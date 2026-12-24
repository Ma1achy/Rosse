// many-suns for the live renderer: the share of a covered, limb-darkened disc, and what one source gives one point.
// The same steps as src/share.rs and src/suns.rs at `fine` = 1; py/step.mjs runs both on the same cases (tests/wgsl.test.mjs).
// Four wavelength nodes at once. No features beyond the WebGPU base; one storage read of a cover list, one of the passage table a strip.
// Heights and weights of the eight strips: sin(t) and w cos(t) pi/2 at the Gauss-Legendre points of -pi/2..pi/2.
const SY = array<f32, 8>(-0.998055214, -0.949425384, -0.734889939, -0.284167924, 0.284167924, 0.734889939, 0.949425384, 0.998055214);
const SW = array<f32, 8>(0.009912028, 0.109682471, 0.334189396, 0.546216105, 0.546216105, 0.334189396, 0.109682471, 0.009912028);
const MOST = 24u;
// An ellipse in units of the star's radius: place, then xx, xy, yy of its form.
struct Bite { at: vec2f, xx: f32, xy: f32, yy: f32, pad0: f32, pad1: f32, pad2: f32 }
struct Limb { a: vec4f, b: vec4f }
// share and y are taken at the third node (561 nm)
struct Seen { light: vec4f, y: f32, share: f32 }
// passage(y) = exp(-depth(y)); the renderer reads the shared air table here. flag 0: even air.
struct Air { on: u32, k0: vec4f, k1: vec4f }
fn passage(air: Air, y: f32) -> vec4f { if (air.on == 0u) { return vec4f(1.0); } return exp(-air.k0 / max(air.k1.x + air.k1.y * y, 0.01)); }

@group(0) @binding(0) var<storage, read> bites: array<Bite>;

