# The disc as a marched body: design

Code: `photoreal/tools/objects/disc-volume/`. Research behind it: `disc-rendering-review.md`. Labels: READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR.
Everything below is a CPU reference in Python. Nothing here runs in the renderer yet. Costs are counts, not timings, unless they say measured.

## 1. What it is

One function gives the density of the gas at a place and time. One loop walks the bent ray through it, front to back. One source law gives the
light. The same code, with other numbers, draws a disc round a 6.6e10 solar mass hole and one 1.3e5 GM/c^2 wide fed by a companion star.

| Piece | File | What it does |
|---|---|---|
| Motion and shift | `gas.py` | four-velocity (circular; free fall inside the last stable orbit), photon, g, clock rate. The only place that knows the spacetime |
| Pattern | `swirl.py` | sheared noise that lives and dies |
| Record | `model.py` | mass, rate, spin, size and feed to small tables by radius; colour table; light of the centre |
| March | `march.py` | density, baked light grid, shadow, the loop, straight legs far out |
| Feed | `feed.py` | companion star, stream, bulge, spray, spiral shocks, wind, debris of a torn star |
| Picture | `develop.py`, `sky.py` | glare, exposure, curve; lensed point stars |

## 2. Light

- **Shift.** Each sample has its own g from its own gas velocity. The colour table is a blackbody seen by three channels, read at gfT, because g^3 B(e/g, T) = B(e, gT). No colour is ever multiplied by a power of g.
- **Depth sets the source.** A surface that sends out w B(fT)(1-u+u mu)/(1-u/2) is the same as a body with source S = w B(fT)((1-u) + u tau)/(1-u/2), tau being the vertical depth above the point (DERIVED). A smooth disc returns the tested flat-disc light; lumps and gaps show what their own depth allows.
- **Centre lights the disc.** A table holds the mean light of the inner disc as seen from above the outer disc along bent rays. It is cut by a shadow found from four places on the centre, so shadows have soft edges. With mu0 the slant and tau the depth, the mean light in a grey body is F0/4pi [2 mu0 + 3 mu0^2 (1 - exp(-tau/mu0)) + exp(-tau/mu0)] (DERIVED, two-stream). Free electrons scatter 45% (PRIOR); below about 7000 K hydrogen takes them back and the gas only absorbs, so the outer disc glows in its own colour instead of turning grey.
- **Unresolved detail keeps its light.** Hot spots smaller than a pixel are averaged with the local slope of brightness against temperature. Without this the disc got 22% fainter when the pixel doubled; now 3%.
- **Time.** Every sample is taken at its own earlier time. Clock rate against flat path length is smooth, so pieces of ray can be long: 8 knots a ray give the clock to about 1 GM/c^3 (median 0.5) and radius to 3e-4.

**How the shift is split** (a convention; only the total can be measured): "clocks only" uses g = 1/u^t, "motion only" uses u^t/(emitted/seen). Their product is the full g.

## 3. Shape

- **Height.** Radiation holds the inner disc up to H = (3/2)(lambda/eta) GM/c^2 (DERIVED, agrees with the brief), only 0.09 to 0.1 GM/c^2 for the hero. Simulated discs turn opaque much higher, held by magnetic pressure: height/radius 0.11, 0.19, 0.31, 0.43, 0.55 at 1, 3, 10, 30, 100% of Eddington (Schnittman et al. 2013, READ). `model.py` follows a slow power law through those. The hero uses 0.13 at 0.6%, a little higher than that law: a choice for relief.
- **Skin.** Even density in the body, then an exponential skin; both heights set so that a smooth disc turns opaque at the height above.
- **The outer edge.** There is no wall. Beyond some tens to hundreds of GM/c^2 discs of the heaviest holes are held together by their own gravity and should break into lumps (PRIOR; not re-read for this radius). So the rim thins, sinks and is torn by the turbulence itself. Where exactly is not known; 66 GM/c^2 is a choice. In a binary the edge is the tidal limit, which is known.
- **Pattern.** Patches in (ln r, azimuth, height), 8 octaves, born slightly sheared, then sheared by the real orbital rate, dead after half a local orbit. Two generations in two rings overlap, with weights whose squares add to one. So it needs no history, never winds up and never pulses. Density is log-normal, contrast growing with height. Heat goes to thin sheets and to thin columns.

