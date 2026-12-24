// The fast rule on a graphics card: which kinds hold a texel, from five stored maps of the place and the short list of kinds a page can hold.
// Twin of `fits` and `weigh` in src/rule.rs; tests/shader.mjs holds the two together. Slow parts (horizons, cold air, water, soil, totals) are maps made on the CPU.
// One dispatch per page and layer. Reads: 5 textures a texel, then 7 vec4 a kind. No derivatives, no optional features.
struct Kind { t: vec4f, /* best: warmth, water, reaction, food */ w: vec4f, /* 1 / tolerance of each */ l: vec4f, /* light best, 1 / tolerance, salt borne, coldest month borne */ a: vec4f, /* least humidity, metals, gypsum, longest snow */ b: vec4f, /* wind, fire, place in succession, strength ready made */ c: vec4f, /* root depth wanted, on rock 1, rock share floor, height */ d: vec4f /* clump size, seed, -, - */ }
struct Page { n: u32, kinds: u32, seed: u32, tall: f32, x0: f32, y0: f32, dx: f32, clump: f32 }
@group(0) @binding(0) var<uniform> page: Page;
@group(0) @binding(1) var<storage, read> kinds: array<Kind>;
@group(0) @binding(2) var m0: texture_2d<f32>; // warmth C, water, reaction, food
@group(0) @binding(3) var m1: texture_2d<f32>; // light figure for this layer, humidity, salt, months of snow
@group(0) @binding(4) var m2: texture_2d<f32>; // coldest month C, metals, gypsum, wind
@group(0) @binding(5) var m3: texture_2d<f32>; // fire, soil m, stage, share of rock
@group(0) @binding(6) var m4: texture_2d<f32>; // this layer's total, tree share, -, -
@group(0) @binding(7) var<storage, read_write> out: array<vec4f>; // two a texel: four kinds, their shares of the ground
fn sm(a: f32, b: f32, x: f32) -> f32 { let t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
fn sat(x: f32) -> f32 { return clamp(x, 0.0, 1.0); }
fn weigh(k: Kind, A: vec4f, B: vec4f, C: vec4f, D: vec4f, tree: f32) -> f32 {
  let bright = select(1.0, 1.0 / (1.15 + 1.1 * sm(0.55, 0.9, B.y)), B.x > k.l.x); let q = (A - k.t) * k.w; let e = (B.x - k.l.x) * k.l.y * bright; let d2 = dot(q, q) + e * e;
  if (d2 > 26.0 || B.z > k.l.z + 1.8 || C.x < k.l.w - 5.0 || B.y < k.a.x - 0.14 || B.w > k.a.w + 0.9) { return 0.0; }
  var f = exp(-0.5 * d2) * sm(k.l.w - 5.0, k.l.w + 0.5, C.x) * sm(k.a.x - 0.14, k.a.x + 0.02, B.y) * (1.0 - sm(k.l.z - 0.2, k.l.z + 1.8, B.z)) * (1.0 - sm(k.a.w - 0.4, k.a.w + 0.9, B.w));
  f *= (1.0 - 0.985 * (1.0 - k.a.y) * sm(0.05, 0.6, C.y)) * (1.0 - 0.97 * (1.0 - k.a.z) * sm(0.1, 0.7, C.z)) * (1.0 - 0.85 * (1.0 - k.b.x) * sm(0.45, 1.15, C.w)) * (1.0 - 0.9 * (1.0 - k.b.y) * sat(D.x * 4.0));
  f *= mix(sm(0.0, k.c.x, D.y), mix(k.c.z, 1.0, D.w), k.c.y); let s = (D.z - k.b.z) / 0.42; let v = f * k.b.w * (0.12 + 0.88 * exp(-0.5 * s * s)); if (v <= 0.0) { return 0.0; }
  let chill = select(1.0, 1.0 - sm(7.0, 13.0, C.x), page.tall > 0.5 && k.l.w <= -7.0); // trees of cold winters need one
  let over = select(1.0, pow(k.c.w / (k.c.w + 5.0), 1.6 * tree), page.tall > 0.5); return pow(v * chill, 1.7) * over;
}
fn hash(p: vec3u) -> f32 { var v = p * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> vec3u(16u); v.x += v.y * v.z; return f32(v.x >> 8u) / 16777216.0; }
fn field(p: vec2f, s: u32) -> f32 { let i = floor(p); let f = p - i; let u = f * f * (3.0 - 2.0 * f); let q = vec2u(vec2i(i) + vec2i(1 << 20)); let a = mix(hash(vec3u(q, s)), hash(vec3u(q + vec2u(1u, 0u), s)), u.x); let b = mix(hash(vec3u(q + vec2u(0u, 1u), s)), hash(vec3u(q + vec2u(1u, 1u), s)), u.x); return mix(a, b, u.y) * 2.0 - 1.0; }
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) id: vec3u) {
  if (id.x >= page.n || id.y >= page.n) { return; } let p = vec2i(id.xy); let A = textureLoad(m0, p, 0); let B = textureLoad(m1, p, 0); let C = textureLoad(m2, p, 0); let D = textureLoad(m3, p, 0); let E = textureLoad(m4, p, 0);
  let x = vec2f(page.x0, page.y0) + (vec2f(id.xy) + 0.5) * page.dx; var who = vec4f(-1.0); var w = vec4f(0.0); var sum = 0.0;
  for (var i = 0u; i < page.kinds; i++) { let k = kinds[i]; var v = weigh(k, A, B, C, D, E.y); if (v <= 0.0) { continue; }
    if (page.clump > 0.0) { v *= exp(1.25 * field(x / k.d.x, u32(k.d.y) + page.seed) - 0.26); } sum += v;
    // keep the best four, in order
    if (v > w.x) { w = vec4f(v, w.xyz); who = vec4f(f32(i), who.xyz); } else if (v > w.y) { w = vec4f(w.x, v, w.yz); who = vec4f(who.x, f32(i), who.yz); } else if (v > w.z) { w = vec4f(w.xy, v, w.z); who = vec4f(who.xy, f32(i), who.z); } else if (v > w.w) { w.w = v; who.w = f32(i); } }
  // the four share the layer's total, so nothing is lost with the rest
  let s = w.x + w.y + w.z + w.w; let o = 2u * (id.y * page.n + id.x); out[o] = who; out[o + 1u] = select(vec4f(0.0), w / max(s, 1e-30) * E.x, s > 0.0);
}