fn limb_mean(l: Limb) -> vec4f { return 1.0 - l.a / 3.0 - l.b / 6.0; }
fn reach(b: Bite) -> f32 { return sqrt(b.xx / max(b.xx * b.yy - b.xy * b.xy, 1e-30)); }
fn span(b: Bite) -> vec2f {
  let r = reach(b); let lo = max(b.at.y - r, -1.0); let hi = min(b.at.y + r, 1.0);
  if (abs(b.xy) > 1e-6 * b.xx || abs(b.xx - b.yy) > 1e-6 * b.xx) { return vec2f(lo, hi); }
  let d = length(b.at); if (d >= 1.0 + r) { return vec2f(1.0, -1.0); } if (d <= abs(1.0 - r) || d < 1e-6) { return vec2f(lo, hi); }
  let m = clamp(0.5 * (1.0 + (d - r) * (d + r)) / d, -1.0, 1.0); let h = sqrt(max(1.0 - m * m, 0.0)); let u = b.at / d; let x2 = b.at.x * b.at.x;
  var top = m * u.y + h * abs(u.x); var low = m * u.y - h * abs(u.x);
  if (x2 + (b.at.y + r) * (b.at.y + r) <= 1.0) { top = b.at.y + r; } else if (x2 + (1.0 - b.at.y) * (1.0 - b.at.y) <= r * r) { top = 1.0; }
  if (x2 + (b.at.y - r) * (b.at.y - r) <= 1.0) { low = b.at.y - r; } else if (x2 + (1.0 + b.at.y) * (1.0 + b.at.y) <= r * r) { low = -1.0; }
  return vec2f(low, top);
}
fn asin1(x: f32) -> f32 { return atan2(x, sqrt(max(1.0 - x * x, 0.0))); }        // the built-in may be off by 1e-3 near its ends
fn run(x0: f32, h2: f32) -> vec3f { let h = sqrt(max(h2, 1e-12)); let x = clamp(x0, -h, h); return vec3f(x, 0.5 * (x * sqrt(max(h2 - x * x, 0.0)) + h2 * asin1(clamp(x / h, -1.0, 1.0))), h2 * x - x * x * x / 3.0); }
fn bright(m: vec3f, l: Limb) -> vec4f { return (1.0 - l.a - l.b) * m.x + (l.a + 2.0 * l.b) * m.y - l.b * m.z; }
fn hidden(y: f32, first: u32, n: u32) -> vec3f {
  let h2 = 1.0 - y * y; if (h2 <= 0.0) { return vec3f(0.0); } let h = sqrt(h2); var s: array<vec2f, MOST>; var c = 0u;
  for (var k = 0u; k < n; k++) { let b = bites[first + k]; let d = y - b.at.y; let g = b.xy * d / b.xx; var q = g * g - (b.yy * d * d - 1.0) / b.xx; if (q <= 0.0) { continue; } q = sqrt(q);
    let p = max(b.at.x - g - q, -h); let e = min(b.at.x - g + q, h); if (e > p) { var i = c; while (i > 0u && s[i - 1u].x > p) { s[i] = s[i - 1u]; i--; } s[i] = vec2f(p, e); c++; } }
  var o = vec3f(0.0); var i = 0u; while (i < c) { let p = s[i].x; var q = s[i].y; i++; while (i < c && s[i].x <= q) { q = max(q, s[i].y); i++; } o += run(q, h2) - run(p, h2); } return o;
}
fn sum(l: Limb, air: Air, y0: f32, y1: f32, first: u32, n: u32, whole: bool) -> Seen {
  var o = Seen(vec4f(0.0), 0.0, 0.0); let c = 0.5 * (y0 + y1); let e = 0.5 * (y1 - y0); let norm = 1.0 / (3.14159265 * limb_mean(l));
  for (var j = 0u; j < 8u; j++) { let y = c + e * SY[j]; var m: vec3f; if (whole) { m = 2.0 * run(1.0, 1.0 - y * y); } else { m = hidden(y, first, n); }
    let q = SW[j] * e * bright(m, l) * norm; let p = q * passage(air, y); o.light += p; o.y += p.z * y; o.share += q.z; } return o;
}
fn seen(l: Limb, floor_y: f32, air: Air, first: u32, count: u32) -> Seen {
  if (floor_y >= 1.0) { return Seen(vec4f(0.0), 0.0, 0.0); } let lo = max(floor_y, -1.0); let n = min(count, MOST); var o = Seen(vec4f(1.0), 0.0, 1.0);
  if (lo > -1.0 || air.on != 0u) { o = sum(l, air, lo, 1.0, 0u, 0u, true); }
  if (n > 0u) { var a = 1.0; var b = lo; for (var k = 0u; k < n; k++) { let s = span(bites[first + k]); a = min(a, s.x); b = max(b, s.y); } a = max(a, lo); b = min(b, 1.0);
    if (b > a) { var cut: array<f32, 10>; cut[0] = a; var c = 1u;
      if (n > 4u) { cut[1] = a + (b - a) / 3.0; cut[2] = b - (b - a) / 3.0; c = 3u; }
      else if (n > 1u) { for (var k = 0u; k < n; k++) { let s = span(bites[first + k]); for (var j = 0u; j < 2u; j++) { let y = s[j]; if (y > a && y < b) { var i = c; while (i > 1u && cut[i - 1u] > y) { cut[i] = cut[i - 1u]; i--; } cut[i] = y; c++; } } } }
      cut[c] = b; for (var i = 0u; i < c; i++) { if (cut[i + 1u] - cut[i] > 1e-6) { let h = sum(l, air, cut[i], cut[i + 1u], first, n, false); o.light -= h.light; o.y -= h.y; o.share -= h.share; } } } }
  o.light = max(o.light, vec4f(0.0)); if (o.share < 2e-6) { return Seen(vec4f(0.0), 0.0, 0.0); } o.y = clamp(o.y / max(o.light.z, 1e-9), -1.0, 1.0); return o;
}
// ---- one source, one point. All vectors are camera-relative metres over `scale`, so f32 holds them; angles are what is left.
// A direction's difference is taken from the cross product, never from acos: at half a degree acos of an f32 loses the disc.
struct Source { pos: vec3f, radius: f32, flux: vec4f, a: vec4f, b: vec4f }
fn outline(up: vec3f, s: vec3f, ws: f32, q: vec3f, rc: f32) -> Bite {
  let lq = length(q); let b = dot(q, s); let flat_ = q - s * b; let off = length(flat_); let t = atan2(off, b); let wc = asin1(min(rc / lq, 1.0)); let r = min(select(14.0, tan(wc), wc < 1.5) / ws, 2000.0); let d = (t - wc) / ws + r;
  let y0 = up - s * dot(up, s); let ye = normalize(select(y0, vec3f(1.0, 0.0, 0.0) - s * s.x, dot(y0, y0) < 1e-10)); let xe = cross(s, ye); var f = vec2f(0.0, 1.0); if (off > 0.0) { f = vec2f(dot(flat_, xe), dot(flat_, ye)) / off; }
  let k = 1.0 / (r * r); return Bite(f * d, k, 0.0, k, 0.0, 0.0, 0.0);
}
