# Noise budget: hiding the march's error under the camera's own noise

The question: the renderer marches dust with noisy rays, removes that noise, blurs with the telescope, then adds sensor or film noise back. Could the march's noise serve as part of the camera's?

**Answer.** Hide it, do not reuse it.

- *Hide it: yes.* Where the camera's own noise is much louder than the march's, one frame needs no filter, no averaging and no history. This is now an optional parameter, `noiseBudget` (off by default).
- *Reuse it as grain ("camera minus march"): no.* The total can be made right, but the look cannot: the error survives the telescope as soft blotches of one colour, and photon noise is sharp and coloured.
- *Inside the galaxy through a telescope: no help at all.* One screen pixel there collects light from millions of detector pixels, so the camera is practically noise-free and the march is far louder.

Labels: MEASURED (this study, CPU replay of the shipped shaders), DERIVED, ABSTRACT (abstract or listing read only). Operation counts are not timings; nothing here was timed on a graphics card.

**What it saves, still views, at a 10% share:** Human eye from inside 1.1 marches a tile instead of 16, SDSS edge-on 1.3, Hubble face-on 4.4, with noise level, spectrum, distribution and colour unchanged. **Moving views gain almost nothing**: they already use one frame and no history.

**Found on the way, unrelated to the budget:** near the Sun the still picture is further from the truth in brightness than the moving one (33% against 12%). See section 5.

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
- With a budget, a tile that stops early keeps the first frame's brightness while its neighbour goes on to the second's. Where tiles stop the camera's noise is louder than either: in the eye trial the difference has an rms of 0.02 camera sigma. Using the first frame's filter for every frame was tried, to rule out seams, and rejected: it erased real dust detail near the Sun that today's still picture shows.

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
| parameter, clear, re-judge, carry the mean | `dust-volume.ts` `setNoiseBudget`, `encodeUnits` |
| film grain as exposure variance | `film/parameters.ts` `grainExposureVariance`; `renderer.ts` `filmGrain` |

