// Entry of the CPU renderer: the project's own build and march, with the light helpers of
// dust-volume-march.wgsl in four bands (F814W, F555W, F435W, F658N) instead of three.
// #import ../../src/shaders/photometric/volume/vt-sample.wgsl
// #import ../../src/shaders/photometric/volume/hii-march.wgsl
// #import ../../src/shaders/photometric/volume/hii-build.wgsl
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
// V optical depth per local unit of the disc's own dust (vt_sample_march without bricks and cavities).
fn cpu_disc(sys: u32, pl: vec3f, fpl: f32) -> f32 {
  let gh = vt_gas_direct_with_heights(sys, pl, fpl);
  let gd = gh.gd;
  let h = gh.hs.h;
  let pair = dust_pair(pl, vec2f(fpl, max(fpl, vt_region)));
  let phi = pair.x;
  vt_phi = phi;
  vt_detail = pair.x / max(1e-3, pair.y);
  let d = gd.d;
  return ((gd.a.x + gd.clumped) * vt_sech2(d, h.x) + gd.a.y * vt_sech2(d, h.y) + gd.a.z * vt_sech2(d, h.z) + gd.a.w * vt_expp(d, h.w)) * phi;
}
fn cpu_young(q: VtPrim, s: VtSpan, ray: VtRay, hits: ptr<function, VtMarchHits>) { vt_prims_march(s, ray, hits); }
