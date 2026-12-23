# Matched rays (G): rays, rebuild and blur solved together

The telescope or film blur P is known before a frame is drawn. G solves three things for it ahead of time: where the rays go, how the marched light is rebuilt from them, and one finishing blur over the whole scene. This note says what was solved, how it was tested against versions A to F, and what is in the renderer.

**Answer.**

- **G wins inside the galaxy, clearly, but mostly for a reason the design did not expect.** Near the Sun and in the disc the largest error today is not where rays fall. It is the length of the march's steps, which erases fine dust and makes the view near the Sun 14% too bright. P hides missing rays, so G marches one ray per 8 x 8 pixels with steps a sixteenth as long, at the same number of steps. Held, HST at its native pixel: error 28.7% to 11.2% near the Sun, 9.8% to 3.9% in the disc, and the brightness error falls to 1.5% and 0.4%.
- **Most of that gain is the trade of rays for steps, and any version can have it.** Given the same freedom, the best of B to F reaches 13.8% and 4.6% there, so G's own share is 15 to 20% at narrow blurs and nothing at wide ones, where C (each ray spread by the blur) ties.
- **The solved positions are worth little**: 12 to 15% less error than places at random at four frames, 3 to 4% at sixteen, nothing on a single frame. The rebuild weights and the split blur do the rest. Step phases solved on the small tile scored a few % better in dusty views but printed a visible lattice on smooth light, so the renderer's own blue-noise mask supplies them.
- **From outside G wins little.** Edge-on it beats today by 20 to 45% held but ties C. Face-on it gains 2 to 17% held and loses slightly on single frames.
- **G loses** on the smooth, strongly zoomed view near dust: today's jitter with the split blur (F), or without it (A), at the same spacing and step has 5 to 25% less error held. G rebuilds more sharply there, and shows more grain.
- **One frame in flight**: G, F and A at 4 x 4 pixels and a quarter step are equal within a few percent, and all well ahead of today.
- **Where P is under a pixel** (wide views), no split of the blur is exact; up to a fifth of a star's light stays misplaced.
- G is in the renderer behind `?matchedRays=2`, `4` or `8`. Off, the picture is byte for byte today's.


Labels: MEASURED (this study: the shipped march shader, run on the CPU from its own text), DERIVED, ABSTRACT, PRIOR. Costs are step counts unless stated. Nothing here was timed on a graphics card.

## 1. The method

**One blur made of two.** P = A * B. Marched light is rebuilt already blurred by a small spot A. Stars are drawn as the same A. One pass over the sum applies B. Both then have exactly P. For A the renderer's own star spline is used (a cubic B-spline, variance 1/3 px², `tile-radiative-raster.wgsl` `stellar_weight`), so stars need no change.

**(1) Where the rays go.** One ray in every S x S pixel cell, nudged on a half-pixel lattice, over a tile (16 or 32 px) and 16 frames; each ray also has a step phase. The cost of two rays a distance `d` apart is

    kappa(d) = sum over f, g of |P(f)|² W(f - g) e^(2 pi i g d)       W: light spectrum k^-3, floor at 64 px

which is the error their pattern leaves *inside what P passes*, summed over the three bands with luminance weights. Phases can be solved with the same term times cos(2 pi Δphase); that was tried and dropped (section 4), and the step phase is the renderer's 64 x 64 blue-noise mask turned by each frame's Halton point. Pairs are weighted by 0.8^|Δframe| (reuse) plus 1/16 (held view). Greedy descent moves one ray at a time to the cheapest place in its cell (`solve.py` `potential`, `pattern`).

**(2) The rebuild.** For every pixel of the tile, the best non-negative weights, sum 1, on nearby rays, aimed at A * light (kriging with C(r) = exp(-r / 64 px) and a noise term). Two sets: *alone* (12 nearest rays of one frame) and *kept* (5 per frame, solved for all 16 frames together, so each ray lands narrowly and the cycle sums to 1). A held view adds up kept rays and divides by the coverage so far; the first frame's own rebuild stays in the sum at a tenth of a frame's weight to fill gaps (`solve.py` `weights`, `reuse_weights`).

**(3) The finish.** B >= 0, unit sum, with A * B nearest P, by multiplicative steps. No inverse and no negative weights. The leftover is measured two ways: light of a star that lands in the wrong place, and error on dust-like light (`methods.py` `leftover`, `spot`). **Limit: 1% on dust light.** If the star spline misses it, a narrower spot is tried; if none passes, the best is used and reported (section 3).

