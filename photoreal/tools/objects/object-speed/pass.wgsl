// The object pass: one workgroup a tile of 16 x 16 rays, only tiles that hold an object. Objects in a tile are met nearest first.
// Out, eight floats a ray: light r g b, depth of the light; what still shows behind r g b, and for the checks reads + places / 4096.
@group(0) @binding(11) var<storage, read> tiles: array<u32>;   // four words a tile: place, where its list starts, how many; then the lists
@group(0) @binding(12) var<storage, read_write> result: array<vec4f>;
@compute @workgroup_size(16, 16)
fn main(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  let n = 4u * (wg.x + 256u * wg.y);
  if (n + 3u >= arrayLength(&tiles)) { return; }
  let job = vec3u(tiles[n], tiles[n + 1u], tiles[n + 2u]);
  if (wg.x + 256u * wg.y >= u32(om.objects)) { return; }
  let at = 16u * vec2u(job.x & 0xfffu, (job.x >> 12u) & 0xfffu) + l.xy;
  if (f32(at.x) >= om.width || f32(at.y) >= om.height) { return; }
  let i = 2u * (at.x + at.y * u32(om.width));
  let dir = om_ray(vec2f(at) + 0.5);
  om_set = (at.x & 1u) + 2u * (at.y & 1u);
  om_dither = om.dither * fract(52.9829189 * fract(dot(vec2f(at), vec2f(0.06711056, 0.00583715))));
  var c = vec3f(0.0);
  var tr = vec3f(1.0);
  var t = vec2f(0.0);
  for (var k = 0u; k < job.z; k++) {
    let hit = om_object(tiles[job.y + k], om.eye, dir);
    let add = tr * hit.c;
    let w = om_lum(add);
    c += add;
    t += vec2f(w * hit.t, w);
    tr *= hit.tr;
    if (max(tr.x, max(tr.y, tr.z)) < om.cut) { break; }
  }
  result[i] = vec4f(c, select(0.0, t.x / max(t.y, 1e-30), t.y > 0.0));
  result[i + 1u] = vec4f(tr, om_reads + om_places / 4096.0);
}
