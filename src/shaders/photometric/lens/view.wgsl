// The picture through bent or moving space: for each pixel where its light comes from, by the one ray of its kind (`bent_ray`), and the galaxy's sky read there. Written into a layer the body trace puts behind the balls
// (src/photometric/lens/view.ts). `bent_ray` is given by a part: path.wgsl, cluster.wgsl, or one of observer.wgsl's three; `far_light` by the far sky.
struct BentView {
  right: vec4f, up: vec4f, fwd: vec4f,      // the picture's axes on those of the ray; w: width, height, and tangent of a pixel
  x: vec4f, y: vec4f, z: vec4f,             // the ray's axes on the scene's; w: how much of the shift of colour and of the beaming shows (0 to 1), first row
  eye: vec4f, white: vec4f,                 // of the ray, its units; white: light a steradian of brightness 1 at 5800 K; w: rays a pixel's side
}
struct BentRay { dir: vec3f, g: f32, own: vec3f, state: u32 }   // g: frequency seen over sent; own: light a steradian, seen
const BENT_DARK = 0u; const BENT_SKY = 1u; const BENT_OWN = 2u;
@group(0) @binding(0) var<uniform> view: BentView;
@group(0) @binding(1) var bent_out: texture_storage_2d<rgba32float, write>;   // light a steradian; w: rays that saw nothing, a share
@group(0) @binding(2) var<storage, read> bent_heat: array<vec4f>;             // ln of black body light by ln of temperature, 300 K to 3e8 K, in the bands in use
@group(0) @binding(3) var<storage, read> bent_slide: array<vec4f>;            // how light of a colour changes as its spectrum slides (lens/slide.ts)
fn heat(T: f32) -> vec3f { let x = clamp(log(max(T, 300.0) / 300.0) / 13.815511, 0.0, 1.0) * 2047.0; let i = min(u32(x), 2046u); return exp(mix(bent_heat[i].xyz, bent_heat[i + 1u].xyz, x - f32(i))); }
fn glow(T: f32, g: f32) -> vec3f { return heat(T * g) / heat(5800.0); }
const SLIDE_COLOURS = 64u; const SLIDE_STEPS = 49u; const SLIDE_MOST = 6.0;
// Light of the galaxy, its spectrum slid by gc: the ratio between the engine's own band tables at two redshifts, for the mix of stars and dust that has this colour. Without gain.
fn slid(l: vec3f, gc: f32) -> vec3f {
  let head = bent_slide[0]; let c = clamp((log(max(l.x, 1e-30) / max(l.z, 1e-30)) - head.x) / head.y, 0.0, 1.0) * f32(SLIDE_COLOURS - 1u); let k = clamp((log2(max(gc, 1e-6)) + SLIDE_MOST) / (2.0 * SLIDE_MOST), 0.0, 1.0) * f32(SLIDE_STEPS - 1u);
  let i = min(u32(c), SLIDE_COLOURS - 2u); let j = min(u32(k), SLIDE_STEPS - 2u); let o = 1u + j * SLIDE_COLOURS + i; let f = c - f32(i);
  return l * exp(mix(mix(bent_slide[o].xyz, bent_slide[o + 1u].xyz, f), mix(bent_slide[o + SLIDE_COLOURS].xyz, bent_slide[o + SLIDE_COLOURS + 1u].xyz, f), k - f32(j)));
}
@compute @workgroup_size(8, 4)
fn bent_main(@builtin(global_invocation_id) g: vec3u) {
  let id = vec2u(g.x, g.y + u32(view.z.w)); if (f32(id.x) >= view.right.w || f32(id.y) >= view.up.w) { return; }
  let n = u32(view.white.w); var sum = vec4f(0.0);
  for (var k = 0u; k < n * n; k++) {
    let at = vec2f(id) + (vec2f(f32(k % n), f32(k / n)) + 0.5) / f32(n); let p = vec2f(at.x - 0.5 * view.right.w, 0.5 * view.up.w - at.y) * view.fwd.w;
    let r = bent_ray(p, normalize(view.fwd.xyz + p.x * view.right.xyz + p.y * view.up.xyz));
    if (r.state == BENT_DARK) { sum.w += 1.0; continue; }
    if (r.state == BENT_OWN) { sum += vec4f(r.own, 0.0); continue; }
    let s = far_light(r.dir.x * view.x.xyz + r.dir.y * view.y.xyz + r.dir.z * view.z.xyz); let gc = pow(r.g, view.x.w);
    sum += vec4f(slid(s.light, gc) * pow(r.g, 4.0 * view.y.w) / gc, 0.0);
  }
  textureStore(bent_out, id, sum / f32(n * n));
}
