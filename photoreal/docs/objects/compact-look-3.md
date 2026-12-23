# Compact objects, third pass (23 Dec 2026)

Follows `compact-look-2.md`. Code: `photoreal/tools/objects/compact-look/` (`scenes3.py`, `star3.*`, `web.*`, `cost3.py`, changes in `gas.h`, `feed2.*`, `star2.cpp`). Pictures: `pass3/` and `rounds3/` on branch `cloud/compact-look-3-images`.

**Labels.** SECONDHAND: seen in a search extract, page not opened · DERIVED: computed or measured by our code · PRIOR: memory. **Nothing is READ, and no real photograph could be opened:** this machine's network refuses arXiv, the journals and the picture archives. Every "looks like the real one" below is a judgement from memory and from written descriptions, not a side-by-side comparison.

## Main results

1. **The companion is a star.** It has granules, limb darkening, a heated face, a dark nose, and spot groups with umbra and penumbra.
2. **Discs are thin, fade at the rim and carry colour.** Blue-white inside, cream to brown outside, two trailing spiral waves in outburst, a bright spot in quiet.
3. **The magnetar's fireball has no edge.** Its light fades over several lengths; the field sets where it shines hardest and where the halo lies.
4. **The neutron star is smooth.** The painted belts, crust pattern and glitch crack are gone. It shows caps of measured shapes, three quarters of the surface through bent light, and one-sided light from spin.
5. **The Crab-like nebula is a web of curves**, not noise in a box. Threads join, hang inward and lie in the right depth order, from far, at the edge and inside.
6. **The nova shell** uses the same engine: a thin skin of clumps with tails, a belt and two caps.

The X-ray hole and the white dwarf's curtain are untouched: drawn from the old branch and from this one, `hole_near`, `hole_skim` and `polar_near` are identical in every pixel (480 px). Bringing in the newer `stars-look` had changed the dyes of their print; an old test caught it, and `scenes2.py` now keeps its own. The visible-light disc round a black hole was left alone.

## 1. What was wrong, and the cause

| Fault | Cause found | Cure |
|---|---|---|
| Plaster egg | Penumbral threads finer than a pixel were sampled raw, so spot edges were saw-toothed; the second-pass print flattened the limb | Threads below a pixel are replaced by their mean; a print curve with contrast in mid tones |
| Limb still flat in round 4 | My own bright-net term gave +35% at the limb, cancelling the darkening | Cut to a third. Linear light on a cut now falls from 0.39 to 0.16 |
| Grey discs | The print was balanced on the disc's own mean colour (9500 K) | Balanced on daylight (6500 K), as a camera is |
| Torn rim | An opaque disc cut by noise at one radius | Gas thins out as a smooth curve over a sixth of the radius; the eddies' relief is halved |
| Orange seam on the magnetar | The crust beside the fireball was heated about 30 times too little | Light summed from 140 points on its skin |
| Confetti in the nebula | Threads were noise by direction, so they had no connection | Built as curves |
| Fingers in random directions | A test showed inner threads no more radial than chance (mean cosine 0.50) | Less sideways lean; now above 0.62 (tested) |

## 2. Sources used

| For | What we take | Label |
|---|---|---|
| Spots | K2 dwarf simulations: penumbra 0.93 and umbra 0.83 of the quiet temperature [1]; 18% of the hemisphere spotted, more on the side facing the white dwarf [2] | SECONDHAND |
| Granules | Width follows the pressure scale height, so 1/gravity; 9 to 13 scale heights [3] | SECONDHAND |
| Spiral waves | Two arms in IP Peg from the start of outburst maximum, lasting at least 8 days [4] | SECONDHAND |
| Pulsar caps | J0030+0451: a small spot and a long thin crescent, both in the far hemisphere, compactness 0.16 [5]. J0740+6620: two spots of 0.10 to 0.15 rad, not opposite [6] | SECONDHAND |
| Smoothness | Largest ellipticity 10⁻⁷ to 4×10⁻⁶ [7], so hills of a millimetre to a few centimetres | SECONDHAND |
| Fireball | Pairs on closed lines; light leaves a thin skin by magnetic scattering; photons scatter again off electrons on outer closed lines [8] | SECONDHAND |
| Columns | A shock over a sinking zone that shines from its sides; hollow walls [9] | SECONDHAND |
| Nebula | Cage and fingers are separate thread families; dusty cores; oxygen skin outside; heads joined back to the cage [10] | SECONDHAND |
| Nebula colour | Hα+[N II] 18 and [O III] 11, against Hβ = 1 [11] | SECONDHAND |
| Nova shells | Ring, polar caps, tails; DQ Her's tails run outward to 800 to 900 km/s; GK Per has over 200 mapped knots, and HST resolves over 1000 threads [12] | SECONDHAND |
| How others draw it | NASA's 3D Crab: a cage of tentacle-like threads round a synchrotron cloud, with ring and jets inside [13] | SECONDHAND |

