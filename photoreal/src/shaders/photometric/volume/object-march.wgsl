// The shared march for discs, jets, remnants and nebulae (docs/objects/object-speed.md). Every such object is a record and one of
// three stored forms, and all three go through the same light sums, the same step rule and the same way out:
//   LAYER   a thin disc: flow kept as polar maps, height profile in closed form (feeding discs, planet-forming discs, rings)
//   BRICKS  a solved or baked volume: sparse 8^3 bricks with a skip distance in every empty one (jets, lobes, pulsar and planetary nebulae)
//   SHEET   a folded thin shell: one radius and light per direction (remnants, wind bubbles, nova shells)
// Nothing is computed from noise here. What moves is baked before the march (object-bake.wgsl), once a frame at most.
//
// Record: OM_ROWS vec4 in om_rec, lengths in the object's own unit.
//   0 centre from the camera's origin (object units), kind    1 its x axis, unit length in scene units
//   2 its y axis, bounding radius                             3 total light r g b, radius of the equal Gaussian
//   4.. by kind, see om_layer, om_bricks, om_sheet
struct OmFrame {
  eye: vec3f, pix: f32,
  right: vec3f, width: f32,
  up: vec3f, height: f32,
  fwd: vec3f, objects: f32,                       // tiles that hold an object
  step_k: f32, cut: f32, cubic: f32, dither: f32,   // step factor, light not worth a step, smooth reads, uneven start for discs (0 to 1)
}
@group(0) @binding(0) var<uniform> om: OmFrame;
@group(0) @binding(1) var<storage, read> om_rec: array<vec4f>;
@group(0) @binding(2) var om_rep: sampler;                       // linear, repeats along u
@group(0) @binding(3) var om_lin: sampler;                       // linear, clamped
@group(0) @binding(4) var om_shape: texture_2d_array<f32>;       // per layer object: height of the middle, thickness, shock, slope to the centre
@group(0) @binding(5) var om_flow: texture_2d_array<f32>;        // two pages per layer object: coarse and fine eddies, now
@group(0) @binding(6) var om_table: texture_2d<f32>;             // rows: colour of temperature, temperature of radius
@group(0) @binding(7) var om_index: texture_3d<u32>;             // per brick cell: skip distance, or brick number + OM_FULL
@group(0) @binding(8) var om_atlas: texture_3d<f32>;
@group(0) @binding(9) var<storage, read> om_scale: array<vec4f>; // two rows per brick: largest light of its channels
@group(0) @binding(10) var om_shell: texture_2d_array<f32>;
@group(0) @binding(13) var om_loop: texture_2d_array<f32>;        // a disc's stored flow, as object-bake.wgsl reads it
@group(0) @binding(15) var om_orbit: texture_2d<f32>;              // light paths round a hole, see object-orbit.wgsl
@group(0) @binding(16) var om_sweep: texture_2d<f32>;
@group(0) @binding(14) var<storage, read> om_rings: array<vec4f>;

const OM_ROWS: u32 = 16u;
const OM_LAYER: u32 = 1u;
const OM_BRICKS: u32 = 2u;
const OM_SHEET: u32 = 3u;
const OM_FULL: u32 = 0x80000000u;
const OM_TAU: f32 = 6.28318531;
// Counting is compiled in only for the checks.
override OM_COUNT: bool = false;
var<private> om_reads: f32;
var<private> om_places: f32;
// 0 to 1, different in neighbouring pixels: turns the faint contours that equal steps leave on a disc into fine grain.
var<private> om_dither: f32;
// Which of four sets of places a volume uses: neighbours in a square of 2 x 2 rays differ, once a cell is smaller than a pixel.
var<private> om_set: u32;
var<private> om_plane: vec2f;  // where the light of a bent ray left the disc, in the disc's plane
var<private> om_pix: f32;     // angle between rays; smaller while a pixel sends several
fn om_note(reads: f32) { if (OM_COUNT) { om_reads += reads; } }
fn om_place() { if (OM_COUNT) { om_places += 1.0; } }

// ---- light -----------------------------------------------------------------------------------------------------------------
// c: light so far. tr: share of what lies behind that still shows. at: depth weighted by light, over its weight.
struct OmSum { c: vec3f, tr: vec3f, at: vec2f }
fn om_new() -> OmSum { return OmSum(vec3f(0.0), vec3f(1.0), vec2f(0.0)); }
fn om_lum(c: vec3f) -> f32 { return dot(c, vec3f(0.2126, 0.7152, 0.0722)); }
// Optical depth of a piece whose opacity runs from a0 to a1 as an exponential: exact for exp(z), close for a Gaussian's flank.
fn om_depth(a0: f32, a1: f32, ds: f32) -> f32 {
  let hi = max(a0, a1);
  let lo = max(min(a0, a1), 1e-6 * hi);
  let q = lo / max(hi, 1e-30);
  return ds * select((hi - lo) / -log(max(q, 1e-7)), 0.5 * (a0 + a1), q > 0.9 || hi <= 0.0);
}
// A piece of thick gas: the source runs straight from s0 to s1 in optical depth.
fn om_thick(o: ptr<function, OmSum>, tau: f32, s0: vec3f, s1: vec3f, t: f32) {
  if (tau <= 0.0) { return; }
  let e = exp(-min(tau, 60.0));
  let one = 1.0 - e;
  let lean = select(one / tau - e, 0.5 * tau, tau < 1e-3);
  let add = (*o).tr * (s0 * one + (s1 - s0) * lean);
  let w = om_lum(add);
  (*o).c += add;
  (*o).at += vec2f(w * t, w);
  (*o).tr *= e;
}
// A piece of thin gas: light j per length, opacity a per length in each colour.
fn om_thin(o: ptr<function, OmSum>, j: vec3f, a: vec3f, ds: f32, t: f32) {
  let x = a * ds;
  let e = exp(-x);
  let add = (*o).tr * j * ds * select((1.0 - e) / max(x, vec3f(1e-6)), 1.0 - 0.5 * x, x < vec3f(1e-3));
  let w = om_lum(add);
  (*o).c += add;
  (*o).at += vec2f(w * t, w);
  (*o).tr *= e;
}
fn om_done(o: ptr<function, OmSum>) -> bool { return max((*o).tr.x, max((*o).tr.y, (*o).tr.z)) < om.cut; }

