// Fewer rays, second part: from one ray a block to every pixel, with what the last frame knew (docs/objects/object-speed.md, section 5).
//   moved   one place a block: how far, in pixels, the gas seen there has come since the last frame (its own flow, the object and the camera)
//   fill    every pixel: this frame's nearest four rays, and the last frame's picture fetched from where this gas was then
// Light and what shows from behind share one texture; the depth stays at the rays' size, which is all the join needs.
struct OfFrame {
  size: vec2f, turn: u32, turns: u32,
  block: vec2u, fresh: f32, kappa: f32,
  eye: vec3f, pix: f32, right: vec3f, still: f32, up: vec3f, keep: f32, fwd: vec3f, edge: f32,
}
struct OmFrame { eye: vec3f, pix: f32, right: vec3f, width: f32, up: vec3f, height: f32, fwd: vec3f, objects: f32, step_k: f32, cut: f32, cubic: f32, dither: f32 }
const OM_ROWS: u32 = 16u;
@group(0) @binding(0) var<uniform> few: OfFrame;
@group(0) @binding(1) var<uniform> om: OmFrame;
@group(0) @binding(2) var<storage, read> of_tiles: array<u32>;
@group(0) @binding(3) var<storage, read> om_rec: array<vec4f>;
@group(0) @binding(4) var<storage, read> om_was: array<vec4f>;       // the records of the last frame, same order
@group(0) @binding(5) var of_light: texture_2d<f32>;
@group(0) @binding(6) var of_where: texture_2d<f32>;
@group(0) @binding(7) var of_before: texture_2d<f32>;                 // last frame's of_where, for bent rays
@group(0) @binding(8) var of_moved: texture_2d<f32>;
@group(0) @binding(9) var of_old: texture_2d<f32>;                    // last frame's picture
@group(0) @binding(10) var of_lin: sampler;
@group(0) @binding(11) var of_moved_out: texture_storage_2d<rgba16float, write>;   // way moved, how far it can be trusted (0 to 1; above 1.4: wholly, and 2 + ln of the shift's change), object + 1
@group(0) @binding(12) var of_out: texture_storage_2d<rgba16float, write>;
//of_pixel
fn of_rotate(p: vec2f, a: f32) -> vec2f { let c = cos(a); let s = sin(a); return vec2f(c * p.x - s * p.y, s * p.x + c * p.y); }
// Where gas of a disc was a frame ago, in the disc's plane: each ring turns at its own speed.
// High gas shows the pattern of rings a little further in (see om_layer_gas), which turn faster. hz: height over radius.
fn of_back(b: u32, p: vec2f, hz: f32) -> vec2f {
  let G = om_rec[b + 9u];
  let x = max(length(p) / om_rec[b + 4u].x, 1e-6);
  return of_rotate(p, -(G.z * inverseSqrt(x * x * x) * exp(1.65 * hz) - G.w));
}
// A place in the scene, on the last frame's picture.
fn of_seen(x: vec3f) -> vec2f { let v = x - few.eye; return 0.5 * few.size + vec2f(dot(v, few.right), -dot(v, few.up)) / (max(dot(v, few.fwd), 1e-30) * few.pix); }
const OF_DEEP: f32 = 1.0;
@compute @workgroup_size(8, 8)
fn moved(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  let tile = wg.x + 256u * wg.y;
  if (tile >= u32(om.objects)) { return; }
  let place = of_tiles[4u * tile];
  let at = vec2i(16u * vec2u(place & 0xfffu, (place >> 12u) & 0xfffu) + 8u * vec2u(wg.z & 1u, wg.z >> 1u) + l.xy);
  let W = textureLoad(of_where, at, 0);
  if (W.w < 0.5) { return; }
  let now = vec2f(of_pixel(at, few.block, few.turn)) + 0.5;
  let b = (u32(W.w) - 1u) * OM_ROWS;
  let c = om_rec[b];
  let X = om_rec[b + 1u];
  let Y = om_rec[b + 2u];
  let q = (now - 0.5 * vec2f(om.width, om.height)) * om.pix;
  let dir = normalize(om.fwd + q.x * om.right - q.y * om.up);
  let rel = (om.eye + W.z * dir) / X.w - c.xyz;
  let Z = cross(X.xyz, Y.xyz);
  var p = vec3f(dot(rel, X.xyz), dot(rel, Y.xyz), dot(rel, Z));
  let kind = u32(c.w);
  let bent = kind == 1u && om_rec[b + 12u].x > 0.0;
  if (kind == 1u && !bent) { p = vec3f(of_back(b, p.xy, min(abs(p.z) / max(length(p.xy), 1e-6), 0.3)), p.z); }
  if (kind == 3u) { p *= 1.0 - om_rec[b + 7u].w; }        // a shell grows
  let c1 = om_was[b];
  let X1 = om_was[b + 1u];
  let Y1 = om_was[b + 2u];
  let Z1 = cross(X1.xyz, Y1.xyz);
  var was = of_seen((c1.xyz + p.x * X1.xyz + p.y * Y1.xyz + p.z * Z1) * X1.w);
  var sure = 1.0;
  if (kind != 1u) {
    // One can look through it: what lies in front and behind has moved another way. The further apart, in pixels, the less the old picture is worth.
    let deep = select(0.35 * om_rec[b + 4u].y, 0.8 * om_rec[b + 4u].x, kind == 3u);
    let q1 = p + deep * vec3f(dot(dir, X.xyz), dot(dir, Y.xyz), dot(dir, Z));
    let behind = of_seen((c1.xyz + q1.x * X1.xyz + q1.y * Y1.xyz + q1.z * Z1) * X1.w);
    let q2 = om.eye + (W.z + deep * X.w) * dir - om.eye;
    let here = 0.5 * few.size + vec2f(dot(q2, om.right), -dot(q2, om.up)) / (max(dot(q2, om.fwd), 1e-30) * om.pix);
    sure = 1.0 / (1.0 + OF_DEEP * length((here - behind) - (now - was)));
  }
  if (bent) {
    // Rays bend, so the way back is looked up: the last frame's places in the disc's plane, followed down their slope to where this gas was.
    let want = of_back(b, W.xy, 2.0 * om_rec[b + 4u].z);
    let B = vec2f(few.block);
    let last = (few.turn + few.turns - 1u) % few.turns;
    sure = 0.0;
    for (var k = 0; k < 3; k++) {
      let i = clamp(vec2i(floor(was / B)), vec2i(1), vec2i(ceil(few.size / B)) - 2);
      let m = textureLoad(of_before, i, 0);
      let e = textureLoad(of_before, i + vec2i(1, 0), 0);
      let w = textureLoad(of_before, i - vec2i(1, 0), 0);
      let s = textureLoad(of_before, i + vec2i(0, 1), 0);
      let n = textureLoad(of_before, i - vec2i(0, 1), 0);
      // Beside an edge there is no slope on one side. Taking the other side's was tried and is worse: an edge stands still in the picture.
      if (min(min(m.w, min(e.w, w.w)), min(s.w, n.w)) < 0.5) { break; }
      // Rows are shifted against each other: the slope down is corrected by the slope across.
      let pm = vec2f(of_pixel(i, few.block, last));
      let dx = (e.xy - w.xy) / (2.0 * B.x);
      let ps = vec2f(of_pixel(i + vec2i(0, 1), few.block, last));
      let pn = vec2f(of_pixel(i - vec2i(0, 1), few.block, last));
      let dy = (s.xy - n.xy - (ps.x - pn.x) * dx) / (ps.y - pn.y);
      let det = dx.x * dy.y - dx.y * dy.x;
      let miss = want - m.xy;
      let go = vec2f(miss.x * dy.y - miss.y * dy.x, dx.x * miss.y - dx.y * miss.x) / select(det, 1e-20, abs(det) < 1e-20);
      if (any(abs(go) > 40.0 * B)) { break; }
      let to = pm + 0.5 + go;
      sure = select(0.0, 1.0, all(abs(to - was) < 2.0 * B) || k > 0);
      was = to;
      if (all(abs(go) < B)) { sure = 1.0; break; }
    }
    if (sure < 0.5) { was = now; sure = 0.9; }           // the thin ring and the edges stand still in the picture
    else {
      // Gas coming towards us shines brighter, and that changes as it turns. For a circle the shift is sqrt(1 - 3 M / r) / (1 - w l) with w the gas's
      // turning speed and l the ray's angular momentum about the axis, which stays the same all along the bent path: so the camera's end will do.
      let x = max(length(want), 3.0 * om_rec[b + 9u].x);
      let w = sqrt(om_rec[b + 9u].x / (x * x * x));
      let Zb = Z;
      let o0 = om.eye / X.w - c.xyz;
      let o1 = few.eye / X1.w - c1.xyz;
      let q1 = (was - 0.5 * few.size) * few.pix;
      let d1 = normalize(few.fwd + q1.x * few.right - q1.y * few.up);
      let l0 = -dot(cross(o0, dir), Zb) / sqrt(1.0 - 2.0 * om_rec[b + 9u].x / length(o0));
      let l1 = -dot(cross(o1, d1), Z1) / sqrt(1.0 - 2.0 * om_rec[b + 9u].x / length(o1));
      sure = 2.0 + clamp(log(max(1.0 - w * l1, 0.05) / max(1.0 - w * l0, 0.05)), -0.5, 0.5);
    }
  }
  textureStore(of_moved_out, at, vec4f(now - was, sure, W.w));
}
const OF_CRISP: f32 = 0.7;          // 0.5 is Catmull-Rom; a little more makes up for reading a picture several times over
fn of_fetch(at: vec2f, way: vec2f) -> vec4f {
  if (all(abs(way) < vec2f(0.01))) { return textureLoad(of_old, vec2i(at), 0); }
  // Catmull-Rom in five linear reads: a moved picture is read a few times over before a new ray falls there, so it must not be softened.
  let q = at - way;
  let t = floor(q - 0.5) + 0.5;
  let f = q - t;
  let w0 = OF_CRISP * f * (-1.0 + f * (2.0 - f));
  let w1 = 1.0 + f * f * (OF_CRISP - 3.0 + (2.0 - OF_CRISP) * f);
  let w3 = OF_CRISP * f * f * (f - 1.0);
  let w12 = 1.0 - w0 - w3;
  let m = t + (w12 - w1) / w12;
  let S = 1.0 / few.size;
  let a = textureSampleLevel(of_old, of_lin, m * S, 0.0);
  let n = textureSampleLevel(of_old, of_lin, vec2f(m.x, t.y - 1.0) * S, 0.0);
  let s = textureSampleLevel(of_old, of_lin, vec2f(m.x, t.y + 2.0) * S, 0.0);
  let w = textureSampleLevel(of_old, of_lin, vec2f(t.x - 1.0, m.y) * S, 0.0);
  let e = textureSampleLevel(of_old, of_lin, vec2f(t.x + 2.0, m.y) * S, 0.0);
  let k = vec4f(w12.x * w0.y, w12.x * w3.y, w0.x * w12.y, w3.x * w12.y);
  let mid = w12.x * w12.y;
  return (a * mid + n * k.x + s * k.y + w * k.z + e * k.w) / (mid + k.x + k.y + k.z + k.w);
}
@compute @workgroup_size(8, 8)
fn fill(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  // One workgroup is 8 x 8 pixels; a tile of 16 x 16 rays holds 4 x block of them.
  let tile = wg.x + 256u * wg.y;
  if (tile >= u32(om.objects)) { return; }
  let place = of_tiles[4u * tile];
  let across = 2u * few.block.x;
  let px = 16u * few.block * vec2u(place & 0xfffu, (place >> 12u) & 0xfffu) + 8u * vec2u(wg.z % across, wg.z / across) + l.xy;
  if (any(vec2f(px) >= few.size)) { return; }
  let P = vec2i(px);
  let B = vec2i(few.block);
  let own = P / B;
  let mine = of_pixel(own, few.block, few.turn);
  // The two nearest rays of this row of blocks, and of the row on the side where the pixel lies.
  let side = select(-1, 1, P.y > mine.y || (P.y == mine.y && few.block.y > 1u && (few.turn & 1u) == 1u));
  let limit = vec2i(ceil(few.size / vec2f(B))) - 1;
  var lo = vec4f(1e9);
  var hi = vec4f(-1e9);
  var c: array<vec4f, 4>;
  var w: array<f32, 4>;
  var at: array<vec2i, 4>;
  var near = 0;
  for (var k = 0; k < 4; k++) {
    let row = clamp(own.y + select(0, side, k > 1), 0, limit.y);
    let first = of_pixel(vec2i(own.x, row), few.block, few.turn);
    let i = clamp(own.x + select(0, select(-1, 1, P.x >= first.x), (k & 1) == 1), 0, limit.x);
    at[k] = vec2i(i, row);
    let d = vec2f(of_pixel(at[k], few.block, few.turn) - P);
    c[k] = textureLoad(of_light, at[k], 0);
    w[k] = exp(-dot(d, d) * few.edge);
    if (w[k] > w[near]) { near = k; }
    lo = min(lo, c[k]);
    hi = max(hi, c[k]);
  }
  // Across an edge the rays that agree with the nearest one count for more.
  var sum = vec4f(0.0);
  var all_w = 0.0;
  let size = max(hi, vec4f(1e-6, 1e-6, 1e-6, 1e-3));
  for (var k = 0; k < 4; k++) {
    let d = (c[k] - c[near]) / size;
    let u = w[k] / (1.0 + 4.0 * dot(d, d));
    sum += u * c[k];
    all_w += u;
  }
  let guess = sum / all_w;
  var out = guess;
  let hit = all(P == mine);
  if (hit) { out = c[0]; }
  if (few.still > 0.5) {
    // Nothing at all has changed: the old picture is right wherever no new ray falls.
    if (!hit) { out = textureLoad(of_old, P, 0); }
  } else if (few.fresh < 0.5) {
    // The nearest ray that found something names the object; the rays that hit the same one tell together how it has moved here.
    var v: array<vec4f, 4>;
    for (var k = 0; k < 4; k++) { v[k] = textureLoad(of_moved, at[k], 0); }
    var best = near;
    if (v[near].w < 0.5) { for (var k = 0; k < 4; k++) { if (v[k].w > 0.5 && (v[best].w < 0.5 || w[k] > w[best])) { best = k; } } }
    var m = vec3f(0.0);
    var share = 1e-9;
    for (var k = 0; k < 4; k++) { if (v[k].w == v[best].w && (v[k].z > 1.4) == (v[best].z > 1.4)) { m += w[k] * v[k].xyz; share += w[k]; } }
    m /= share;
    let source = vec2f(P) + 0.5 - m.xy;
    if (all(source > vec2f(0.0)) && all(source < few.size) && m.z > 0.02) {
      var old = of_fetch(vec2f(P) + 0.5, m.xy);
      if (m.z > 1.4) { old = vec4f(old.xyz * exp((m.z - 2.0) * om_rec[(u32(v[best].w) - 1u) * OM_ROWS + 14u].xyz), old.w); }
      let moving = clamp(length(m.xy) * 4.0, 0.0, 1.0);
      // Where hardly anything moves an old ray is as good as a new one, however much finer than the blocks what it saw.
      let room = mix(20.0, few.kappa, moving) * (hi - lo) + 0.02 * size;
      let kept = clamp(old, max(lo - room, vec4f(0.0)), hi + room);
      out = select(mix(kept, guess, max(0.04 * moving, 1.0 - min(m.z, 1.0))), mix(c[0], kept, few.keep * moving), hit);
    }
  }
  textureStore(of_out, px, vec4f(out.xyz, clamp(out.w, 0.0, 1.0)));
}
