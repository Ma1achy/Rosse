// Small objects, all in one draw (docs/objects/object-speed.md, section 8). Below about 20 pixels in radius an object is a card that shows a picture of
// itself, made by the shared march from the very direction it is seen. So it looks the same at the hand-over; a new picture is made only when that direction
// has turned by a few degrees, and the two then fade into each other. Light is premultiplied; alpha is the share that still shows from behind.
struct OsFrame {
  eye: vec3f, pix: f32, right: vec3f, width: f32, up: vec3f, height: f32, fwd: vec3f, tiles: f32,   // tiles: how many stand beside each other in the atlas
}
// One card, eight numbers a row: centre from the camera's origin (scene units), radius; the picture's right and up as seen; two tiles and the fade.
struct OsCard { at: vec4f, right: vec4f, up: vec4f, look: vec4f, total: vec4f }   // right.w, up.w: tiles (now, before); look: -, share of the new one, -, spread; total: light, while there is no picture yet
@group(0) @binding(0) var<uniform> os: OsFrame;
@group(0) @binding(1) var<storage, read> os_card: array<OsCard>;
@group(0) @binding(2) var os_atlas: texture_2d<f32>;
@group(0) @binding(3) var os_lin: sampler;
@group(0) @binding(4) var os_big: texture_2d<f32>;         // the large objects' picture and depth at its rays, to stand before or behind them
@group(0) @binding(5) var os_far: texture_2d<f32>;
struct OsOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) card: u32, @location(2) @interpolate(flat) total: vec4f }
@vertex
fn card(@builtin(vertex_index) v: u32, @builtin(instance_index) i: u32) -> OsOut {
  let c = os_card[i];
  let q = vec2f(f32(v & 1u), f32(v >> 1u)) * 2.0 - 1.0;
  let rel = c.at.xyz - os.eye;
  let z = dot(rel, os.fwd);
  let px = os.pix * z;
  // The whole light of the portrait, from its coarsest level: 4 x 4 texels. So the small Gaussian holds exactly what the picture held.
  var total = c.total;
  if (c.right.w >= 0.0) {
    let corner = vec2i(vec2f(c.right.w % os.tiles, floor(c.right.w / os.tiles))) * 4;
    total = vec4f(0.0);
    for (var k = 0; k < 16; k++) { total += textureLoad(os_atlas, corner + vec2i(k & 3, k >> 2), 4); }
    total *= 0.25 * c.at.w * c.at.w;
  }
  total.w = select(0.0, smoothstep(3.0, 6.0, c.at.w / px), c.right.w >= 0.0);        // how much of the portrait shows
  // Never smaller than two pixels, so that a tiny object keeps its light however it falls between pixels, and large enough for all of the Gaussian.
  let R = max(max(c.at.w, 4.0 * px), select(0.0, 3.5 * sqrt(c.look.w * c.look.w + 0.25 * px * px), total.w < 1.0));
  let p = rel + R * (q.x * os.right + q.y * os.up);
  let s = vec2f(dot(p, os.right), dot(p, os.up)) / (dot(p, os.fwd) * os.pix);
  return OsOut(vec4f(2.0 * s.x / os.width, 2.0 * s.y / os.height, 0.5, 1.0), q * R, i, total);
}
fn os_look(tile: f32, uv: vec2f, lod: f32) -> vec4f {
  let n = vec2f(tile % os.tiles, floor(tile / os.tiles));
  let edge = 0.5 * exp2(ceil(lod)) / 64.0;                  // keep the coarser level's reads inside the tile
  let size = vec2f(textureDimensions(os_atlas));
  return textureSampleLevel(os_atlas, os_lin, (n + clamp(0.5 + 0.5 * uv, vec2f(edge), vec2f(1.0 - edge))) * 64.0 / size, lod);
}
@fragment
fn show(o: OsOut) -> @location(0) vec4f {
  let c = os_card[o.card];
  let rel = c.at.xyz - os.eye;
  let z = dot(rel, os.fwd);
  let px = os.pix * z;
  var out = vec4f(0.0, 0.0, 0.0, 1.0);
  // The picture's own axes on the screen.
  let way = o.uv.x * os.right + o.uv.y * os.up;
  let uv = vec2f(dot(way, c.right.xyz), -dot(way, c.up.xyz)) / c.at.w;
  let lod = clamp(log2(px / (c.at.w / 32.0)), 0.0, 4.0);
  if (o.total.w > 0.0 && all(abs(uv) < vec2f(1.0))) {
    // Four reads one level finer make a pixel's square; one read of the coarse level would be twice as soft.
    let fine = max(lod - 1.0, 0.0);
    var t = vec4f(0.0);
    for (var k = 0u; k < 4u; k++) {
      let q = uv + (vec2f(f32(k & 1u), f32(k >> 1u)) - 0.5) * 0.5 * px / c.at.w;
      var s = os_look(c.right.w, q, fine);
      if (c.look.y < 1.0) { s = mix(os_look(c.up.w, q, fine), s, c.look.y); }
      t += 0.25 * s;
    }
    out = vec4f(t.xyz * o.total.w, mix(1.0, t.w, o.total.w));
  }
  if (o.total.w < 1.0) {
    let s2 = c.look.w * c.look.w + 0.25 * px * px;
    out += vec4f(o.total.xyz * ((1.0 - o.total.w) * exp(-0.5 * dot(o.uv, o.uv) / s2) / (6.28318531 * s2)), 0.0);
  }
  let at = vec2i(o.pos.xy);
  let block = vec2i(textureDimensions(os_big) / max(textureDimensions(os_far), vec2u(1u)));
  let far = textureLoad(os_far, at / max(block, vec2i(1)), 0);
  if (far.w > 0.5 && far.z < length(rel)) { out = vec4f(out.xyz * textureLoad(os_big, at, 0).w, 1.0); }
  return out;
}

