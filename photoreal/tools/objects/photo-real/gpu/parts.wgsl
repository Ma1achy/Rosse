// Shared parts for the live engine: the same functions as src/{noise,rock,tint,contact,air}.rs and camera.py, in portable WGSL (no optional feature).
// One knob: `knob.e`, the error allowed on screen in pixels. Every footprint fp below is the width of a pixel at the point, in metres, times e.
struct Knob { e: f32, count: u32, beds: u32, units: u32 }
struct Unit { z: f32, thick: f32, slope: f32, bed: f32, hard: f32, kind: u32, pad0: u32, pad1: u32 }
struct Bed { z: f32, thick: f32, unit: u32, id: u32 }
struct Face { out: f32, fresh: f32, crack: f32, bed: u32, kind: u32, hard: f32, up: f32 }
@group(0) @binding(0) var<uniform> knob: Knob;
@group(0) @binding(1) var<storage, read> units: array<Unit>;
@group(0) @binding(2) var<storage, read> beds: array<Bed>;
@group(0) @binding(3) var<storage, read> ask: array<vec4f>;          // s, z, fp, which test
@group(0) @binding(4) var<storage, read_write> answer: array<vec4f>;

fn hash(a: i32, b: i32, c: i32, s: u32) -> u32 { var h = (u32(a) * 0x8da6b343u) ^ (u32(b) * 0xd8163841u) ^ (u32(c) * 0xcb1ab31fu) ^ (s * 0x9e3779b9u); h = (h ^ (h >> 15u)) * 0x2c1b3c6du; h = (h ^ (h >> 12u)) * 0x297a2d39u; return h ^ (h >> 15u); }
fn bit(h: u32, k: u32) -> f32 { var x = h ^ (k * 0x9e3779b9u + 0x7f4a7c15u); x = (x ^ (x >> 16u)) * 0x45d9f3bu; x = (x ^ (x >> 16u)) * 0x45d9f3bu; return f32((x ^ (x >> 16u)) >> 8u) / 16777216.0; }
fn bell(h: u32, k: u32) -> f32 { return (bit(h, k) + bit(h, k + 101u) + bit(h, k + 202u) + bit(h, k + 303u) - 2.0) * 1.732; }
fn grad(h: u32, p: vec3f) -> f32 { let q = h & 15u;
  // same table as the CPU version
  switch q { case 0u, 12u: { return p.x + p.y; } case 1u, 13u: { return p.y - p.x; } case 2u: { return p.x - p.y; } case 3u: { return -p.x - p.y; } case 4u: { return p.x + p.z; } case 5u: { return p.z - p.x; } case 6u: { return p.x - p.z; } case 7u: { return -p.x - p.z; } case 8u: { return p.y + p.z; } case 9u, 14u: { return p.z - p.y; } case 10u: { return p.y - p.z; } default: { return -p.y - p.z; } } }
fn gn(p: vec3f, s: u32) -> f32 { let f = floor(p); let i = vec3i(f); let x = p - f; let u = x * x * x * (x * (x * 6.0 - 15.0) + 10.0); var c: array<f32, 8>;
  for (var k = 0; k < 8; k++) { let o = vec3i(k & 1, (k >> 1) & 1, (k >> 2) & 1); c[k] = grad(hash(i.x + o.x, i.y + o.y, i.z + o.z, s) >> 7u, x - vec3f(o)); }
  let a = mix(vec4f(c[0], c[2], c[4], c[6]), vec4f(c[1], c[3], c[5], c[7]), u.x); let b = mix(a.xz, a.yw, u.y); return mix(b.x, b.y, u.z); }
