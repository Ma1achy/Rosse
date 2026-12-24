// The atom, at any size: brightness is electrons along the line of sight. One read of a 64-entry curve (logarithms, even in log distance) for each atom near the ray; no step, no march.
struct P { size: vec2u, count: u32, elements: u32, field: f32, eye: f32, fade: f32, gain: f32, lo: f32, hi: f32, pad: vec2f }
struct Atom { at: vec3f, el: u32 }        // angstrom from the camera's own atom: the address stays on the CPU, only differences come here
@group(0) @binding(0) var<uniform> p: P;
@group(0) @binding(1) var<storage, read> atoms: array<Atom>;
@group(0) @binding(2) var<storage, read> curve: array<f32>;
@group(0) @binding(3) var<storage, read_write> img: array<f32>;
fn line(el: u32, d: f32) -> f32 {
  let u = clamp((log(max(d, 1e-9)) - p.lo) / (p.hi - p.lo), 0.0, 1.0) * 63.0; let i = min(u32(u), 62u);
  return exp(mix(curve[el * 64u + i], curve[el * 64u + i + 1u], u - f32(i)));
}
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) g: vec3u) {
  if (any(g.xy >= p.size)) { return; }
  let px = p.field / f32(p.size.x); let at = vec2f((f32(g.x) + 0.5 - 0.5 * f32(p.size.x)) * px, (0.5 * f32(p.size.y) - f32(g.y) - 0.5) * px); var s = 0.0;
  for (var i = 0u; i < p.count; i++) {
    let a = atoms[i]; let k = select(1.0, p.eye / (p.eye - a.at.z), p.eye > 0.0); let d = distance(at / k, a.at.xy); if (d > 3.2) { continue; }
    s += line(a.el, d) * exp(p.fade * min(a.at.z, 0.0));
  }
  img[g.y * p.size.x + g.x] = s;
}