**Fewer rays, shorter steps.** "Skip dust detail and shorten the march where P would hide it" turned out to be the wrong way round for the march: P hides *missing rays*, but not the error of *long steps*. So G spends the rays P makes unnecessary on step length. A frame costs (4 / S²) / y of today's, with y the step scale: S = 4, y = 1/4 and S = 8, y = 1/16 both cost exactly today's frame. Counted, not assumed: near the Sun a ray takes 223 steps at y = 1 and 1725 at y = 1/8 (7.7 times); disc 264 and 2052; face-on 54 and 421; edge-on 177 at y = 1.

## 2. How it was tested

- **Rays.** `capture.mjs` captures the march's inputs from the real renderer under software WebGPU. `build.sh` turns `dust-volume-march.wgsl` into C++ (from cloud/transport-split's replay) and `rays.cpp` runs it for any ray, phase, filter and step. Against the renderer's own march texture: medians of 0.4% (dust depth) and 1.6% (light) per ray near the Sun, 0.2 to 0.4% mean in the disc, means within 0.3%.
- **Truth.** A ray every half pixel, dust filtered to half a pixel, 1/32 of today's step, then P. On a test block near the Sun it lies 1.3% from a 1/64 step (0.9% brightness). The shader's limit of 1024 steps is lifted for it.
- **Views.** Milky Way near the Sun (40° field), disc from inside, face-on, edge-on, and a 12 times zoom near the Sun for the bright star. 480 x 270 px windows of a 1280 x 800 frame.
- **Spreads.** The renderer's own (`observe/psf.ts`) for HST ACS, JWST NIRCam, SDSS, Rubin, the eye and the Alexa 65 lens, at native pixels and zoomed. `hst-1` is HST at its native pixel; `-4` one output pixel over four native ones (P under a pixel); `-0.25` a fourfold zoom. Wings past 48 px are left out for every version alike. Charge sharing between native pixels is left out.
- **Versions**, my own simple forms: A today; B rays aimed by the blur; C each ray spread by the blur; D C with dust filtered to the ray spacing; E core and wings; F today's rays with a split blur; G.
- **Scores.** rms error in % of the view's mean, with each picture's own slow brightness error (over 20 px) divided out; brightness error apart; and pixels a person could see: CIELAB difference above 2.3 after the display curve (PRIOR: about one just-noticeable difference).
- **Fair cost.** Every version may use any mix of spacing and step that costs no more than today's frame. B and E were run on two spreads per view only.

## 3. The split: how far today's blur is from P

Today marched light is blurred by its 2 x 2 cell, the bilinear step and (moving) the tent, stars by their spline, and then both by the full P. So both are softer than the instrument, and not equally: in variance, +1/3 px² for stars, +1 px² for held dust, +3 px² for dust in motion (DERIVED). Worst band, MEASURED on the kernels. "G" uses the best spot for each spread; the renderer always uses the star spline.

| spread | FWHM, px (red, green, blue) | today, star | today, dust light moving | held | G, star | G, dust light |
|---|---|--:|--:|--:|--:|--:|
| hst-4 | 0.6, 0.5, 0.5 | 36.3% | 25.0% | 14.9% | 21.6% | 3.5% |
| hst-1 | 1.6, 0.9, 0.7 | 18.5% | 18.6% | 9.9% | 18.1% | 3.2% |
| hst-0.25 | 6.6, 3.8, 2.8 | 5.6% | 8.3% | 3.6% | 3.6% | 0.3% |
| jwst-4 | 0.9, 0.5, 0.5 | 31.1% | 22.1% | 12.9% | 19.4% | 5.5% |
| jwst-1 | 3.8, 2.0, 1.2 | 14.4% | 14.6% | 7.5% | 9.4% | 1.0% |
| jwst-0.25 | 13.6, 8.8, 5.0 | 3.6% | 5.5% | 2.1% | 5.5% | 0.6% |
| sdss-4 | 0.8, 0.8, 0.9 | 23.9% | 22.1% | 12.2% | 6.6% | 2.5% |
| sdss-1 | 3.2, 3.3, 3.5 | 4.2% | 10.1% | 4.1% | 0.1% | 0.0% |
| sdss-0.25 | 12.7, 12.9, 13.1 | 0.3% | 1.5% | 0.5% | 0.1% | 0.0% |
| rubin-4 | 0.8, 0.8, 0.9 | 24.4% | 22.7% | 12.5% | 5.4% | 1.5% |
| rubin-1 | 3.2, 3.3, 3.5 | 4.2% | 10.2% | 4.2% | 0.1% | 0.0% |
| rubin-0.25 | 12.6, 12.9, 13.1 | 0.3% | 1.5% | 0.5% | 0.0% | 0.0% |
| eye-4 | 0.5, 0.5, 0.5 | 12.9% | 13.7% | 6.9% | 18.6% | 3.8% |
| eye-1 | 1.7, 1.7, 1.5 | 4.2% | 5.7% | 2.7% | 3.2% | 0.2% |
| eye-0.25 | 6.6, 6.8, 5.8 | 1.0% | 1.9% | 0.7% | 0.8% | 0.2% |
| film-1 | 0.5, 0.5, 0.5 | 42.8% | 27.2% | 16.7% | 6.7% | 1.6% |