fn sm(a: f32, b: f32, x: f32) -> f32 { let t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
/// Octaves finer than the footprint are not asked at all: this is where the cost falls with distance.
fn fbm(p0: vec3f, h: f32, fp: f32, s: u32) -> f32 { var p = p0; var a = 1.0; var l = 1.0; var o = 0.0; for (var k = 0u; k < 14u; k++) { if (l < 2.0 * fp) { break; } o += a * clamp(l / (2.0 * fp) - 1.0, 0.0, 1.0) * gn(p, s + k); a *= h; l *= 0.5; p = vec3f(p.x * 1.62 + p.y * 1.17 + 3.71, p.y * 1.62 - p.x * 1.17 + 1.37, p.z * 2.0 + 5.13); } return o; }
fn facet(p: vec3f, tilt: f32, s: u32) -> f32 { let i = vec3i(floor(p)); var b = 9.0; var o = 0.0; for (var c = -1; c <= 1; c++) { for (var q = -1; q <= 1; q++) { for (var a = -1; a <= 1; a++) { let j = i + vec3i(a, q, c); let h = hash(j.x, j.y, j.z, s); let d = p - vec3f(j) - 0.1 - 0.8 * vec3f(bit(h, 1u), bit(h, 2u), bit(h, 3u)); let l = dot(d, d); if (l < b) { b = l; o = (bit(h, 4u) - 0.5) + tilt * dot(d, vec3f(bit(h, 5u), bit(h, 6u), bit(h, 7u)) - 0.5) * 2.0; } } } } return o; }
fn row(x: f32, jit: f32, s: u32) -> vec3f { let i = floor(x); let a0 = i + jit * (bit(hash(i32(i), 13, 0, s), 1u) - 0.5); let b0 = i + 1.0 + jit * (bit(hash(i32(i) + 1, 13, 0, s), 1u) - 0.5); if (x < a0) { return vec3f(i - 1.0, x - (i - 1.0 + jit * (bit(hash(i32(i) - 1, 13, 0, s), 1u) - 0.5)), a0 - x); } if (x > b0) { return vec3f(i + 1.0, x - b0, i + 2.0 + jit * (bit(hash(i32(i) + 2, 13, 0, s), 1u) - 0.5) - x); } return vec3f(i, x - a0, b0 - x); }
fn find(z: f32) -> u32 { var lo = 0u; var hi = knob.beds; while (lo < hi) { let m = (lo + hi) / 2u; if (beds[m].z <= z) { lo = m + 1u; } else { hi = m; } } return max(lo, 1u) - 1u; }
fn gap(e: f32, w: f32, fp: f32) -> f32 { let q = max(w, 0.6 * fp); let t = e / q; return exp(-t * t) * w / q; }
/// Form of steep rock at s along the wall and z up. Twin of Strata::face.
fn face(s: f32, z: f32, fp0: f32, dip: f32, sd: u32) -> Face {
  let fp = fp0 * knob.e; let y = z + dip * s + 3.0 * gn(vec3f(s / 260.0, z / 500.0, 1.5), sd + 1u) + 0.25 * gn(vec3f(s / 9.0, z / 14.0, 0.5), sd + 2u); var b = beds[find(y)];
  if (bit(b.id, 31u) < 0.22 && gn(vec3f(s / (30.0 * max(b.thick, 0.5)), bit(b.id, 32u) * 60.0, 0.5), sd + 41u) > 0.05) { b = beds[find(max(b.z - 0.01, beds[0].z))]; }
  let u = units[b.unit]; let up = min((y - b.z) / b.thick, 1.0); let h = b.id; var f = Face(0.0, 0.0, 0.0, select(h, hash(i32(b.unit), 1, 1, sd), u.kind == 2u), u.kind, u.hard, up);
  let scar = fbm(vec3f(s / 38.0, z / 26.0, 4.5), 0.55, 0.1, sd + 3u); let wear = fbm(vec3f(s / 14.0, z / 6.0, 9.5), 0.6, 0.15, sd + 4u);
  let w1 = 17.0; let r1 = row((s + 0.10 * z + 1.6 * gn(vec3f(s / 21.0, z / 17.0, 2.5), sd + 5u)) / w1, 0.8, sd + 6u); let w2 = 5.3; let r2 = row((s - 0.17 * z + 0.8 * gn(vec3f(s / 8.0, z / 9.0, 3.5), sd + 7u)) / w2, 0.85, sd + 8u);
  let g1 = hash(i32(r1.x), i32(b.unit), 1, sd + 9u); let g2 = hash(i32(r2.x), i32(b.unit) * 3, 2, sd + 9u); let big = u.hard;
  f.out += big * (1.9 * bell(g1, 1u) + 0.75 * bell(g2, 1u)) + big * ((r1.y - r1.z) * 0.5 * w1 * 0.10 * bell(g1, 2u) + (r2.y - r2.z) * 0.5 * w2 * 0.10 * bell(g2, 2u));
  let a1 = 0.10 + 0.5 * pow(bit(hash(i32(r1.x), 3, 3, sd), 1u), 3.0); let a2 = 0.05 + 0.18 * pow(bit(hash(i32(r2.x), 4, 3, sd), 1u), 3.0); let j1 = gap(min(r1.y, r1.z) * w1, a1, fp) * big; let j2 = gap(min(r2.y, r2.z) * w2, a2, fp) * big; f.out += 4.2 * a1 * j1 + 3.0 * a2 * j2;
  let t = min(b.thick, 2.2); f.out += t * 0.30 * bell(h, 1u) * (0.5 + u.hard) + 0.12 * t * gn(vec3f(s / 11.0, bit(h, 4u) * 90.0, 0.5), sd + 10u);
  let w = max(b.thick * (0.7 + 1.1 * bit(h, 5u)), 0.22);
  if (w > 1.5 * fp) { let r = row((s + 0.12 * (y - b.z) * bell(h, 6u)) / w + 31.0 * bit(h, 7u), 0.75, h); let q = hash(i32(r.x), 0, 7, h); let lost = 0.10 + 0.55 * sm(0.05, 0.55, scar) + 0.18 * clamp(wear, 0.0, 1.0); let gone = select(0.0, 1.0, bit(q, 1u) < lost); f.out += t * (0.10 * bell(q, 2u) + gone * (0.25 + 0.85 * bit(q, 3u))); f.fresh = gone * (0.3 + 0.7 * bit(q, 4u)) * sm(-0.1, 0.5, scar);
    f.out += (r.y - r.z) * 0.5 * w * 0.16 * bell(q, 5u) + (up - 0.5) * t * 0.14 * bell(q, 6u); let e = min(r.y, r.z) * w; let a = 0.015 + 0.05 * pow(bit(q, 7u), 2.0); let j = gap(e, a, fp); f.out += 2.6 * a * j; f.crack = j; let c = min(e, min(up, 1.0 - up) * b.thick); let rr = 0.05 + 0.10 * bit(q, 8u); if (c < rr) { let v = 1.0 - c / rr; f.out += 0.55 * rr * v * v; } }
  let e = min(up, 1.0 - up) * b.thick; let ih = hash(i32(select(b.z + b.thick, b.z, up < 0.5) * 50.0), 0, 9, sd); let a = 0.012 + 0.09 * pow(bit(ih, 1u), 3.0) * (0.4 + min(b.thick, 1.0)); let j = gap(e, a, fp) * sm(-0.6, 0.2, gn(vec3f(s / 5.0, bit(ih, 2u) * 70.0, 0.5), sd + 11u) + 0.35); f.out += 3.2 * a * j; f.crack = max(max(f.crack, j), max(0.8 * j1, 0.6 * j2));
  let k = 0.4 + 0.6 * u.hard; var ls = array<vec2f, 4>(vec2f(9.0, 1.5), vec2f(3.4, 0.62), vec2f(1.3, 0.26), vec2f(0.5, 0.11)); for (var i = 0; i < 4; i++) { let l = ls[i]; if (l.x > 2.5 * fp) { f.out += k * l.y * sm(2.5, 5.0, l.x / fp) * facet(vec3f(s / l.x, z / (l.x * 0.8), l.x), 1.1, sd + 14u + u32(l.x * 10.0)); } }
  f.out += 0.30 * k * fbm(vec3f(s / 4.2, z / 3.1, 0.5), 0.56, fp / 4.0, sd + 12u); f.fresh = max(f.fresh, sm(0.42, 0.75, scar) * 0.8); return f; }
/// Colour of carbonate rock from what it has been through. lived: fresh, crack, run, rust; more: crust, dust. Twin of tint::carbonate.
fn carbonate(p: vec3f, lived: vec4f, more: vec2f, kind: u32, bed: u32, fp0: f32, s: u32) -> vec3f { let fp = fp0 * knob.e; let lum = vec3f(0.2126, 0.7152, 0.0722); var c = select(select(vec3f(0.205, 0.170, 0.130), vec3f(0.255, 0.232, 0.195), kind == 1u), vec3f(0.335, 0.313, 0.275), kind == 0u) * (1.0 + 0.17 * bell(bed, 21u)); let warm = bell(bed, 22u) * 0.05; c *= vec3f(1.0 + warm, 1.0, 1.0 - 1.6 * warm); c *= 1.0 + 0.30 * fbm(p / 6.0, 0.62, fp / 6.0, s + 1u); c = mix(c, vec3f(dot(c, lum) * 0.97), 0.25 * (1.0 - lived.x)); let o = clamp(0.5 + 0.9 * fbm(p / 9.0, 0.6, fp / 9.0, s + 2u), 0.0, 1.0); c = mix(c, mix(vec3f(0.44, 0.405, 0.35), vec3f(0.43, 0.315, 0.185), o), 0.75 * lived.x); c = mix(c, vec3f(0.30, 0.165, 0.085), 0.55 * lived.w); c = mix(c, vec3f(0.062, 0.062, 0.058), 0.80 * lived.z); let k = sm(0.05, 0.6, fbm(p * 0.9, 0.7, fp * 0.9, s + 3u) + 0.45 * more.x - 0.2) * more.x; c = mix(c, vec3f(0.115, 0.115, 0.105), 0.6 * k); c = mix(c, vec3f(0.30, 0.275, 0.23), 0.6 * more.y); return c * (1.0 - 0.45 * lived.y); }
/// Rise of the soil against one stone. d: way from its middle over its half width; side: -1 sheltered .. 1 open. Add the greatest over the stones of a cell (at most 8 kept a cell).
fn bank(d: f32, side: f32, tall: f32, lobe: f32) -> vec2f { let q = 0.6 + 0.4 * lobe; let t = max(d - 0.75, 0.0) / 0.42; let f = exp(-t * t); return vec2f(tall * (0.20 - 0.13 * side) * q * f, clamp(f * (0.7 - 0.4 * side) * q, 0.0, 1.0)); }
/// Share of light let through by a straight stretch t from height h0 (above the sea), climbing `up` a metre: closed form for each layer of the air.
fn thru(h0: f32, up: f32, t: f32, mie: vec3f, hm: f32) -> vec3f { var col = vec2f(0.0); let hs = vec2f(8000.0, hm); for (var i = 0; i < 2; i++) { let a = exp(-h0 / hs[i]); let k = up / hs[i]; col[i] = select(a * (1.0 - exp(-k * t)) / k, a * t, abs(k * t) < 1e-3); } return exp(-(vec3f(5.802e-6, 13.558e-6, 33.1e-6) * col.x + mie * 1.087 * col.y)); }
/// Light the air adds between the eye and a point, for one or a few places on the way. `pass`: passage of the sun to height y; `even`: later scattering there (two small tables, read outside);
/// lit: share of the sun seen from that place, from the shadow test. mu: cosine between the view and the sun.
fn between(h0: f32, up: f32, t: f32, x: f32, mu: f32, star: vec3f, passed: vec3f, even: vec3f, lit: f32, mie: vec3f, hm: f32) -> vec3f { let y = max(h0 + up * x, 0.0); let r = vec3f(5.802e-6, 13.558e-6, 33.1e-6) * exp(-y / 8000.0); let m = mie * exp(-y / hm); let g = 0.76; let pr = 0.0596831 * (1.0 + mu * mu); let pm = 0.1193662 * (1.0 - g * g) / (2.0 + g * g) * (1.0 + mu * mu) / pow(max(1.0 + g * g - 2.0 * g * mu, 1e-4), 1.5); return star * ((r * pr + m * pm) * passed * lit + (r + m) * even) * thru(h0, up, x, mie, hm) * t; }
/// Where the stored sky (512 x 256, finer toward the level) is read for a direction: texture coordinates 0..1.
fn sky_uv(d: vec3f) -> vec2f { return vec2f(fract(atan2(d.y, d.x) / 6.2831853 + 1.0), sqrt(asin(min(abs(d.z), 1.0)) / 1.5707964) * sign(d.z) * 0.5 + 0.5); }
/// Loose pieces too small to draw. Twin of noise::grain.
fn grain(p: vec3f, big: f32, fp: f32, s: u32) -> f32 { return 0.62 * fbm(p / big, 0.90, 0.6 * fp / big, s); }
/// The camera's curve: grey .18 stays, contrast 1.7, a toe, a long shoulder. Twin of camera.curve.
fn film(x: vec3f) -> vec3f { let w = 5.5; let k = 0.82; let y = max(x - 0.0045, vec3f(0.0)) * (0.18 / 0.1755); let t = 0.18 * pow(max(y, vec3f(1e-7)) / 0.18, vec3f(1.70)); return clamp(t * (1.0 + t / (w * w)) / (k + t) * ((k + 0.18) / (1.0 + 0.18 / (w * w))), vec3f(0.0), vec3f(1.0)); }

@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id: vec3u) { if (id.x >= knob.count) { return; } let q = ask[id.x]; switch u32(q.w) {
  case 0u: { let f = face(q.x, q.y, q.z, 0.13, 11u); answer[id.x] = vec4f(f.out, f.fresh, f.crack, bit(f.bed, 1u)); }
  case 1u: { answer[id.x] = vec4f(gn(vec3f(q.xyz) * 1.7, 5u), fbm(q.xyz * 0.3, 0.6, 0.02, 6u), facet(q.xyz * 0.4, 1.1, 7u), 0.0); }
  case 2u: { answer[id.x] = vec4f(carbonate(q.xyz, vec4f(0.3, 0.1, 0.2, 0.1), vec2f(0.5, 0.12), 0u, 12345u, 0.05, 81u), 0.0); }
  case 3u: { answer[id.x] = vec4f(thru(1900.0, 0.12, q.x * 20.0, vec3f(5e-5), 1300.0), grain(q.xyz, 1.6, 0.05, 75u) + 0.0 * (sky_uv(vec3f(0.6, 0.0, 0.8)).x + between(1900.0, 0.1, 10.0, 5.0, 0.5, vec3f(1.0), vec3f(1.0), vec3f(0.1), 1.0, vec3f(5e-5), 1300.0).x)); }
  default: { answer[id.x] = vec4f(film(abs(q.xyz) * 0.004), 0.0); } } }
