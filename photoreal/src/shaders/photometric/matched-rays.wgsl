// Matched rays (docs/matched-rays.md): rebuilds the marched light at every
// pixel from this frame's rays, with weights solved ahead of time for the
// solved ray positions (tools/matched-rays/solve.py). It replaces the 3 x 3
// tent and the raster's bilinear step. The result is light blurred by exactly
// the stars' own spline, so one finishing blur gives both the telescope's.
//
// One ray per MR_GAP x MR_GAP pixels, positions repeating over MR_TILE pixels
// and 16 frames. Each table entry holds a ray (bits 0..4: its place in
// the 5 x 5 cells about the pixel's) and a weight (bits 5..15, of 2047).
// Per frame and pixel: 5 "kept" entries, solved for all 16 frames together
// (they sum to 1 over the cycle), then 12 "alone" entries (sum 1), for a
// frame with nothing to build on.
const MR_KEPT: u32 = 5u;
const MR_ALONE: u32 = 12u;
const MR_WORDS: u32 = 9u;
override MR_GAP: u32 = 2u;
override MR_TILE: u32 = 16u;
// Weight at which the first frame's own rebuild stays in the sum, for pixels
// no kept ray has reached yet.
const MR_PRIOR: f32 = 0.1;

struct MatchedParams {
  frame: u32,  // 0 .. 15; 0 starts again
  mean: f32,   // weight of this frame in the march's running mean
  pad: vec2<u32>,
}
@group(0) @binding(0) var<uniform> mr: MatchedParams;
@group(0) @binding(1) var<storage, read> mr_table: array<u32>;
// The march's running mean after and before this frame: their difference is the frame.
@group(0) @binding(2) var mr_mean: texture_2d<f32>;
@group(0) @binding(3) var mr_before: texture_2d<f32>;
@group(0) @binding(4) var<storage, read_write> mr_sum: array<vec4f>;
@group(0) @binding(5) var mr_out: texture_storage_2d<rgba32float, write>;

fn mr_entry(at: u32, k: u32) -> vec2<u32> {
  let e = (mr_table[at + k / 2u] >> (16u * (k & 1u))) & 0xffffu;
  return vec2<u32>(e & 31u, e >> 5u);
}
fn mr_ray(c: vec2<i32>, k: u32, dims: vec2<i32>) -> vec4f {
  let q = clamp(c + vec2<i32>(i32(k % 5u) - 2, i32(k / 5u) - 2), vec2<i32>(0), dims - 1);
  let now = textureLoad(mr_mean, q, 0);
  if (mr.mean >= 1.0) { return now; }
  return max((now - (1.0 - mr.mean) * textureLoad(mr_before, q, 0)) / mr.mean, vec4f(0.0));
}

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
  let size = textureDimensions(mr_out);
  if (any(id.xy >= size)) { return; }
  let dims = vec2<i32>(textureDimensions(mr_mean));
  let c = vec2<i32>(id.xy / MR_GAP);
  let place = (id.y % MR_TILE) * MR_TILE + id.x % MR_TILE;
  let at = (mr.frame * MR_TILE * MR_TILE + place) * MR_WORDS;
  var kept = vec4f(0.0);
  for (var k = 0u; k < MR_KEPT; k++) {
    let e = mr_entry(at, k);
    if (e.y > 0u) { kept += f32(e.y) / 2047.0 * mr_ray(c, e.x, dims); }
  }
  let i = id.y * size.x + id.x;
  var show = vec4f(0.0);
  if (mr.frame == 0u) {
    var sum = 0.0;
    for (var k = MR_KEPT; k < MR_KEPT + MR_ALONE; k++) {
      let e = mr_entry(at, k);
      if (e.y > 0u) { show += f32(e.y) * mr_ray(c, e.x, dims); sum += f32(e.y); }
    }
    show /= max(sum, 1.0);
    // Kept weights are shares of the cycle: a frame holds a sixteenth on average.
    kept += MR_PRIOR / 16.0 * show;
  } else {
    kept += mr_sum[i];
    // The sum of kept weights so far, tabulated after the entries.
    let cover = bitcast<f32>(mr_table[16u * MR_TILE * MR_TILE * MR_WORDS + mr.frame * MR_TILE * MR_TILE + place]);
    show = kept / (cover + MR_PRIOR / 16.0);
  }
  mr_sum[i] = kept;
  textureStore(mr_out, vec2<i32>(id.xy), show);
}

// Light that did not come from solved rays (per-filter layers): the raster's
// four-tap bilinear step, at every pixel.
@compute @workgroup_size(8, 8, 1)
fn expand(@builtin(global_invocation_id) id: vec3<u32>) {
  if (any(id.xy >= textureDimensions(mr_out))) { return; }
  let dims = vec2<i32>(textureDimensions(mr_mean));
  let u = (vec2f(id.xy) + 0.5) / f32(MR_GAP) - 0.5;
  let j0 = vec2<i32>(floor(u));
  let fr = u - floor(u);
  var sum = vec4f(0.0);
  for (var c = 0; c < 4; c++) {
    let off = vec2<i32>(c & 1, c >> 1);
    let w = select(1.0 - fr, fr, off == vec2<i32>(1));
    sum += w.x * w.y * textureLoad(mr_mean, clamp(j0 + off, vec2<i32>(0), dims - 1), 0);
  }
  textureStore(mr_out, vec2<i32>(id.xy), sum);
}
