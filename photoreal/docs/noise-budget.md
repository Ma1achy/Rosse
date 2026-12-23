# Noise budget: hiding the march's error under the camera's own noise

The question: the renderer marches dust with noisy rays, removes that noise, blurs with the telescope, then adds sensor or film noise back. Could the march's noise serve as part of the camera's?

**Answer.** Hide it, do not reuse it.

- *Hide it: yes.* Where the camera's own noise is much louder than the march's, one frame needs no filter, no averaging and no history. This is now an optional parameter, `noiseBudget` (off by default).
- *Reuse it as grain ("camera minus march"): no.* The total can be made right, but the look cannot: the error survives the telescope as soft blotches of one colour, and photon noise is sharp and coloured.
- *Inside the galaxy through a telescope: no help at all.* One screen pixel there collects light from millions of detector pixels, so the camera is practically noise-free and the march is far louder.

Labels: MEASURED (this study, CPU replay of the shipped shaders), DERIVED, ABSTRACT (abstract or listing read only). Operation counts are not timings; nothing here was timed on a graphics card.

@@RESULTS@@

## 1. What the code does

| stage | where |
|---|---|
| march, one ray per 2 x 2 pixels, step and pixel offset by blue noise | `dust-volume-march.wgsl` `ks_*`; `dust-volume-jitter.wgsl` |
| first frame: 3 x 3 tent; a still view then averages 16 frames (none reused while moving) | `dust-volume-spatial.wgsl`; `dust-volume.ts` `DV_ACC_FRAMES`, `encodeUnits` |
| bilinear to full resolution, point stars added behind their own dust | `tile-radiative-raster.wgsl` `dv_setup`, `raster_tile` |
| telescope blur of the whole scene | `telescope.wgsl`, `telescope-pyramid.wgsl` |
| detector: photons, sky, dark, read noise, ADC, stack | `sky-and-lensing/detector.wgsl` `expose` |
| film: scatter, curve, grain in density, scanner | `film.wgsl` `develop`, `grain_field`, `scan` |
| display | `sky-and-lensing/display.wgsl`, `press.wgsl` |

The order in the brief is right, with three details that matter:

1. **The detector takes the march's error for signal.** `expose` draws photons about whatever mean it is given, so the errors add: total variance = camera + march. Nothing is counted twice today, but nothing is saved either.
2. **The Ideal and tracked-cinema displays damp camera noise but not the march's.** `display_exposure` shrinks `observed - expected` on faint light, and the march's error is inside `expected`. Budgets for those two must use the noise that stays visible, not the electrons.
3. **The press look uses the optical image as its "noise-free guide"** for local contrast (`press_output`), so march error also enters there.

There is no history while the camera moves, so there is no ghosting today to cure. What a budget removes is the tent's softness in motion and the change of picture after the camera stops.

## 2. The rule

Compare noise *power at low spatial frequency*, flux² per render pixel, not variance per pixel. It does not depend on either pixel grid, and it is the strictest place: the telescope has not yet reduced the march's error there.

For mean flux `f`, electrons per flux in one read `k`, sky and dark `b`, read noise `r`, gain `g`, well `w`, `N` reads, and a detector pixel `p` render pixels wide:

    camera power  C = p² [min(k f + b, w) + r² + g²/12] / (N k²)
    march power   M = 4 s²          s² = error variance of one texel (2 x 2 pixels)
    budget ratio  R = M / C, worst band;   within budget when R <= share

- **Poisson, dark, read noise, ADC**: the bracket. Ideal and photon-counting detectors have no `r`, `g`, `w`.
- **Stacking**: `N` reads divide everything in the bracket. Sixteen press exposures leave a sixteenth of the room.
- **Film**: grain sits in density, so divide it by the slope of the curve: `σ(ln H) = ln 10 · σ_D / γ`, and `C = f² σ²(ln H) / negatives averaged`.
- **Stars and other light that is not marched** need nothing. The camera's noise is never altered, so they always carry all of it.
- **March louder than camera**: the texel keeps today's tent and averaging. Nothing is subtracted, so nothing can go negative.
- A share of 0.1 adds at most 5% to the noise (√1.1), DERIVED.

`s²` comes from the frame itself: the mean square of a Laplacian (weights 1, -2, 4) over 8 x 4 texels. It cannot see a smooth image, so it reads noise and not brightness gradients. Against the true error from eight frames it was typically within 10%, and too high where the image has real texel-scale detail, which only costs extra frames. MEASURED.

## 3. Why the march's noise cannot be the grain