Above about 3 px FWHM the split is exact to 0.1%. Under a pixel it is not possible: A would have to be narrower than the pixel. There B stops at a spike, nothing is sharpened, and the leftover above is what remains.

## 4. Results

Each cell: today / best of A to F with any mix that costs no more / **G**, rms error in %. Letters say which version. All twelve spreads: `tools/matched-rays/results.md`.

**Held, sixteen frames**

| view | hst-4 | hst-1 | hst-0.25 | jwst-1 | sdss-1 | eye-1 | film-1 |
|---|--:|--:|--:|--:|--:|--:|--:|
| near the Sun | 32.8 / 19.8C / **15.5** | 28.7 / 13.8C / **11.2** | 20.8 / 5.7C / **5.3** | 24.9 / 10.4C / **8.6** | 26.1 / 8.1C / **7.8** | 17.4 / 5.3C / **4.4** | 34.2 / 21.7C / **17.2** |
| disc from inside | 11.1 / 6.4C / **5.3** | 9.8 / 4.6C / **3.9** | 7.2 / 2.0C / **1.9** | 8.6 / 3.5C / **3.0** | 8.9 / 2.8C / **2.7** | 6.0 / 1.8C / **1.5** | 11.6 / 6.9C / **5.8** |
| face-on | 42.9 / 39.6C / **37.9** | 30.4 / 29.3C / **27.5** | 17.1 / 17.0C / **16.4** | 24.2 / 23.6C / **22.4** | 22.8 / 22.8C / **22.1** | 14.3 / 14.1C / **13.7** | 48.5 / 44.1C / **40.3** |
| edge-on | 18.0 / 14.0C / **14.1** | 13.8 / 9.9E / **9.8** | 7.4 / 4.6C / **4.6** | 11.0 / 7.6C / **7.5** | 10.6 / 6.7E / **6.7** | 6.0 / 4.0C / **3.9** | 19.4 / 15.6C / **15.3** |
| bright star near dust | 8.3 / 5.6F / **7.1** | 7.1 / 4.2F / **5.5** | 5.7 / 2.8F / **3.2** | 6.4 / 3.5F / **4.4** | 6.7 / 3.7A / **4.4** | 5.4 / 2.5F / **2.9** | 8.8 / 6.2F / **7.9** |

**One frame alone**

