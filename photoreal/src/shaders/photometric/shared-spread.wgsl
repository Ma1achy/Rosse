// #import ./dust-volume-jitter.wgsl

// One spread for the whole scene (docs/psf-sampling.md, ?sharedSpread=1). It
// replaces the 3 x 3 tent and the raster's bilinear step for the marched light:
// each ray is added to the pixels around the place it was fired at, with the
// stars' own spot (tile-radiative-raster.wgsl stellar_weight), into a sum kept
// at every pixel. The sum over the weight that arrived is light spread by that
// spot and nothing else, so one finishing blur (observe/shared-spread.ts
// finishingKernel) gives dust, stars and galaxies the telescope's spread once.
//
// Kept frames sharpen it: today's running mean forgets where in its 2 x 2
// block a ray fell, this one does not.

struct SpreadParams {
  frame: u32,      // 0 .. 15; 0 starts the sum again
  share: f32,      // weight of this frame in the march's running mean
  pad: vec2<u32>,
}
// The march's own jitter (dust-volume-march.wgsl DvAcc, bindings 26 and 31).
struct DvAcc {
  jit: vec4<f32>,
  cfg: vec4<f32>,
}
@group(0) @binding(0) var<uniform> ss: SpreadParams;
@group(0) @binding(1) var<storage, read> ss_cover: array<f32>; // observe/shared-spread.ts spreadCoverage
// The running mean with and without this frame: their difference is the frame.
@group(0) @binding(2) var ss_now: texture_2d<f32>;
@group(0) @binding(3) var ss_before: texture_2d<f32>;
@group(0) @binding(4) var<storage, read_write> ss_sum: array<vec4f>;
@group(0) @binding(5) var ss_out: texture_storage_2d<rgba32float, write>;
@group(0) @binding(26) var<uniform> u_acc: DvAcc;
@group(0) @binding(31) var<uniform> u_blue: array<vec4<u32>, 512>;

const SS_TILE: u32 = 128u;
const SS_WIDE_SHARE: f32 = 0.02;
const SS_WIDE_SIGMA: f32 = 1.19;

fn ss_spot(offset: vec2f) -> vec2f {
  let x = abs(offset);
  let tail = max(vec2f(0.0), 2.0 - x);
  return select(tail * tail * tail, 4.0 - x * x * (6.0 - 3.0 * x), x < vec2f(1.0)) / 6.0;
}

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
  let size = textureDimensions(ss_out);
  if (any(id.xy >= size)) { return; }
  let dims = vec2<i32>(textureDimensions(ss_now));
  let c = vec2<i32>(id.xy / 2u);
  let at = vec2f(id.xy) + 0.5;
  var add = vec4f(0.0);
  for (var b = -1; b <= 1; b++) {
    for (var a = -1; a <= 1; a++) {
      let cell = c + vec2<i32>(a, b);
      // Past the edge of the picture the nearest texel stands in, at the place its ray would have had.
      let q = clamp(cell, vec2<i32>(0), dims - 1);
      let jit = dv_jitter(vec2<u32>((cell + 64) % 64));
      let d = 2.0 * (vec2f(cell) + jit.yz) - at;
      let s = ss_spot(d);
      let w = s.x * s.y + SS_WIDE_SHARE * exp(-0.5 * dot(d, d) / (SS_WIDE_SIGMA * SS_WIDE_SIGMA));
      var ray = textureLoad(ss_now, q, 0);
      if (ss.share < 1.0) {
        ray = max((ray - (1.0 - ss.share) * textureLoad(ss_before, q, 0)) / ss.share, vec4f(0.0));
      }
      add += w * ray;
    }
  }
  let i = id.y * size.x + id.x;
  if (ss.frame > 0u) { add += ss_sum[i]; }
  ss_sum[i] = add;
  let tile = id.xy % SS_TILE;
  var show = add / ss_cover[(ss.frame * SS_TILE + tile.y) * SS_TILE + tile.x];
  // One or two frames are too few rays to stand alone (tools/psf-sampling/early.py).
  // The first frame's tent, which "before" holds in both, is shown whole and then
  // half; a moving camera, which never gets further, sees that.
  if (ss.frame < 2u) { show = mix(ss_step_up(ss_before, id.xy), show, 0.5 * f32(ss.frame)); }
  textureStore(ss_out, vec2<i32>(id.xy), show);
}

// The raster's bilinear step, at one pixel.
fn ss_step_up(t: texture_2d<f32>, id: vec2<u32>) -> vec4f {
  let last = vec2<i32>(textureDimensions(t)) - 1;
  let u = vec2f(id) * 0.5 - 0.25;
  let j = vec2<i32>(floor(u));
  let f = fract(u);
  let row0 = mix(textureLoad(t, clamp(j, vec2<i32>(0), last), 0), textureLoad(t, clamp(j + vec2<i32>(1, 0), vec2<i32>(0), last), 0), f.x);
  let row1 = mix(textureLoad(t, clamp(j + vec2<i32>(0, 1), vec2<i32>(0), last), 0), textureLoad(t, clamp(j + 1, vec2<i32>(0), last), 0), f.x);
  return mix(row0, row1, f.y);
}

// Marched light with no kept frames of its own (a survey's filter layers).
@compute @workgroup_size(8, 8, 1)
fn expand(@builtin(global_invocation_id) id: vec3<u32>) {
  if (any(id.xy >= textureDimensions(ss_out))) { return; }
  textureStore(ss_out, vec2<i32>(id.xy), ss_step_up(ss_now, id.xy));
}