// ---- LAYER -------------------------------------------------------------------------------------------------------------------
//   4 rim radius, inner edge, thickness over radius at the rim, optical depth at the rim (half)
//   5 strength of eddies in density, in heat, of the torn atmosphere, of shocks in heat
//   6 share of heat from the centre, impact's temperature, line light, how far the pattern has turned (radians, less whole turns)
//   7 shape page, flow page, table row, steepest height over radius (from the shape map)
//   8 flow map: ln(r / rim) of its first row, 1 / its span, radians a texel, rows a radian of ln r
//   9 mass (0: straight rays), whether there is a third size of eddies; since the last frame: angle turned at the rim, turn of the axes
//   14 round a hole: powers of the shift with which red, green and blue grow
//   13 how far the rim has turned since each of the two flow maps was made
//   12 light paths: angle of the path that winds for ever (0: seen from too far to bend visibly), how the rows crowd towards it, rows
//   10 where the stream lands: angle, radius over the rim's, whether it does      11 third eddies' rings, see om_ring
// Heights of a layer above which its gas is not looked at; longest step in heights; optical depth of a step near the surface.
const OM_TOP: f32 = 5.2;
const OM_EASY: f32 = 0.5;
const OM_SKIN: f32 = 0.05;
const OM_WANT: f32 = 0.3;
const OM_AGAIN: f32 = 2.0;        // a step this many times deeper than asked is taken again, half as long
const OM_RIM: f32 = 1.31;         // torn blobs reach this far past the rim
struct OmGas { a: f32, z: f32, h: f32, s: vec3f, slope: f32, mid: f32, wide: f32 }   // opacity, height in heights, height, source, fall of ln a, middle plane, one height over radius
fn om_ring(b: u32, lr: f32, turn: f32) -> vec2f {
  let L = om_rec[b + 11u];             // first ring's number, its row in om_rings, orbits between frames, half a texel
  let q = lr * 34.0;
  let i = floor(q);
  let fr = q - i;
  var o = vec2f(0.0);
  for (var a = 0; a < 2; a++) {
    let weight = select(cos(fr * 1.57079633), sin(fr * 1.57079633), a == 1);
    let id = i + f32(a);
    let u = (q - id) * 0.5;
    let R = om_rings[u32(max(id - L.x, 0.0) + L.y)];
    let x = 17.0 * turn + R.w + L.w;
    let go = exp(-1.5 * u) * L.z;
    let e0 = textureSampleLevel(om_loop, om_rep, vec2f(x - go * R.z, u + 0.5), u32(R.x), 0.0).xy;
    let e1 = textureSampleLevel(om_loop, om_rep, vec2f(x + go * (1.0 - R.z), u + 0.5), u32(R.y), 0.0).xy;
    o += weight * (mix(e0, e1, R.z) * 255.0 - 112.0) / 28.0;
  }
  om_note(4.0);
  return o;
}
fn om_edge(a: f32, b: f32, x: f32) -> f32 { let t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
// Opacity and source of the disc at p; k points to the eye. Same formulas as gas() in compact-look-2, on baked maps.
fn om_layer_gas(b: u32, p: vec3f, k: vec3f, px: f32, top: f32) -> OmGas {
  let A = om_rec[b + 4u];
  let B = om_rec[b + 5u];
  let C = om_rec[b + 6u];
  let D = om_rec[b + 7u];
  let F = om_rec[b + 8u];
  let G = om_rec[b + 9u];
  let r = max(length(p.xy), 1e-9);
  let x = r / A.x;
  let lr = log(x);
  let ph = atan2(p.y, p.x);
  let S = textureSampleLevel(om_shape, om_rep, vec2f(ph / OM_TAU, sqrt(x / 1.32)), u32(D.x), 0.0);
  om_note(1.0);
  om_place();
  let H = A.z * r * exp(0.125 * lr) * S.y;
  var z = (p.z - S.x * r) / H;
  // The rim is tapered: a ray that comes from outside must clear the full height that stands behind it.
  var o = OmGas(0.0, z, H, vec3f(0.0), 0.0, S.x * r, H / (r * sqrt(max(1.0 - om_edge(0.90, 1.15, x), 0.06))));
  if (abs(z) > top + 0.15 || x > OM_RIM || r < A.y * 0.97) { return o; }
  let hz = z * H / r;
  let rim = om_edge(0.7, 1.0, x);
  // Eddies: two pages, the second four times finer round the circle. Higher layers lean back, as the gas there lags.
  let ang = (ph + C.w - 0.25 * abs(hz) + select(0.0, 1.7, hz < 0.0) * om_edge(0.6, 1.0, x)) / OM_TAU;
  let v = (lr - 1.1 * abs(hz) - F.x) * F.y;
  // The maps may be a few frames old: since then each ring has turned at its own speed.
  let late = om_rec[b + 13u].xy * exp(1.65 * abs(hz) - 1.5 * lr) / OM_TAU;
  let lod = log2(max(px / (r * F.z), 1e-6));
  let e1 = (textureSampleLevel(om_flow, om_rep, vec2f(ang - late.x, v), u32(D.y), max(lod, 0.0)) * 255.0 - 112.0) / 28.0;
  let e2 = (textureSampleLevel(om_flow, om_rep, vec2f(4.0 * (ang - late.y), v), u32(D.y) + 1u, max(lod, 0.0)) * 255.0 - 112.0) / 28.0;
  om_note(2.0);
  var lumps = 0.955 * (e1.x + 0.30 * e2.x);
  var warm = 0.955 * (e1.y + 0.34 * e2.y);
  var fine = e2.x;
  if (G.y > 0.0) {
    // Near views only: a third size of eddies, seventeen times round the circle, straight from the stored loop.
    let see = 1.0 - smoothstep(0.5, 1.5, px / (r * 0.0009));
    if (see > 0.0) {
      let e3 = see * om_ring(b, lr - 1.1 * abs(hz), ang);
      lumps = 0.985 * lumps + 0.94 * 0.17 * e3.x;
      warm = 0.985 * warm + 0.94 * 0.20 * e3.y;
      fine += 0.55 * e3.x;
    }
  }
  let lump = clamp(lumps, -2.6, 3.0);
  let past = z * z;
  let J = om_rec[b + 10u];
  let da = ph - J.x - OM_TAU * floor((ph - J.x) / OM_TAU + 0.5);
  let dr = (x - J.y) / 0.085;
  let imp = select(0.0, exp(-da * da * select(3.893, 77.85, da < 0.0) - dr * dr - 0.16 * past), J.z > 0.0);
  let grow = 1.0 + B.x * 0.2 * lump * (1.0 - 0.3 * rim) + 0.35 * imp * (1.0 + 0.5 * lump);
  z /= max(grow, 0.3);
  let az = abs(z);
  let edge = 1.0 - om_edge(0.90, 1.10, x * (1.0 - 0.05 * lump) - 0.08 * imp + 0.012 * z * z);
  let inner = om_edge(A.y * 0.97, A.y * 1.12, r);
  let gauss = exp(-0.5 * z * z);
  let stir = exp(B.x * lump);
  let body = gauss + 0.010 * B.z * exp(-1.35 * az + 1.1 * fine) * om_edge(6.2, 4.0, az);
  let tau = A.w * min(exp(-0.75 * lr), 12.0);
  o.a = 2.0 * tau / (2.5066 * H) * body * edge * inner * stir;
  o.slope = az / max(H * max(grow, 0.3), 1e-30);
  if (o.a * H < 1e-5) { o.a = 0.0; return o; }
  let above = tau * edge * gauss / (0.7 * az + sqrt(0.12 * z * z + 0.64)) * 0.8 * sqrt(stir);
  let te = textureSampleLevel(om_table, om_lin, vec2f(((1.0 + lr / 13.8155) * 511.0 + 0.5) / 1024.0, (D.z + 1.5) / vec2f(textureDimensions(om_table)).y), 0.0).x;
  // ln T: warmer deep down, in eddies and behind shocks.
  var t4 = 0.75 * (min(above, 2.2) + 0.6667);
  let hot = max(1.0 + B.y * clamp(warm, -2.2, 3.2) + B.w * S.z, 0.35);
  if (C.x > 0.0) {
    // Slopes that face the centre catch its light: the fall of the eddies, and of the fixed shape, over a step of 0.965 of the radius.
    let vi = (lr - 0.0356271781 - F.x) * F.y;
    let ai = (ph + C.w) / OM_TAU;
    let i1 = textureSampleLevel(om_flow, om_rep, vec2f(ai - late.x, vi), u32(D.y), max(lod, 0.0)).x;
    let i2 = textureSampleLevel(om_flow, om_rep, vec2f(4.0 * (ai - late.y), vi), u32(D.y) + 1u, max(lod, 0.0)).x;
    om_note(2.0);
    let inward = clamp(0.955 * ((i1 * 255.0 - 112.0) + 0.30 * (i2 * 255.0 - 112.0)) / 28.0, -2.6, 3.0);
    let away = 1.0 - 0.9 * om_edge(0.74, 1.02, x);
    let rel = 1.25 * B.x * (lump - inward) + S.w;
    t4 *= max(clamp(1.0 + C.x * rel * away, 0.08, 2.0) * (1.0 - C.x * (1.0 - away)), 0.035);
  }
  var lt = te + 0.25 * log(t4) + log(hot);
  if (imp > 0.002) {
    let spot = 4.0 * log(C.y * (1.0 + 0.1 * lump + 0.06 * fine));
    let base = 4.0 * lt;
    lt = 0.25 * (base + log(1.0 + exp(spot - base) * imp * sqrt(imp)));
  }
  if (G.x > 0.0) {
    let R = length(p);
    let fall = max(1.0 - 2.0 * G.x / R, 0.02);
    let beta = sqrt(G.x / max(r - 2.0 * G.x, G.x));
    let er = p / R;
    let kr = dot(k, er);
    let kt = (k - er * kr) * sqrt(fall);
    let kl = (kt + er * kr) / sqrt(kr * kr + dot(kt, kt));
    let c = (p.x * kl.y - p.y * kl.x) / r;
    lt += log(sqrt(fall * max(1.0 - beta * beta, 0.05)) / (1.0 - beta * c));
  }
  let size = vec2f(textureDimensions(om_table));
  o.s = exp(textureSampleLevel(om_table, om_lin, vec2f(((lt / 2.302585 - 2.7) / 7.8 * 1023.0 + 0.5) / 1024.0, (D.z + 0.5) / size.y), 0.0).xyz);
  om_note(2.0);
  if (C.z > 0.0) { o.s += vec3f(2.9, 0.30, 0.75) * (om_lum(o.s) * C.z * (1.0 - om_edge(0.03, 0.40, above))); }
  return o;
}
// Way along the ray to the cone |z| = s r, a little past it; 1e9 when it is never met.
fn om_cone(p: vec3f, d: vec3f, s: f32) -> f32 {
  let k = s * s;
  let a = d.z * d.z - k * dot(d.xy, d.xy);
  let q = p.z * d.z - k * dot(p.xy, d.xy);
  let c = p.z * p.z - k * dot(p.xy, p.xy);
  let D = q * q - a * c;
  if (D < 0.0) { return 1e9; }
  // Both roots by the form that keeps its digits.
  let m = -(q + select(-1.0, 1.0, q >= 0.0) * sqrt(D));
  let t0 = m / select(a, 1e-12, abs(a) < 1e-12);
  let t1 = c / select(m, 1e-30, abs(m) < 1e-30);
  let lo = min(t0, t1);
  let t = select(max(t0, t1), lo, lo > 0.0);
  return select(1e9, t * 1.0001, t > 0.0);
}
// The last place in the gas and how far along the ray it was (below 0: outside). Kept from one leg to the next.
var<private> om_last: OmGas;
var<private> om_from: f32;
var<private> om_entered: bool;
var<private> om_back: bool;     // the last step was cut in half
var<private> om_gap: f32;       // the last place without gas, when it lay inside the layer (below 0: none)
// A light path through the disc: straight, or round a mass that does not spin. There it stays in a plane, so its height over the radius is a plain
// sine of the angle swept round the hole, and only the radius is looked up (object-orbit.wgsl). t: length, or swept angle.
struct OmPath { p: vec3f, d: vec3f, speed: f32 }              // place, unit direction, length for one of t
var<private> om_bent: bool;
var<private> om_out: vec3f;      // straight: start; bent: the way from the hole to the camera
var<private> om_way: vec3f;      // straight: direction; bent: at right angles to it, in the path's plane
var<private> om_row: vec4f;      // row in the table, whole swept angle, b (in the disc's unit), 1 / whole angle
fn om_path(t: f32) -> OmPath {
  if (!om_bent) { return OmPath(om_out + t * om_way, om_way, 1.0); }
  let n = vec2f(textureDimensions(om_orbit));
  let U = textureSampleLevel(om_orbit, om_lin, vec2f((t * om_row.w * (n.x - 1.0) + 0.5) / n.x, om_row.x), 0.0).xy;
  om_note(1.0);
  let c = cos(t);
  let s = sin(t);
  let e = c * om_out + s * om_way;
  let f = c * om_way - s * om_out;
  let r = om_row.z / max(U.x, 1e-6);
  let v = f - U.y / max(U.x, 1e-6) * e;                      // dr/dt over r is -u'/u
  let l = length(v);
  return OmPath(r * e, v / l, r * l);
}
var<private> om_tilt: vec2f;     // bent: the sine of the height angle is x sin(t + y)
// Swept angle until a bent path next meets the cone z = q r (q with its sign); 9 when it never does.
fn om_meet(t: f32, q: f32) -> f32 {
  let k = q / sqrt(1.0 + q * q) / om_tilt.x;
  if (abs(k) >= 1.0) { return 9.0; }
  let a = asin(k);
  let now = t + om_tilt.y;
  // One that was passed a moment ago counts as here, not as a whole turn away.
  let x = fract((vec2f(a, 3.14159265 - a) - now) / OM_TAU + 0.01) - 0.01;
  return max(min(x.x, x.y), 0.0) * OM_TAU;
}
var<private> om_was: f32;        // t of the last place in the gas
fn om_layer_leg(b: u32, o: ptr<function, OmSum>, ta: f32, tb: f32, sa: f32) {
  let A = om_rec[b + 4u];
  let steep = om_rec[b + 7u].w;
  let rough = A.w * exp(2.0 * om_rec[b + 5u].x) / (OM_SKIN * 3.0);
  var t = ta;
  var s = sa;                                               // length so far
  var stop = false;
  om_from = -1.0;
  om_gap = -1.0;
  om_entered = true;
  for (var i = 0u; i < u32(max(48.0, 48.0 / om.step_k)) && t < tb; i++) {
    let way_ = om_path(t);
    let p = way_.p;
    let d = way_.d;
    let r = length(p.xy);
    let az = abs(p.z);
    // The gas above this many heights holds less than OM_SKIN of optical depth along the ray, eddies included.
    let deep = rough / max(abs(d.z), 0.06);
    let top = clamp(sqrt(2.0 * log(max(deep * min(exp(-0.75 * log(max(r / A.x, 1e-9))), 12.0), 3.0))), 2.0, OM_TOP);
    // How fast the ray changes its height over the local surface, with a floor for rays that graze it.
    let climb = max(abs(d.z - p.z * dot(p.xy, d.xy) / max(r * r, 1e-30)), abs(d.z)) + 0.03;
    var h = 0.0;
    if (az > steep * r * 1.0001 + 1e-9 || r > OM_RIM * A.x || r < A.y) {
      // Clear of the steepest surface: no map needed, one step to where the ray meets that cone.
      om_from = -1.0;
      om_gap = -1.0;
      om_entered = true;
      if (r > OM_RIM * A.x && dot(p.xy, d.xy) > 0.0) { return; }
      h = max(0.95 * (A.y - r), select(0.25, 0.05, om_bent) * A.y);
      if (r > OM_RIM * A.x) { h = 0.8 * (r - (OM_RIM - 0.01) * A.x); }
      if (az > steep * r && !om_bent) { h = max(h, om_cone(p, d, steep)); }
      h = max(h, 1e-5 * (tb - ta) * way_.speed);
    } else {
      let g = om_layer_gas(b, p, -d, om_pix * s, top);
      if (g.a <= 0.0) {
        // The end of a torn piece lies somewhere in the last step: half of it, on average.
        if (om_from >= 0.0) { om_thick(o, 0.5 * om_last.a * (s - om_from), om_last.s, om_last.s, 0.5 * (om_from + s)); }
        om_from = -1.0;
        om_entered = true;
        // Above the gas: step to its top, taken as a cone of the slope found here. Elsewhere (past the rim) small even steps.
        let above = abs(p.z - g.mid) > top * g.wide * r;
        om_gap = select(s, -1.0, above);
        var to = 0.0;
        if (above) {
          if (om_bent) { to = min(0.98 * om_meet(t, g.mid / r + sign(p.z - g.mid) * top * g.wide), 0.35) * way_.speed; }
          else { to = min(0.98 * om_cone(vec3f(p.xy, p.z - g.mid), d, top * g.wide), 0.4 * r); }
        }
        h = max(to, om.step_k * max(0.7 * (abs(g.z) - top), 0.4) * g.h / climb);
        if (r < 1.2 * A.y) { h = max(h, 0.02 * r); }        // the inner edge is as sharp as the rim, but as wide as the radius
      } else {
        let grow = -sign(g.z) * (d.z - 1.125 * p.z * dot(p.xy, d.xy) / max(r * r, 1e-30)) * g.slope;
        let shone = (*o).tr.x;
        let want = om.step_k * OM_WANT / max(sqrt((*o).tr.x), 0.15);
        // A step that ran from thin gas into a dense eddy: look half way first, or the eddy's edge is put too far out and comes out dark.
        if (om_from >= 0.0 && !om_back && g.a > 1.5 * om_last.a && (*o).tr.x > 0.1 && om_depth(om_last.a, g.a, s - om_from) > OM_AGAIN * want) {
          om_back = true;
          t = 0.5 * (t + om_was);
          s = 0.5 * (s + om_from);
          continue;
        }
        om_back = false;
        if (om_from >= 0.0) { om_thick(o, om_depth(om_last.a, g.a, s - om_from), om_last.s, g.s, 0.5 * (om_from + s)); }
        else if (om_gap >= 0.0) { om_thick(o, 0.5 * g.a * (s - om_gap), g.s, g.s, s); }
        else if (grow > 0.0 && om_entered) { om_thick(o, min(g.a / grow, 0.3), g.s, g.s, s); }     // the thin gas passed on the way in, in closed form
        // Where the light of the first crossing comes from, as a mean over its places, so that it runs smoothly from ray to ray.
        if (om_bent && !om_seen) { let w = shone - (*o).tr.x; om_plane += w * p.xy; om_weight += w; }
        let uneven = select(1.0, 1.0 - 0.7 * om_dither, om_from < 0.0);
        if (om_done(o)) { return; }
        om_last = g;
        om_from = s;
        om_was = t;
        om_gap = -1.0;
        // Step rule: the way to the next share of optical depth, for gas that thickens as an exponential, but no more than a layer height.
        let easy = om.step_k * OM_EASY * g.h / max(climb, 0.6);      // eddies are about a height wide sideways too
        let way = select(want / g.a, log(max(1.0 + want * grow / g.a, 1e-3)) / select(grow, 1e-9, abs(grow) < 1e-9), abs(grow) * want > 1e-3 * g.a);
        h = clamp(select(way, easy, way <= 0.0 || grow * want < -0.9 * g.a), 0.05 * easy, easy) * uneven;
      }
    }
    if (om_bent) {
      // Along a bent path the angle for a length is good only over a part of the radius.
      h = min(h, 0.35 * way_.speed);
    }
    t += h / way_.speed;
    s += h;
  }
}
var<private> om_seen: bool;
var<private> om_weight: f32;
fn om_layer(b: u32, o0: vec3f, d0: vec3f) -> OmSum {
  var o = om_new();
  om_back = false;
  om_seen = false;
  om_weight = 0.0;
  om_plane = vec2f(0.0);
  let A = om_rec[b + 4u];
  let G = om_rec[b + 9u];
  let top = OM_RIM * A.x;
  let steep = om_rec[b + 7u].w;
  let M = G.x;
  om_bent = M > 0.0 && om_rec[b + 12u].x > 0.0;
  if (!om_bent) {
    // Straight ray: the piece inside the rim's cylinder and under the steepest height.
    let a = dot(d0.xy, d0.xy);
    let q = dot(o0.xy, d0.xy);
    let c = dot(o0.xy, o0.xy) - top * top;
    let D = q * q - a * c;
    if (D <= 0.0 || a < 1e-12) { if (c > 0.0) { return o; } }
    let s = sqrt(max(D, 0.0));
    var ta = select(max((-q - s) / max(a, 1e-12), 0.0), 0.0, a < 1e-12);
    var tb = select((-q + s) / max(a, 1e-12), 1e9, a < 1e-12);
    let high = steep * top;
    let u = 1.0 / select(d0.z, 1e-9, abs(d0.z) < 1e-9);
    let z0 = (-high - o0.z) * u;
    let z1 = (high - o0.z) * u;
    ta = max(ta, min(z0, z1));
    tb = min(tb, max(z0, z1));
    if (tb <= ta) { return o; }
    om_out = o0;
    om_way = d0;
    om_layer_leg(b, &o, ta, tb, ta);
    return o;
  }
  // The path's row, from the angle between the ray and the way to the hole.
  let r0 = length(o0);
  om_out = o0 / r0;
  let side = d0 - om_out * dot(d0, om_out);
  let sine = length(side);
  om_way = side / max(sine, 1e-7);
  let turn = atan2(sine, -dot(d0, om_out));
  let E = om_rec[b + 12u];                                    // angle of the path that winds for ever, how the rows crowd, rows
  let falls = turn < E.x;
  let near = clamp(select((turn - E.x) / (3.14159265 - E.x), 1.0 - turn / E.x, falls), 0.0, 1.0);
  let half = 0.5 * E.z;
  let row = select(half, 0.0, falls) + log(1.0 + near * (exp(E.y) - 1.0)) / E.y * (half - 1.0);
  let low = min(floor(row), select(E.z - 2.0, half - 2.0, falls));
  let S0 = textureLoad(om_sweep, vec2i(i32(low), 0), 0).x;
  let S1 = textureLoad(om_sweep, vec2i(i32(low) + 1, 0), 0).x;
  om_note(2.0);
  let whole = mix(S0, S1, row - low);
  om_row = vec4f((row + 0.5) / E.z, whole, r0 * max(sin(turn), 1e-6) / sqrt(1.0 - 2.0 * M / r0), 1.0 / whole);
  // Height over radius along the path is A sin(t + lag): it lies under the steepest height in one interval a half turn.
  let amp = max(length(vec2f(om_out.z, om_way.z)), 1e-7);
  let lag = atan2(om_out.z, om_way.z);
  om_tilt = vec2f(amp, lag);
  let reach = steep / sqrt(1.0 + steep * steep) / amp;
  if (reach >= 1.0) { om_layer_leg(b, &o, 0.0, whole, 0.0); }
  else {
    let wide = asin(reach);
    var k = ceil((lag - wide) / 3.14159265);
    for (var i = 0; i < 6; i++) {
      let mid = k * 3.14159265 - lag;
      if (mid - wide >= whole || om_done(&o)) { break; }
      om_layer_leg(b, &o, max(mid - wide, 0.0), min(mid + wide, whole), r0);
      om_seen = om_weight > 0.3;
      k += 1.0;
    }
  }
  om_plane /= max(om_weight, 1e-6);
  if (falls) { o.tr = vec3f(0.0); }
  return o;
}

// ---- BRICKS ------------------------------------------------------------------------------------------------------------------
//   4 cells along x y z (finest), levels      5 colour of channel 0, opacity's share in red
//   6 colour of channel 1, in green           7 colour of channel 2, in blue
//   8 opacity, tint of the second page (rgb gains)
//   9 gains of scattered light for tables 1 to 4, measured by this march itself from the direction it is seen: wide cells mix a star with
//     the dust that hides it, so coarse levels would show too much of it
//   10.. per table: first index cell x y z, - (row 10: light of a bright pixel)        15 light packed round the star at the centre, its radius
// A table's entry is a skip distance, or: brick number (24 bits), whether a second page follows (bit 24), the brick's level (bits 26-28), OM_FULL.
// Sample places lie on spheres round the eye, the same for every pixel, and each sphere reads the volume with its own small offset. The offsets
// follow a tent, so the mean of the linear reads is the cubic B-spline: smooth pictures for one read a place, with no grain and nothing to settle.
const OM_FAINT: f32 = 0.1;          // share of the bright level under which a brick counts as faint
fn om_tent(i: u32) -> vec3f {
  let k = vec3u(i * 3518319155u, i * 2882110345u, i * 2360945575u);      // the R3 sequence in whole numbers
  let u = vec3f(k >> vec3u(8u)) / 16777216.0;
  let w = 2.0 * u - 1.0;
  return sign(w) * (1.0 - sqrt(1.0 - abs(w)));
}
fn om_home(n: u32, across: vec3u) -> vec3f { return vec3f(vec3u(n % across.x, (n / across.x) % across.y, n / (across.x * across.y)) * 10u + 1u); }
fn om_bricks(b: u32, o0: vec3f, d0: vec3f) -> OmSum {
  var o = om_new();
  let N = om_rec[b + 4u];
  let half = 0.5 * N.xyz;
  let inv = 1.0 / select(d0, vec3f(1e-9), abs(d0) < vec3f(1e-9));
  let q0 = (-half - o0) * inv;
  let q1 = (half - o0) * inv;
  let lo = min(q0, q1);
  let hi = max(q0, q1);
  let ta = max(max(lo.x, max(lo.y, lo.z)), 0.0);
  let tb = min(hi.x, min(hi.y, hi.z));
  if (tb <= ta) { return o; }
  let c0 = om_rec[b + 5u];
  let c1 = om_rec[b + 6u];
  let c2 = om_rec[b + 7u];
  let kap = vec3f(c0.w, c1.w, c2.w);
  var tint = om_rec[b + 8u];
  // Level whose cell is as wide as the pixel where the ray enters; between two levels, each sphere picks one, in proportion.
  let want = clamp(log2(max(om_pix * max(ta, 1e-3) * 1.2, 1.0)), 0.0, N.w - 1.0);
  let base = u32(want);
  let part = want - f32(base);
  let bright = om_rec[b + 10u].w;
  let gains = om_rec[b + 9u];
  var g0 = 1.0;
  if (base > 0u) { g0 = gains[min(base, 4u) - 1u]; }
  tint = vec4f(tint.x, tint.yzw * mix(g0, gains[min(base, 3u)], part));
  let cell = exp2(want);
  let ds = om.step_k * cell;
  let kind = select(0u, om_set & 3u, want > 0.0);
  let phase = (f32(kind) + 0.5) * 0.25;
  let start = kind * 7919u;
  var i = u32(max(ceil(ta / ds - phase), 0.0));
  let texels = vec3f(textureDimensions(om_atlas));
  let across = vec3u(textureDimensions(om_atlas)) / 10u;
  // The peak round the star is a small Gaussian, one event at its own depth.
  let star = om_rec[b + 15u];
  let ts = -dot(o0, d0);
  let off = o0 + ts * d0;
  let s2 = star.w * star.w + 0.25 * om_pix * om_pix * ts * ts;
  var peak = select(0.0, exp(-min(0.5 * dot(off, off) / s2, 60.0)) / (OM_TAU * s2), ts > 0.0 && star.w > 0.0);
  for (var n = 0u; n < 400u; n++) {
    let t = (f32(i) + phase) * ds;
    if (t >= tb) { break; }
    let coarse = part > 0.0 && fract(f32(i + 5u * kind) * 0.7548777) < part;
    let level = base + select(0u, 1u, coarse);
    let size = exp2(f32(level));
    let grid = max(N.xyz / size, vec3f(1.0));
    let q = (o0 + t * d0 + half) / size;
    let at = clamp(q + om.cubic * om_tent(i + start), vec3f(0.0), grid - 0.001);
    let bc = vec3u(at) / 8u;
    let first = vec3u(om_rec[b + 10u + level].xyz);
    let slot = textureLoad(om_index, first + bc, 0).x;
    om_note(1.0);
    if (slot < OM_FULL) {
      // Empty: every brick nearer than `slot` is empty too. One cell is kept back for the offsets.
      let side = 8.0 * f32(slot) - 1.0;
      let w0 = (vec3f(bc) * 8.0 - (side - 7.0) - q) * inv;
      let w1 = (vec3f(bc) * 8.0 + side + 1.0 - q) * inv;
      let w = max(w0, w1);
      let far = max(min(w.x, min(w.y, w.z)), 0.0) * size;
      i = max(i + 1u, u32(ceil((t + far) / ds - phase)));
      continue;
    }
    om_place();
    // The brick may be kept at a coarser level, where the volume is smooth; then the step is as much longer. Long steps start only at
    // multiples of their own length, so that the places stay the same for every pixel.
    let up = min((slot >> 26u) & 7u, level + 3u) - level;
    // A brick too faint to show, even if its brightest cell filled it, takes steps twice as long.
    let most = om_scale[2u * (slot & 0xffffffu)];
    let faint = (om_lum(most.x * c0.xyz + most.y * c1.xyz + most.z * c2.xyz) * o.tr.y + 0.2 * bright * most.w) * 8.0 * ds < OM_FAINT * bright && (slot & 0x1000000u) == 0u;
    var m = 1u << (up + select(0u, 1u, faint));
    m = min(m, max(1u << countTrailingZeros(i | 8u), 1u));
    let len = ds * f32(m);
    let shrink = exp2(-f32(up));
    let mid = 0.5 * f32(m - 1u) * ds;
    let corner = 8.0 * vec3f(bc >> vec3u(up));
    let local = clamp((at + mid / size * d0) * shrink - corner, vec3f(-0.5), vec3f(8.5));
    let num = slot & 0xffffffu;
    let e = textureSampleLevel(om_atlas, om_lin, (om_home(num, across) + local) / texels, 0.0);
    om_note(1.0);
    let v = e * om_scale[2u * num];
    var j = v.x * c0.xyz + v.y * c1.xyz + v.z * c2.xyz;
    if ((slot & 0x1000000u) != 0u) {
      // The second page, light scattered by dust, sits in the next brick; the finest level keeps it times the square of the distance to the star.
      let f = textureSampleLevel(om_atlas, om_lin, (om_home(num + 1u, across) + local) / texels, 0.0);
      om_note(1.0);
      let from_star = o0 + (t + mid) * d0;
      j += (f * om_scale[2u * num + 2u]).xyz * tint.yzw / select(1.0, dot(from_star, from_star) + 2.25, level + up == 0u);
    }
    let a = kap * (v.w * tint.x);
    if (peak > 0.0 && t + mid + 0.5 * len > ts) {
      // Dimmed by the part of this step that lies before it: the star sits in the densest dust there is.
      o.c += o.tr * exp(-a * clamp(ts - (t + mid - 0.5 * len), 0.0, len)) * star.xyz * tint.yzw * peak;
      peak = 0.0;
    }
    om_thin(&o, j, a, len, t + mid);
    if (om_done(&o)) { break; }
    i += m;
  }
  if (peak > 0.0) { o.c += o.tr * star.xyz * tint.yzw * peak; }
  return o;
}

// ---- SHEET -------------------------------------------------------------------------------------------------------------------
//   4 mean, least, greatest radius, gap between the two lines' layers over the radius
//   5 colour of the first line's total light      6 colour of the second      7 page, map size, steepest slope, growth since the last frame
struct OmKnot { f: f32, r: f32, ha: f32, o3: f32, wide: f32 }
fn om_oct(d: vec3f) -> vec2f {
  let p = d.xy / (abs(d.x) + abs(d.y) + abs(d.z));
  let s = select(vec2f(-1.0), vec2f(1.0), p >= vec2f(0.0));
  return 0.5 * select((1.0 - abs(p.yx)) * s, p, d.z >= 0.0) + 0.5;
}
// Levels sit side by side with one texel of border, as in the remnants' atlas.
fn om_sheet_read(page: u32, n: f32, uv: vec2f, l: u32) -> vec4f {
  var a = vec2f(0.0);
  if (l > 0u) { a = vec2f(n + 2.0, 2.0 * n * (1.0 - exp2(1.0 - f32(l))) * 0.5 + 2.0 * f32(l - 1u)); }
  om_note(1.0);
  return textureSampleLevel(om_shell, om_lin, (a + 1.0 + uv * n * exp2(-f32(l))) / vec2f(textureDimensions(om_shell)), page, 0.0);
}
fn om_sheet_smooth(page: u32, n: f32, uv: vec2f) -> vec4f {
  let x = uv * n - 0.5;
  let i = floor(x);
  let f = x - i;
  let g = 1.0 - f;
  let w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0;
  let w3 = f * f * f / 6.0;
  let a = g * g * g / 6.0 + w1;
  let lo = (clamp(i - 1.0 + w1 / a, vec2f(-1.0), vec2f(n)) + 0.5) / n;
  let hi = (clamp(i + 1.0 + w3 / (1.0 - a), vec2f(-1.0), vec2f(n)) + 0.5) / n;
  return a.y * (a.x * om_sheet_read(page, n, lo, 0u) + (1.0 - a.x) * om_sheet_read(page, n, vec2f(hi.x, lo.y), 0u))
    + (1.0 - a.y) * (a.x * om_sheet_read(page, n, vec2f(lo.x, hi.y), 0u) + (1.0 - a.x) * om_sheet_read(page, n, hi, 0u));
}
// near: whether the front is close enough for its creases to matter; else one plain read does.
fn om_sheet_knot(b: u32, p: vec3f, px: f32, near: bool) -> OmKnot {
  let A = om_rec[b + 4u];
  let D = om_rec[b + 7u];
  let r = max(length(p), 1e-6);
  let uv = om_oct(p / r);
  let texel = 3.5449077 / D.y;
  let lod = clamp(log2(max(px / (r * texel), 1e-6)), 0.0, log2(D.y / 8.0));
  om_place();
  var m: vec4f;
  if (lod <= 0.0) {
    if (near) { m = om_sheet_smooth(u32(D.x), D.y, uv); } else { m = om_sheet_read(u32(D.x), D.y, uv, 0u); }
  } else {
    // Two levels are mixed only near the change from one to the next.
    let l = u32(lod);
    let f = smoothstep(0.25, 0.75, lod - f32(l));
    m = om_sheet_read(u32(D.x), D.y, uv, l + select(0u, 1u, f >= 1.0));
    if (f > 0.0 && f < 1.0) { m = mix(m, om_sheet_read(u32(D.x), D.y, uv, l + 1u), f); }
  }
  let R = A.x * exp(m.x);
  return OmKnot(r - R, r, m.z, m.w, m.y * R * R);
}
fn om_erf(x: f32) -> f32 {
  let t = 1.0 / (1.0 + 0.3275911 * abs(x));
  let y = 1.0 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * exp(-min(x * x, 80.0));
  return sign(x) * y;
}
// Mean of a unit Gaussian layer of width d over a piece on which the distance to it runs straight from a to b.
fn om_layer_mean(a: f32, b: f32, d: f32) -> f32 {
  let e = b - a;
  if (abs(e) < 0.02 * d) { let m = 0.5 * (a + b) / d; return 0.39894228 / d * exp(-0.5 * min(m * m, 160.0)); }
  return 0.5 * (om_erf(b / d * 0.70710678) - om_erf(a / d * 0.70710678)) / e;
}
fn om_sheet_side(b: u32, o: ptr<function, OmSum>, o0: vec3f, d0: vec3f, ta: f32, tb: f32) {
  if (tb <= ta) { return; }
  let A = om_rec[b + 4u];
  let lag = A.w * A.x;
  let c0 = om_rec[b + 5u].xyz;
  let c1 = om_rec[b + 6u].xyz;
  let pix = om_pix;
  var t = ta;
  var near = false;
  var K = om_sheet_knot(b, o0 + t * d0, pix * t, near);
  var rate = 1.0;
  for (var k = 0u; k < 28u && t < tb; k++) {
    let px = pix * t;
    let w0 = sqrt(0.16 * px * px + K.wide);
    let thin = max(px, w0);
    let off = min(abs(K.f), abs(K.f + lag));
    // Far off, go most of the way to where the front would be at the rate of the last piece; close by, less than two widths.
    let h = max(off * clamp(0.62 / rate, 0.45, 1.6) * om.step_k, min(1.8 * thin * om.step_k, 0.08 * K.r));
    var u = min(tb, t + h);
    if (k == 27u) { u = tb; }
    near = off < 0.03 * A.x + 4.0 * px || off < 1.3 * h;
    var Q = om_sheet_knot(b, o0 + u * d0, px, near);
    rate = max(abs(Q.f - K.f) / max(u - t, 1e-9), 0.05);
    // A long step over the front: close in from both sides, so that its own slope sets its light.
    var P = K;
    let next = Q;
    var tp = t;
    var tq = u;
    for (var i = 0u; i < 5u && P.f * Q.f < 0.0 && tq - tp > 3.0 * (thin + lag); i++) {
      let at = mix(tp, tq, P.f / (P.f - Q.f));
      let to = select(-1.0, 1.0, tq - at > at - tp) * min(1.2 * (thin + lag), 0.3 * (tq - tp));
      let m = clamp(at + to, mix(tp, tq, 0.05), mix(tp, tq, 0.95));
      let C = om_sheet_knot(b, o0 + m * d0, px, true);
      if (C.f * P.f > 0.0) { om_sheet_piece(o, P, C, m - tp, 0.5 * (m + tp), px, lag, c0, c1, A.y); P = C; tp = m; }
      else { om_sheet_piece(o, C, Q, tq - m, 0.5 * (m + tq), px, lag, c0, c1, A.y); Q = C; tq = m; }
    }
    om_sheet_piece(o, P, Q, tq - tp, 0.5 * (tp + tq), px, lag, c0, c1, A.y);
    t = u;
    K = next;
  }
}
fn om_sheet_piece(o: ptr<function, OmSum>, P: OmKnot, Q: OmKnot, len: f32, t: f32, px: f32, lag: f32, c0: vec3f, c1: vec3f, inner: f32) {
  let w = sqrt(0.16 * px * px + 0.5 * (P.wide + Q.wide));
  if (min(abs(P.f), abs(Q.f)) > 5.0 * w + lag && P.f * Q.f > 0.0) { return; }
  let e = len / max(P.r * Q.r, 0.25 * inner * inner) * 0.0397887358;     // the floor only guards rays through the very centre
  om_thin(o, (c0 * (om_layer_mean(P.f + lag, Q.f + lag, w) * (P.ha + Q.ha)) + c1 * (om_layer_mean(P.f, Q.f, w) * (P.o3 + Q.o3))) * e, vec3f(0.0), 1.0, t);
}
fn om_sheet(b: u32, o0: vec3f, d0: vec3f) -> OmSum {
  var o = om_new();
  let A = om_rec[b + 4u];
  let ts = -dot(o0, d0);
  let near = o0 + ts * d0;
  let nn = dot(near, near);
  let room = 2.0 * om_pix * max(ts, 0.0) + 0.02 * A.x;
  let hi = A.z + room;
  if (nn >= hi * hi) { return o; }
  let lo = max(A.y - room, 0.0);
  let h1 = sqrt(hi * hi - nn);
  let h0 = sqrt(max(lo * lo - nn, 0.0));
  om_sheet_side(b, &o, o0, d0, max(ts - h1, 0.0), max(ts - h0, 0.0));
  om_sheet_side(b, &o, o0, d0, max(ts + h0, 0.0), max(ts + h1, 0.0));
  return o;
}

// ---- any object ----------------------------------------------------------------------------------------------------------------
// Light, what still shows behind, and the depth of the light (scene units). Below six pixels across the radius the object turns into a
// Gaussian that holds the same light, and at three it is only that; smaller still, it belongs to the pass that draws points.
struct OmHit { c: vec3f, t: f32, tr: vec3f, w: f32 }
const OM_SMALL: f32 = 40.0;
// The picture's own axes and the angle between its rays: the frame's, or those of a small object's portrait. om_ray sets them.
var<private> om_base: f32;
var<private> om_r: vec3f;
var<private> om_u: vec3f;
fn om_object(id: u32, eye: vec3f, dir: vec3f) -> OmHit {
  om_pix = om_base;
  let b = id * OM_ROWS;
  let c = om_rec[b];
  let X = om_rec[b + 1u];
  let Y = om_rec[b + 2u];
  let g = om_rec[b + 3u];
  let rel = eye / X.w - c.xyz;
  let mid = -dot(rel, dir);
  let miss = rel + mid * dir;
  let nn = dot(miss, miss);
  let px = om_pix * max(mid, 1e-9);
  var hit = OmHit(vec3f(0.0), max(mid, 0.0) * X.w, vec3f(1.0), 0.0);
  let inside = dot(rel, rel) < Y.w * Y.w;
  if (!inside && (mid <= 0.0 || nn > (Y.w + 4.0 * px) * (Y.w + 4.0 * px))) { return hit; }
  let show = select(smoothstep(3.0, 6.0, Y.w / px), 1.0, inside || g.w <= 0.0);
  if (show < 1.0) {
    let s2 = g.w * g.w + 0.25 * px * px;
    hit.c = g.xyz * ((1.0 - show) * exp(-0.5 * nn / s2) / (OM_TAU * s2));
  }
  if (show <= 0.0) { return hit; }
  let Z = cross(X.xyz, Y.xyz);
  let o0 = vec3f(dot(rel, X.xyz), dot(rel, Y.xyz), dot(rel, Z));
  let d0 = vec3f(dot(dir, X.xyz), dot(dir, Y.xyz), dot(dir, Z));
  // A small disc gets more rays a pixel, about forty across its radius, since its light crowds to the centre. A small volume gets as many
  // as keep the rays no wider apart than its coarsest cells. Shells smooth themselves.
  let kind = u32(c.w);
  var need = 1.0;
  if (kind == OM_LAYER) { need = OM_SMALL * px / Y.w; } else if (kind == OM_BRICKS) { need = px * exp2(1.0 - om_rec[b + 4u].w); }
  let many = select(u32(clamp(ceil(need), 1.0, 7.0)), 1u, inside);
  if (many > 1u) {
    let n = f32(many);
    om_pix = om_base / n;
    var sum = OmSum(vec3f(0.0), vec3f(0.0), vec2f(0.0));
    for (var k = 0u; k < many * many; k++) {
      om_set = k % many + 2u * (k / many);
      let q = ((vec2f(f32(k % many), f32(k / many)) + 0.5) / n - 0.5) * om_base;
      let e = normalize(dir + q.x * om_r + q.y * om_u);
      let l = vec3f(dot(e, X.xyz), dot(e, Y.xyz), dot(e, Z));
      var s: OmSum;
      if (kind == OM_LAYER) { s = om_layer(b, o0, l); } else { s = om_bricks(b, o0, l); }
      sum.c += s.c;
      sum.tr += s.tr;
      sum.at += s.at;
    }
    let w = 1.0 / (n * n);
    om_pix = om_base;
    return OmHit(hit.c + show * w * sum.c, select(hit.t, sum.at.x / max(sum.at.y, 1e-30) * X.w, sum.at.y > 0.0), mix(vec3f(1.0), w * sum.tr, show), w * sum.at.y);
  }
  var s: OmSum;
  switch kind {
    case OM_LAYER: { s = om_layer(b, o0, d0); }
    case OM_BRICKS: { s = om_bricks(b, o0, d0); }
    default: { s = om_sheet(b, o0, d0); }
  }
  hit.c += show * s.c;
  hit.tr = mix(vec3f(1.0), s.tr, show);
  hit.w = s.at.y;
  if (s.at.y > 0.0) { hit.t = s.at.x / s.at.y * X.w; }
  return hit;
}
fn om_ray(at: vec2f) -> vec3f {
  om_base = om.pix;
  om_r = om.right;
  om_u = om.up;
  let q = (at - 0.5 * vec2f(om.width, om.height)) * om.pix;
  return normalize(om.fwd + q.x * om.right - q.y * om.up);
}