This is 13 groups, fewer than the 15 rendering sources LOOK.md asks for. Production write-ups did not turn up in search.

## 3. How each is made

**Companion** (`feed2.cpp`, `donor_light`). Field, spot thresholds and granules come from the newest `stars-look`; `stars-look-2` did not exist. New here:
- Granules widen as gravity falls toward the stream point, by fading between lattices a factor of two apart.
- Granules smaller than a pixel leave the grain that averaging N cells leaves, 1/√N.
- The high-latitude spot is a cluster of ordinary groups. That is a choice: tomography cannot tell.
- The boundary layer at the white dwarf adds as much light as the disc.

**Disc** (`gas.h`). Two new inputs, `soft` (fading rim) and `wave` (spiral waves). At 0 they give the old picture exactly.

**Print** (`scenes3.py`, `film3`). Slope 1.65 at mid grey, easing to 0.72 above it, so the disc's core keeps its shape. **One liberty:** film saturation 1.5, applied to all colours alike.

**Neutron star** (`star3.cpp`). Paths, redshift, Doppler shift and aberration are exact for a star that does not drag space. The atmosphere's limb darkening is a fitted power, not a computed model.
- The round spot of J0030 is out of sight for about half of each turn. The crescent never quite sets. Light never drops below 7% of its peak and has two humps a turn (DERIVED).
- A glitch is not drawn. No change above 3% was ever seen, so an honest picture of one is the star unchanged.

**Fireball** (`star3.cpp`). Opacity goes as sin² of the angle to the field and falls where the field is strong, so the feet are hotter and the arch shines along the field. The halo sits where each photon energy meets the cyclotron resonance: about 6, 4 and 3 stellar radii for the three bands.

**Nebula and nova** (`web.cpp`, `web.py`).
- *Shape:* cell walls in three sizes on the shell, each a loose rope of strands; fingers hang from the joints and gather into a head. One smooth warp moves everything, so joints stay joined.
- *Drawing:* 2.4 million soft points, in 32 depth slices from back to front, with the glow marched in each slice. Near strands split into finer ones.
- *Light:* the total is tied to the Crab's. 38% in lines is PRIOR.
- *Colour:* a camera's, not the eye's. By eye the oxygen green would be stronger than the red.

## 4. Rounds

| Object | Rounds | What each changed |
|---|---|---|
| Binaries | 7 | fading rim, daylight · thinner relief · smooth wave fronts · net brightness · contrast · no clouds on the star · simulated spot temperatures, long shoulder |
| Neutron star, flare | 6 | framing · crust heating, field-dependent opacity · bands that show the cool star · thin curtains · fewer dark streaks · exposure |
| Nebula | 5 | first web · calmer light along threads · even spacing, splitting near the camera · line ratios · straight fingers |
| Nova shell | 3 | first · small swept heads · framing, haze |

## 5. Cost at 3024×1890

One ray a pixel, four CPU cores. These are CPU times and **not** GPU forecasts; the counts carry over, the times do not.

| View | Default | Counts | Cheap | Counts | Mean difference |
|---|---|---|---|---|---|
| Dwarf nova, whole | 24.7 s | 41 steps a ray, 33 in gas | 8.2 s | 27, 2 in gas | 0.08% |
| Its disc filling the view | 86.8 s | 101, 84 in gas | 30.1 s | 63, 15 in gas | 0.40% |
| Companion near | 23.2 s | 39, 31 in gas | 9.6 s | 27, 3 in gas | 0.20% |
| Quiet system | 10.8 s | 29, 4 in gas | 6.2 s | 25, 2 in gas | 0.05% |
| Magnetar flare | 41.1 s | 63 steps | 14.7 s | 54 steps | **10.3%** |
| Bare neutron star | 4.0 s | no marching | – | – | – |
| Nebula from far | 9.3 s | 11.4 glow steps a pixel, 2.4 million points | 1.6 s | 1.2 steps, 0.8 million points | 0.38% |
| Nova shell | 0.5 s | 1.7 million points | 0.3 s | 0.6 million points | 0.52% |