`swap.py`: one frame's true error, scaled to a chosen share of the camera's variance, plus the missing part. The error's variance and colour covariance are given *exactly*, which a renderer would not have. The camera alone is 1, 1, 1, 0. Near the Sun, Ideal camera, MEASURED:

| march share | method | variance | low frequency | high frequency | colour correlation |
|--:|---|--:|--:|--:|--:|
| 0.1 | leave the camera alone | 1.10 | 1.40 | 1.00 | +0.09 |
| 0.1 | missing variance, per band | 1.00 | 1.30 | 0.90 | +0.10 |
| 0.3 | leave the camera alone | 1.30 | 2.15 | 1.01 | +0.23 |
| 0.3 | missing variance, per band | 1.00 | 1.85 | 0.71 | +0.30 |
| 0.3 | missing colour covariance | 1.00 | 1.85 | 0.70 | -0.00 |
| 0.6 | missing variance, per band | 1.00 | 2.72 | 0.42 | +0.60 |
| 0.9 | missing variance, per band | 1.00 | 3.63 | 0.12 | +0.90 |

At 0.1 the correction is worth 5% of noise level and is not visible. At 0.3 and above, where it would save rays, the noise is blotchy and grey. The colour can be repaired up to about 0.3; beyond that the correlated error alone exceeds what the camera has in its brightest combination (1.26 instead of 1.00 at 0.6). The spectrum cannot be repaired by adding noise at all: **the excess is at low frequency, and added noise can only add.**

This is a property of blur, not of our jitter. After a point spread the error has no power above the telescope's cut-off, and photon noise is drawn after it and is flat. So the only useful shape for the march's error is one the blur *removes*.

## 4. Shaping, and rays per blur area

