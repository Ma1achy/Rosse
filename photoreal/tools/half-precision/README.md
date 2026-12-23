# 16-bit floats in the volume march

What drops to 16 bits, what must not, and how both were measured (2026-12-23).
Everything here is an error measurement on a CPU driver. **Nothing here is a
timing**: whether it is faster on an M3 Pro is still to be measured there.

## What ships

`dust-field.wgsl` names a working type, `Half`, inside one marked block. As
written it is `f32`, so every shader is valid on any device.
`src/photometric/half-precision.ts` rewrites that block to `f16` when the march
module is built on a device with `shader-f16`. There is one shader source.
Compare the two on the same machine with `?f16=0`, which forces 32 bits.

The device asks for `shader-f16` only if the adapter offers it. The reduced
device used after a failure asks for no features and gets 32 bits.

Operations that become 16-bit, per noise octave (up to 16 a sample):

- the offset in the lattice cell, the quintic fade, the eight corner offsets,
  gradient signs and sums, and the seven interpolations;
- the octave weight, the weighted sum and the unresolved variance.

Per band of four octaves (up to 4 a sample): sigma's square root, the lookup
coordinate's square root, `exp2` and the running product of the density
multiplier. Per sample: the `exp2` of each vertical profile (three sech², two
exponentials, one Gaussian) and the sech² quotient.

Still 32-bit in those functions: rotation, scaling and phase of the position,
`floor`, the cell and its hash, texture coordinates, all heights and densities.

Two rewrites were needed. Both cost no extra operations and also apply in 32 bits:

- **The fade is written about the cell centre.** The usual `f(6f - 15) + 10`
  subtracts numbers near 10. In 16 bits the noise error is 1.4e-3 rms and
  1.4e-2 at most that way, against 2.5e-4 and 1.9e-3 now (262,144 points).
- **Exponentials are `exp2` of a value scaled in 32 bits.** A 16-bit `exp` on
  the test driver scales by a log2(e) rounded to 16 bits. That made every
  density read low by 0.1% and profiles read high by an amount growing with
  distance. With `exp2` the profile bias is gone and mean density is within
  0.034%. I expect other drivers to do the same (inferred).

A profile is the square of a 16-bit root, squared in 32 bits, so its tail runs
to 4e-9 of the peak. A 16-bit value alone stops at 6e-5 where a driver flushes
subnormals.

## Every value in the hot loop

Ranges are the largest and smallest non-zero over the `i60` and `sun` captures
unless marked. "Half" means the 16-bit type.

