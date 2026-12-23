// Coarser levels of one small object's picture, plain means: the light stays.
struct ObJob { eye: vec4f, right: vec4f, up: vec4f, fwd: vec4f }
@group(0) @binding(0) var<storage, read> os_job: array<ObJob>;
@group(0) @binding(1) var os_from: texture_2d<f32>;
@group(0) @binding(2) var os_to: texture_storage_2d<rgba16float, write>;
@group(0) @binding(3) var<uniform> os_level: vec4u;
@compute @workgroup_size(8, 8)
fn smaller(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  let J = os_job[wg.z];
  let n = 64u >> os_level.x;
  let at = 8u * wg.xy + l.xy;
  if (any(at >= vec2u(n))) { return; }
  let p = (vec2u(u32(J.right.w), u32(J.up.w)) >> vec2u(os_level.x)) + at;
  var c = vec4f(0.0);
  for (var k = 0u; k < 4u; k++) { c += 0.25 * textureLoad(os_from, vec2i(2u * p + vec2u(k & 1u, k >> 1u)), 0); }
  textureStore(os_to, p, c);
}