Measured on the hero at r = 20 (`stats.py`), Z being the height where it turns opaque:

| | Ours | Published |
|---|---|---|
| Density length along, across | 4.3, 0.51 Z | 3, 0.38 H (Beckwith et al. 2011, READ) |
| Tilt from the orbit | 14 deg | 9 deg density, 15 to 18 deg field (same; Davis et al. 2010) |
| Azimuth reach | 32 deg | 25 deg lumps (Schnittman et al. 2006, READ) |
| Midplane contrast | 0.64 rms | at most 2 between high and low (Hirose et al. 2009, READ) |
| Contrast at the photosphere | 3.6 rms, over 10 times each way | 10 times each way (Blaes et al. 2007, READ) |
| Life | 0.5 orbit | 0.3 orbit for lumps, 0.05 to 0.5 for turbulence |

## 4. Feeds: one system from 8 to 6.6e10 solar masses

Taken from `compact-look/feed.py`, rescaled and put into this density function: the spiral shocks, the bulge and spray where the stream lands, the
strands of the stream, the Roche-shaped companion, the idea of a rim moved by the turbulence, relief lit from the centre, and a wind that only
scatters. Changed: its flat straight rays became the bent path plus straight legs; its slope-based relief became real shadows; its grey light became
per-sample shifts; its spiral grooves (all one width) became patches of mixed age and scale.

A torn star uses the same stream on a near-parabola. Its disc is drawn round, though simulations give eccentric discs (0.6 to 0.9): not done.

## 5. Cost

Same rays, against a fine march of 861 samples; hero view, 320 px wide, error = rms of ln(brightness) after a 3x3 mean. Measured counts.

| Setting | Gas samples a ray | Knots a ray | Error | Mean shift |
|---|---|---|---|---|
| used for the sheets | 266 | 15 | 0.08 | -0.2% |
| coarser | 175 | 15 | 0.15 | -1% |
| coarse | 119 | 15 | 0.27 | -3% |
| coarser still | 91 | 15 | 0.42 | -7% |
| cheapest | 71 | 15 | 0.63 | -13% |
| 7 knots a ray | 266 | 7 | 0.19 | -1% |
| 5 octaves instead of 8 | 266 | 15 | 0.20 | -5% |
| 3 octaves | 267 | 15 | 0.73 | -27% |

By eye "coarse" still looks right; its error is grain, which a denoiser removes. "Cheapest" does not.

**A baked density grid alone is not good enough.** With 224 x 768 x 64 cells the edges turn to teeth, because the sheared pattern crosses the cells at a
slant, and the light falls by half. The grid is right for shadows and depth, which are smooth, not for the gas itself.

**A few milliseconds at 3024 x 1890: the counts do not support it yet.** One sample needs up to 4 patches x 8 octaves. With the octaves held in one repeating
3D texture (4 per fetch) that is 8 fetches plus 3 for light, about 11. Then 119 samples a ray is about 1300 fetches, and 5.7 million rays is 7.5e9
fetches a frame. At a PRIOR 2e10 useful 3D fetches a second that is about 0.4 s. What could close the gap, not tested:

1. Find the surface first from a small map of greatest height, then spend samples only around optical depth 0.1 to 4. Expect 25 to 35 samples.
2. One ray for every 4 pixels, with the existing temporal reuse and denoiser.
3. Two patches instead of four where one weight is small; fewer octaves when the footprint hides them (already in the code).

Together about 0.4 s x (30/119) x (1/4) x 0.7 = 18 ms with the disc filling the view, less in proportion to its area.

**Far away.** When H is under a pixel, the sheet takes over: same record, same surface law, same shift, one crossing. The thin-limit test is the hand-over
test: shift within 0.4%, light within 1%. The blend itself, and a check that it does not pop, are not built.

## 6. What we must build

