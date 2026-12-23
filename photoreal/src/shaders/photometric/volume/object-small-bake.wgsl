// The pictures of small objects (object-small.wgsl): the shared march on a tile of 64 x 64, four rays a texel. Appended to object-march.wgsl.
struct ObJob { eye: vec4f, right: vec4f, up: vec4f, fwd: vec4f }      // eye: scene units, record; right.w, up.w: the tile's corner in texels; fwd.w: angle between texels
@group(1) @binding(0) var<storage, read> os_job: array<ObJob>;
@group(1) @binding(1) var os_out: texture_storage_2d<rgba16float, write>;
@compute @workgroup_size(8, 8)
fn portrait(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  let J = os_job[wg.z];
  let at = 8u * wg.xy + l.xy;
  om_base = J.fwd.w;
  om_r = J.right.xyz;
  om_u = J.up.xyz;
  // A disc splits its rays by itself.
  let n = select(2u, 1u, u32(om_rec[u32(J.eye.w) * OM_ROWS].w) == OM_LAYER);
  let w = 1.0 / f32(n * n);
  var c = vec4f(0.0);
  for (var k = 0u; k < n * n; k++) {
    let q = (vec2f(at) + (vec2f(f32(k % n), f32(k / n)) + 0.5) / f32(n) - 32.0) * J.fwd.w;
    om_set = k;
    om_dither = om.dither * fract(52.9829189 * fract(dot(vec2f(at), vec2f(0.06711056, 0.00583715))));
    let hit = om_object(u32(J.eye.w), J.eye.xyz, normalize(J.fwd.xyz + q.x * J.right.xyz - q.y * J.up.xyz));
    c += w * vec4f(min(hit.c, vec3f(6e4)), hit.tr.y);
  }
  textureStore(os_out, vec2u(u32(J.right.w), u32(J.up.w)) + at, c);
}
