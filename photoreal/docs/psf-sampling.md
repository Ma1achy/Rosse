# The telescope's spread, made by the rays

Should the telescope's point spread come from where rays are fired, instead of marching sharp and blurring afterwards?

**Answer: not from where they are fired. Partly from how they are put back together. And today neither is what limits the picture.**

- **B, rays aimed by the spread, loses clearly.** A ray serves one pixel instead of all the pixels under the spread. At today's one ray per 2 x 2 pixels its error is 2.7 to 6.6 times today's on one frame and 1.3 to 2.6 times held (Hubble and SDSS spreads).
- **C, one ray for all the pixels its spread covers, works in held views** and is no better than today on a single frame. It needs its own blur for dust while stars still need theirs.
- **H, a cheaper C with the split blur (F) in it, is the best form.** Each ray goes down with the stars' own small spot where it was fired; one finishing blur over dust, stars and galaxies does the rest. If every ray returned the true light, a held view would have 1.5 to 10 times less error than today at equal rays, or today's error with about half the rays inside the galaxy and a quarter outside.
- **With the renderer's own march almost none of that arrives.** Held, Hubble's spread: edge-on 9.1% to 7.9%; near the Sun 37.0% to 37.8%; disc 9.1% to 9.3%; face-on 29.2% to 28.8%. Step length and the 2 px dust filter make the error, and no blur removes it. Near the Sun the picture also shows more grain, because today's second blur was hiding it.
- **So nothing clearly wins as a new default.** H is in the renderer behind `?sharedSpread=1`, off by default. Fix the steps first; then it pays.
- **Moving camera: no gain.** One frame has too few rays to stand alone, so H shows today's tent there.
- **Ray saving by instrument:** only where the spread is several pixels wide, which means ground, infrared and submillimetre telescopes seen from outside. Inside a galaxy every telescope's spread is 0.0 to 0.5 of a pixel: nothing to save.

Labels: MEASURED (here; CPU unless stated), DERIVED, ABSTRACT (abstract or search summary only), PRIOR (memory). Nothing was timed on a graphics card. `cloud/matched-rays` studied solved ray positions for the same purpose; what is taken from it is marked MR. Its versions and code are separate from these.

## 1. How wide is the spread, in screen pixels?

MEASURED from the renderer's own kernels (`tools/psf-sampling/widths.ts`). Full width at half maximum of the optics alone, red / green / blue channel, on a 3024 x 1890 screen; halve it for 1512. "Whole galaxy" is the app's opening view (0.032" a pixel, galaxy at 104 Mpc); "closer" is the 60 degree bench view (0.0148"); "own pixel" is one detector pixel to one screen pixel.

