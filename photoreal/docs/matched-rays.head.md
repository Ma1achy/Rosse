# Matched rays (G): rays, rebuild and blur solved together

The telescope or film blur P is known before a frame is drawn. G solves three things for it ahead of time: where the rays go, how the marched light is rebuilt from them, and one finishing blur over the whole scene. This note says what was solved, how it was tested against versions A to F, and what is in the renderer.

@@ANSWER@@

Labels: MEASURED (this study: the shipped march shader, run on the CPU from its own text), DERIVED, ABSTRACT, PRIOR. Costs are step counts unless stated. Nothing here was timed on a graphics card.

## 1. The method

**One blur made of two.** P = A * B. Marched light is rebuilt already blurred by a small spot A. Stars are drawn as the same A. One pass over the sum applies B. Both then have exactly P. For A the renderer's own star spline is used (a cubic B-spline, variance 1/3 px², `tile-radiative-raster.wgsl` `stellar_weight`), so stars need no change.

**(1) Where the rays go.** One ray in every S x S pixel cell, nudged on a half-pixel lattice, over a tile (16 or 32 px) and 16 frames; each ray also has a step phase. The cost of two rays a distance `d` apart is

    kappa(d) = sum over f, g of |P(f)|² W(f - g) e^(2 pi i g d)       W: light spectrum k^-3, floor at 64 px

which is the error their pattern leaves *inside what P passes*, summed over the three bands with luminance weights. Phases add the same term times cos(2 pi Δphase). Pairs are weighted by 0.8^|Δframe| (reuse) plus 1/16 (held view). Greedy descent moves one ray at a time to the cheapest place in its cell (`solve.py` `potential`, `pattern`).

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

