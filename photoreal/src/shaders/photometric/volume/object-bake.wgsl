// What the object march reads, made before it (docs/objects/object-speed.md). Discs only: volumes and shells are built once when the object appears.
struct ObParams {
  row0: f32, span: f32, cols: f32, rows: f32,      // ln(r / rim) of the first row, span of the map, its size
  mul: f32, first: f32, seed: f32, page: f32,      // how many times the pattern repeats round the circle, its first ring in the table
  rd: f32, shock: f32, bulge: f32, phi_i: f32,
  r_i: f32, warp: f32, warp_ph: f32, step: f32,    // step: orbits between two stored frames
}
@group(0) @binding(0) var<uniform> ob: ObParams;
@group(0) @binding(1) var ob_loop: texture_2d_array<f32>;          // the stored flow: frames of (azimuth, ln r), density and heat
@group(0) @binding(2) var ob_rep: sampler;
@group(0) @binding(3) var<storage, read> ob_rings: array<vec4f>;   // per ring: frame, next frame, share, offset. In double precision on the CPU
@group(0) @binding(4) var ob_out: texture_storage_2d<rgba8unorm, write>;
@group(0) @binding(5) var ob_shape: texture_storage_2d<rgba16float, write>;
@group(0) @binding(6) var ob_from: texture_2d<f32>;

fn ob_ring(lr: f32, x0: f32) -> vec2f {
  let w = 0.5 / ob.mul;
  let q = lr / w;
  let i = floor(q);
  let fr = q - i;
  var o = vec2f(0.0);
  for (var a = 0; a < 2; a++) {
    let weight = select(cos(fr * 1.57079633), sin(fr * 1.57079633), a == 1);
    let id = i + f32(a);
    let u = (lr - id * w) * ob.mul;
    let R = ob_rings[u32(max(id - ob.first, 0.0))];
    let x = x0 + R.w + 0.5 / f32(textureDimensions(ob_loop).x);
    // The earlier frame is carried forward and the later one back, each at its own radius's speed.
    let go = exp(-1.5 * u) * ob.step;
    let e0 = textureSampleLevel(ob_loop, ob_rep, vec2f(x - go * R.z, u + 0.5), u32(R.x), 0.0).xy;
    let e1 = textureSampleLevel(ob_loop, ob_rep, vec2f(x + go * (1.0 - R.z), u + 0.5), u32(R.y), 0.0).xy;
    o += weight * (mix(e0, e1, R.z) * 255.0 - 112.0) / 28.0;
  }
  return o;
}
@compute @workgroup_size(8, 8)
fn flow(@builtin(global_invocation_id) id: vec3u) {
  if (f32(id.x) >= ob.cols || f32(id.y) >= ob.rows) { return; }
  let lr = ob.row0 + (f32(id.y) + 0.5) / ob.rows * ob.span;
  let x = (f32(id.x) + 0.5) / ob.cols;
  let e = ob_ring(lr, x);
  textureStore(ob_out, id.xy, vec4f((e * 28.0 + 112.0) / 255.0, 0.0, 1.0));
}
@compute @workgroup_size(8, 8)
fn halve(@builtin(global_invocation_id) id: vec3u) {
  let n = textureDimensions(ob_out);
  if (any(id.xy >= n)) { return; }
  textureStore(ob_out, id.xy, textureSampleLevel(ob_from, ob_rep, (vec2f(id.xy) + 0.5) / vec2f(n), 0.0));
}

// The disc's fixed shape in the frame that turns with the companion: tide-raised arms, the bulge where the stream lands, the warp.
fn ob_hash(p: vec3i, s: u32) -> u32 {
  var h = (u32(p.x) * 0x8da6b343u) ^ (u32(p.y) * 0xd8163841u) ^ (u32(p.z) * 0xcb1ab31fu) ^ (s * 0x9e3779b1u);
  h ^= h >> 15u; h *= 0x2c1b3c6du; h ^= h >> 12u; h *= 0x297a2d39u;
  return h ^ (h >> 15u);
}
fn ob_corner(p: vec3i, s: u32, d: vec3f) -> f32 {
  let h = ob_hash(p, s);
  return dot(vec3f(vec3u(h, h >> 10u, h >> 20u) & vec3u(1023u)) * (2.0 / 1023.0) - 1.0, d);
}
fn ob_noise(p: vec3f, s: u32) -> f32 {
  let i = vec3i(floor(p));
  let f = p - floor(p);
  let u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  var o = 0.0;
  for (var k = 0; k < 8; k++) {
    let c = vec3i(k & 1, (k >> 1) & 1, k >> 2);
    let w = mix(1.0 - u, u, vec3f(c));
    o += w.x * w.y * w.z * ob_corner(i + c, s, f - vec3f(c));
  }
  return o * 5.2;
}
fn ob_smooth(a: f32, b: f32, x: f32) -> f32 { let t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
fn ob_wrap(a: f32) -> f32 { return a - 6.28318531 * floor(a / 6.28318531 + 0.5); }
struct ObShape { mid: f32, H: f32, sh: f32 }
fn ob_shape_at(ph: f32, x: f32) -> ObShape {
  var u = 2.0 * (ph - 0.9 + 3.1 * log(x) + 0.30 * ob_noise(vec3f(3.1 * cos(ph), 3.1 * sin(ph), 5.0 * x), 301u)) / 6.28318531;
  u -= floor(u);
  let sh = ob.shock * ob_smooth(0.16, 0.8, x) * (exp(-u / 0.16) * ob_smooth(0.0, 0.07, u) + 0.10 * exp(-(1.0 - u) / 0.03));
  let d = ob_wrap(ph - ob.phi_i);
  let wide = d / select(0.55, 1.25, d > 0.0);
  let g = ob.bulge * 0.75 * exp(-wide * wide) * ob_smooth(0.60, 0.97, x);
  let back = ob_wrap(d - 3.3) / 0.7;
  let m = ob.bulge * 0.35 * exp(-back * back) * ob_smooth(0.7, 1.0, x);
  let H = (1.0 + 0.45 * sh + g + m) * sqrt(max(1.0 - ob_smooth(0.90, 1.15, x), 0.06));
  return ObShape(ob.warp * x * sqrt(x) * sin(ph - ob.warp_ph), H, sh);
}
@compute @workgroup_size(8, 8)
fn shape(@builtin(global_invocation_id) id: vec3u) {
  let n = vec2f(textureDimensions(ob_shape));
  if (any(vec2f(id.xy) >= n)) { return; }
  let q = (vec2f(id.xy) + 0.5) / n;
  let ph = ob_wrap(6.28318531 * q.x);
  let x = 1.32 * q.y * q.y;
  let S = ob_shape_at(ph, x);
  let I = ob_shape_at(ph, 0.965 * x);
  // Last: how much the surface rises over the step from 0.965 of the radius, for light from the centre.
  textureStore(ob_shape, id.xy, vec4f(S.mid, S.H, S.sh, 7.0 * clamp(S.H / (I.H * 0.96071) - 1.045, -0.1, 0.12)));
}