Differences are in the print, as a share of full scale. Side by side at normal contrast the cheap disc and nebula look the same as the default; at 30 times the contrast they show only fine grain.

- **Cheap binary:** 2.2 times longer steps, two sizes of eddies, no wind.
- **Cheap flare:** no halo, 70 light points instead of 140. The missing halo is plain to see: use it only when the star is small.
- **Cheap web:** every third point, 25% wider, 10 slices, glow at a sixth of the resolution.
- **Largest items:** wind and disc samples; the companion's field sum over some 3400 buried poles, which should be baked into one map per star; web points under a pixel, which should be thinned by distance.
- **Memory:** 2.4 million points × 32 bytes = 76 MB for the nebula, against 700 MB before. Still too much: thin by distance and pack to 12 bytes.
- **Not checked:** the cheap settings in motion.

## 6. What we must build

| Piece | We have | Missing | Cheapest → better |
|---|---|---|---|
| Companion bake | `donor_light` | one map per star: temperature, spot, net | map 1024×512 → map plus granules near |
| Fading rim, waves | `soft`, `wave` in `gas.h` | two uniforms in the disc's field | – |
| Bare neutron star | `star3.cpp` | bend table, 4 to 8 caps as uniforms; no marching | one table read a pixel |
| Fireball | `star3.cpp` | bounds in the march, 70 lights | no halo → halo |
| Webs | `web.cpp` | soft points in the point-source pass, sorted into depth slices with the march. **This is the one addition the engine needs** | a third of the points → all, split when near |

## 7. Tests

`tests/test_look3.py`, five classes that run side by side: limb and gravity darkening, spot cover, fading rim, two trailing waves, print curve, bent size, far side visible, Doppler side, cap size, no edge on the fireball, light kept at any distance and pixel size, cage and inward fingers, line colours, dust order, thin shell, and old switches off for the kept views.

All pass: 18 new, 22 of the second pass, 18 of the first, and 12 of `stars-look`.

## 8. What still gives it away

1. **Companion:** spots are a little too round and evenly spread in the chain, and at mid exposure the star is still nearer cream than glowing. No prominences or flares.
2. **Disc:** from above, the texture reads as brushed cloud. The turbulence is still a flat flow with stirring. The rim's brown is partly the dimness of thin gas.
3. **Stream:** the beads are too regular.
4. **Fireball:** the body is evenly bright, and its stripes too parallel. Pair density and temperature across the lines are chosen, not solved.
5. **Column:** the wall's top is a brush of streaks; the falling curtain above it is almost invisible. The disc's inner hole looks like an eye.
6. **Nebula:** some strands near the camera look like wire or hair, and some heads like wool. The skin is too even. Wisps near the pulsar make letter-like marks in the far view, and the X-ray ring's bright knots are too regular. One jet is hard to see.
7. **Nova shell:** knots are alike in shape. The belt is clear only where it is seen edge-on.
8. **Everything:** no real photograph was put beside any of it.

**Next pass:** compare with real pictures once the network allows arXiv, NASA, ESA and STScI · bake the companion · thin web points by distance and check in motion · solve the fireball's skin · a fly-through clip of the nebula.

## Sources

**1** arXiv 2412.16921 (also 2003.09656) · **2** astro-ph/0602393, 0707.0739 · **3** 1302.2621, 1303.1780, 1307.2810 · **4** astro-ph/9708005, astro-ph/9903459, astro-ph/0110197 · **5** Riley 2019, ApJL 887 L21; 1912.05703; svs.gsfc.nasa.gov/13240 · **6** 2609.37928, 2209.12840 · **7** 2309.04855 · **8** 2109.14252, 1605.08022, 2004.09541, 1511.00475 · **9** 1608.04211, 2206.13759, 2506.02288 · **10** 2512.11103, 2406.00172, Hester 1996 (abstract seen in search) · **11** Kirshner 1974, ApJ 194, 323 · **12** 0706.0054, 0909.4689, 1601.00923 · **13** chandra.si.edu/photo/2020/crab3d
