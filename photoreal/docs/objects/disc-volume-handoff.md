# Disc volume: handoff

State of the work on `cloud/disc-volume-3`, for whoever renders next. Design: `disc-volume.md`. Sources: `disc-rendering-review.md`.
CPU Python only. Nothing is in the renderer, and no time on a real graphics card has been measured.

## Files (`photoreal/tools/objects/disc-volume/`)

| File | What it does |
|---|---|
| `link.py` | puts the sibling folders `compact-objects`, `disc-elements`, `lensing-system` on the path; they must be present |
| `gas.py` | gas velocity, photon, shift g, clock rate: all that knows the spacetime |
| `swirl.py` | the moving, shearing noise. `F[22], F[23]` pick a range of octaves |
| `model.py` | mass, rate, spin, size, feed to tables by radius; colour table per band; light of the centre |
| `march.py` | density, light grid (`bake`), shadow (`shadow`), stored pattern (`lay`, `stored`), top map (`tops`), the march, `Scene` |
| `feed.py` | companion star, stream, bulge, spray, spiral shocks, wind, torn-star debris |
| `sky.py`, `develop.py` | lensed point stars; glare, exposure, curve, colour lift |
| `shots.py` | the hero record `HERO`, the named views `VIEWS`, `take` and `dev` |
| `job.py`, `clip.py`, `jobs/*.json` | pictures and clips from job files; both go on where they stopped |
| `sheets.py` | labelled comparison sheets and the map of g |
| `sided.py` | left against right on one line through the hole, against g^4 |
| `stats.py`, `cost.py`, `stored.py` | statistics against published ones; samples against error; stored pattern and leaping against the plain march |
| `tests/` | `test_gas.py` (5), `test_disc.py` (15) |

## Commands

From `photoreal/tools/objects/disc-volume`, with `OUT` a folder outside the repo. Needs Python 3 with numpy, scipy, numba, pillow.
`NUMBA_NUM_THREADS` sets the cores. `RUN` below is `uv run --no-project --with numba --with scipy --with pillow python`.

```
RUN tests/test_gas.py ; RUN tests/test_disc.py          # first
RUN job.py OUT jobs/quick.json                          # far and near, 480 px, one ray: check the set-up
RUN job.py OUT jobs/views.json                          # V-arc, mid, near, far, hero, edge, face at 1600 px, 2x2 rays, 6x6 on hard edges
RUN job.py OUT jobs/others.json                         # eleven other discs at 1200 px
RUN clip.py OUT jobs/turn.json                          # disc turning, 120 frames at 960 px
RUN clip.py OUT jobs/orbit.json                         # camera round a frozen disc, 120 frames
RUN job.py OUT jobs/compare.json                        # shift split, masses, bands, spins, rates, tilts, X-ray of the hot discs, 800 px
for k in split mass band spin rate tilt; do RUN sheets.py OUT $k M; done
RUN job.py OUT jobs/feeds.json                          # companion-fed disc and torn star, middle and near
RUN sided.py                                            # one-sided light table
RUN stored.py OUT hero:6,22 ; RUN stored.py OUT near:0,8     # cost tables
ffmpeg -framerate 24 -i OUT/turn/%03d.png -c:v libx264 -crf 16 -pix_fmt yuv420p OUT/turn.mp4
```

To make one view only, copy its line out of `jobs/views.json`. An optional last number for `job.py` and `clip.py` is a time limit in seconds; exit code 7
means "run the same line again". Each picture also leaves `NAME.npz` with the linear light (`im`), so exposure, glare and colour can be changed
without rendering again: `RUN -c "import shots as S; S.dev('OUT', 'V-mid', '-b', ev=3., deep=1.)"`. `sheets.py OUT raise M name...` takes picture names.

Work per picture: 110 to 210 gas samples a ray with leaping. On four slow threads about 15 minutes for the middle or near view at 1600 px, 25 for the low one, 85 s for a frame of the turning clip
at 960 px with one ray (all measured). Run one job at a time; `job.py` compiles for about a minute after each change to `march.py`.

## Tried and rejected

| What | Why it went |
|---|---|
| Disc read from the baked grid only | saw teeth, 81% of the light lost |
| Stored pattern with straight columns | saw teeth; columns must lie along the arms (azimuth + 5 ln r) |
| Stored pattern at one height | walls and gaps smear into columns, error 1.4 |
| No light delay in the stored pattern | the pattern moves, error 1.6 |
| Leaping with a top map that only covers its own cell | black pits beside tall lanes |
| Flat lid on the gas, or a cut at 2.75 H | plastic facets and slabs |
| Untamed 5 to 6 sigma noise | lone slabs high above the disc |
| Point source for the centre's shadow | hard beads and stair teeth along lit crests |
| Grey scattering at all temperatures | the outer disc looked like storm cloud |
| Smooth heat for warmed gas | the mustard band: no structure left in it |
| Two strong spiral arms, few large cells | looked like a drawn two-armed galaxy |
| Colour lift by scaling channels, 1.6 | mustard; replaced by a hue-constant lift, 1.35 |
| Glare of 3 to 5% | the hole showed 17 to 30 display levels of haze |
| White set on the disc's own light | the gold went grey |
| Skin step 0.3 H | grain at crest lips; 0.12 is close to 0.05 at two thirds of the samples |
| The ring at 80 or 88.6 deg on the full hero disc | its own near rim hides the hole and the image below it |

## Tried and rejected in the third round

| What | Why it went |
|---|---|
| A cool camera white (9000 or 12,000 K) to warm the gas | mustard |
| Film curve on each colour layer by itself | metallic yellow, white washed out |
| Gentler film contrast to show the dim outer gas | browner: glow needs contrast |
| A cheap march of the baked grid as a guide for filling in | its detail is wrong; no better than none |
| Filling in on logarithms | 10 to 17% of the light lost |
| Finer map, more heights, farther reach, to cure the stored pattern's light loss | not the cause; see section 5 of the design |
| Turning clip at 9 GM/c^3 a frame | gas at r = 6 moves 35 deg a frame and strobes; 3 is used |

## Still open

See section 9 of `disc-volume.md`. Not built or not tested: WGSL version and any real timing; fill-in and stored pattern in motion; hand-over to the thin sheet and to the layer method.