| view | hst-4 | hst-1 | hst-0.25 | jwst-1 | sdss-1 | eye-1 | film-1 |
|---|--:|--:|--:|--:|--:|--:|--:|
| near the Sun | 33.8 / 27.9C / **27.4** | 29.3 / 23.1F / **22.7** | 20.9 / 14.1F / **14.0** | 25.3 / 19.0F / **18.8** | 26.3 / 19.5F / **19.2** | 17.5 / 11.3F / **11.2** | 35.3 / 29.4C / **29.0** |
| disc from inside | 11.4 / 8.3F / **8.2** | 10.0 / 6.8F / **6.8** | 7.3 / 4.2A / **4.0** | 8.7 / 5.6F / **5.5** | 9.0 / 5.7F / **5.5** | 6.1 / 3.3A / **3.1** | 11.9 / 8.8F / **8.8** |
| face-on | 44.9 / 44.9A / **45.8** | 31.7 / 31.7A / **32.8** | 17.4 / 17.4A / **18.7** | 25.0 / 25.0A / **26.2** | 23.2 / 23.2A / **24.8** | 14.5 / 14.5A / **15.5** | 50.6 / 50.6A / **50.8** |
| edge-on | 26.6 / 24.2F / **21.8** | 21.4 / 15.8E / **17.8** | 11.5 / 7.5C / **8.7** | 17.3 / 14.5F / **13.9** | 17.1 / 9.8E / **13.3** | 9.3 / 9.3A / **7.3** | 28.2 / 24.3C / **24.4** |
| bright star near dust | 9.1 / 6.4A / **7.2** | 7.7 / 5.2A / **5.9** | 5.8 / 3.7A / **4.1** | 6.8 / 4.5A / **5.0** | 6.9 / 4.7A / **5.4** | 5.5 / 3.4A / **3.5** | 9.8 / 7.0A / **7.7** |

**Turning camera (1.6 px a frame), older rays kept; today keeps none**

| view | hst-4 | hst-1 | hst-0.25 | jwst-1 | sdss-1 | eye-1 | film-1 |
|---|--:|--:|--:|--:|--:|--:|--:|
| near the Sun | 33.8 / 20.1C / **17.3** | 29.3 / 14.6C / **12.7** | 20.9 / 7.0C / **6.2** | 25.3 / 11.6C / **9.8** | 26.3 / 9.8C / **9.0** | 17.5 / 6.5C / **5.1** | 35.3 / 21.8C / **19.0** |
| disc from inside | 11.4 / 6.4C / **5.6** | 10.0 / 4.7C / **4.2** | 7.3 / 2.3C / **2.0** | 8.7 / 3.7C / **3.2** | 9.0 / 3.1C / **2.9** | 6.1 / 2.0C / **1.6** | 11.9 / 6.9C / **6.1** |
| face-on | 44.9 / 40.9C / **41.2** | 31.7 / 30.0E / **29.3** | 17.4 / 17.0C / **16.7** | 25.0 / 23.9C / **23.4** | 23.2 / 22.8A / **22.4** | 14.5 / 14.2C / **14.0** | 50.6 / 45.6C / **46.0** |
| edge-on | 26.6 / 14.7C / **14.6** | 21.4 / 10.2E / **10.0** | 11.5 / 4.8C / **4.6** | 17.3 / 8.1C / **7.6** | 17.1 / 6.9E / **6.7** | 9.3 / 4.7C / **3.9** | 28.2 / 16.4C / **15.9** |
| bright star near dust | 9.1 / 5.5F / **7.1** | 7.7 / 4.2F / **5.4** | 5.8 / 2.7F / **3.1** | 6.8 / 3.5A / **4.3** | 6.9 / 3.6A / **4.4** | 5.5 / 2.4F / **2.8** | 9.8 / 6.2F / **7.8** |

**Verdict per instrument and view**, held (H) and one frame alone (1), at equal cost. The number is the lead over the next version in %; versions within 3% are ties.

| view | hst-4 | hst-1 | hst-0.25 | jwst-1 | sdss-1 | eye-1 | film-1 |
|---|---|---|---|---|---|---|---|
| near the Sun | H: G +28%, 1: A=C=F=G | H: G +23%, 1: A=F=G | H: G +7%, 1: F=G | H: G +21%, 1: A=F=G | H: G +4%, 1: F=G | H: G +20%, 1: F=G | H: G +27%, 1: A=C=F=G |
| disc from inside | H: G +20%, 1: A=F=G | H: G +16%, 1: A=F=G | H: G +8%, 1: G +4% | H: G +16%, 1: A=F=G | H: G +4%, 1: A=F=G | H: G +18%, 1: G +4% | H: G +19%, 1: A=F=G |
| face-on | H: G +5%, 1: A=F=G | H: G +7%, 1: A=F | H: G +3%, 1: A +4% | H: G +5%, 1: A +3% | H: G +3%, 1: A +5% | H: G +3%, 1: A +3% | H: G +10%, 1: A=F=G |
| edge-on | H: C=G, 1: G +11% | H: C=E=G, 1: E=F | H: C=G, 1: C +13% | H: C=G, 1: G +4% | H: C=E=G, 1: C=E | H: G +5%, 1: G +27% | H: C=G, 1: C=G |
| bright star near dust | H: A=F, 1: A=F | H: A=F, 1: A=F | H: A=F, 1: A=F | H: A=F, 1: A=F | H: A=F, 1: A=F | H: A=F, 1: A=F | H: A=F, 1: A=F |

