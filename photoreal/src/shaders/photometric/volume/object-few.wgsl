// Fewer rays, first part: one ray for a block of pixels (docs/objects/object-speed.md, section 5). Appended to object-march.wgsl.
// Every frame another pixel of the block has its turn, and blocks of odd rows are shifted by half a block, so that the rays of one frame lie evenly.
struct OfFrame {
  size: vec2f, turn: u32, turns: u32,                    // pixels of the picture; which pixel of a block, of how many
  block: vec2u, fresh: f32, kappa: f32,                  // fresh 1: nothing of the last frame is of use; how far outside its neighbours an old value may lie
  eye: vec3f, pix: f32, right: vec3f, still: f32, up: vec3f, keep: f32, fwd: vec3f, edge: f32,   // last frame's camera; still 1: camera and objects are as they were; keep: share of an old value kept where a ray falls
}
@group(1) @binding(0) var<uniform> few: OfFrame;
@group(1) @binding(1) var<storage, read> of_tiles: array<u32>;   // four words a tile: place, where its list starts, how many; then the lists
@group(1) @binding(2) var of_light: texture_storage_2d<rgba16float, write>;   // light, share of green that shows from behind
@group(1) @binding(3) var of_where: texture_storage_2d<rgba32float, write>;   // place in the disc's plane (bent rays only), depth, object + 1
//of_pixel
@compute @workgroup_size(8, 8)
fn rays(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_id) l: vec3u) {
  // Four workgroups a tile of 16 x 16 rays.
  let tile = wg.x + 256u * wg.y;
  if (tile >= u32(om.objects)) { return; }
  let job = vec3u(of_tiles[4u * tile], of_tiles[4u * tile + 1u], of_tiles[4u * tile + 2u]);
  let at = 16u * vec2u(job.x & 0xfffu, (job.x >> 12u) & 0xfffu) + 8u * vec2u(wg.z & 1u, wg.z >> 1u) + l.xy;
  let px = of_pixel(vec2i(at), few.block, few.turn);
  if (any(vec2f(px) >= few.size)) { return; }
  let dir = om_ray(vec2f(px) + 0.5);
  om_set = u32(px.x & 1) + 2u * u32(px.y & 1);
  om_dither = om.dither * fract(52.9829189 * fract(dot(vec2f(px), vec2f(0.06711056, 0.00583715))));
  var c = vec3f(0.0);
  var tr = vec3f(1.0);
  var t = vec2f(0.0);
  var best = 0.0;
  var id = 0.0;
  var place = vec2f(0.0);
  for (var k = 0u; k < job.z; k++) {
    let which = of_tiles[job.y + k];
    let hit = om_object(which, om.eye, dir);
    let add = tr * hit.c;
    let w = om_lum(add);
    if (w > best) { best = w; id = f32(which) + 1.0; place = om_plane; }
    c += add;
    t += vec2f(w * hit.t, w);
    tr *= hit.tr;
    if (max(tr.x, max(tr.y, tr.z)) < om.cut) { break; }
  }
  textureStore(of_light, at, vec4f(min(c, vec3f(6e4)), tr.y));
  textureStore(of_where, at, vec4f(place, select(0.0, t.x / max(t.y, 1e-30), t.y > 0.0), id));
}
