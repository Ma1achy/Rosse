// Entry of the CPU sky: the renderer's own shaders with their light in four channels (three bands, and line light alone).
// #import ../../../../src/shaders/photometric/volume/vt-sample.wgsl
// #import ../../../../src/shaders/photometric/volume/hii-march.wgsl
// #import ../../../../src/shaders/photometric/volume/hii-build.wgsl
alias Light = vec3f;
// Rows: extinction, albedo, asymmetry, the three line groups, young stars.
@group(3) @binding(0) var<storage, read> cpu_optics: array<vec4f>;
fn l_zero() -> Light { return vec4f(0.0); }
fn l_ext() -> Light { return cpu_optics[0]; }
fn l_nebula(i: u32) -> Light { return cpu_optics[select(3u + i, i - 3u, i > 3u)]; }
fn l_phase(mu: f32) -> Light {
  let g = cpu_optics[2];
  return (1.0 - g * g) / pow(max(1.0 + g * g - 2.0 * g * mu, vec4f(1e-3)), vec4f(1.5));
}
fn l_mul(a: Light, b: Light) -> Light { return a * b; }
fn l_attn(k: Light, x: f32, cap: f32) -> Light { return exp(-min(k * x, vec4f(cap))); }
struct CpuDisc { kd: f32, dig: f32 }
// vt_sample_march without bricks and cavities. pl: galaxy frame, for smooth fields; at: from the camera origin, for the noise.
fn cpu_disc(sys: u32, pl: vec3f, at: vec3f, fpl: f32) -> CpuDisc {
  let gh = vt_gas_direct_with_heights(sys, pl, fpl);
  let gd = gh.gd;
  let h = gh.hs.h;
  let d = gd.d;
  let smooth_gas = (gd.a.x + gd.clumped) * vt_sech2(d, h.x) + gd.a.y * vt_sech2(d, h.y) + gd.a.z * vt_sech2(d, h.z) + gd.a.w * vt_expp(d, h.w);
  if (smooth_gas < 1e-7) { vt_phi = 1.0; vt_phi_wide = 1.0; return CpuDisc(0.0, gd.dig * vt_expp(d, gh.hs.dig)); }
  let fine = max(fpl, hii_fine);
  let pair = dust_pair(at, vec2f(fine, max(fine, hii_fp)));
  vt_phi = pair.x;
  vt_phi_wide = pair.y;
  vt_phi_fp = fine;
  return CpuDisc(smooth_gas * pair.x, vt_glowing(gd, d, h.x, gh.hs.dig, pair.x, fpl).y);
}
fn cpu_smooth(sys: u32, pl: vec3f, fpl: f32) -> f32 {
  let gh = vt_gas_direct_with_heights(sys, pl, fpl);
  let h = gh.hs.h;
  let d = gh.gd.d;
  return (gh.gd.a.x + gh.gd.clumped) * vt_sech2(d, h.x) + gh.gd.a.y * vt_sech2(d, h.y) + gh.gd.a.z * vt_sech2(d, h.z) + gh.gd.a.w * vt_expp(d, h.w);
}