B is the worst everywhere on few frames: a ray aimed by the blur carries the whole blur's variance. E equals C: the split into core and wings saves convolution work, not rays. F is level with G on single frames inside the galaxy and worse held there, because its rays are averaged on a coarse grid before they are blurred; on smooth light that same averaging is why it wins. Only G had a setting tuned here (how noisy its weights take the rays to be, near the Sun), which favours it slightly.

**Where nothing helps.** Face-on the remaining error (rms 22% at SDSS's pixel, 4% of pixels visibly off) is the same for every version: small bright nebulae a ray hits or misses, and the fine dust network that the 2 px filter removes. More rays and a finer filter do touch it, see below.

**Rays until a person cannot tell** (at most 1% of pixels over a difference of 2.3, slow brightness error set aside). Work in units of today's frame; in brackets rays per pixel. "–": not reached in sixteen frames of any mix that was tried.

| view | version | hst-4 | hst-1 | hst-0.25 | jwst-1 | sdss-1 | eye-1 | film-1 | sdss-0.25 |
|---|---|---|---|---|---|---|---|---|---|
| disc from inside | C | – | – | – | – | – | – | – | 8 (0.12) |
| disc from inside | F | – | – | – | – | – | – | – | 8 (0.12) |
| disc from inside | G | – | – | – | – | – | – | – | 4 (0.062) |
| face-on | A | – | – | – | – | – | – | – | 2 (0.5) |
| face-on | C | – | – | – | – | – | – | – | 2 (0.5) |
| face-on | F | – | – | – | – | – | – | – | 2 (0.5) |
| face-on | G | – | – | – | – | – | – | – | 4 (1) |
| edge-on | A | – | – | 2 (0.5) | – | 2 (0.5) | 0.5 (0.12) | – | 0.25 (0.062) |
| edge-on | C | – | – | 2 (0.5) | 8 (2) | 1 (0.25) | 1 (0.25) | – | 0.25 (0.062) |
| edge-on | F | – | – | 2 (0.5) | – | 1 (0.25) | 0.5 (0.12) | – | 0.25 (0.062) |
| edge-on | G | – | – | 0.5 (0.12) | 2 (0.5) | 1 (0.25) | 0.25 (0.062) | – | 0.125 (0.031) |

**What each part is worth** (S = 8, step 1/16, rms %; one frame / four / sixteen / panning).

| part | near the Sun, sdss-1 | near the Sun, hst-1 | disc from inside, sdss-1 |
|---|---|---|---|
| today's jitter and rebuild (A) | 22.8 / 15.5 / 14.5 / 15.2 | 26.3 / 19.3 / 18.4 / 19.2 | 7.4 / 5.2 / 4.8 / 4.7 |
| today's jitter, split blur (F) | 22.2 / 14.8 / 13.3 / 14.0 | 25.9 / 18.8 / 17.6 / 18.4 | 7.3 / 5.0 / 4.5 / 4.3 |
| today's jitter, spread rays (C) | 23.4 / 14.9 / 8.1 / 9.8 | 24.3 / 19.2 / 13.8 / 14.6 | 7.6 / 4.6 / 2.8 / 3.1 |
| solved weights, places at random | 20.4 / 14.3 / 8.1 / 8.9 | 23.9 / 18.7 / 11.5 / 12.7 | 6.3 / 4.2 / 2.8 / 3.0 |
| G: places solved for one wide spread | 21.3 / 12.1 / 7.8 / 9.0 | 24.8 / 16.5 / 11.2 / 12.7 | 6.1 / 3.7 / 2.7 / 2.9 |
| G: places solved for this spread | 21.8 / 12.5 / 7.8 / 8.7 | 24.5 / 17.2 / 11.2 / 12.1 | 6.2 / 3.7 / 2.7 / 2.9 |
| G with its steps solved on the tile too | 21.1 / 11.4 / 7.3 / 8.4 | 24.6 / 15.9 / 10.8 / 12.2 | 6.0 / 3.6 / 2.6 / 2.9 |

**From outside, the other way round**: more rays, longer steps (G, held, SDSS native pixel).

| view | spacing, step, dust filter | cost | rms | seen | brightness |
|---|---|--:|--:|--:|--:|
| face-on | 2, x1, 2 px | 1 | 22.1% | 3.7% | -4.0% |
| face-on | 2, x2, 2 px | 0.5 | 15.8% | 3.7% | -1.3% |
| face-on | 1, x4, 2 px | 1 | 16.7% | 4.4% | -2.0% |
| face-on | 1, x4, 1 px | 1 | 9.9% | 1.5% | +5.4% |
| edge-on | 2, x1, 2 px | 1 | 6.7% | 0.3% | +0.1% |
| edge-on | 2, x2, 2 px | 0.5 | 6.6% | 0.3% | +0.4% |
| edge-on | 1, x4, 2 px | 1 | 8.2% | 0.6% | +1.1% |
| edge-on | 1, x4, 1 px | 1 | 7.8% | 0.6% | +1.1% |

Edge-on, steps twice as long cost half and change nothing. Face-on, a ray per pixel with a 1 px dust filter and four times the step halves the error at today's cost, but comes out 5% too bright.

**Brightness error**, mean over the view, held, against truth. No pattern of rays changes it.

| view | today's step, 0.12 filter | today as shipped (0.03 after the first frame) | S = 4, step 1/4 | S = 8, step 1/16 |
|---|--:|--:|--:|--:|
| near the Sun | +14.5% | +40.9% | +1.7% | -1.5% |
| disc from inside | +2.8% | +7.9% | +0.4% | -0.4% |
| face-on | -4.1% | -4.1% | -4.4% | -4.2% |
| edge-on | +0.1% | not run | +0.1% | +0.1% |
| bright star near dust | +11.8% | not run | +2.7% | +0.1% |

The held view near the Sun is brighter than the moving one today, because frames after the first use a finer dust filter. cloud/noise-budget found the same on its own.

**D: dust filtered to the ray spacing** (held; rms %, brightness error).

| view | spacing, step | filter 2 px: C, G | filter = spacing: D, G |
|---|---|---|---|
| near the Sun | 4, 1/4 | 15.1, +1.7%; 15.0, +1.7% | 15.6, +0.1%; 15.4, +0.1% |
| near the Sun | 8, 1/16 | 8.1, -1.7%; 7.8, -1.5% | 17.6, -5.6%; 17.8, -5.6% |
| disc from inside | 4, 1/4 | 4.3, +0.4%; 4.3, +0.4% | 5.3, -0.1%; 5.2, -0.1% |
| disc from inside | 8, 1/16 | 2.8, -0.4%; 2.7, -0.4% | 7.5, -1.3%; 7.5, -1.3% |

Filtering dust to the spacing does not pay: it saves no steps here, and at 8 px it darkens and blurs the view.

**Stars behind dust**: error of a star's dimming read from the rebuilt column, median over about 2000 places (90th percentile).

| view | today, held | S = 4, step 1/4: A | G | S = 8, step 1/16: A | G |
|---|--:|--:|--:|--:|--:|
| near the Sun | 26% (73%) | 20% (54%) | 20% (55%) | 20% (53%) | 17% (47%) |
| disc from inside | 16% (44%) | 12% (32%) | 12% (31%) | 14% (38%) | 11% (28%) |

**With a noise budget**: mean frames a 16 px tile needs before the march's error holds at most a tenth of the camera's variance (the rule of cloud/noise-budget), then it stops; 16 = no help. SDSS native pixel; camera noise in % at mean light.

| view | today: 3% | 10% | 30% | G, best mix: 3% | 10% | 30% |
|---|--:|--:|--:|--:|--:|--:|
| near the Sun | 16.0 | 15.9 | 13.1 | 16.0 | 13.8 | 6.0 |
| disc from inside | 16.0 | 15.5 | 5.7 | 16.0 | 8.4 | 1.1 |
| face-on | 13.8 | 10.0 | 3.9 | 14.1 | 10.2 | 3.8 |
| edge-on | 5.1 | 4.0 | 2.0 | 4.3 | 2.9 | 1.5 |
| bright star near dust | 16.0 | 12.9 | 2.8 | 16.0 | 11.6 | 1.4 |

A budget helps only cameras noisier than about 10% a pixel. G reaches the budget sooner inside the disc; the two add up. This is a CPU estimate: the two branches have not been joined in the renderer.

## 5. Moving cameras and older rays

Turning or zooming, a kept ray keeps its place in the sky, and reuse brings a moving view close to a held one (table above). Flying is different:

**Flying sideways**, 0.0005 scene units a frame, older rays fetched at each pixel's mean light depth (SDSS-like blur, G; rms %).

| view | spacing, step | frame alone | with older rays |
|---|---|--:|--:|
| near the Sun | 2, 1 | 27.3 | 30.0 |
| near the Sun | 4, 0.25 | 18.4 | 26.7 |
| near the Sun | 8, 0.0625 | 20.0 | 26.9 |
| disc from inside | 2, 1 | 9.1 | 10.4 |
| disc from inside | 4, 0.25 | 5.5 | 10.4 |
| disc from inside | 8, 0.0625 | 6.2 | 10.4 |

Reuse makes flight *worse* in both views. One pixel holds a near lane and the bright disc behind it, which move at different speeds, and one depth cannot serve both. A shorter memory only brings the error back to that of a lone frame (checked at one spacing near the Sun). So the renderer's version keeps nothing in flight. This agrees with `docs/octree-sparse-reconstruction.md`.

## 6. In the renderer

Off by default: `?matchedRays=S` with S = 2, 4 or 8 pixels between rays; the step scale is 4/S² so a frame takes the same number of steps as today's, or set `?matchedStep`. One pipeline: same march kernels, same raster, same telescope; no variants of the march are compiled.

| piece | where |
|---|---|
| solved place in the block, step from the blue-noise mask | `dust-volume-jitter.wgsl:39` `dv_jitter` |
| ray spacing, frame and tile in the march's uniform; step cap that follows the step | `dust-volume-march.wgsl:55` `DvAcc.grid`, `:250` `dv_max_steps`, `:834` `ks_ray_geom` |
| rebuild at every pixel, held sum, coverage | `matched-rays.wgsl:47` `main` |
| light that is not from solved rays (filter layers) | `matched-rays.wgsl:83` `expand` |
| raster, scene and bright stars read the rebuilt light; dust depths stay on the march grid | `tile-radiative-raster.wgsl:33` `dv_setup`, `scene-tiles.wgsl:50` `foreground`, `telescope-bright.wgsl:143` `dvTauAt` |
| table, buffers, passes, switching | `dust-volume.ts:522` `loadMatched`, `:549` `makeWide`, `:560` `rebuild`, `:616` `ensureHalf` |
| finishing blur B | `observe/matched.ts:30` `finishingKernel`, called in `gpu/telescope-plan.ts:271` |

**How a held frame is read.** The march still keeps its running mean. The rebuild takes this frame's rays as the difference of two running means, so the march kernels need no change and depths stay averaged as today.

**Table** (`export.py`; little-endian, loaded once): for each of 16 frames and T x T pixels (T = 16 px at S = 2 and 4, 32 px at S = 8), 18 half-words: 5 kept and 12 lone entries, each 5 bits of ray (its place in the 5 x 5 cells about the pixel) and 11 bits of weight; then the coverage so far (f32); then 1024 ray places of 16 bits. **166 KB** at S = 2 and 4, **657 KB** at S = 8. The table depends on the spot A, not on the telescope: **one table per spacing serves every instrument and zoom.**

**Zooming never pops** because nothing in the table changes with P: only B does, and B is built with the telescope's own kernels, whose zoom steps are the ones used today. With a spot that varied with P, weights could be mixed linearly between two sizes, since each set has sum 1; that is not needed while A is fixed. Changing S while drawing would restart the held sum; it is fixed per page load.

**Passes.** One more compute pass per march frame (the rebuild, 8 x 8 groups over the full picture). The first-frame tent still runs, for the dust depths only.

**Memory at 3024 x 1890** (DERIVED). March textures, seven of 16 bytes a ray: 160 MB today and at S = 2, 40 MB at S = 4, 10 MB at S = 8. New: the rebuilt light and the held sum, 16 bytes a pixel each, 183 MB. So 343, 223 and 193 MB in all, against 160 today. Both new planes could be half floats after scaling by the exposure (91 MB); not done.

**Work** (counts, DERIVED). Rebuild, per pixel and frame: on average 4.8, 2.7 and 1.6 rays read (S = 2, 4, 8) from two textures, 3 table words, 1 coverage word, 1 read and 1 write of the sum, 1 texture write; the first frame reads 12 more rays. The raster reads one texel more per pixel. The march takes the same number of steps, in 1/4 or 1/16 as many threads.

**Checked** (MEASURED, software WebGPU, 256 x 256, near the Sun): the light the shader rebuilt against `check_gpu.py`'s own.

| spacing | frames | median difference, dust depth | light | ratio of means |
|--:|--:|--:|--:|--:|
| 4 | 3 | 0.6% | 2.0% | 0.997 |
| 4 | 16 | 0.4% | 1.2% | 0.996 |
| 8 | 3 | 1.0% | 3.6% | 0.995 |
| 8 | 16 | 0.7% | 2.2% | 0.995 |

The CPU replay's own error per ray in this view is 0.4% and 1.6%, and longer at 16 times the steps, so no fault of the rebuild shows. An earlier build at S = 2 gave 1.5% (light, held). With no parameter, rebuilt light and displayed picture are byte for byte those of the original code after 3 and 16 frames.

**Limits of the version in the renderer.**
- No older rays are used while the camera moves (section 5 says why). In motion it draws frame 0's rays each frame, as today.
- Surveys with extra filter layers march at half resolution as before.
- Galaxies of the deep field are not drawn with the star spline, so they come out narrower by 1/3 px² of variance. Give them that spot before this becomes the default.
- B is taken out of the inner 24 px of the kernel; beyond, the spline changes nothing that shows.
- Step length is set by hand. It should follow the view: see the build order.

## 7. What to do next

1. **Shorten the step inside dust; that is where the error is.** Even without G, today's jitter at S = 4 and a quarter step, or S = 8 and a sixteenth, is far better near the Sun at the same cost. Better still, get the mean of an unresolved step in closed form (cloud/transport-split's `l_clumped`): it attacks the brightness error, which no ray pattern touches.
2. **Use one dust filter for all sixteen held frames.** Today's 0.03 on later frames makes held views near the Sun much too bright. One line, no cost.
3. From outside, double the step: half the cost, no loss measured face-on or edge-on.
4. Choose S and the step from the view: count steps and dust in the first frame, then S = 8 or 4 inside a disc, 2 from outside (or 1, with a 1 px dust filter, face-on).
5. Time S = 2, 4, 8 on the M3. Step counts say the cost is equal; long rays in few threads may behave differently.
6. Older rays in motion: only for turning and zooming, or with separate near and far light.

