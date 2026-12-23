// #import ./noise-budget.wgsl

// First frame after a change of the dust march: a 3 x 3 tent over the
// half-resolution march texels. Each texel sampled its segments and its
// 2 x 2 pixel block at its own point of the frame's Halton point rotated by
// blue noise (dust-volume-jitter.wgsl dv_jitter), so the tent averages
// neighbouring strata of the converged mean. Later frames
// add to the running mean unfiltered; until it holds all of them the raster
// sees the mean through this tent too (DustVolume.encodeUnits), then the
// mean itself. Tau and emission are plain means; the depths are
// column-weighted, as the raster blends texels.

//
// With a noise budget (budget.share.x > 0) the tent works only where the
// march's error would show through the camera's own noise. The error of a
// texel is measured on the texels themselves: the mean square of a Laplacian,
// blind to a smooth image, over blocks of 8 x 4. A block within the budget
// keeps its unfiltered texels and marks its tiles settled, so later frames
// leave them alone (prep_scan, dust-volume.ts).

@group(0) @binding(0) var in_a: texture_2d<f32>;
@group(0) @binding(1) var in_b: texture_2d<f32>;
@group(0) @binding(2) var in_t: texture_2d<f32>;
@group(0) @binding(3) var out_a: texture_storage_2d<rgba32float, write>;
@group(0) @binding(4) var out_b: texture_storage_2d<rgba32float, write>;
@group(0) @binding(5) var out_t: texture_storage_2d<rgba32float, write>;

@group(0) @binding(6) var<uniform> budget: NoiseBudget;
@group(0) @binding(7) var<uniform> camera: CameraOpticsUniform;
@group(0) @binding(8) var<storage, read> exposure: array<f32>;
// Per half march tile (8 x 2 texels), row by row: 1 once it needs no more frames.
// Cleared before a view's first two frames.
@group(0) @binding(9) var<storage, read_write> settled: array<u32>;

const BLOCK_ROWS: u32 = 4u;
var<workgroup> block_error: array<vec3f, 64>;
var<workgroup> block_flux: array<vec4f, 64>;

// Error variance of one texel from its 3 x 3 neighbourhood: weights 1, -2, 4
// remove any plane, and their squares sum to 36.
fn texel_error(c: vec2<i32>, dims: vec2<i32>) -> vec3f {
  var s = vec3f(0.0);
  for (var j = -1; j <= 1; j++) {
    for (var i = -1; i <= 1; i++) {
      let w = f32((2 - 3 * abs(i)) * (2 - 3 * abs(j)));
      s += w * textureLoad(in_t, clamp(c + vec2<i32>(i, j), vec2<i32>(0), dims - 1), 0).yzw;
    }
  }
  return s * s / 36.0;
}

// The block's march noise power over the camera's.
fn block_ratio(row: u32) -> f32 {
  var error = vec3f(0.0);
  var flux = vec4f(0.0);
  for (var i = 0u; i < 8u * BLOCK_ROWS; i++) {
    error += block_error[8u * BLOCK_ROWS * row + i];
    flux += block_flux[8u * BLOCK_ROWS * row + i];
  }
  let n = max(flux.w, 1.0);
  let mean = flux.xyz / n;
  var noise = budget.film.xyz * mean * mean;
  if (budget.share.y < 0.5) { noise = detector_power(mean, camera, exposure[0], exposure[1], exposure[4]); }
  return budget_ratio(error / n, noise);
}

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) gid: vec3<u32>, @builtin(local_invocation_index) li: u32) {
  let dims = vec2<i32>(textureDimensions(in_t));
  let c = vec2<i32>(gid.xy);
  let inside = c.x < dims.x && c.y < dims.y;
  // Weight of the tent: one without a budget.
  var soften = 1.0;
  if (budget.share.x > 0.0) {
    block_error[li] = vec3f(0.0);
    block_flux[li] = vec4f(0.0);
    if (inside) {
      block_error[li] = texel_error(c, dims);
      block_flux[li] = vec4f(textureLoad(in_t, c, 0).yzw, 1.0);
    }
    workgroupBarrier();
    let ratio = block_ratio(li / (8u * BLOCK_ROWS));
    soften = smoothstep(0.5 * budget.share.x, budget.share.x, ratio);
    if (inside && li % 16u == 0u && ratio <= budget.share.x) {
      settled[(gid.y / 2u) * ((u32(dims.x) + 15u) / 16u * 2u) + gid.x / 8u] = 1u;
    }
  }
  if (!inside) { return; }
  var t = vec4<f32>(0.0);
  var ka = vec4<f32>(0.0);
  var kb = vec4<f32>(0.0);
  var wsum = 0.0;
  var mass = 0.0;
  for (var j = -1; j <= 1; j++) {
    for (var i = -1; i <= 1; i++) {
      let q = clamp(c + vec2<i32>(i, j), vec2<i32>(0), dims - 1);
      let w = f32(2 - abs(i)) * f32(2 - abs(j));
      let tt = textureLoad(in_t, q, 0);
      t += w * tt;
      wsum += w;
      let m = w * tt.x;
      mass += m;
      ka += m * textureLoad(in_a, q, 0);
      kb += m * textureLoad(in_b, q, 0);
    }
  }
  let inv = 1.0 / max(mass, 1e-30);
  var a = select(textureLoad(in_a, c, 0), ka * inv, mass > 0.0);
  var b = select(textureLoad(in_b, c, 0), kb * inv, mass > 0.0);
  t /= wsum;
  if (soften < 1.0) {
    a = mix(textureLoad(in_a, c, 0), a, soften);
    b = mix(textureLoad(in_b, c, 0), b, soften);
    t = mix(textureLoad(in_t, c, 0), t, soften);
  }
  textureStore(out_a, c, a);
  textureStore(out_b, c, b);
  textureStore(out_t, c, t);
}