- **Passes**: none added while moving. The tent pass does the test. In a still view, one more tent pass before the second frame, because the first was judged by the previous view's exposure.
- **Memory**: two buffers of 8 bytes per 16 x 2 tile: 180 KB at 1512 x 944, 0.7 MB at 3024 x 1890. No texture.
- **Work per half-resolution texel, first frame**: 10 more texel loads (9 of them the tent's own neighbours), about 40 additions, and one camera evaluation per lane. Per later frame: one read of two words per tile, and three plane copies (48 bytes a texel).
- **Saved**: every march kernel of every settled tile, and the tent's blur.
- **Not covered**: noise in the dust depth that dims point stars. It is not measured by the rule; it is included in the trial pictures.

Off is today's path: same tent, same frames (tested). On, a tile that goes on marching is still exactly today's.

## 7. Trial

`proto.py` marches real captured views with the shipped kernels and applies the budget exactly as the shaders do. The pictures then go through the renderer's own detector and display shaders. Against the real renderer on the same optical image, the CPU meter agrees to six digits and the finished picture, noise included, to a median of 0.14 display levels (99% within 0.5). "Truth" for noise is the converged march at the same step plus fresh camera noise. Share 0.1, MEASURED:

| view | picture | marches per tile | noise level | power, low to high frequency | colour correlation |
|---|---|--:|--:|---|--:|
| face-on, Hubble ACS | truth + camera | | 1.000 | 1.00 1.00 1.00 1.00 | 0.06 |
| | today, moving | 1 | 1.009 | 1.22 1.07 1.03 1.01 | 0.22 |
| | **budget, moving** | 1 | 1.008 | 1.21 1.07 1.03 1.01 | 0.22 |
| | today, still | 16 | 1.002 | 1.03 1.02 1.01 1.00 | 0.08 |
| | **budget, still** | **4.4** | 1.003 | 1.02 1.03 1.01 1.00 | 0.08 |
| edge-on, SDSS | today, still | 16 | 1.001 | 1.00 0.99 1.00 1.00 | 0.06 |
| | **budget, still** | **1.27** | 1.003 | 1.01 1.00 1.00 1.00 | 0.06 |
| disc from inside, human eye | today, still | 16 | 1.000 | 1.02 1.01 1.00 1.00 | 0.00 |
| | **budget, still** | **1.09** | 1.000 | 1.01 1.00 1.00 1.00 | 0.00 |
| near the Sun, Portra 400, one negative | **budget, still** | **16** | | as today: grain does not cover the march | |

- **Still views: clearly good.** The picture is indistinguishable from today's for 1.1 to 4.4 marches a tile instead of 16. Kurtosis and the count beyond 4 sigma also match.
- **Moving views: about the same as today.** One frame was already all there was. The tent's softness goes in quiet areas, but the visible defect, bright knots that flicker from frame to frame, is a sampling miss that no budget can hide. Those tiles are over budget and stay as they are.
- **By eye**: at 8 x contrast the budgeted still picture differs from the converged one only at a few knots and faintly along arm edges. No tile pattern shows.

**The rule is strict.** Leftover error after the telescope, face-on Hubble, still view, in units of the camera's sigma (`share.py`):

| share | marches per tile | 90% of pixels under | 99% under | pixels over 1 sigma |
|--:|--:|--:|--:|--:|
| 0.1 | 4.4 | 0.04 | 0.16 | 0.20% |
| 0.3 | 3.7 | 0.05 | 0.21 | 0.20% |
| 1 | 3.0 | 0.07 | 0.31 | 0.21% |
| 3 | 2.4 | 0.09 | 0.47 | 0.27% |

It assumes white error, while the jitter's is blue. From outside, a share of 1 would still be invisible; 0.1 is the safe value for all views.

The renderer itself was run with the budget on software WebGPU (256 x 160 march, face-on Hubble): no errors, 72% of half tiles settled after the first frame and 79% after sixteen, total light equal to the unbudgeted run within 1 part in 100,000, and every tile that went on marching bit-identical to today's.


## 8. Every mode

1512 x 944, each scene framed as the app frames it. Medians over six blocks from faint to bright. "Electrons" and both noises are per detector pixel over the whole stack (per render pixel where four or more detector pixels fit across one); levels are 8-bit display levels. March noise is one frame through today's tent, after the telescope. "Budget ratio" is section 2's `R` without the tent, worst band; "frames" is `R / 0.1`, between 1 and 16, for the median block. Real frames mix tiles: Hubble face-on has a median near 0.5 here and took 4.4 marches in the trial.

- **wins**: `R` up to 0.1, one frame is enough. **partly**: up to 1.6, some tiles stop early. **cannot help**: the march is louder.

| view | wins | partly | cannot help |
|---|--:|--:|--:|
| near the Sun | 1 | 0 | 71 |
| disc from inside | 1 | 0 | 71 |
| face-on | 34 | 29 | 8 |
| edge-on | 34 | 23 | 14 |

- **From inside, only the human eye wins.** One render pixel there holds up to ten million telescope pixels, so the camera's noise is a hundredth of a level or less. Pointing a telescope at its own fine pixel scale does not rescue it: near the Sun a Hubble pixel then holds about 900 electrons, 3% noise, against 58% for one ray (DERIVED).
- **From outside, ground surveys win outright.** Seeing spreads the march's error over many pixels and the sky is bright.
- **Space telescopes from outside win in faint tiles and lose in bright ones.** Press stacks have less room, as they should.
- **Ideal and Cinematic never win**: their displays damp their own faint noise, so there is nothing to hide behind.
- **Films** (141, last table): edge-on, 75 cover even one raw frame of a whole Auto stack. Face-on, one negative covers a tented frame for 66 in total variance, but for none at blotch scale, where grain is weak. From inside, none covers a raw frame.
- Alexa 65 shows the galaxy at under a pixel from outside, so those rows are empty.

**inside, near the Sun**

| mode | detector pixel, render px | blur FWHM, px | electrons | camera noise, e⁻ | march noise after blur, e⁻ | camera, levels | march, levels | budget ratio | frames of 16 | verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|
| Hubble ACS | 0.00031 | 0.89 | 9.1e9 | 9.3e4 | 1.1e8 | 0.00 | 2.28 | 7.2e8 | 16 | cannot help |
| SDSS | 0.0025 | 0.89 | 1.2e9 | 3.3e4 | 1.2e7 | 0.01 | 2.43 | 3.0e7 | 16 | cannot help |
| JWST NIRCam | 0.00019 | 0.89 | 3.2e10 | 1.8e5 | 2.0e8 | 0.00 | 0.49 | 4.2e8 | 16 | cannot help |
| Ideal space camera | 1 | 0.89 | 1.0e4 | 99 | 618 | 0.36 | 2.77 | 1.3e4 | 16 | cannot help |
| Cinematic | 1 | 0.89 | 6.5e5 | 793 | 4.0e4 | 0.05 | 1.63 | 8.3e5 | 16 | cannot help |
| Hubble press | 0.00031 | 0.89 | 2.4e10 | 1.6e5 | 6.9e8 | 0.00 | 3.24 | 7.3e9 | 16 | cannot help |
| JWST press (NIRCam) | 0.00019 | 0.89 | 1.3e11 | 3.7e5 | 8.0e8 | 0.00 | 0.49 | 1.7e9 | 16 | cannot help |
| JWST press (NIRCam+MIRI) | 0.00019 | 0.89 | 5.3e11 | 6.4e5 | 1.5e9 | 0.00 | 0.68 | 1.6e10 | 16 | cannot help |
| Euclid ERO | 0.00063 | 0.89 | 9.3e9 | 9.7e4 | 8.8e7 | 0.00 | 1.05 | 7.9e8 | 16 | cannot help |
| Roman press | 0.00069 | 0.89 | 2.0e10 | 1.4e5 | 2.2e8 | 0.00 | 0.88 | 2.2e9 | 16 | cannot help |
| IMAX digital (Alexa 65) | 0.3 | 0.89 | 1455 | 259 | 20 | 1.25 | 2.76 | 1879 | 16 | cannot help |
| JWST stars + PAHs | 0.00019 | 0.89 | 1.3e11 | 3.2e5 | 3.7e8 | 0.00 | 0.67 | 4.0e9 | 16 | cannot help |
| Roman Fornax A RGB | 0.00069 | 0.89 | 7.5e9 | 8.6e4 | 8.2e7 | 0.00 | 0.70 | 8.2e8 | 16 | cannot help |
| PHANGS-inspired JWST | 0.00019 | 0.89 | 2.1e11 | 4.3e5 | 3.7e8 | 0.01 | 0.81 | 3.7e9 | 16 | cannot help |
| JWST mid infrared | 0.00069 | 0.89 | 1.0e12 | 8.7e5 | 1.9e7 | 0.02 | 0.17 | 8.8e5 | 16 | cannot help |
| GALEX ultraviolet | 0.0094 | 0.89 | 5.7e5 | 723 | 1.5e4 | 0.14 | 2.53 | 2.0e5 | 16 | cannot help |
| Euclid early release | 0.00063 | 0.89 | 4.4e9 | 6.6e4 | 4.1e7 | 0.00 | 0.77 | 3.9e8 | 16 | cannot help |
| Roman wide field | 0.00069 | 0.89 | 5.2e9 | 7.4e4 | 4.3e7 | 0.00 | 0.71 | 2.7e8 | 16 | cannot help |
| Roman + JWST | 0.00019 | 0.89 | 3.7e10 | 1.9e5 | 3.4e8 | 0.00 | 0.63 | 2.8e9 | 16 | cannot help |
| DESI Legacy grz | 0.0017 | 0.89 | 5.5e9 | 6.5e4 | 2.6e7 | 0.00 | 2.04 | 1.3e8 | 16 | cannot help |
| DES gri | 0.0017 | 0.89 | 9.1e9 | 8.6e4 | 8.9e7 | 0.00 | 2.27 | 3.0e8 | 16 | cannot help |
| Pan-STARRS gri | 0.0016 | 0.89 | 6.0e8 | 2.9e4 | 6.7e6 | 0.01 | 2.42 | 1.4e7 | 16 | cannot help |
| Subaru HSC gri | 0.0011 | 0.89 | 4.0e10 | 1.9e5 | 7.3e8 | 0.00 | 2.60 | 5.1e9 | 16 | cannot help |
| KiDS gri | 0.0013 | 0.89 | 1.6e10 | 1.2e5 | 2.2e8 | 0.00 | 2.57 | 1.3e9 | 16 | cannot help |
| CFHT gri | 0.0012 | 0.89 | 2.8e9 | 5.3e4 | 4.4e7 | 0.01 | 2.54 | 2.8e8 | 16 | cannot help |
| Rubin LSST gri | 0.0013 | 0.89 | 5.4e9 | 7.1e4 | 6.9e7 | 0.00 | 2.42 | 2.1e8 | 16 | cannot help |
| SDSS gri | 0.0025 | 0.89 | 1.2e9 | 3.3e4 | 1.2e7 | 0.01 | 2.41 | 3.0e7 | 16 | cannot help |
| Euclid H Y VIS | 0.00063 | 0.89 | 4.4e9 | 6.6e4 | 4.1e7 | 0.00 | 0.63 | 3.9e8 | 16 | cannot help |
| Hubble ACS BVI | 0.00031 | 0.89 | 8.9e9 | 9.1e4 | 2.6e8 | 0.00 | 2.69 | 2.9e9 | 16 | cannot help |
| PHANGS-inspired Hubble | 0.00025 | 0.89 | 3.9e9 | 6.1e4 | 1.1e8 | 0.00 | 2.80 | 1.3e9 | 16 | cannot help |
| Hubble WFC3 infrared | 0.00082 | 0.89 | 1.2e10 | 1.1e5 | 2.4e8 | 0.00 | 1.29 | 1.6e9 | 16 | cannot help |
| JWST NIRCam short | 0.00019 | 0.89 | 3.8e10 | 2.1e5 | 2.8e8 | 0.00 | 0.56 | 8.1e8 | 16 | cannot help |
| JWST NIRCam long | 0.0004 | 0.89 | 3.3e10 | 1.8e5 | 6.4e7 | 0.00 | 0.14 | 1.2e8 | 16 | cannot help |
| JWST NIRCam combined | 0.00019 | 0.89 | 4.1e10 | 2.1e5 | 5.4e8 | 0.00 | 0.80 | 3.6e9 | 16 | cannot help |
| PHANGS MIRI | 0.00069 | 0.89 | 1.1e12 | 8.9e5 | 1.7e7 | 0.01 | 0.18 | 3.7e5 | 16 | cannot help |
| Roman three bands | 0.00069 | 0.89 | 6.3e9 | 7.9e4 | 1.9e8 | 0.00 | 1.44 | 1.4e9 | 16 | cannot help |
| Spitzer IRAC | 0.0077 | 0.89 | 5.5e8 | 2.0e4 | 1.9e5 | 0.02 | 0.12 | 3.3e5 | 16 | cannot help |
| WISE | 0.017 | 0.89 | 3.0e8 | 1.3e4 | 3.9e4 | 0.05 | 0.12 | 7.6e4 | 16 | cannot help |
| GALEX atlas | 0.0094 | 0.89 | 5.7e5 | 723 | 1.5e4 | 0.14 | 2.46 | 2.0e5 | 16 | cannot help |
| 2MASS | 0.013 | 0.89 | 1.3e9 | 3.5e4 | 1.9e5 | 0.09 | 0.47 | 3.8e4 | 16 | cannot help |
| VISTA | 0.0021 | 0.89 | 1.7e11 | 3.5e5 | 2.4e7 | 0.01 | 0.65 | 8.9e6 | 16 | cannot help |
| Gaia | 0.00037 | 0.89 | 2.0e7 | 4733 | 4.4e5 | 0.03 | 2.51 | 2.4e6 | 16 | cannot help |
| Herschel | 0.02 | 0.89 | 2.4e11 | 4.7e5 | 3.1e8 | 0.00 | 0.16 | 2.2e8 | 16 | cannot help |
| Pan-STARRS cutout | 0.0016 | 0.89 | 9.1e8 | 3.4e4 | 3.2e6 | 0.02 | 1.61 | 9.5e6 | 16 | cannot help |
| WISE four bands | 0.017 | 0.89 | 6.8e8 | 2.3e4 | 1.5e5 | 0.20 | 0.40 | 8.1e5 | 16 | cannot help |
| Survey view · SDSS optical | 0.0025 | 0.89 | 1.2e9 | 3.3e4 | 1.2e7 | 0.01 | 2.43 | 3.0e7 | 16 | cannot help |
| Survey view · DESI Legacy grz | 0.0017 | 0.89 | 5.5e9 | 6.5e4 | 2.6e7 | 0.00 | 2.04 | 1.3e8 | 16 | cannot help |
| Survey view · Hubble ACS + Hα | 0.00031 | 0.89 | 9.1e9 | 9.3e4 | 1.1e8 | 0.00 | 2.28 | 7.2e8 | 16 | cannot help |
| Survey view · PHANGS-inspired JWST | 0.00019 | 0.89 | 2.1e11 | 4.3e5 | 3.7e8 | 0.01 | 0.81 | 3.7e9 | 16 | cannot help |
| Survey view · Euclid early release | 0.00063 | 0.89 | 4.4e9 | 6.6e4 | 4.1e7 | 0.00 | 0.77 | 3.9e8 | 16 | cannot help |
| Survey view · Roman wide field | 0.00069 | 0.89 | 5.2e9 | 7.4e4 | 4.3e7 | 0.00 | 0.71 | 2.7e8 | 16 | cannot help |
| Survey view · GALEX ultraviolet | 0.0094 | 0.89 | 5.7e5 | 723 | 1.5e4 | 0.14 | 2.53 | 2.0e5 | 16 | cannot help |
| Ideal | 1 | 0.89 | 1.9e4 | 124 | 1026 | 0.30 | 2.11 | 1.7e4 | 16 | cannot help |
| JWST MIRI | 0.00069 | 0.89 | 1.0e12 | 8.7e5 | 1.9e7 | 0.02 | 0.17 | 8.8e5 | 16 | cannot help |
| Roman WFI | 0.00069 | 0.89 | 5.2e9 | 7.4e4 | 4.3e7 | 0.00 | 0.71 | 2.7e8 | 16 | cannot help |
| Euclid VIS | 0.00063 | 0.89 | 4.4e9 | 6.6e4 | 4.1e7 | 0.00 | 0.77 | 3.9e8 | 16 | cannot help |
| GALEX | 0.0094 | 0.89 | 5.7e5 | 723 | 1.5e4 | 0.14 | 2.53 | 2.0e5 | 16 | cannot help |
| DECam | 0.0017 | 0.89 | 5.5e9 | 6.5e4 | 2.6e7 | 0.00 | 2.04 | 1.3e8 | 16 | cannot help |
| Newtonian | 0.0061 | 0.89 | 3.8e8 | 2.0e4 | 3.6e6 | 0.02 | 2.39 | 1.1e7 | 16 | cannot help |
| Human eye | 0.18 | 1 | 24 | 11 | 0.0062 | 5.04 | 0.00 | 0.00042 | 1 | wins |
| Pan-STARRS | 0.0016 | 0.89 | 6.0e8 | 2.9e4 | 6.7e6 | 0.01 | 2.42 | 1.4e7 | 16 | cannot help |
| Subaru HSC | 0.0011 | 0.89 | 4.0e10 | 1.9e5 | 7.3e8 | 0.00 | 2.60 | 5.1e9 | 16 | cannot help |
| VST OmegaCAM | 0.0013 | 0.89 | 1.6e10 | 1.2e5 | 2.2e8 | 0.00 | 2.57 | 1.3e9 | 16 | cannot help |
| CFHT MegaCam | 0.0012 | 0.89 | 2.8e9 | 5.3e4 | 4.4e7 | 0.01 | 2.54 | 2.8e8 | 16 | cannot help |
| Rubin LSST | 0.0013 | 0.89 | 5.4e9 | 7.1e4 | 6.9e7 | 0.00 | 2.42 | 2.1e8 | 16 | cannot help |
| UKIRT | 0.0025 | 0.89 | 2.4e11 | 4.6e5 | 7.6e7 | 0.01 | 0.61 | 3.2e7 | 16 | cannot help |
| Hubble WFC3 UVIS | 0.00025 | 0.89 | 3.9e9 | 6.1e4 | 1.1e8 | 0.00 | 2.80 | 1.3e9 | 16 | cannot help |
| Hubble WFC3 IR | 0.00082 | 0.89 | 1.2e10 | 1.1e5 | 2.4e8 | 0.00 | 1.29 | 1.6e9 | 16 | cannot help |
| Euclid NISP | 0.0019 | 0.89 | 1.3e9 | 3.5e4 | 5.2e7 | 0.00 | 1.30 | 2.7e8 | 16 | cannot help |
| Spitzer MIPS | 0.016 | 0.89 | 3.5e10 | 1.9e5 | 5.4e5 | 0.09 | 0.27 | 3855 | 16 | cannot help |
| Herschel PACS | 0.02 | 0.89 | 2.4e11 | 4.7e5 | 3.1e8 | 0.00 | 0.16 | 2.2e8 | 16 | cannot help |
| Herschel SPIRE | 0.038 | 0.89 | 6.6e10 | 2.5e5 | 1.3e8 | 0.00 | 0.07 | 1.8e8 | 16 | cannot help |

**disc from inside**

| mode | detector pixel, render px | blur FWHM, px | electrons | camera noise, e⁻ | march noise after blur, e⁻ | camera, levels | march, levels | budget ratio | frames of 16 | verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|
| Hubble ACS | 0.00031 | 0.89 | 3.8e10 | 1.9e5 | 4.8e8 | 0.00 | 0.88 | 4.3e9 | 16 | cannot help |
| SDSS | 0.0025 | 0.89 | 3.3e9 | 5.6e4 | 3.2e7 | 0.00 | 0.87 | 2.0e8 | 16 | cannot help |
| JWST NIRCam | 0.00019 | 0.89 | 1.7e11 | 4.0e5 | 1.6e9 | 0.00 | 0.59 | 5.2e9 | 16 | cannot help |
| Ideal space camera | 1 | 0.89 | 2.7e4 | 160 | 918 | 0.23 | 0.95 | 6997 | 16 | cannot help |
| Cinematic | 1 | 0.89 | 1.7e6 | 1282 | 5.9e4 | 0.03 | 0.79 | 4.5e5 | 16 | cannot help |
| Hubble press | 0.00031 | 0.89 | 1.0e11 | 3.1e5 | 1.2e9 | 0.00 | 1.04 | 1.1e10 | 16 | cannot help |
| JWST press (NIRCam) | 0.00019 | 0.89 | 6.9e11 | 8.1e5 | 6.5e9 | 0.00 | 0.56 | 2.1e10 | 16 | cannot help |
| JWST press (NIRCam+MIRI) | 0.00019 | 0.89 | 9.9e11 | 9.6e5 | 3.8e9 | 0.00 | 0.17 | 8.0e9 | 16 | cannot help |
| Euclid ERO | 0.00063 | 0.89 | 5.9e10 | 2.4e5 | 6.1e8 | 0.00 | 0.73 | 3.9e9 | 16 | cannot help |
| Roman press | 0.00069 | 0.89 | 8.6e10 | 2.9e5 | 9.4e8 | 0.00 | 0.71 | 4.2e9 | 16 | cannot help |
| IMAX digital (Alexa 65) | 0.3 | 0.89 | 5603 | 267 | 74 | 1.33 | 0.74 | 450 | 16 | cannot help |
| JWST stars + PAHs | 0.00019 | 0.89 | 2.5e11 | 4.8e5 | 9.4e8 | 0.00 | 0.17 | 2.0e9 | 16 | cannot help |
| Roman Fornax A RGB | 0.00069 | 0.89 | 3.2e10 | 1.8e5 | 3.5e8 | 0.00 | 0.58 | 1.6e9 | 16 | cannot help |
| PHANGS-inspired JWST | 0.00019 | 0.89 | 3.2e11 | 5.6e5 | 8.4e8 | 0.00 | 0.20 | 1.6e9 | 16 | cannot help |
| JWST mid infrared | 0.00069 | 0.89 | 1.1e12 | 9.1e5 | 5.0e7 | 0.00 | 0.19 | 5.9e6 | 16 | cannot help |
| GALEX ultraviolet | 0.0094 | 0.89 | 2.1e6 | 1367 | 8.1e4 | 0.06 | 2.46 | 1.1e6 | 16 | cannot help |
| Euclid early release | 0.00063 | 0.89 | 2.8e10 | 1.6e5 | 2.9e8 | 0.00 | 0.52 | 1.8e9 | 16 | cannot help |
| Roman wide field | 0.00069 | 0.89 | 3.1e10 | 1.7e5 | 3.0e8 | 0.00 | 0.75 | 1.5e9 | 16 | cannot help |
| Roman + JWST | 0.00019 | 0.89 | 1.7e11 | 4.0e5 | 1.7e9 | 0.00 | 0.61 | 6.4e9 | 16 | cannot help |
| DESI Legacy grz | 0.0017 | 0.89 | 1.1e10 | 1.0e5 | 8.8e7 | 0.00 | 0.78 | 2.5e8 | 16 | cannot help |
| DES gri | 0.0017 | 0.89 | 2.8e10 | 1.5e5 | 4.3e8 | 0.00 | 1.16 | 4.5e9 | 16 | cannot help |
| Pan-STARRS gri | 0.0016 | 0.89 | 1.8e9 | 4.5e4 | 1.8e7 | 0.00 | 0.92 | 1.1e8 | 16 | cannot help |
| Subaru HSC gri | 0.0011 | 0.89 | 1.2e11 | 3.4e5 | 2.0e9 | 0.00 | 1.22 | 1.8e10 | 16 | cannot help |
| KiDS gri | 0.0013 | 0.89 | 4.1e10 | 1.9e5 | 5.9e8 | 0.00 | 1.19 | 4.8e9 | 16 | cannot help |
| CFHT gri | 0.0012 | 0.89 | 7.6e9 | 8.7e4 | 1.1e8 | 0.00 | 1.16 | 1.0e9 | 16 | cannot help |
| Rubin LSST gri | 0.0013 | 0.89 | 1.8e10 | 1.3e5 | 1.9e8 | 0.00 | 0.93 | 1.2e9 | 16 | cannot help |
| SDSS gri | 0.0025 | 0.89 | 3.3e9 | 5.6e4 | 3.2e7 | 0.00 | 0.96 | 2.0e8 | 16 | cannot help |
| Euclid H Y VIS | 0.00063 | 0.89 | 2.8e10 | 1.6e5 | 2.9e8 | 0.00 | 0.43 | 1.8e9 | 16 | cannot help |
| Hubble ACS BVI | 0.00031 | 0.89 | 3.8e10 | 1.8e5 | 4.4e8 | 0.00 | 1.01 | 4.3e9 | 16 | cannot help |
| PHANGS-inspired Hubble | 0.00025 | 0.89 | 1.6e10 | 1.2e5 | 2.8e8 | 0.00 | 0.84 | 2.2e9 | 16 | cannot help |
| Hubble WFC3 infrared | 0.00082 | 0.89 | 6.6e10 | 2.6e5 | 8.7e8 | 0.00 | 0.35 | 2.7e9 | 16 | cannot help |
| JWST NIRCam short | 0.00019 | 0.89 | 2.0e11 | 4.5e5 | 2.4e9 | 0.00 | 0.90 | 8.4e9 | 16 | cannot help |
| JWST NIRCam long | 0.0004 | 0.89 | 1.8e11 | 4.2e5 | 3.3e8 | 0.00 | 0.11 | 3.9e8 | 16 | cannot help |
| JWST NIRCam combined | 0.00019 | 0.89 | 2.1e11 | 4.6e5 | 1.7e9 | 0.00 | 0.34 | 8.1e9 | 16 | cannot help |
| PHANGS MIRI | 0.00069 | 0.89 | 1.1e12 | 9.1e5 | 7.4e7 | 0.00 | 0.19 | 7.5e6 | 16 | cannot help |
| Roman three bands | 0.00069 | 0.89 | 3.6e10 | 1.9e5 | 3.3e8 | 0.00 | 0.45 | 1.5e9 | 16 | cannot help |
| Spitzer IRAC | 0.0077 | 0.89 | 8.4e8 | 2.8e4 | 7.7e5 | 0.01 | 0.10 | 5.4e5 | 16 | cannot help |
| WISE | 0.017 | 0.89 | 3.5e8 | 1.6e4 | 1.6e5 | 0.02 | 0.13 | 1.3e5 | 16 | cannot help |
| GALEX atlas | 0.0094 | 0.89 | 2.1e6 | 1367 | 8.1e4 | 0.06 | 2.13 | 1.1e6 | 16 | cannot help |
| 2MASS | 0.013 | 0.89 | 1.4e9 | 3.7e4 | 1.3e6 | 0.02 | 0.57 | 1.1e6 | 16 | cannot help |
| VISTA | 0.0021 | 0.89 | 1.9e11 | 3.7e5 | 9.2e7 | 0.00 | 0.31 | 6.8e7 | 16 | cannot help |
| Gaia | 0.00037 | 0.89 | 9.9e7 | 9879 | 1.2e6 | 0.01 | 0.84 | 1.1e7 | 16 | cannot help |
| Herschel | 0.02 | 0.89 | 4.6e11 | 6.6e5 | 5.0e9 | 0.00 | 1.02 | 4.0e10 | 16 | cannot help |
| Pan-STARRS cutout | 0.0016 | 0.89 | 1.8e9 | 4.5e4 | 2.9e7 | 0.00 | 1.06 | 1.5e8 | 16 | cannot help |
| WISE four bands | 0.017 | 0.89 | 7.5e8 | 2.6e4 | 1.6e5 | 0.05 | 0.18 | 1.2e5 | 16 | cannot help |
| Survey view · SDSS optical | 0.0025 | 0.89 | 3.3e9 | 5.6e4 | 3.2e7 | 0.00 | 0.87 | 2.0e8 | 16 | cannot help |
| Survey view · DESI Legacy grz | 0.0017 | 0.89 | 1.1e10 | 1.0e5 | 8.8e7 | 0.00 | 0.78 | 2.5e8 | 16 | cannot help |
| Survey view · Hubble ACS + Hα | 0.00031 | 0.89 | 3.8e10 | 1.9e5 | 4.8e8 | 0.00 | 0.88 | 4.3e9 | 16 | cannot help |
| Survey view · PHANGS-inspired JWST | 0.00019 | 0.89 | 3.2e11 | 5.6e5 | 8.4e8 | 0.00 | 0.20 | 1.6e9 | 16 | cannot help |
| Survey view · Euclid early release | 0.00063 | 0.89 | 2.8e10 | 1.6e5 | 2.9e8 | 0.00 | 0.52 | 1.8e9 | 16 | cannot help |
| Survey view · Roman wide field | 0.00069 | 0.89 | 3.1e10 | 1.7e5 | 3.0e8 | 0.00 | 0.75 | 1.5e9 | 16 | cannot help |
| Survey view · GALEX ultraviolet | 0.0094 | 0.89 | 2.1e6 | 1367 | 8.1e4 | 0.06 | 2.46 | 1.1e6 | 16 | cannot help |
| Ideal | 1 | 0.89 | 2.6e4 | 153 | 338 | 0.23 | 0.80 | 3246 | 16 | cannot help |
| JWST MIRI | 0.00069 | 0.89 | 1.1e12 | 9.1e5 | 5.0e7 | 0.00 | 0.19 | 5.9e6 | 16 | cannot help |
| Roman WFI | 0.00069 | 0.89 | 3.1e10 | 1.7e5 | 3.0e8 | 0.00 | 0.75 | 1.5e9 | 16 | cannot help |
| Euclid VIS | 0.00063 | 0.89 | 2.8e10 | 1.6e5 | 2.9e8 | 0.00 | 0.52 | 1.8e9 | 16 | cannot help |
| GALEX | 0.0094 | 0.89 | 2.1e6 | 1367 | 8.1e4 | 0.06 | 2.46 | 1.1e6 | 16 | cannot help |
| DECam | 0.0017 | 0.89 | 1.1e10 | 1.0e5 | 8.8e7 | 0.00 | 0.78 | 2.5e8 | 16 | cannot help |
| Newtonian | 0.0061 | 0.89 | 1.0e9 | 3.2e4 | 9.8e6 | 0.00 | 0.81 | 6.5e7 | 16 | cannot help |
| Human eye | 0.18 | 1 | 26 | 11 | 0.042 | 5.82 | 0.00 | 0.015 | 1 | wins |
| Pan-STARRS | 0.0016 | 0.89 | 1.8e9 | 4.5e4 | 1.8e7 | 0.00 | 0.92 | 1.1e8 | 16 | cannot help |
| Subaru HSC | 0.0011 | 0.89 | 1.2e11 | 3.4e5 | 2.0e9 | 0.00 | 1.22 | 1.8e10 | 16 | cannot help |
| VST OmegaCAM | 0.0013 | 0.89 | 4.1e10 | 1.9e5 | 5.9e8 | 0.00 | 1.19 | 4.8e9 | 16 | cannot help |
| CFHT MegaCam | 0.0012 | 0.89 | 7.6e9 | 8.7e4 | 1.1e8 | 0.00 | 1.16 | 1.0e9 | 16 | cannot help |
| Rubin LSST | 0.0013 | 0.89 | 1.8e10 | 1.3e5 | 1.9e8 | 0.00 | 0.93 | 1.2e9 | 16 | cannot help |
| UKIRT | 0.0025 | 0.89 | 2.6e11 | 4.9e5 | 1.9e8 | 0.00 | 0.58 | 1.9e8 | 16 | cannot help |
| Hubble WFC3 UVIS | 0.00025 | 0.89 | 1.6e10 | 1.2e5 | 2.8e8 | 0.00 | 0.84 | 2.2e9 | 16 | cannot help |
| Hubble WFC3 IR | 0.00082 | 0.89 | 6.6e10 | 2.6e5 | 8.7e8 | 0.00 | 0.35 | 2.7e9 | 16 | cannot help |
| Euclid NISP | 0.0019 | 0.89 | 5.7e9 | 7.5e4 | 6.4e7 | 0.00 | 0.60 | 1.7e8 | 16 | cannot help |
| Spitzer MIPS | 0.016 | 0.89 | 3.5e10 | 1.9e5 | 3.2e6 | 0.03 | 0.53 | 7.2e4 | 16 | cannot help |
| Herschel PACS | 0.02 | 0.89 | 4.6e11 | 6.6e5 | 5.0e9 | 0.00 | 1.02 | 4.0e10 | 16 | cannot help |
| Herschel SPIRE | 0.038 | 0.89 | 1.7e11 | 4.0e5 | 3.4e9 | 0.00 | 1.18 | 2.5e10 | 16 | cannot help |

**face-on**

| mode | detector pixel, render px | blur FWHM, px | electrons | camera noise, e⁻ | march noise after blur, e⁻ | camera, levels | march, levels | budget ratio | frames of 16 | verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|
| Hubble ACS | 0.54 | 0.97 | 235 | 16 | 0.42 | 4.12 | 0.05 | 0.54 | 6 | partly |
| SDSS | 4.3 | 14 | 5744 | 73 | 0.42 | 6.11 | 0.00 | 0.0058 | 1 | wins |
| JWST NIRCam | 0.33 | 0.96 | 125 | 17 | 0.33 | 3.05 | 0.07 | 1.3 | 13 | partly |
| Ideal space camera | 1 | 0.9 | 116 | 11 | 0.29 | 1.94 | 0.28 | 375 | 16 | cannot help |
| Cinematic | 1 | 0.9 | 7393 | 86 | 19 | 3.39 | 0.29 | 4.4 | 16 | cannot help |
| Hubble press | 0.54 | 0.97 | 595 | 31 | 0.99 | 4.51 | 0.05 | 0.99 | 10 | partly |
| JWST press (NIRCam) | 0.33 | 0.96 | 498 | 35 | 1.3 | 1.55 | 0.08 | 5.1 | 16 | cannot help |
| JWST press (NIRCam+MIRI) | 0.33 | 1.2 | 5739 | 64 | 0.85 | 4.77 | 0.00 | 4.1 | 16 | cannot help |
| Euclid ERO | 1.1 | 3.7 | 1074 | 35 | 1.6 | 3.74 | 0.06 | 0.76 | 8 | partly |
| Roman press | 1.2 | 1.3 | 1019 | 39 | 2.5 | 1.71 | 0.06 | 1.2 | 12 | partly |
| IMAX digital (Alexa 65) | 0.3 | 0.89 | | | | | | | | galaxy unresolved |
| JWST stars + PAHs | 0.33 | 1.2 | 1435 | 32 | 0.21 | 6.61 | 0.00 | 1 | 11 | partly |
| Roman Fornax A RGB | 1.2 | 1.3 | 382 | 24 | 0.94 | 2.97 | 0.05 | 0.43 | 5 | partly |
| PHANGS-inspired JWST | 0.33 | 2.9 | 2358 | 46 | 0.17 | 7.16 | 0.00 | 0.9 | 10 | partly |
| JWST mid infrared | 1.2 | 3.9 | 4.4e5 | 508 | 1.5 | 6.03 | 0.00 | 0.048 | 1 | wins |
| GALEX ultraviolet | 16 | 27 | 23 | 4.5 | 0.025 | 12.64 | 0.03 | 0.0018 | 1 | wins |
| Euclid early release | 1.1 | 3.7 | 507 | 23 | 0.76 | 4.12 | 0.05 | 0.39 | 4 | partly |
| Roman wide field | 1.2 | 1.1 | 385 | 24 | 0.99 | 3.52 | 0.07 | 0.41 | 5 | partly |
| Roman + JWST | 0.33 | 1.3 | 123 | 16 | 0.33 | 2.76 | 0.07 | 1.3 | 14 | partly |
| DESI Legacy grz | 2.8 | 10 | 1.3e4 | 99 | 0.61 | 5.91 | 0.00 | 0.017 | 1 | wins |
| DES gri | 2.8 | 10 | 1.9e4 | 124 | 1.9 | 4.12 | 0.00 | 0.052 | 1 | wins |
| Pan-STARRS gri | 2.8 | 14 | 1225 | 44 | 0.1 | 6.41 | 0.00 | 0.0023 | 1 | wins |
| Subaru HSC gri | 1.8 | 8 | 3.2e4 | 169 | 5.2 | 2.73 | 0.00 | 0.31 | 4 | partly |
| KiDS gri | 2.3 | 13 | 2.3e4 | 140 | 1.6 | 4.00 | 0.00 | 0.079 | 1 | wins |
| CFHT gri | 2 | 8.3 | 2306 | 49 | 0.37 | 6.35 | 0.00 | 0.018 | 1 | wins |
| Rubin LSST gri | 2.2 | 7.2 | 6293 | 77 | 1.1 | 4.63 | 0.00 | 0.047 | 1 | wins |
| SDSS gri | 4.3 | 14 | 5744 | 73 | 0.42 | 6.20 | 0.00 | 0.0058 | 1 | wins |
| Euclid H Y VIS | 1.1 | 3.7 | 507 | 23 | 0.76 | 3.71 | 0.04 | 0.39 | 4 | partly |
| Hubble ACS BVI | 0.54 | 0.97 | 223 | 15 | 0.37 | 4.16 | 0.05 | 0.5 | 5 | partly |
| PHANGS-inspired Hubble | 0.43 | 1.1 | 60 | 8.2 | 0.11 | 5.88 | 0.06 | 0.25 | 3 | partly |
| Hubble WFC3 infrared | 1.4 | 1.1 | 1167 | 42 | 2.8 | 2.29 | 0.06 | 0.76 | 8 | partly |
| JWST NIRCam short | 0.33 | 0.94 | 161 | 20 | 0.46 | 2.65 | 0.08 | 1.3 | 13 | partly |
| JWST NIRCam long | 0.68 | 1.2 | 626 | 31 | 0.66 | 2.78 | 0.03 | 0.8 | 9 | partly |
| JWST NIRCam combined | 0.33 | 1 | 180 | 18 | 0.33 | 2.41 | 0.05 | 1.4 | 14 | partly |
| PHANGS MIRI | 1.2 | 3.9 | 4.4e5 | 508 | 2 | 5.56 | 0.00 | 0.062 | 1 | wins |
| Roman three bands | 1.2 | 1 | 458 | 25 | 1.3 | 3.00 | 0.07 | 0.43 | 5 | partly |
| Spitzer IRAC | 13 | 20 | 1.6e4 | 96 | 0.2 | 8.68 | 0.00 | 0.0045 | 1 | wins |
| WISE | 30 | 26 | 2.8e4 | 128 | 0.093 | 9.54 | 0.00 | 0.00022 | 1 | wins |
| GALEX atlas | 16 | 27 | 23 | 4.5 | 0.025 | 14.11 | 0.04 | 0.0018 | 1 | wins |
| 2MASS | 22 | 23 | 2.0e5 | 441 | 0.084 | 6.98 | 0.00 | 9.6e-06 | 1 | wins |
| VISTA | 3.7 | 8.5 | 8.0e5 | 735 | 1.2 | 6.63 | 0.00 | 0.0023 | 1 | wins |
| Gaia | 0.64 | 1.4 | 0.65 | 0.99 | 0.0014 | 6.19 | 0.01 | 0.0012 | 1 | wins |
| Herschel | 35 | 27 | 3.3e7 | 5574 | 4.5e4 | 12.40 | 0.05 | 507 | 16 | cannot help |
| Pan-STARRS cutout | 2.8 | 13 | 2042 | 51 | 0.12 | 6.30 | 0.00 | 0.0063 | 1 | wins |
| WISE four bands | 30 | 27 | 6.7e4 | 226 | 0.19 | 9.70 | 0.00 | 0.00063 | 1 | wins |
| Survey view · SDSS optical | 4.3 | 14 | 5744 | 73 | 0.42 | 6.11 | 0.00 | 0.0058 | 1 | wins |
| Survey view · DESI Legacy grz | 2.8 | 10 | 1.3e4 | 99 | 0.61 | 5.91 | 0.00 | 0.017 | 1 | wins |
| Survey view · Hubble ACS + Hα | 0.54 | 0.97 | 235 | 16 | 0.42 | 4.12 | 0.05 | 0.54 | 6 | partly |
| Survey view · PHANGS-inspired JWST | 0.33 | 2.9 | 2358 | 46 | 0.17 | 7.16 | 0.00 | 0.9 | 10 | partly |
| Survey view · Euclid early release | 1.1 | 3.7 | 507 | 23 | 0.76 | 4.12 | 0.05 | 0.39 | 4 | partly |
| Survey view · Roman wide field | 1.2 | 1.1 | 385 | 24 | 0.99 | 3.52 | 0.07 | 0.41 | 5 | partly |
| Survey view · GALEX ultraviolet | 16 | 27 | 23 | 4.5 | 0.025 | 12.64 | 0.03 | 0.0018 | 1 | wins |
| Ideal | 1 | 0.9 | 130 | 11 | 0.32 | 2.33 | 0.08 | 523 | 16 | cannot help |
| JWST MIRI | 1.2 | 3.9 | 4.4e5 | 508 | 1.5 | 6.03 | 0.00 | 0.048 | 1 | wins |
| Roman WFI | 1.2 | 1.1 | 385 | 24 | 0.99 | 3.52 | 0.07 | 0.41 | 5 | partly |
| Euclid VIS | 1.1 | 3.7 | 507 | 23 | 0.76 | 4.12 | 0.05 | 0.39 | 4 | partly |
| GALEX | 16 | 27 | 23 | 4.5 | 0.025 | 12.64 | 0.03 | 0.0018 | 1 | wins |
| DECam | 2.8 | 10 | 1.3e4 | 99 | 0.61 | 5.91 | 0.00 | 0.017 | 1 | wins |
| Newtonian | 10 | 25 | 9235 | 98 | 0.44 | 6.45 | 0.00 | 0.0021 | 1 | wins |
| Human eye | 1 | 1.5 | 0.8 | 2 | 4.3e-06 | 5.00 | 0.00 | 4.4e-09 | 1 | wins |
| Pan-STARRS | 2.8 | 14 | 1225 | 44 | 0.1 | 6.41 | 0.00 | 0.0023 | 1 | wins |
| Subaru HSC | 1.8 | 8 | 3.2e4 | 169 | 5.2 | 2.73 | 0.00 | 0.31 | 4 | partly |
| VST OmegaCAM | 2.3 | 13 | 2.3e4 | 140 | 1.6 | 4.00 | 0.00 | 0.079 | 1 | wins |
| CFHT MegaCam | 2 | 8.3 | 2306 | 49 | 0.37 | 6.35 | 0.00 | 0.018 | 1 | wins |
| Rubin LSST | 2.2 | 7.2 | 6293 | 77 | 1.1 | 4.63 | 0.00 | 0.047 | 1 | wins |
| UKIRT | 4.3 | 5.7 | 1.5e6 | 1157 | 2.5 | 6.35 | 0.00 | 0.0018 | 1 | wins |
| Hubble WFC3 UVIS | 0.43 | 1.1 | 60 | 8.2 | 0.11 | 5.88 | 0.06 | 0.25 | 3 | partly |
| Hubble WFC3 IR | 1.4 | 1.1 | 1167 | 42 | 2.8 | 2.29 | 0.06 | 0.76 | 8 | partly |
| Euclid NISP | 3.2 | 3.7 | 790 | 31 | 0.77 | 3.97 | 0.03 | 0.047 | 1 | wins |
| Spitzer MIPS | 28 | 27 | 2.9e6 | 1722 | 14 | 11.52 | 0.00 | 0.00045 | 1 | wins |
| Herschel PACS | 35 | 27 | 3.3e7 | 5574 | 4.5e4 | 12.40 | 0.05 | 507 | 16 | cannot help |
| Herschel SPIRE | 65 | 27 | 3.8e7 | 6165 | 2762 | 19.40 | 0.01 | 6.8 | 16 | cannot help |

**edge-on**

| mode | detector pixel, render px | blur FWHM, px | electrons | camera noise, e⁻ | march noise after blur, e⁻ | camera, levels | march, levels | budget ratio | frames of 16 | verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|
| Hubble ACS | 0.67 | 0.99 | 475 | 22 | 0.13 | 5.11 | 0.01 | 0.16 | 2 | partly |
| SDSS | 5.3 | 18 | 5829 | 74 | 0.37 | 5.89 | 0.00 | 0.031 | 1 | wins |
| JWST NIRCam | 0.42 | 1 | 405 | 23 | 0.55 | 2.54 | 0.08 | 3.4 | 16 | cannot help |
| Ideal space camera | 1 | 0.91 | 199 | 14 | 0.22 | 2.02 | 0.08 | 3.3e4 | 16 | cannot help |
| Cinematic | 1 | 0.91 | 1.3e4 | 112 | 14 | 9.08 | 0.06 | 20 | 16 | cannot help |
| Hubble press | 0.67 | 0.99 | 1288 | 40 | 1.1 | 4.41 | 0.05 | 3 | 16 | cannot help |
| JWST press (NIRCam) | 0.42 | 1 | 1619 | 47 | 2.2 | 1.33 | 0.10 | 14 | 16 | cannot help |
| JWST press (NIRCam+MIRI) | 0.42 | 1.4 | 1.7e4 | 1e+02 | 0.33 | 5.48 | 0.00 | 2.2 | 16 | cannot help |
| Euclid ERO | 1.3 | 4.7 | 920 | 32 | 0.053 | 3.07 | 0.00 | 0.015 | 1 | wins |
| Roman press | 1.5 | 1.8 | 2912 | 57 | 2.9 | 1.84 | 0.05 | 2.5 | 16 | cannot help |
| IMAX digital (Alexa 65) | 0.3 | 0.89 | | | | | | | | galaxy unresolved |
| JWST stars + PAHs | 0.42 | 1.4 | 4183 | 50 | 0.082 | 6.43 | 0.00 | 0.56 | 6 | partly |
| Roman Fornax A RGB | 1.5 | 1.8 | 1092 | 35 | 1.1 | 2.57 | 0.05 | 0.95 | 10 | partly |
| PHANGS-inspired JWST | 0.42 | 3.6 | 6913 | 76 | 0.063 | 6.98 | 0.00 | 0.5 | 5 | partly |
| JWST mid infrared | 1.5 | 5.2 | 5.0e5 | 601 | 0.38 | 6.16 | 0.00 | 0.0051 | 1 | wins |
| GALEX ultraviolet | 20 | 27 | 21 | 4.4 | 0.0014 | 12.24 | 0.00 | 0.00029 | 1 | wins |
| Euclid early release | 1.3 | 4.7 | 434 | 22 | 0.025 | 3.05 | 0.00 | 0.0075 | 1 | wins |
| Roman wide field | 1.5 | 1.4 | 1040 | 34 | 1.1 | 3.11 | 0.06 | 0.83 | 9 | partly |
| Roman + JWST | 0.42 | 1.8 | 380 | 22 | 0.57 | 2.58 | 0.09 | 5.3 | 16 | cannot help |
| DESI Legacy grz | 3.5 | 12 | 1.3e4 | 98 | 0.034 | 4.90 | 0.00 | 0.0008 | 1 | wins |
| DES gri | 3.5 | 12 | 1.9e4 | 126 | 1.7 | 3.91 | 0.01 | 0.45 | 5 | partly |
| Pan-STARRS gri | 3.5 | 18 | 1246 | 44 | 0.086 | 6.52 | 0.00 | 0.015 | 1 | wins |
| Subaru HSC gri | 2.3 | 10 | 3.2e4 | 170 | 4.3 | 2.48 | 0.01 | 1.6 | 16 | cannot help |
| KiDS gri | 2.9 | 16 | 2.3e4 | 141 | 1.4 | 3.66 | 0.00 | 0.38 | 4 | partly |
| CFHT gri | 2.5 | 10 | 2956 | 55 | 0.28 | 5.85 | 0.01 | 0.081 | 1 | wins |
| Rubin LSST gri | 2.7 | 9 | 6425 | 77 | 0.93 | 4.20 | 0.01 | 0.24 | 3 | partly |
| SDSS gri | 5.3 | 18 | 5829 | 74 | 0.37 | 6.09 | 0.00 | 0.031 | 1 | wins |
| Euclid H Y VIS | 1.3 | 4.7 | 434 | 22 | 0.025 | 2.76 | 0.00 | 0.0075 | 1 | wins |
| Hubble ACS BVI | 0.67 | 0.99 | 483 | 22 | 0.4 | 4.14 | 0.05 | 1.3 | 14 | partly |
| PHANGS-inspired Hubble | 0.54 | 1.2 | 137 | 12 | 0.12 | 6.12 | 0.05 | 0.64 | 7 | partly |
| Hubble WFC3 infrared | 1.8 | 1.3 | 3099 | 60 | 3.5 | 2.18 | 0.07 | 1.9 | 16 | cannot help |
| JWST NIRCam short | 0.42 | 0.95 | 489 | 27 | 0.75 | 2.20 | 0.09 | 5.3 | 16 | cannot help |
| JWST NIRCam long | 0.85 | 1.5 | 1532 | 43 | 0.26 | 2.69 | 0.02 | 0.3 | 4 | partly |
| JWST NIRCam combined | 0.42 | 1.2 | 404 | 23 | 0.13 | 2.28 | 0.02 | 0.17 | 2 | partly |
| PHANGS MIRI | 1.5 | 5.2 | 5.0e5 | 601 | 0.49 | 6.40 | 0.00 | 0.0068 | 1 | wins |
| Roman three bands | 1.5 | 1.2 | 850 | 32 | 0.052 | 2.88 | 0.00 | 0.0074 | 1 | wins |
| Spitzer IRAC | 16 | 24 | 2.8e4 | 126 | 0.033 | 15.26 | 0.00 | 0.00085 | 1 | wins |
| WISE | 37 | 27 | 8.4e4 | 206 | 0.025 | 17.44 | 0.00 | 0.00012 | 1 | wins |
| GALEX atlas | 20 | 27 | 21 | 4.4 | 0.0014 | 13.51 | 0.00 | 0.00029 | 1 | wins |
| 2MASS | 27 | 27 | 2.0e5 | 441 | 0.24 | 13.77 | 0.00 | 4.5e-05 | 1 | wins |
| VISTA | 4.6 | 11 | 8.0e5 | 736 | 1.7 | 6.85 | 0.00 | 0.011 | 1 | wins |
| Gaia | 0.79 | 1.7 | 1.7 | 1.4 | 0.0013 | 6.47 | 0.01 | 0.0029 | 1 | wins |
| Herschel | 43 | 27 | 6.6e7 | 7527 | 1136 | 22.26 | 0.00 | 1.6 | 16 | partly |
| Pan-STARRS cutout | 3.5 | 16 | 2010 | 51 | 0.0025 | 5.84 | 0.00 | 9.3e-05 | 1 | wins |
| WISE four bands | 37 | 27 | 2.0e5 | 380 | 0.16 | 17.09 | 0.00 | 0.0006 | 1 | wins |
| Survey view · SDSS optical | 5.3 | 18 | 5829 | 74 | 0.37 | 5.89 | 0.00 | 0.031 | 1 | wins |
| Survey view · DESI Legacy grz | 3.5 | 12 | 1.3e4 | 98 | 0.034 | 4.90 | 0.00 | 0.0008 | 1 | wins |
| Survey view · Hubble ACS + Hα | 0.67 | 0.99 | 475 | 22 | 0.13 | 5.11 | 0.01 | 0.16 | 2 | partly |
| Survey view · PHANGS-inspired JWST | 0.42 | 3.6 | 6913 | 76 | 0.063 | 6.98 | 0.00 | 0.5 | 5 | partly |
| Survey view · Euclid early release | 1.3 | 4.7 | 434 | 22 | 0.025 | 3.05 | 0.00 | 0.0075 | 1 | wins |
| Survey view · Roman wide field | 1.5 | 1.4 | 1040 | 34 | 1.1 | 3.11 | 0.06 | 0.83 | 9 | partly |
| Survey view · GALEX ultraviolet | 20 | 27 | 21 | 4.4 | 0.0014 | 12.24 | 0.00 | 0.00029 | 1 | wins |
| Ideal | 1 | 0.92 | 215 | 14 | 0.23 | 1.89 | 0.08 | 8.9e4 | 16 | cannot help |
| JWST MIRI | 1.5 | 5.2 | 5.0e5 | 601 | 0.38 | 6.16 | 0.00 | 0.0051 | 1 | wins |
| Roman WFI | 1.5 | 1.4 | 1040 | 34 | 1.1 | 3.11 | 0.06 | 0.83 | 9 | partly |
| Euclid VIS | 1.3 | 4.7 | 434 | 22 | 0.025 | 3.05 | 0.00 | 0.0075 | 1 | wins |
| GALEX | 20 | 27 | 21 | 4.4 | 0.0014 | 12.24 | 0.00 | 0.00029 | 1 | wins |
| DECam | 3.5 | 12 | 1.3e4 | 98 | 0.034 | 4.90 | 0.00 | 0.0008 | 1 | wins |
| Newtonian | 13 | 27 | 1.1e4 | 109 | 0.41 | 7.91 | 0.00 | 0.014 | 1 | wins |
| Human eye | 1 | 1.5 | 0.81 | 2 | 5.8e-06 | 4.98 | 0.00 | 5.4e-08 | 1 | wins |
| Pan-STARRS | 3.5 | 18 | 1246 | 44 | 0.086 | 6.52 | 0.00 | 0.015 | 1 | wins |
| Subaru HSC | 2.3 | 10 | 3.2e4 | 170 | 4.3 | 2.48 | 0.01 | 1.6 | 16 | cannot help |
| VST OmegaCAM | 2.9 | 16 | 2.3e4 | 141 | 1.4 | 3.66 | 0.00 | 0.38 | 4 | partly |
| CFHT MegaCam | 2.5 | 10 | 2956 | 55 | 0.28 | 5.85 | 0.01 | 0.081 | 1 | wins |
| Rubin LSST | 2.7 | 9 | 6425 | 77 | 0.93 | 4.20 | 0.01 | 0.24 | 3 | partly |
| UKIRT | 5.4 | 7.1 | 1.5e6 | 1159 | 4.1 | 7.26 | 0.00 | 0.0086 | 1 | wins |
| Hubble WFC3 UVIS | 0.54 | 1.2 | 137 | 12 | 0.12 | 6.12 | 0.05 | 0.64 | 7 | partly |
| Hubble WFC3 IR | 1.8 | 1.3 | 3099 | 60 | 3.5 | 2.18 | 0.07 | 1.9 | 16 | cannot help |
| Euclid NISP | 4 | 4.7 | 1218 | 36 | 1 | 3.50 | 0.04 | 0.19 | 2 | partly |
| Spitzer MIPS | 34 | 27 | 8.9e6 | 3006 | 0.22 | 8.86 | 0.00 | 2.9e-07 | 1 | wins |
| Herschel PACS | 43 | 27 | 6.6e7 | 7527 | 1136 | 22.26 | 0.00 | 1.6 | 16 | partly |
| Herschel SPIRE | 81 | 27 | 5.9e7 | 7616 | 927 | 25.88 | 0.00 | 1.4 | 15 | partly |

**Films**, one negative and the stack tracked Auto averages; the march is one frame through today's tent, after the film's scatter; ratio of variances march / grain

| film | µm per px | grain, % of exposure | Auto stack | inside, near the Sun | disc from inside | face-on | edge-on |
|---|--:|--:|--:|--:|--:|--:|--:|
| Canon AE-1 · Portra 400 | 24 | 6.8 | 16 | 0.76 / 12 | 0.22 / 3.5 | 0.039 / 0.62 | 0.00074 / 0.012 |
| Canon AE-1 · CineStill 800T | 24 | 10.6 | 23 | 0.3 / 7 | 0.087 / 2 | 0.016 / 0.36 | 0.0003 / 0.0069 |
| Polaroid SX-70 | 52 | 1.9 | 11 | 11 / 126 | 1.9 / 20 | 0.51 / 5.6 | 0.017 / 0.18 |
| IMAX 15/70 (Vision3 500T) | 47 | 3.8 | 18 | 3.6 / 65 | 0.39 / 7 | 0.11 / 1.9 | 0.005 / 0.091 |
| IMAX 15/70 (Vision3 250D) | 47 | 2.4 | 13 | 9.2 / 120 | 1 / 13 | 0.27 / 3.5 | 0.013 / 0.17 |
| IMAX 15/70 (Vision3 50D) | 47 | 1.7 | 8 | 18 / 147 | 2 / 16 | 0.54 / 4.3 | 0.026 / 0.2 |
| IMAX 15/70 (Double-X) | 47 | 3.5 | 13 | 4.3 / 55 | 0.46 / 6 | 0.12 / 1.6 | 0.0059 / 0.077 |
| AE-1 · Fujifilm Acros II | 24 | 4.2 | 8 | 2 / 16 | 0.58 / 4.6 | 0.1 / 0.81 | 0.002 / 0.016 |
| AE-1 · Aerochrome 1443 + No. 12 | 24 | 7.6 | 8 | 0.43 / 3.4 | 0.12 / 0.99 | 0.027 / 0.21 | 0.00045 / 0.0036 |
| AE-1 · Ektachrome E100 | 24 | 5.2 | 8 | 1.2 / 9.7 | 0.34 / 2.8 | 0.064 / 0.51 | 0.0012 / 0.0096 |
| AE-1 · Ektachrome EIR + No. 12 | 24 | 6.7 | 8 | 0.56 / 4.5 | 0.16 / 1.3 | 0.035 / 0.28 | 0.00059 / 0.0047 |
| AE-1 · Fomapan 100 | 24 | 4.8 | 8 | 1.5 / 12 | 0.44 / 3.5 | 0.079 / 0.63 | 0.0015 / 0.012 |
| AE-1 · Fomapan 400 | 24 | 6.2 | 16 | 0.91 / 14 | 0.26 / 4.1 | 0.047 / 0.75 | 0.00089 / 0.014 |
| AE-1 · Fujicolor C200 | 24 | 7.8 | 12 | 0.57 / 6.8 | 0.16 / 1.9 | 0.029 / 0.35 | 0.00056 / 0.0067 |
| AE-1 · Fujifilm 200 | 24 | 5.7 | 12 | 1.1 / 13 | 0.3 / 3.6 | 0.055 / 0.66 | 0.001 / 0.012 |
| AE-1 · Kodak Gold 200 | 24 | 7.6 | 12 | 0.59 / 7.1 | 0.17 / 2 | 0.031 / 0.37 | 0.00058 / 0.007 |
| AE-1 · Kodak HIE + No. 25 | 24 | 8.2 | 8 | 0.43 / 3.4 | 0.12 / 0.98 | 0.024 / 0.2 | 0.00043 / 0.0035 |
| AE-1 · Ilford Delta 100 | 24 | 3.5 | 8 | 2.9 / 23 | 0.83 / 6.7 | 0.15 / 1.2 | 0.0029 / 0.023 |
| AE-1 · Ilford Delta 3200 | 24 | 10.8 | 26 | 0.29 / 7.6 | 0.083 / 2.2 | 0.015 / 0.39 | 0.00029 / 0.0074 |
| AE-1 · Ilford Delta 400 | 24 | 4.8 | 16 | 1.5 / 24 | 0.44 / 7 | 0.077 / 1.2 | 0.0015 / 0.024 |
| AE-1 · Ilford Fp4 Plus | 24 | 6.0 | 9 | 0.99 / 8.9 | 0.28 / 2.5 | 0.05 / 0.45 | 0.00096 / 0.0087 |
| AE-1 · Ilford HP5 Plus | 24 | 9.2 | 16 | 0.41 / 6.5 | 0.12 / 1.9 | 0.021 / 0.34 | 0.0004 / 0.0064 |
| AE-1 · Ilford Pan F Plus | 24 | 4.9 | 8 | 1.5 / 12 | 0.43 / 3.4 | 0.076 / 0.6 | 0.0015 / 0.012 |
| AE-1 · Ilford Sfx 200 | 24 | 7.1 | 12 | 0.7 / 8.4 | 0.2 / 2.4 | 0.036 / 0.43 | 0.00068 / 0.0082 |
| AE-1 · Ilford Xp2 Super | 24 | 7.9 | 16 | 0.52 / 8.3 | 0.15 / 2.4 | 0.028 / 0.44 | 0.00051 / 0.0082 |
| Instax Mini 12 · Instax Mini | 30 | 2.0 | 23 | 9.9 / 227 | 1.6 / 37 | 0.45 / 10 | 0.014 / 0.33 |
| Instax Wide 300 · Instax Wide | 65 | 0.6 | 23 | 106 / 2429 | 17 / 396 | 4.7 / 108 | 0.15 / 3.5 |
| AE-1 · Kodachrome 25 | 24 | 5.0 | 8 | 1.4 / 11 | 0.39 / 3.1 | 0.071 / 0.57 | 0.0013 / 0.011 |
| AE-1 · Harman Phoenix 200 | 24 | 14.7 | 12 | 0.097 / 1.2 | 0.028 / 0.34 | 0.0067 / 0.08 | 0.0001 / 0.0013 |
| AE-1 · Harman Phoenix II 200 · speculative H&D | 24 | 14.0 | 12 | 0.13 / 1.5 | 0.037 / 0.45 | 0.008 / 0.096 | 0.00013 / 0.0016 |
| AE-1 · Portra 160 | 24 | 5.6 | 11 | 1.1 / 12 | 0.32 / 3.5 | 0.057 / 0.63 | 0.0011 / 0.012 |
| AE-1 · Portra 800 | 24 | 7.7 | 23 | 0.59 / 14 | 0.17 / 3.9 | 0.03 / 0.7 | 0.00058 / 0.013 |
| AE-1 · Pro 400H | 24 | 8.4 | 16 | 0.49 / 7.8 | 0.14 / 2.2 | 0.025 / 0.4 | 0.00048 / 0.0076 |
| AE-1 · Provia 100F | 24 | 5.6 | 8 | 1.1 / 8.5 | 0.3 / 2.4 | 0.056 / 0.45 | 0.0011 / 0.0084 |
| AE-1 · Rollei IR 400 + R72 | 24 | 5.9 | 16 | 1 / 16 | 0.29 / 4.6 | 0.051 / 0.81 | 0.00098 / 0.016 |
| AE-1 · Superia Xtra 400 | 24 | 7.2 | 16 | 0.67 / 11 | 0.19 / 3 | 0.034 / 0.55 | 0.00065 / 0.01 |
| AE-1 · Tmax 100 | 24 | 3.8 | 8 | 2.5 / 20 | 0.7 / 5.6 | 0.12 / 0.99 | 0.0024 / 0.019 |
| AE-1 · Tmax 400 | 24 | 5.9 | 16 | 1 / 16 | 0.29 / 4.7 | 0.052 / 0.83 | 0.001 / 0.016 |
| AE-1 · Tmax P3200 | 24 | 10.8 | 26 | 0.3 / 7.9 | 0.086 / 2.2 | 0.015 / 0.4 | 0.0003 / 0.0077 |
| AE-1 · Kodak UltraMax 400 | 24 | 8.4 | 16 | 0.48 / 7.6 | 0.14 / 2.2 | 0.025 / 0.4 | 0.00047 / 0.0075 |
| AE-1 · Velvia 100 | 24 | 3.8 | 8 | 2.4 / 19 | 0.68 / 5.5 | 0.12 / 1 | 0.0024 / 0.019 |
| AE-1 · Vision3 200T Remjet | 24 | 8.5 | 12 | 0.48 / 5.7 | 0.14 / 1.6 | 0.024 / 0.29 | 0.00047 / 0.0056 |
| AE-1 · Vision3 250D Remjet | 24 | 8.8 | 13 | 0.44 / 5.7 | 0.13 / 1.6 | 0.023 / 0.3 | 0.00043 / 0.0057 |
| AE-1 · Vision3 500T Remjet | 24 | 11.8 | 18 | 0.25 / 4.4 | 0.07 / 1.3 | 0.013 / 0.23 | 0.00024 / 0.0044 |
| AE-1 · Vision3 50D Remjet | 24 | 5.6 | 8 | 1.1 / 8.6 | 0.31 / 2.5 | 0.056 / 0.45 | 0.0011 / 0.0085 |
| AE-1 · Velvia 50 | 24 | 8.9 | 8 | 0.43 / 3.4 | 0.12 / 0.97 | 0.022 / 0.18 | 0.00042 / 0.0034 |
| AE-1 · Kodachrome 64 | 24 | 5.4 | 8 | 1.1 / 9 | 0.32 / 2.6 | 0.059 / 0.48 | 0.0011 / 0.0089 |
| Polaroid SX-70 · SX-70 B&W | 52 | 0.7 | 11 | 94 / 1032 | 15 / 168 | 4.2 / 46 | 0.14 / 1.5 |
| Polaroid SX-70 · Time-Zero Supercolor | 52 | 1.5 | 10 | 18 / 184 | 3 / 30 | 0.82 / 8.2 | 0.027 / 0.27 |
| AE-1 · Ortho Plus · ID-11 8 min | 24 | 6.7 | 8 | 0.79 / 6.3 | 0.23 / 1.8 | 0.04 / 0.32 | 0.00078 / 0.0062 |
| AE-1 · Technical Pan 2415 · Technidol | 24 | 2.5 | 8 | 5.5 / 44 | 1.6 / 13 | 0.28 / 2.2 | 0.0054 / 0.043 |
| 36×24 plate gate · FD 50 · IIIa-J + GG385 | 24 | 1.3 | 8 | 20 / 159 | 5.7 / 45 | 1 / 8 | 0.019 / 0.16 |
| 36×24 plate gate · FD 50 · IIIa-F + OG590 | 24 | 1.3 | 8 | 20 / 159 | 5.7 / 45 | 1 / 8 | 0.019 / 0.16 |
| 36×24 plate gate · FD 50 · Hypered Tech Pan 4415 + OG590 | 24 | 1.3 | 8 | 23 / 181 | 6.4 / 52 | 1.1 / 9.1 | 0.022 / 0.18 |
| 36×24 plate gate · FD 50 · 103a-O · POSS I | 24 | 1.3 | 8 | 20 / 159 | 5.7 / 45 | 1 / 8 | 0.019 / 0.16 |
| 36×24 plate gate · FD 50 · 103a-E · POSS I | 24 | 1.3 | 8 | 20 / 159 | 5.7 / 45 | 1 / 8 | 0.019 / 0.16 |
| AE-1 · Harman Red 125 | 24 | 12.8 | 9 | 0.13 / 1.1 | 0.037 / 0.33 | 0.0088 / 0.079 | 0.00014 / 0.0012 |
| AE-1 · LomoChrome Purple · EI 100 | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · LomoChrome Metropolis · EI 100 proxy | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · LomoChrome Turquoise · EI 100 | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · Harman Switch Azure | 24 | 13.6 | 9 | 0.14 / 1.2 | 0.04 / 0.36 | 0.0085 / 0.076 | 0.00014 / 0.0013 |
| AE-1 · Fujicolor Pro 160NS | 24 | 6.7 | 11 | 0.78 / 8.6 | 0.22 / 2.4 | 0.04 / 0.44 | 0.00076 / 0.0084 |
| AE-1 · Fujicolor Superia 200 | 24 | 5.4 | 12 | 1.2 / 14 | 0.34 / 4 | 0.06 / 0.72 | 0.0012 / 0.014 |
| AE-1 · Fujicolor Natura 1600 | 24 | 7.4 | 32 | 0.63 / 20 | 0.18 / 5.7 | 0.032 / 1 | 0.00062 / 0.02 |
| AE-1 · Fomapan 200 Creative | 24 | 4.7 | 12 | 1.6 / 19 | 0.45 / 5.4 | 0.08 / 0.96 | 0.0015 / 0.018 |
| AE-1 · CineStill 50D | 24 | 5.6 | 8 | 1.1 / 8.6 | 0.31 / 2.5 | 0.056 / 0.45 | 0.0011 / 0.0085 |
| AE-1 · Fujifilm Eterna 250D | 24 | 7.3 | 13 | 0.59 / 7.7 | 0.17 / 2.2 | 0.032 / 0.42 | 0.0006 / 0.0077 |
| AE-1 · Fujifilm Eterna 500 | 24 | 11.6 | 18 | 0.22 / 3.9 | 0.063 / 1.1 | 0.012 / 0.22 | 0.00022 / 0.004 |
| AE-1 · Fujifilm Eterna Vivid 500 | 24 | 9.9 | 18 | 0.31 / 5.6 | 0.09 / 1.6 | 0.017 / 0.31 | 0.00032 / 0.0057 |
| AE-1 · Agfa APX 100 | 24 | 4.6 | 8 | 1.6 / 13 | 0.46 / 3.7 | 0.083 / 0.66 | 0.0016 / 0.013 |
| AE-1 · Agfa APX 400 | 24 | 8.5 | 16 | 0.46 / 7.4 | 0.13 / 2.1 | 0.024 / 0.39 | 0.00046 / 0.0073 |
| AE-1 · Agfa Vista 200 | 24 | 7.4 | 12 | 0.62 / 7.4 | 0.18 / 2.1 | 0.032 / 0.38 | 0.00061 / 0.0073 |
| AE-1 · Agfa Vista 400 | 24 | 7.8 | 16 | 0.57 / 9.1 | 0.16 / 2.6 | 0.029 / 0.47 | 0.00056 / 0.0089 |
| AE-1 · AgfaPhoto Vista plus 200 | 24 | 8.0 | 12 | 0.55 / 6.6 | 0.16 / 1.9 | 0.028 / 0.34 | 0.00054 / 0.0064 |
| AE-1 · AgfaPhoto Vista plus 400 | 24 | 7.4 | 16 | 0.64 / 10 | 0.18 / 2.9 | 0.033 / 0.52 | 0.00063 / 0.01 |
| AE-1 · Kodak Pro Image 100 | 24 | 6.0 | 8 | 0.96 / 7.7 | 0.27 / 2.2 | 0.05 / 0.4 | 0.00095 / 0.0076 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid 600 (Corp) | 52 | 1.2 | 21 | 31 / 642 | 5 / 104 | 1.4 / 29 | 0.044 / 0.93 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid 779 (High Definition) | 52 | 0.8 | 21 | 64 / 1341 | 10 / 218 | 2.9 / 60 | 0.092 / 1.9 |
| Polaroid Spectra / Image · Polaroid Spectra / Image | 61 | 1.0 | 21 | 42 / 877 | 6.8 / 143 | 1.9 / 39 | 0.06 / 1.3 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Color 600 | 52 | 1.0 | 21 | 41 / 859 | 6.7 / 140 | 1.8 / 38 | 0.059 / 1.2 |
| Polaroid Now (i-Type) · Polaroid Color i-Type | 52 | 1.0 | 21 | 41 / 859 | 6.7 / 140 | 1.8 / 38 | 0.059 / 1.2 |
| Polaroid SX-70 · Polaroid Color SX-70 | 52 | 1.0 | 11 | 44 / 482 | 7.1 / 78 | 2 / 22 | 0.063 / 0.7 |
| Polaroid Go · Polaroid Go Color | 31 | 2.6 | 21 | 5.9 / 125 | 0.96 / 20 | 0.27 / 5.7 | 0.0086 / 0.18 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid B&W (600 / i-Type) | 52 | 0.9 | 21 | 57 / 1200 | 9.3 / 195 | 2.6 / 54 | 0.083 / 1.7 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Duochrome Blue | 52 | 0.8 | 21 | 71 / 1488 | 12 / 242 | 3.2 / 67 | 0.1 / 2.2 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Duochrome Red | 52 | 0.8 | 21 | 71 / 1488 | 12 / 242 | 3.2 / 67 | 0.1 / 2.2 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Duochrome Green | 52 | 0.8 | 21 | 71 / 1488 | 12 / 242 | 3.2 / 67 | 0.1 / 2.2 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Duochrome Yellow | 52 | 0.8 | 21 | 71 / 1488 | 12 / 242 | 3.2 / 67 | 0.1 / 2.2 |
| Polaroid 600 (OneStep / Sun 600) · Polaroid Reclaimed Blue | 52 | 0.7 | 21 | 81 / 1702 | 13 / 277 | 3.6 / 76 | 0.12 / 2.5 |
| Polaroid SX-70 · Impossible PX 70 Color Shade First Flush | 52 | 0.8 | 9 | 70 / 634 | 11 / 103 | 3.2 / 28 | 0.1 / 0.92 |
| Polaroid 600 (OneStep / Sun 600) · Impossible PX 680 Color Protection | 52 | 0.9 | 21 | 51 / 1072 | 8.3 / 174 | 2.3 / 48 | 0.074 / 1.6 |
| Polaroid 600 (OneStep / Sun 600) · Impossible Color (Gen 3, 2016) | 52 | 1.0 | 21 | 45 / 942 | 7.3 / 153 | 2 / 42 | 0.065 / 1.4 |
| Polaroid SX-70 · Impossible PX 100 Silver Shade | 52 | 0.6 | 10 | 114 / 1144 | 19 / 186 | 5.1 / 51 | 0.17 / 1.7 |
| Polaroid 600 (OneStep / Sun 600) · Impossible PX 600 Silver Shade | 52 | 0.6 | 21 | 109 / 2288 | 18 / 372 | 4.9 / 102 | 0.16 / 3.3 |
| Polaroid 600 (OneStep / Sun 600) · Impossible B&W (Gen 2, 2015) | 52 | 0.8 | 21 | 63 / 1314 | 10 / 214 | 2.8 / 59 | 0.09 / 1.9 |
| Instax SQ1 · Instax Square | 41 | 1.9 | 23 | 11 / 259 | 1.8 / 42 | 0.51 / 12 | 0.016 / 0.38 |
| Instax Mini 12 · Instax Mini Monochrome | 30 | 2.3 | 23 | 7.7 / 178 | 1.2 / 29 | 0.36 / 8.2 | 0.011 / 0.26 |
| Instax SQ1 · Instax Square Monochrome | 41 | 1.6 | 23 | 16 / 362 | 2.6 / 59 | 0.71 / 16 | 0.023 / 0.52 |
| Polaroid Land 250 (pack film) · Fujifilm FP-100C | 63 | 1.0 | 8 | 43 / 348 | 7.1 / 57 | 1.9 / 15 | 0.063 / 0.5 |
| Polaroid Land 250 (pack film) · Fujifilm FP-3000B | 63 | 1.0 | 46 | 42 / 1922 | 6.8 / 313 | 1.9 / 86 | 0.06 / 2.8 |
| Polaroid Land 250 (pack film) · Fujifilm FP-100B | 63 | 1.1 | 8 | 35 / 282 | 5.7 / 46 | 1.6 / 13 | 0.051 / 0.41 |
| Polaroid Land 250 (pack film) · Polacolor 669 | 63 | 1.2 | 8 | 29 / 232 | 4.7 / 38 | 1.3 / 10 | 0.042 / 0.33 |
| Polaroid Land 250 (pack film) · Polacolor Pro 100 (679) | 63 | 1.3 | 8 | 27 / 219 | 4.5 / 36 | 1.2 / 9.8 | 0.04 / 0.32 |
| Polaroid Land 250 (pack film) · Polacolor 690 | 63 | 1.0 | 8 | 41 / 328 | 6.7 / 53 | 1.8 / 15 | 0.059 / 0.47 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Polacolor 8×10 (809) | 160 | 0.5 | 8 | 191 / 1531 | 31 / 250 | 8.4 / 68 | 0.28 / 2.2 |
| Polaroid Land 250 (pack film) · Polaroid 665 P/N (print) | 63 | 1.0 | 8 | 40 / 321 | 6.5 / 52 | 1.8 / 14 | 0.058 / 0.46 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polaroid Type 55 P/N (print) | 75 | 0.9 | 8 | 49 / 388 | 7.9 / 63 | 2.2 / 17 | 0.07 / 0.56 |
| Polaroid 195 (pack film, negatives) · Polaroid 665 P/N (negative) | 63 | 1.9 | 8 | 10 / 84 | 3 / 24 | 0.52 / 4.2 | 0.01 / 0.082 |
| 4×5 camera · Polaroid 545 holder (negatives) · Polaroid Type 55 P/N (negative) | 75 | 1.1 | 8 | 28 / 222 | 7.9 / 63 | 1.4 / 11 | 0.027 / 0.22 |
| Polaroid 195 (pack film, negatives) · Fujifilm FP-100C (reclaimed negative) | 63 | 3.4 | 8 | 3.1 / 25 | 0.89 / 7.1 | 0.16 / 1.3 | 0.003 / 0.024 |
| Polaroid SX-70 · Polaroid SX-70 Land Film (1972) | 52 | 1.0 | 10 | 47 / 468 | 7.6 / 76 | 2.1 / 21 | 0.068 / 0.68 |
| Polaroid Land 250 (pack film) · Polapan 400 (672) | 63 | 0.8 | 16 | 75 / 1207 | 12 / 197 | 3.4 / 54 | 0.11 / 1.7 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polapan Pro 400 (52 / 552) | 75 | 0.7 | 16 | 78 / 1252 | 13 / 204 | 3.5 / 56 | 0.11 / 1.8 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polaroid 53 / 553 (ISO 800) | 75 | 0.7 | 23 | 83 / 1914 | 14 / 312 | 3.7 / 85 | 0.12 / 2.8 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polapan Pro 100 (54 / 554) | 75 | 0.9 | 8 | 54 / 434 | 8.8 / 71 | 2.4 / 19 | 0.078 / 0.63 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polaroid 57 (ISO 3000) | 75 | 0.7 | 44 | 87 / 3814 | 14 / 621 | 3.8 / 169 | 0.13 / 5.5 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polapan 400 (72 / 572) | 75 | 0.6 | 16 | 109 / 1749 | 18 / 285 | 4.9 / 78 | 0.16 / 2.5 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polacolor 58 (4×5, ER curve stand-in) | 75 | 1.0 | 8 | 47 / 374 | 7.6 / 61 | 2.1 / 17 | 0.067 / 0.54 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polacolor ER (59 / 559) | 75 | 1.0 | 8 | 42 / 336 | 6.8 / 55 | 1.9 / 15 | 0.061 / 0.48 |
| 4×5 view camera · Polaroid 545i holder (prints) · Polacolor Pro 100 (79 / 579) | 75 | 0.9 | 8 | 53 / 428 | 8.7 / 70 | 2.4 / 19 | 0.077 / 0.62 |
| Polaroid Land 250 (pack film) · Polapan Pro 100 pack (664) | 63 | 1.1 | 8 | 37 / 299 | 6.1 / 49 | 1.7 / 13 | 0.054 / 0.43 |
| Polaroid Land 250 (pack film) · Polaroid 667 (ISO 3000 pack) | 63 | 0.6 | 44 | 108 / 4749 | 18 / 773 | 4.8 / 212 | 0.16 / 6.9 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Polaroid 803 (8×10 B&W, ISO 800) | 160 | 0.3 | 23 | 379 / 8721 | 62 / 1422 | 17 / 385 | 0.55 / 13 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Polapan Pro 100 8×10 (804) | 160 | 0.4 | 8 | 247 / 1977 | 40 / 322 | 11 / 87 | 0.36 / 2.8 |
| Polaroid 20×24 studio camera · Polacolor ER 20×24 | 403 | 0.2 | 8 | 1219 / 9752 | 199 / 1591 | 54 / 430 | 1.8 / 14 |
| Polaroid 20×24 studio camera · Polacolor 7 20×24 (690 chemistry, ISO est.) | 403 | 0.2 | 8 | 1726 / 1.4e4 | 282 / 2253 | 76 / 608 | 2.5 / 20 |
| Polaroid 20×24 studio camera · Polapan 400 20×24 (ISO est.) | 403 | 0.1 | 16 | 3174 / 5.1e4 | 518 / 8284 | 140 / 2237 | 4.6 / 73 |
| Polaroid 40×80 museum camera · Polacolor ER 40×80 (museum camera) | 1076 | 0.1 | 8 | 8679 / 6.9e4 | 1416 / 1.1e4 | 382 / 3059 | 12 / 1e+02 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Impossible Color 8×10 | 160 | 0.3 | 21 | 432 / 9073 | 70 / 1480 | 19 / 400 | 0.62 / 13 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Impossible B&W 8×10 | 160 | 0.3 | 21 | 603 / 1.3e4 | 98 / 2064 | 27 / 558 | 0.87 / 18 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Polaroid Color 8×10 | 160 | 0.3 | 21 | 394 / 8274 | 64 / 1350 | 17 / 365 | 0.57 / 12 |
| 8×10 view camera · 81-06 holder and 81-12 processor · Polaroid B&W 8×10 | 160 | 0.3 | 21 | 550 / 1.2e4 | 90 / 1885 | 24 / 510 | 0.79 / 17 |
| AE-1 · CineStill · 2383 print | 24 | 10.6 | 23 | 0.3 / 7 | 0.087 / 2 | 0.016 / 0.36 | 0.0003 / 0.0069 |
| AE-1 · T-ring 1000 mm f/10 · Portra 400 | 24 | 6.8 | 16 | 0.76 / 12 | 0.22 / 3.5 | 0.039 / 0.62 | 0.00074 / 0.012 |
| AE-1 · Ektar · NCPS chart scan | 24 | 4.7 | 8 | 1.6 / 13 | 0.45 / 3.6 | 0.081 / 0.65 | 0.0015 / 0.012 |
| AE-1 · Turquoise · guide scan | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · Purple · guide scan | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · Metropolis · guide scan | 24 | 7.2 | 8 | 0.65 / 5.2 | 0.18 / 1.5 | 0.034 / 0.27 | 0.00064 / 0.0051 |
| AE-1 · Portra 400 · 2011 chart scan | 24 | 6.8 | 16 | 0.76 / 12 | 0.22 / 3.5 | 0.039 / 0.62 | 0.00074 / 0.012 |
| Canon AE-1 · FD 50 mm · Ektar 100 | 24 | 4.7 | 8 | 1.6 / 13 | 0.45 / 3.6 | 0.081 / 0.65 | 0.0015 / 0.012 |
| Canon AE-1 · FD 50 mm · Tri-X 400 | 24 | 10.9 | 16 | 0.29 / 4.6 | 0.082 / 1.3 | 0.015 / 0.24 | 0.00028 / 0.0045 |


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