## 8. Weakest points

- **No timing.** Equal steps is not equal milliseconds.
- One galaxy model, five views, 480 x 270 px windows. The noise settings of G's weights were tuned near the Sun and then held fixed.
- Truth near the Sun is itself 1.3% from a step twice as fine.
- The light spectrum in the solver is assumed (k^-3), not fitted per view.
- Film: lens only. Scatter in the film (halation) is a separate, wide blur after this one and is not in the test. Seeing is in SDSS and Rubin. A blur that varies over the field is not tested; B would vary with it, the table would not.
- Stored pages: the test reads the renderer's own captured bricks at their stored resolution, so page error is in truth and versions alike and is not measured.
- Versions A to F are my own simple forms, not the ones being built on cloud/psf-sampling (nothing had been pushed there when this ended). From cloud/noise-budget the budget rule was used; its findings on brightness agree with these.

## 9. Running it

    cd photoreal/tools/matched-rays && export MR_DATA=/some/empty/dir
    node capture.mjs $MR_DATA/scene sun disc face edge star    # software WebGPU, 5 to 10 minutes a view
    (cd ../.. && npx vite-node tools/matched-rays/kernels.ts $MR_DATA/kernels)
    ./build.sh && python3 check_replay.py sun                  # the march in C++, against the renderer
    python3 test_matched.py                                    # solver against known limits
    python3 library.py sun face edge star disc                 # truth and rays: about 2 hours on 4 cores
    python3 compare.py sun; python3 report.py                  # section 4
    # other studies: ablate.py filtered.py longer.py extras.py shipped.py budget.py blurs.py sheets.py
    python3 export.py ../../src/photometric/physics/data       # tables for the shader