| device | own pixel | whole galaxy | closer | saves rays outside? |
|---|--:|--:|--:|---|
| Hubble ACS | 1.6 / 0.9 / 0.8 | 2.5 / 1.5 / 1.2 | 5.5 / 3.2 / 2.5 | closer views only |
| Hubble WFC3 visible | 1.7 / 1.7 / 1.0 | 2.1 / 2.1 / 1.2 | 4.7 / 4.6 / 2.6 | closer views only |
| Hubble WFC3 infrared | 1.3 / 0.8 / 0.7 | 5.2 / 3.3 / 2.8 | 11 / 7.3 / 6.2 | yes, a little |
| JWST NIRCam | 3.7 / 2.2 / 1.2 | 3.6 / 2.1 / 1.2 | 7.8 / 4.6 / 2.5 | limited by blue |
| JWST NIRCam long | 2.4 / 1.9 / 1.5 | 4.7 / 3.8 / 2.9 | 10 / 8.2 / 6.4 | yes, a little |
| JWST NIRCam + MIRI | 8.6 / 3.7 / 2.2 | 8.3 / 3.6 / 2.1 | 18 / 7.8 / 4.6 | limited by blue |
| JWST MIRI | 6.3 / 3.5 / 2.4 | 21 / 12 / 8.3 | 47 / 26 / 18 | yes |
| Roman | 1.5 / 1.0 / 0.7 | 5.0 / 3.5 / 2.4 | 11 / 7.7 / 5.2 | yes, a little |
| Euclid VIS + NISP | 3.8 / 3.5 / 1.5 | 12 / 11 / 4.6 | 26 / 23 / 10 | yes |
| Gaia | 2.7 / 1.9 / 1.7 | 4.9 / 3.4 / 3.0 | 11 / 7.4 / 6.6 | yes, a little |
| SDSS | 3.2 / 3.3 / 3.5 | 40 / 41 / 43 | 86 to 94 | yes |
| Rubin | 3.2 / 3.3 / 3.5 | 20 / 21 / 22 | 43 to 47 | yes |
| DECam (Legacy; DES similar) | 3.0 / 3.5 / 4.1 | 25 / 29 / 34 | 54 to 73 | yes |
| Subaru HSC | 3.5 / 4.4 / 4.6 | 18 / 23 / 24 | 40 to 52 | yes |
| Pan-STARRS | 4.7 / 5.1 / 5.7 | 37 / 41 / 46 | 81 to 100 | yes |
| KiDS (VST) | 5.3 / 5.5 / 5.8 | 35 / 36 / 38 | 77 to 84 | yes |
| CFHT | 4.0 / 4.1 / 4.3 | 23 / 24 / 25 | 50 to 55 | yes |
| VISTA | 2.1 / 2.3 / 2.4 | 23 / 24 / 25 | 49 to 55 | yes |
| UKIRT | 1.3 | 16 / 16 / 17 | 34 to 36 | yes |
| 2MASS | 1.0 / 1.1 / 1.1 | 64 / 67 / 70 | 140 to 153 | yes |
| amateur camera | 2.4 / 2.5 / 2.6 | 73 / 74 / 77 | 158 to 168 | yes |
| GALEX | 3.5 / 3.5 / 2.7 | 160 / 160 / 125 | 273 to 349 | yes |
| Spitzer IRAC; MIPS 24 | 2.2 / 1.5 / 1.5; 2.3 | 84 / 57 / 58; 183 | 123 to 399 | yes |
| WISE | 2.2 / 2.2 / 2.0 | 189 / 186 / 173 | 378 to 412 | yes |
| Herschel PACS; SPIRE | 5.2 / 3.3 / 1.5; 5.9 / 3.9 / 2.8 | 147 to 517; 517 to 1095 | wider | yes |
| **Ideal** (automatic exposure, 2.4 m pupil) | - | 2.2 / 1.6 / 1.2 (face-on 1.5 / 1.1 / 0.8) | 4.7 / 3.4 / 2.5 | closer views only |
| **human eye** | 1.7 / 1.6 / 1.5 (29" pixel) | not a real use | - | no: never wide on its own screen |
| Alexa 65 | 0.2 | not a real use | - | no |

**From inside a galaxy** (near the Sun, 79" a pixel) all telescopes are 0.00 to 0.63 px wide; Ideal 0.1; Alexa 0.08; the eye 0.6. The pixel's own box decides the picture and the spread saves nothing.

**Film** has its own path (`film.wgsl:299` `spread`): Airy core, focus, spherical aberration and scatter in the emulsion as one Gaussian per colour, then a veil three times as wide holding 21% of the light, then halation. It never passes through `telescope.ts`. Its pixel is the film gate divided by the screen width, so zooming does not change it:

| film | wide open | f/8 |
|---|--:|--:|
| Canon AE-1, Portra 400 | 2.1 / 1.9 / 2.1 | 1.1 / 0.7 / 0.6 |
| Canon AE-1, CineStill 800T | 2.0 / 1.9 / 2.3 | 0.8 / 0.8 / 1.1 |
| Polaroid SX-70 | 0.9 / 0.9 / 0.9 | same |
| IMAX 500T, 250D, 50D, Double-X | 0.8 to 0.9 | 0.4 to 0.6 |

No film mode saves rays at crop 1. A crop of 2 or more makes the wide-open Canon worthwhile. The library's other film types were not run.

The channels share one ray, so **the sharpest channel sets the spacing**. JWST's composite has red 8 px wide and blue 2: no saving.

**How coarse may rays be?** A safe working rule is a block side of about a third of the sharpest FWHM: 2 px blocks to 6 px, 4 px to 12 px, 8 px to 24 px (DERIVED, not tuned). Tested spreads reach 6 px on the real scenes and 14 px on synthetic light. Dust depth for stars must stay at 2 px whatever the spread (section 4).

## 2. The maths

Light on the screen `L(x)`, spread `P` (sum 1), pixel box included once. The picture is `P * L` at the pixel centres. `rho` rays a pixel.

**Blur, then draw rays (B).** A pixel's `n` rays at places drawn from `P` give variance

    Var_B = (1/n) [ P * L^2 - (P * L)^2 ]

This is the whole variance of the light under the spread. Every other pixel starts again.

**Share rays (C).** Independent rays of density `rho` spread by `P`, divided by the weight that arrived:

    I = sum P(x - x_i) L_i / sum P(x - x_i)        Var_C ~ V / (rho Neff),   Neff = 1 / integral P^2

`Neff` is the number of pixels under the spread: 2.3 FWHM² for a Gaussian. At equal rays `Var_B / Var_C ~ Neff`: 41 / 16 / 11 pixels for Hubble red / green / blue at the opening view, 38 to 44 for SDSS at its own pixel (MEASURED on the kernels, unit test `test_noise_law`). Rays placed one per block do better still, since only light finer than the block is left as error.

**Dividing by the weight** keeps even light exactly even. Trusting the average number of rays instead costs 9.4% to 16.6% on dust in one frame and 1.4% to 1.9% held. The division bends brightness by under 0.4% held and 1.2% on hard edges in one frame. MEASURED.

**One ray, all bands.** With C a ray carries all three colours and each band spreads it with its own kernel: no loss. With B rays follow the luminance mean and bands need weights `P_b / P_mean`; their variance grows by `integral P_b^2 / P_mean`: 1.27 / 1.02 / 1.15 for Hubble, 1.46 / 1.04 / 1.38 for JWST, 1.00 for SDSS, with single weights up to 7.5.

**Splitting the blur (F).** `P = A * B`: `A` is what the rays and their rebuild already do. Gaussian variances subtract. For real spreads, `B >= 0` is found by Richardson-Lucy steps, never by an inverse, so noise is never raised. This is the rule Magain, Courbin and Sohy (1998) use for photographs: do not take out the whole spread, only down to a small one the pixels can carry.

What today does to dust before the full blur (DERIVED, checked in `test_today_blur_width`):

| light | extra blur today, px² an axis |
|---|--:|
| stars, cubic spline (`tile-radiative-raster.wgsl:81` `stellar_weight`) | 1/3 |
| dust, held: 2 px block (1/3) and bilinear step at whole pixels (3/4) | 1.08 |
| dust, moving or partly held: also the 3 x 3 tent (2) | 3.08 |

So yes: **marched light is blurred twice today and is softer than the stars**, more so in motion. Share of a point's light that lands in the wrong place, today and with the best `B` (MEASURED):

| FWHM of P | star spline | dust held | dust moving |
|--:|--:|--:|--:|
| 3 px | 6.6% to 0.1% | 18% to 7% | 38% to 25% |
| 2 px | 13% to 1.3% | 31% to 17% | 54% to 49% |
| 1 px | 29% to 8% | 55% to 51% | 75% to 74% |
| 0.5 px | 45% to 34% | 70% to 68% | 86% to 86% |

`B` can repair the star spline down to about 1.5 px. It cannot repair the dust's own blur below 3 px: that must come from the rebuild. Hence H.

**H** = rays put down with the star spline `A` where they were fired, divided by the weight, then `B = P / A` over everything.

## 3. Test

- Rays are the renderer's own march turned into C++ (`replay/`, from cloud/transport-split by way of MR). Scenes captured from the real renderer on software WebGPU: near the Sun, disc from inside, edge-on, face-on. Windows of 384 x 240 px in a 1280 x 800 frame.
- Truth: a ray every half pixel, half-pixel dust filter, a sixteenth of today's step, then the true spread and the pixel box.
- Spreads: the renderer's kernels at the scales of section 1, wings to 40 or 48 px.
- Error: rms difference over mean light, in %, all bands. Equal cost means equal rays when the step is equal.
- Two questions kept apart: **placement** (every ray returns the true light of its line) and **march** (the shipped steps).

### 3.1 Placement alone

Today's ray count. One frame (0.25 rays a pixel, what a moving camera shows) / held sixteen frames (4 rays a pixel). MEASURED.

| view, spread | A today | B | C | E | F | H |
|---|--:|--:|--:|--:|--:|--:|
| near the Sun, Hubble | 10.8 / 4.7 | 29.9 / 8.2 | 15.5 / 3.0 | 15.3 / 3.0 | 11.1 / 4.1 | **10.7 / 2.9** |
| near the Sun, SDSS own pixel | 8.8 / 2.8 | 30.9 / 6.7 | 11.1 / 1.9 | 11.1 / 1.9 | 10.1 / 2.4 | **8.7 / 1.8** |
| near the Sun, Ideal | 13.9 / 6.5 | 25.6 / 7.5 | 21.5 / 4.4 | 21.6 / 4.4 | 13.8 / 5.8 | **13.8 / 4.2** |
| disc, Hubble | 3.0 / 1.3 | 8.6 / 2.2 | 4.0 / 0.8 | 4.0 / 0.8 | 3.0 / 1.1 | **2.9 / 0.7** |
| edge-on, Hubble | 16.6 / 6.6 | 63.0 / 13.6 | 13.5 / 1.9 | **11.0** / 1.8 | 11.8 / 3.3 | 15.5 / **1.7** |
| edge-on, SDSS own pixel | 14.6 / 5.1 | 62.8 / 10.9 | 8.8 / 1.0 | 8.5 / 1.0 | **8.4** / 1.3 | 13.5 / **0.5** |
| edge-on, Ideal | 19.9 / 7.9 | 47.1 / 10.9 | 17.5 / 2.2 | **16.2** / 2.1 | 16.6 / 5.0 | 18.7 / **1.9** |
| face-on, Hubble | 18.4 / 12.6 | 49.7 / 16.8 | 18.2 / **5.4** | **18.0 / 5.4** | 18.2 / 11.3 | 18.2 / 5.8 |
| face-on, SDSS own pixel | 12.4 / 6.7 | 81.4 / 11.8 | **11.4 / 3.2** | **11.4 / 3.2** | 13.4 / 5.9 | 12.4 / 3.4 |

Curves of error against rays for all versions, 1/64 to 16 rays a pixel: `curves-*.png` on `cloud/psf-sampling-images`. Rays a pixel that H needs, held, to match today's 4: 1.8 to 2.2 inside the galaxy, 1.2 or fewer outside (DERIVED from the curves).

Why held views gain so much: today's running mean averages rays over the block and forgets where each fell. C and H remember.

Which version when:

- **B** beats today only below one ray per 16 to 64 pixels, edge-on or face-on, where everything is unusable.
- **E** equals C: it saves blur work, not rays. As built here, its coarse wing adds blur of its own, so at 1 to 16 rays a pixel under very wide spreads it stops improving.
- **F alone** helps edge-on single frames (16.6 to 11.8) and little else.
- **C on one frame** is noisier than today inside the galaxy: the tent averages nine rays, a narrow spread two or three.

### 3.2 With the renderer's own march

Hubble's spread at the opening view, held sixteen frames; rms % (brightness error). MEASURED.

| view | A, today | C | F | H | A, rays 4 px apart, step 1/4 | H, same |
|---|--:|--:|--:|--:|--:|--:|
| near the Sun | 37.0 (+13%) | 37.8 | 37.7 | 37.8 (+13%) | **19.6 (-2%)** | 20.4 (-2%) |
| disc from inside | 9.1 (+2%) | 9.3 | 9.3 | 9.3 (+2%) | **4.8 (0%)** | 5.2 (0%) |
| edge-on | 9.1 (0%) | 7.9 | 8.0 | **7.9 (0%)** | 21.4 (0%) | 8.2 (0%) |
| face-on | 29.2 (-4%) | 28.9 | 29.1 | **28.8 (-4%)** | 33.9 (-4%) | 31.9 (-5%) |

The last two columns cost about the same number of steps as the first four. Inside, trading rays for steps halves the error for any version; MR found the same independently and went further (8 px, 1/16 step). Outside that trade is wrong for today's rebuild, and nearly free for H edge-on.

**D, dust filtered to the blur** (4 px filter instead of 2, same nominal step): held, near the Sun 37.0 (A), edge-on 12.1 against 9.1, face-on 29.9 against 29.2. It saves 0 to 2% of the steps inside, 14% edge-on and 25% face-on (step length is set mostly by the dust layer, not the filter), and it blurs once more. **D does not pay** at these widths. MR reached the same at 4 and 8 px.

March steps a ray, counted: near the Sun 202 at a 2 px filter, 198 at 4 px, 783 at a quarter step; disc 268, 268, 1047; edge-on 209, 179, 781; face-on 56, 42, 218.

## 4. The awkward cases

- **Pixel area.** In the kernels already (`observe/psf.ts` `integratePixels`). Rays must not add it again: C uses the kernel with its box, H the spline and then `B`, whose target holds the box.
- **Spikes and wings.** Under H they stay in `B`, the FFT or pyramid pass that stars need anyway. No ray work. C would need rays from up to 40 px away for each pixel.
- **Seeing, film, halation.** Any fixed blur is just another `P`. Film: H's rebuild works, but the lens pass (`film.wgsl:506` `lens_x`) should take 1/3 px² out of its variance; not done, so film stays a third of a square pixel too soft, as today's stars are.
- **Spread that varies over the field.** The light's own place decides its width. Test with a width doubling from centre to corner (MEASURED): one kernel for the frame 9.1% error; each ray its own kernel 2.3%; five shared blurs mixed by place 2.4%. So C does it naturally and H does it with a few blurs. Even light must come out up to 1.5% uneven there; the division by weight hides that, so multiply it back.
- **Hard dust edges against bright light.** The extreme case of section 3: edge-on held 6.6% to 1.7% with true rays. No negative weights, so no dark rings.
- **Stars, clusters, galaxies.** They keep their exact places and the spline, and share `B`; bright stars drawn with the exact kernel (`telescope-pyramid.wgsl:588` `brightGather`) use the same spline, so they match. Resolved field sources use a Gaussian of up to 2 px sigma in the Ideal view for pointing jitter (`renderer.ts:1652`) that dust does not get: an existing mismatch, left alone.
- **Dust in front of stars.** Dim first, blur after. Dimming with an already blurred dust picture is 56% wrong in a test of 400 stars behind sharp lanes. But stars read dust from the ray grid, and that is worse: 76% from one frame, 67% held at 2 px, 85% at 4 px. **Fewer rays make stars behind dust worse, whatever is done for the light.** The dust depth must stay as fine as today, or be asked for at each star.
- **Zoomed in** (spread of many pixels): `P = A * B` is exact, rays can thin out. **Wide view** (spread under a pixel): `B` becomes a spike, nothing is sharpened, light stays as wide as the spline. H cannot be sharper than that: at 16 rays a pixel on a 0.7 to 1.2 px spread it is worse than today (20% against 13% on synthetic hard edges), better at today's count (26% against 87%).
- **Moving camera, reprojection.** Fetching a kept picture bilinearly adds `(1-a)/a f(1-f)` px² of blur (a: weight of the new frame, f: fraction of a pixel moved): 2.25 px² at a = 0.1, f = 0.5, more than the whole spread of Hubble. Keep the ray samples with their places, or take that blur out of `B`. In flight, depth differences defeat reuse whatever the kernel (MR). H keeps nothing in motion.
- **Stored pages.** Never bake the spread into a page: it changes with zoom, band and instrument (9% error when the view comes 1.5 times closer), and pages must be layered before blurring. A page's texel is another `A`; if `B` knows it, error at 2 px texels falls from 3.6% to 1.0%, at 4 px from 10.8% to 7.3% (synthetic dust).
- **Lensing.** The spread belongs to the telescope, so it acts on the screen after the light is bent. Rays bend, their screen places do not, so C, F and H need no change (1.4% error through a point lens, today 3.4%); blurring the sky before bending is wrong by 12%. Magnification changes the ray's footprint on the sky, which must set the dust filter (`sky-and-lensing/lens-model.wgsl:61`).
- **Separate layers with a blur each.** Blurs add, so it gives the same picture as one shared blur when the layers' own spots match. It costs a second full blur and 16 bytes a pixel (91 MB at 3024 x 1890). Only worth it if dust and stars must keep different spots.

## 5. With camera noise

Read from `cloud/noise-budget` (`docs/noise-budget.md`) as data. Its rule stops marching a tile once the march's error is a tenth of the camera's noise power at low frequency. How the two combine:

- **They act on different ends of the spectrum.** H changes sharpness and fine error; its spot passes low frequencies as the tent does. The budget's number `M = 4 s²` and the frames it asks for stay the same (DERIVED). H then lowers what the camera has to hide after that.
- **The spread cannot hide march noise for free.** After the blur the march's leftovers are soft blotches; photon noise is sharp and drawn after it. Its result: hide march error below the camera, never use it as grain. H does not change that.
- **They can run together.** H divides by a known weight for each frame count; a tile that stops at frame k keeps the divisor of frame k. The two branches have not been joined.
- **Where they help differs.** Budget: noisy cameras seen from outside, and the eye from inside. H: held outside views. Through a telescope near the Sun neither helps; shorter steps do.
- It also found held views near the Sun much too bright because later frames use a finer dust filter. This study's truth agrees on direction (+13% at the first frame's filter).

## 6. In the renderer

`?sharedSpread=1`, off by default. Rays, steps, march kernels and jitter are untouched.

| piece | where |
|---|---|
| rays put down with the spline, running sum, divide | `shared-spread.wgsl:45` `main` |
| first frame shows today's tent, second half of it | `shared-spread.wgsl:77` |
| light without kept rays (extra filter layers) | `shared-spread.wgsl:93` `expand` |
| spot, weight that has arrived, finishing kernel | `observe/shared-spread.ts:13` `starSpot`, `:33` `spreadCoverage`, `:61` `finishingKernel` |
| kernel swapped for `B` | `gpu/telescope-plan.ts:271`, `gpu/telescope.ts:377` |
| buffers, passes, publishing | `dust-volume.ts:543` `createSpread`, `:569` `publishSpread`, `:592` `ensureHalf`, `:1050` `encode` |
| readers | `tile-radiative-raster.wgsl:33` `dv_setup`, `scene-tiles.wgsl:48`, `telescope-bright.wgsl:143` `dvTauAt` |

- **Order:** march, tent (as today), **rebuild**, raster with stars dimmed at their own places, one blur with `B`, detector. One pass more per marched frame, none when the view holds.
- **Work per pixel and marched frame** (counts): 9 rays, two texture reads each after the first frame; 27 uniform reads and 9 blue-noise turns for their places; 9 spline products and exponentials; one sum read and written; one table read; one texture write. The FFT or pyramid is unchanged. The finishing kernel is 60 steps on at most 51 x 51 on the CPU, with the plan, off the main thread in live zooms.
- **Memory at 3024 x 1890** (DERIVED): sum 91 MB, light 91 MB, weights 1 MB. 184 MB more is a lot; half floats would halve it. Not done.
- **Portable:** two storage buffers, three textures and three uniforms; no optional features.

**Checked.** Software WebGPU, near the Sun, 256 x 256: the shader's light against `check_gpu.py`, median difference 2.1% after 3 frames and 1.3% after 16, ratio of means 0.997; the replay itself carries about that much. Without the parameter, light and displayed picture are byte for byte those of the base branch after 3 and 16 frames. Type check passes, and the full unit suite (1147 passed, 3 skipped). The browser suite was not run.

**How many frames before H is ahead** (near the Sun, placement only, Hubble; today / H): 1 frame 10.8 / 10.7, 2: 9.1 / 8.0, 3: 8.8 / 9.0, 4: 8.6 / 7.5, 8: 8.3 / 4.6, 16: 4.7 / 2.9.

## 7. Published work

- Shirley et al. 2011, [local reconstruction for stochastic rendering](https://research.nvidia.com/publication/2011-02_local-image-reconstruction-algorithm-stochastic-rendering): samples spread over neighbours with a width equal to their own blur; usable at 16 samples a pixel. The idea of C, for lens and motion blur. ABSTRACT.
- Soler et al. 2009, [Fourier Depth of Field](https://www.doi.org/10.1145/1516522.1516529): bandwidth of blurred regions predicted, fewer pixels computed there, rebuilt by splatting. ABSTRACT.
- Ernst, Stamminger and Greiner 2006, [Filter Importance Sampling](https://search.isc.ac/inventory/49/3232379.htm): draw samples from the pixel filter, which is B. It removes the noise of filter weights; for a filter many pixels wide it gives up sharing. ABSTRACT; the last remark is DERIVED here.
- Rowe et al. 2015, [GalSim](https://arxiv.org/pdf/1407.7676): astronomy's image simulator offers both Fourier drawing and photon shooting. Shooting carries shot noise, and cannot deconvolve. ABSTRACT.
- Magain, Courbin and Sohy 1998, [Deconvolution with correct sampling](https://arxiv.org/abs/astro-ph/9704059): split the spread and leave a narrow part the pixels can hold. ABSTRACT.
- Heitz and Belcour 2019 and Chizhov et al. 2022, on error shaped for a later blur: through cloud/noise-budget. SECONDHAND.

Papers could not be opened: the cloud session's network refused the sites, so all of these rest on search summaries.

## 8. What to do next

1. Inside a galaxy: fewer rays and shorter steps. That is where half the error is, with or without this. MR has it behind `?matchedRays=8`.
2. Finer dust filter outside. Face-on, 29% remains whatever the rebuild.
3. Then H, or MR's G, as the rebuild. They are the same idea; G solves the ray places and weights ahead (0.17 to 0.66 MB of tables), H needs no table and has the better first frame. **Keep one, not both.**
4. Only then thin out rays by the sharpest channel's width, for ground and infrared telescopes from outside. Keep dust depth for stars at today's spacing.

## 9. Weakest points

- No timing. Equal rays or steps are not equal milliseconds.
- One galaxy model, four views, small windows, one random seed for the captured scenes. No live moving-camera or lensed run in the renderer; those are synthetic.
- `march` answers come from one ray per half pixel, each with one fixed step phase. Truth steps are a sixteenth of today's, not converged further; MR put a 1/32 step within 1.3% near the Sun.
- Very wide spreads (above about 14 px) were not run, so the savings for SDSS and the infrared at the opening view are DERIVED.
- Off the lattice: kernels sit on a quarter-pixel grid, worth about 0.02 px² of extra blur, in truth and versions alike.

## 10. Running it

    cd photoreal/tools/psf-sampling && export PS_DATA=/some/empty/dir
    python3 -m unittest test_psf                         # known limits, 15 s; needs numpy, scipy, pillow, matplotlib
    node replay/capture.mjs $PS_DATA/scene sun edge disc face      # software WebGPU, 4 to 10 minutes a view
    replay/build.sh                                      # the march in C++; needs clang++
    (cd ../.. && npx vite-node tools/psf-sampling/kernels.ts $PS_DATA/kernels; npx vite-node tools/psf-sampling/widths.ts $PS_DATA/widths.json)
    for k in march quarter blurred blurquarter true; do python3 scene.py $k sun edge disc face; done    # about 2 hours on 4 cores
    python3 real.py place sun hst,sdss; python3 real.py march sun hst; python3 extras.py; python3 early.py sun
    python3 sheets.py out sun hst 2 16; python3 plots.py out
    SCRIPT=gpu.js QUERY='?sharedSpread=1' node replay/capture.mjs $PS_DATA/gpu sun; python3 check_gpu.py sun $PS_DATA/gpu 3
