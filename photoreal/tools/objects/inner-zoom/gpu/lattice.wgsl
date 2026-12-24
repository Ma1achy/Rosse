// A crystal in relief: one cell of its electron density is baked once into a small block that repeats for ever, then any face, step or fault is a march through that one block. `keep` cuts the crystal: a cell is there or not, by whole numbers.
struct P { size: vec2u, atoms: u32, n: u32, field: f32, level: f32, steps: u32, seed: u32, a: vec4f, b: vec4f, c: vec4f, ia: vec4f, ib: vec4f, ic: vec4f, eye: vec4f, right: vec4f, up: vec4f, ahead: vec4f }
@group(0) @binding(0) var<uniform> p: P;
@group(0) @binding(1) var<storage, read> atoms: array<vec4f>;       // place in the cell, angstrom; w: element
@group(0) @binding(2) var<storage, read> curve: array<f32>;         // log density by log distance, 64 an element
@group(0) @binding(3) var<storage, read_write> img: array<f32>;
@group(0) @binding(4) var<storage, read_write> block: array<f32>;   // log density, n^3; a 3D texture with hardware mixing in the engine
fn world(f: vec3f) -> vec3f { return f.x * p.a.xyz + f.y * p.b.xyz + f.z * p.c.xyz; }
fn share(v: vec3f) -> vec3f { return vec3f(dot(v, p.ia.xyz), dot(v, p.ib.xyz), dot(v, p.ic.xyz)); }
@compute @workgroup_size(4, 4, 4) fn bake(@builtin(global_invocation_id) g: vec3u) {
  if (any(g >= vec3u(p.n))) { return; }
  let q = world(vec3f(g) / f32(p.n)); var s = 0.0;
  for (var i = 0u; i < p.atoms; i++) { for (var k = 0; k < 27; k++) { let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0); let d = distance(q, atoms[i].xyz + world(o)); if (d < 4.5) { let u = clamp((log(max(d, 0.01)) + 4.60517) / 6.10926, 0.0, 1.0) * 63.0; let j = min(u32(u), 62u); let e = u32(atoms[i].w) * 64u; s += exp(mix(curve[e + j], curve[e + j + 1u], u - f32(j))); } } }
  block[(g.z * p.n + g.y) * p.n + g.x] = log(s + 1e-9);
}
fn tex(i: vec3i) -> f32 { let n = i32(p.n); let q = ((i % n) + n) % n; return block[u32((q.z * n + q.y) * n + q.x)]; }
fn field(v: vec3f) -> f32 { let f = share(v) * f32(p.n); let i = floor(f); let t = f - i; let j = vec3i(i);
  let a = mix(mix(tex(j), tex(j + vec3i(1, 0, 0)), t.x), mix(tex(j + vec3i(0, 1, 0)), tex(j + vec3i(1, 1, 0)), t.x), t.y); let b = mix(mix(tex(j + vec3i(0, 0, 1)), tex(j + vec3i(1, 0, 1)), t.x), mix(tex(j + vec3i(0, 1, 1)), tex(j + vec3i(1, 1, 1)), t.x), t.y); return mix(a, b, t.z); }
// the face is c, sheets lie one over another; each is cut back along a wandering line, so its edge is a step
fn top(v: vec3f) -> f32 { let s = share(v); return -0.5 * floor((s.x * 0.9 + s.y * 0.35 + 0.8 * sin(s.y * 0.55 + 1.0) + 41.0) / 3.6) + 5.25; }
fn solid(v: vec3f) -> f32 { let h = share(v).z - top(v); return field(v) - p.level - 30.0 * max(h, 0.0); }
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) g: vec3u) {
  if (any(g.xy >= p.size)) { return; }
  let px = p.field / f32(p.size.x); let u = vec2f((f32(g.x) + 0.5 - 0.5 * f32(p.size.x)) * px, (0.5 * f32(p.size.y) - f32(g.y) - 0.5) * px); let d = p.ahead.xyz; var o = p.eye.xyz + p.right.xyz * u.x + p.up.xyz * u.y; let c = p.c.z; o += d * ((share(o).z - 5.0) * c / max(-d.z, 1e-3)); // start just over the highest sheet
  let dt = 0.24; var t = 0.0; var hit = false; for (var i = 0u; i < p.steps; i++) { if (solid(o + d * t) > 0.0) { hit = true; break; } t += dt; }
  var v = 0.0; if (hit) { var a = t - dt; var b = t; for (var i = 0; i < 5; i++) { let m = 0.5 * (a + b); if (solid(o + d * m) > 0.0) { b = m; } else { a = m; } } let q = o + d * b; let e = 0.14; let n = -normalize(vec3f(solid(q + vec3f(e, 0, 0)) - solid(q - vec3f(e, 0, 0)), solid(q + vec3f(0, e, 0)) - solid(q - vec3f(0, e, 0)), solid(q + vec3f(0, 0, e)) - solid(q - vec3f(0, 0, e))));
    let open = clamp(0.5 - 0.10 * (field(q + n * 1.2) - p.level), 0.15, 1.0); v = (0.10 + 0.9 * max(dot(n, normalize(vec3f(-0.6, 0.5, 0.62))), 0.0)) * open * exp((share(q).z - 1.0) * 0.5); }
  img[g.y * p.size.x + g.x] = v;
}