Shape the error so that the blur cancels it: blue noise. That is the published direction too. [Heitz and Belcour 2019](https://belcour.github.io/blog/research/publication/2019/06/18/animation-bluenoise.html) permute seeds between frames to spread error as blue noise (ABSTRACT); [Chizhov et al. 2022](https://arxiv.org/abs/2012.02344) minimise the error after a viewing kernel (ABSTRACT). Here the kernel is not a model of the eye but the telescope, which we know.

The shipped jitter already does this. `shaping.py`, error of one frame after a Gaussian blur, against the same march with shuffled (white) offsets. "Worth" is how many independent rays the same error would take. MEASURED:

| view | blur FWHM, px | rays under the blur | error, blue | error, white | blue is worth, rays |
|---|--:|--:|--:|--:|--:|
| near the Sun | 2 | 2 | 6.5% | 17% | 79 |
| | 4 | 9 | 3.7% | 14% | 250 |
| | 8 | 36 | 1.5% | 8.7% | 1,500 |
| | 16 | 145 | 0.71% | 4.7% | 6,600 |
| disc from inside | 8 | 36 | 0.36% | 2.5% | 2,200 |
| face-on | 8 | 36 | 0.86% | 1.3% | 90 |
| | 16 | 145 | 0.46% | 0.74% | 310 |

(All include the tent. Near the Sun one ray alone is 58% off, face-on 8%.)

Inside the disc the blue-noise mask is worth 40 times its rays at 8 pixels of blur, because the error there is mostly the step offset, which varies smoothly from ray to ray. Face-on it is worth only 2.5 times, because the error comes from which small bright spot a ray happens to hit. Shaping it further would gain little: the remaining face-on error needs those spots drawn as points.

**Rays per blur area needed.** From section 2, for a share `β`, white error in the worst case: rays per blur area = `(blur area) · s² / (β C)`. A wide blur does not lower the number of rays per *blur area*; it lowers the number per pixel. The table in section 7 gives the ratio at one ray per 2 x 2 pixels: `R / 0.1` is the number of frames, and where it is below 1 the same factor could come off the rays. The limit is then detail: a ray grid coarser than about half the blur's FWHM would show, so only wide blurs (SDSS, GALEX, WISE, Spitzer 24 µm, Herschel from outside) could march at a quarter resolution or less. That is not built.

## 5. Limits

**Brightness error is not noise.** `bias.py`, mean of many frames against a step sixteen times finer, six blocks from faint to bright, green, MEASURED:

| view | first frame | averaged frames | step x 2 | step / 2 | step / 4 |
|---|--:|--:|--:|--:|--:|
| near the Sun, mean size over blocks | 12% | **33%** | 15% | 11% | 7% |
| near the Sun, worst block | +29% | **+88%** | +37% | +17% | +10% |
| disc from inside, mean size over blocks | 3% | 10% | 8% | 2.5% | 2.3% |
| disc from inside, worst block | -5% | +29% | -23% | -4% | +5% |
| face-on, mean size over blocks | 0.5% | 0.5% | 3% | 0.3% | 0.2% |

The first frame confirms the known 26-29% in hard patches near the Sun. More rays do not touch this error, and no budget may count it as grain. The references march without the shader's limit of 1024 steps (`DV_MAX_STEPS`): with it, fine-step rays are cut short, come out too dark, and make the error look several times larger. Two consequences:

- **The picture brightens when the camera stops.** Averaged frames use a finer field filter (0.03 of a step) than the first frame (0.12), and the finer one is further from the truth: 33% against 12% near the Sun. This happens today, without any budget.
- With a budget, tiles that stop early would sit next to tiles that go on. So a budget uses the first frame's filter for all sixteen. That also makes the still picture less wrong.

**Heavy tails.** Face-on, about 1% of texels carry nearly all of the variance: a ray that hits an unresolved cluster or H II spot returns up to 700 times the local mean. These are flashes, not grain, and no variance rule may average them away. They are left out of the march noise in the tables and counted in `over` and `rare` of `table.py`. The Laplacian does see them, so their tiles go on marching.

**Colour.** March error is nearly the same in all bands; photon noise is independent. This is why the rule takes the worst band and why section 3 fails.

**Still, moving, frozen, live.** The jitter is a function of the texel and of the frame number since the view last changed, so a frozen exposure always shows the same march error, as one photograph must. In motion the offsets are fixed to the screen. Under a budget that pattern lies below the camera's noise; over it, the tent stays. A live feed needs only a new detector seed, never a new march.

**Faint stretches.** The rule works in flux before the display. A stretch raises both noises alike, so their ratio holds at any stretch, except in the Ideal and tracked-cinema displays, which `shown_share` handles.

**Noise-free looks.** Long stacks raise `N`, `C` falls and tiles go back to full averaging on their own. Readbacks, snapshots and blended filter layers ignore the budget.

## 6. In the shaders

One pipeline, one parameter: `obs.noiseBudget` (share, 0 = off, 0.1 suggested).

| piece | where |
|---|---|
| camera noise power, visible share, ratio | `noise-budget.wgsl` `detector_power`, `shown_share`, `budget_ratio` |
| texel error, block ratio, tent only over budget, settled tiles | `dust-volume-spatial.wgsl` `texel_error`, `block_ratio`, `main` |
| settled tiles leave the march queues | `dust-volume.ts` `KS_PREP_WGSL` `tile_class`; `ks_classify` passes the band row |
| parameter, one field filter, clear, re-judge, carry the mean | `dust-volume.ts` `setNoiseBudget`, `encodeUnits` |
| film grain as exposure variance | `film/parameters.ts` `grainExposureVariance`; `renderer.ts` `filmGrain` |

- **Passes**: none added while moving. The tent pass does the test. In a still view, one more tent pass before the second frame, because the first was judged by the previous view's exposure.
- **Memory**: two buffers of 8 bytes per 16 x 2 tile: 180 KB at 1512 x 944, 0.7 MB at 3024 x 1890. No texture.
- **Work per half-resolution texel, first frame**: 10 more texel loads (9 of them the tent's own neighbours), about 40 additions, and one camera evaluation per lane. Per later frame: one read of two words per tile, and three plane copies (48 bytes a texel).
- **Saved**: every march kernel of every settled tile, and the tent's blur.
- **Not covered**: noise in the dust depth that dims point stars. It is not measured by the rule; it is included in the trial pictures.

Off is today's path: same tent, same frames, same filter (tested).

@@TRIAL@@

@@TABLES@@

## 9. Running it

Linux, no graphics card: `cloud-render.md` applies.

    export NB_DIR=/some/empty/dir
    sh build.sh                      # CPU march, meter, detector and display from the shaders' own text
    sh start.sh 1512 944             # one headless renderer, kept open
    node capture-all.mjs; sh chain.sh
    python3 table.py t.json sun_d0 ... ; npx vite-node films.ts films.json; python3 film.py films.json f.json; python3 report.py t.json f.json
    python3 shaping.py sun_d3 ... ; python3 bias.py sun_d3 ... ; python3 swap.py sun_d3
    python3 proto.py march face_d0 out; python3 proto.py planes face_d0 out 0.1; node draw.mjs face d0 today-moving,new-moving,...; python3 metrics.py face_d0 ...

Mode tags are positions in the device picker's list (`modes.json`).