One pipeline: the bent path pass gives pieces of ray; the one volume march samples local media along them; the disc is one such medium.
No second tree: the disc is one entry in the one octree, a node with a bound (torus of height 1.5 Z) and a record index.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Distances | Needs | Cheapest, then better |
|---|---|---|---|---|---|---|---|---|
| Bent path as knots | `tools/objects/lensing-system/path.py` `trace`; WGSL lens is only `sky-and-lensing/lens-model.wgsl` | WGSL port with curved pieces kept | mass, spin | 8 knots x 48 B a ray, in the pass | about 8 Taylor steps, 2 to 4 k ops | hole over about 2 px | lensing system | straight ray outside 600 GM/c^2; full knots |
| March over knots | `dust-volume-march.wgsl:466` `main`, straight rays, camera-space froxels | local position, direction and g along a curved piece | knots | - | one cubic, about 60 ops a sample | near, middle | path | one loop, "local medium" branch |
| Disc record | `model.py` `Disc` | Rust/TS version, buffer layout | m, rate, spin, size, feed, seed | 512 x 6 floats = 12 KB a disc | once per disc, CPU | all | units, disc-elements table | shared unit-free tables by spin |
| Surface law and colour | `model.py` `channel`, `law`; `spectra.wgsl` | blackbody LUT per band; f16 textures | band set | 2048 x 3 + 24 x 160 x 3 | 2 fetches | all | band colours | one LUT per band set |
| Moving pattern | `swirl.py`; `bake-turbulence-3d.wgsl` | repeating 3D texture holding 4 octaves of rounded, ridge and coarse fields | seed | 128^3 x 4 x 8 bit = 8 MB, shared by all discs | 4 to 8 fetches | near, middle | - | 2 patches, 4 octaves; 4 patches, 8 octaves |
| Depth and shadow grid | `march.py` `bake`, `shadow` | compute pass, refreshed a slice at a time | record, time | 224 x 768 x 64 x 2 x 16 bit = 44 MB; half size 5.5 MB | full refresh about 1.1e7 cells x 200 steps, so spread over 60 frames | near, middle | pattern | quarter grid; full |
| Light of the centre | `model.py` `self_light` | background job | record | 22 x 14 x 3 | some seconds in Python, once a disc (17 s measured on two shared threads) | near, middle | path | as is |
| Companion, stream, wind | `feed.py` | WGSL; stream as a distance to a stored curve | masses, period, seed | 420 x 6 floats | stream: about 80 distance tests, so bound it | near, middle | stars-close surface | bulge and shocks only; all |
| Thin sheet | `compact-objects/disc.py`; `disc-elements` | WGSL, the blend with the march | record | - | 1 to 3 crossings | far | path | as is |
| Point light | - | total light by angle, table of 16 inclinations x bands | record | 1 KB | 1 fetch | very far | sheet | as is |
| Glare and curve | `telescope*.wgsl`, `film.wgsl`, `halation.wgsl` | the hue-keeping curve as an option | exposure | exists | exists | all | - | as is |

Order: path knots; record and colour; march with smooth disc (pass the thin and slab tests); pattern texture; surface finder; depth and shadow; sheet
hand-over; feeds; refresh budget and denoiser guides (first-surface radius, height and motion of the gas, not of the pixel).

Portable WGSL only: no 64-bit, no subgroups needed. Time must be wrapped by patch clock on the CPU, since 32-bit time loses the phase.

## 7. Not physical, or not known

- Colour strength is lifted 1.6 times and white is set part of the way to the disc's own light. Both are switches in `develop.py`; `sat=1, white=0` gives the plain daylight picture.
- The star field is lifted far above its true level beside such a disc (`sky_ev`): a real exposure would show no stars.
- The pattern imitates measured statistics. It is not a solved flow, so arms do not push gas about.
- Gas off the midplane turns at the rate of the plane below it. Turbulent speeds do not enter the shift.
- The corona is a thin scattering haze. Its X-rays are not modelled.
- Companion discs: opacity is grey, and shocks, bulge, spray and wind are shapes, not solutions.