| Value | Range | Needs | Decision |
|---|---|---|---|
| Ray origin, direction, sample point, `t` | to about 17 units, steps to 3e-11 | exact | f32 |
| Noise position | to about 2e6 cells (from the code) | exact cell | f32 |
| Cell address, hash | u32, wraps | exact | u32 |
| Offset in cell, fade, corner offsets | 0 to 1, -1 to 1 | 1e-3 | **Half** |
| Gradient sums, noise | -2 to 2; measured 0.95 | 1e-3 | **Half** |
| Footprint width of an octave | no upper limit | 1e-3 below 0.5 | f32, bounded at 1, then **Half** |
| Octave weight, amplitude | 0 to 1, up to 3.3 | 1e-3 | **Half** |
| Unresolved variance | 0 to 13.7 | cancels near 0 | **Half**, from s(2 - s) not 1 - w² |
| Density multiplier | 2e-7 to 651 (product of the table's extremes) | 1% a step | **Half** |
| Profile shapes | 0 to 1, tails to 1e-9 | 0.5% | **Half** root, f32 square |
| Layer heights, distances to a sheet | from 1e-9 | relative | f32 |
| Density a world unit | 1.5e-22 to 3.1e4 | relative | f32: tails underflow |
| Step length | 2.9e-11 to 0.175 | relative | f32 |
| Optical depth of a step | 1e-23 to 70 | relative | f32: small steps vanish |
| Running optical depth | to 71 | sums up to 1024 steps | f32 |
| Transmittance | 1 to 1e-3 in the clearest band, lower in others | drifts as a product | f32 |
| Light of a step | 2e-15 to 4.2e3 | 1e18 range | f32 |
| Accumulated light | output to 2.8e6 | over the 65504 limit | f32 |
| Gas map coordinates, radius, angle | 0 to 1 over 512 texels | 1/256 texel | f32 |
| Smooth starlight | visible without dust to hide steps | no steps | f32, see below |

## Measured error

Production march kernels on captured scenes, one frame unless stated, 16-bit build against
32-bit build. Levels are 8-bit display values without any smoothing.

| View (half-resolution texels) | Rays | Tiles, by kernel | p99 | Max | Over 1 level | 8x8 mean | Total light | Total column |
|---|---|---|---|---|---|---|---|---|
| `sun`: inside, toward the centre (384 x 240) | 92,160 | all `ks_prim` | 0.40 | 1.68 | 0.016% | 0.095 | -0.009% | +0.008% |
| `sun` at 3024 x 1890, whole frame (1512 x 945) | 1,428,840 | all `ks_prim` | 0.41 | 6.51 | 0.020% | 0.254 | -0.010% | +0.003% |
| the same, 16 frames averaged, 32 rows | 48,384 | all `ks_prim` | 0.15 | 0.55 | 0 | 0.058 | -0.031% | +0.001% |
| `i60`: outside, inclined (240 x 150) | 36,000 | 701 `ks_dense1`, 424 `ks_prim` | 0.017 | 0.12 | 0 | 0.004 | -0.001% | +0.005% |
| `edge`: outside, edge-on (384 x 240) | 92,160 | 1829 `ks_light`, 914 `ks_dense1`, 137 `ks_prim` | 0.003 | 0.03 | 0 | 0.002 | -0.001% | +0.000% |
| `antennae`: two galaxies (384 x 240) | 92,160 | 2106 `ks_denseN`, 774 `ks_prim` | 0.007 | 0.03 | 0 | 0.003 | +0.001% | -0.003% |

- *8x8 mean* is the largest error left after averaging 8 x 8 texels. Grain
  averages away there; a band or an offset would stay.
- The 32-bit fallback against the shader before this change: relative light
  error at most 4.3e-6 (`i60`).
- In the native frame 290 rays differ by more than 1 level and 14 by more than
  2. Of those 14, 11 are single texels in dark clouds at the march's cut, where
  neighbouring rays already differ by several optical depths. The app averages
  16 frames, which brings the worst down to 0.55.
- Levels depend on the exposure; relative light does not. From the Sun, rays
  with at least a tenth of the median light differ by p99.9 2.0% and at most
  5.8%, with a mean of -0.007%: grain behind dense clouds, not an offset. Rays
  darker than a few thousandths of the median can differ by several times.
  They lie past the march's cut. In the other views the largest is 0.23%.
- The largest errors in optical depth from the Sun (up to 4.6) are 3 rays of
  49,152 at an optical depth of 8 or more. They straddle the march's own cut at
  0.1% transmittance: one build stops there and extends the column as a screen,
  the other goes on.
- Flushing 16-bit subnormals to zero, which WGSL allows, gave the same scores
  in `i60` and `sun`.

Long synthetic rays (`rays.ts`; 4 views, 147,456 rays each, up to 477 steps):
max 0.77 level, no ray over 1 level, total column within 0.04%, total light
within 0.013%.

### Tried in 16 bits and not shipped

From the Sun, 49,152 rays, on top of what ships:

| Running value in 16 bits | Total light | Over 1 level | Largest 8x8 mean | |
|---|---|---|---|---|
| (as shipped) | -0.010% | 0.014% | 0.09 | |
| Transmittance, multiplied step by step | -0.24% | 0.10% | 0.48 | biased: a thin step rounds to exactly 1 |
| Light | -0.32% | 0.75% | 0.46 | biased: small additions are lost |
| Optical depth | -0.009% | 0.033% | 0.10 | total column -1.1%: stars behind the dust brighten |
| Exponentials of smooth starlight | -0.011% | 0.014% | 0.10 | no visible error here |

The last row could ship on error alone in this view. It is left out because
each `exp2` would be wrapped in two conversions inside 32-bit code, its
argument can pass 16 near a galaxy's centre where a half overflows, and that
light has no grain to hide a step. Worth a timing before more work.

## Smaller buffers and textures

Bytes at 3024 x 1890. **None of these is changed here.** Errors are the worst of
the `sun`, `edge` and `antennae` captures.

| Resource | Now | Packed | Saved | Error |
|---|---|---|---|---|
| Depth planes, 2 pairs `rgba32float` | 91.4 MB | `rgba16float` | 45.7 MB | star transmittance p99.9 3.9e-4, max 2.8e-3 |
| Tile scratch, 24 crossing depths | 74.7 MB (cap) | two to a word | 36.9 MB | as the depth planes (inferred) |
| tau and light, 1 pair `rgba32float` | 45.7 MB | `rgba16float` | 22.9 MB | **overflows in 77% of rays from the Sun**; needs a shared exposure scale, then 4.9e-4 except in light 1e-7 of the median or fainter |
| Star map, 1024², 4 layers, `rgba16float` | 44.7 MB | two systems a texel | 22.4 MB | none: `.zw` are always zero |
| Emission depth `rgba32float` | 22.9 MB | `rg16float` + weight | 11.4 MB | depth 2e-3 units; the weight reaches 1.8e6 and needs the same scale |
| Light froxel `rgba16float` (small captures) | 1.5 MB | - | - | `.w` unused; `rg11b10ufloat` has 6-bit mantissas and would band |
| Dust bricks, noise table | 9.0, 0.03 MB | - | - | already `r16float` |
| Tree nodes, 64 bytes | 4.2 MB | 48 bytes | 1 MB | exact for the cell; bounds must round outwards (inferred) |

The star map is the safest next step: no error, 22 MB, two shaders. The depth
planes are the largest. `rgba16float` is a storage format everywhere, and the
readers use `textureLoad`. `rg16float` storage is not in core WebGPU.

## Run it

Needs Linux with Mesa's lavapipe (a CPU Vulkan driver with real 16-bit
arithmetic) and Dawn's Node binding, kept out of the app's dependencies:

```sh
apt-get install mesa-vulkan-drivers && npm install --prefix /tmp/dawn webgpu
export WEBGPU_NODE=/tmp/dawn VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
b() { npx esbuild tools/half-precision/$1.ts --bundle --platform=node --format=esm --outfile=/tmp/dawn/$1.mjs; }
b rays && node /tmp/dawn/rays.mjs
b replay && PLANES=1 VARIANTS=ftz,trans16 node /tmp/dawn/replay.mjs <dump dir> sun <out dir>
python3 tools/half-precision/score.py <out dir> sun
python3 tools/half-precision/pack.py <dump dir> <out dir> sun
```

lavapipe's 16-bit multiply, add and subtract matched numpy `float16` bit for
bit on 262,144 inputs, and a separate numpy version of the noise gave the same error.

A dump is what `tools/transport-split/dump.js` on `cloud/transport-split`
writes. The dumps are not in git. These were captured in headless Chromium on
SwiftShader, at the sizes above. That capture skipped the march, raster and
telescope passes, whose output the replay does not read.
