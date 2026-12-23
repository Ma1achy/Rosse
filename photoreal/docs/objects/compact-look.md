# Neutron stars and feeding binaries worth looking at (23 Dec 2026)

Follows `compact-objects.md` (physics; sections cited as CO). Code: `photoreal/tools/objects/compact-look/`. Pictures and clips: branch `cloud/compact-look-images`.

**Labels.** READ full text · ABSTRACT · SECONDHAND (seen in a search extract, page not opened) · DERIVED (computed by our code) · PRIOR (memory). **No page could be opened in this session.** The machine's network rules refused arXiv, journals, NASA, SIGGRAPH and author sites; only a search service answered. So nothing here is READ. The brief asked for 15 rendering sources read in full: the sources are here, the full reading is not. Check any SECONDHAND number before using it as a hard limit.

## Main results

1. **What was missing was structure and shading, not decoration.** A star became interesting once heat followed a field with many small poles. A lit disc became solid once slopes facing the centre were lit and slopes facing away were not.
2. **Colour comes from the band.** By eye every neutron star is flat blue-white (DERIVED; CO 1). Three X-ray bands shown as red, green and blue give real colour contrast from the same temperatures.
3. **A neutron star has no air to draw.** Its hydrogen atmosphere is 1.0 cm deep at 10⁶ K (DERIVED). It shows only as limb darkening. The exception is a burst that lifts the photosphere: then there is a true, soft, extended atmosphere for some seconds.
4. **Round a young pulsar the glow is real and wins.** In visible light the Crab's magnetosphere gives about 6×10³³ erg/s against 2×10²⁷ from a 10⁶ K surface: 3 million times more (DERIVED from the CO 2 laws). At a spin-down power of 3×10³⁴ erg/s the two are equal. Below that the surface wins.
5. **The companion's shadow band and penumbra come out of the disc itself.** The same density function that is drawn is also marched from the centre to the star.
6. **Turbulence shears but never winds up**, at any time t, with no history (section 5; tested to t = 10⁶).

## 1. How others draw it

| Source | What makes it good, and the method | Cost | Wrong or missing | We take |
|---|---|---|---|---|
| Interstellar / DNGR, James et al. 2015 [1] | Ray bundles, smooth edges, a scene behind; flare simulated apart | film farm | Doppler shifts judged confusing and left out | glare as its own step |
| Nubis clouds, Schneider 2015, 2017 [2] | Low-frequency shape eroded by fine noise; march only where needed | 2 ms, then 1.2–1.8 ms on a PS4 | clouds only | big steps outside, small inside; erode edges |
| Bruneton 2020 [3] | Tables for bent light, stars kept as points | real time | thin disc, no volume | stars are never marched |
| Browser holes: Meridian, vivar, gargantua-webgl, Fizgrad [4] | Noise stretched along the orbit gives streaks; jitter hides bands | Meridian: 600 steps a pixel | painted colour ramps; streaks fixed or winding up | jitter; streaks, but from real shear |
| NASA Goddard disc, Schnittman [5] | Bright knots form, shear into lanes and dissolve | not given | – | knots with a birth, a shear and an end |
| BinSim, Hynes 2001 [6] | The standard X-ray binary picture: star, disc, stream and spot from triangles | desktop | partly transparent surfaces, so hard edges and no depth | list of parts; ours are one medium |
| Curl noise, Bridson 2007 [7] | Small swirls carried by large ones | a few noises | needs a path history for long flows | domain displacement, kept small |
| Advected textures, Neyret and followers [8] | Two copies, reset half a cycle apart and cross-faded | twice the noise | plain cross-fade makes contrast pulse | sine and cosine weights, which keep the variance |
| Glare, Spencer et al. 1995 [9] | Light spread by the eye: a steep core, then a wide skirt | one convolution | – | wide power-law wings on everything bright |
| Production Volume Rendering courses [10] | Emission, absorption and scattering in one march | film farm | – | front-to-back transfer; source function per sample |
| CV discs, Ju, Stone and Zhu 2016–17 [11] | Two spiral shocks; stream makes a bow shock (the hot spot) | cluster | locally isothermal | two trailing arms with a sharp front |
| Stream impact, Armitage and Livio 1996–97 [12] | Overflow above and below the rim; explosion-like when cooling is poor | cluster | – | spray and overflow |
| Warped irradiated discs, Foulkes et al. [13] | Warp shadows the outer disc | cluster | – | warp and self-shading |
| Funnel flows, Romanova and Kulkarni [14] | Two curtains, arc- or ring-shaped spots; "tongues" when unstable | cluster | – | curtains on field lines, arc caps |
| Pulsar PIC, Philippov and Spitkovsky; Cerutti [15] | Light from the separatrix and the sheet, torn into plasmoids | cluster | few spins, scaled fields | sheet surface plus ropes riding outward |
| Burst flames, Spitkovsky 2002; Cavecchi 2013; Eiden, Zingale [16] | Front held by the Coriolis force; hurricane-like flow | cluster | often sped-up spins | front width of about one Rossby radius |
| Crust heat maps, De Grandis; Igoshev; Dehman [17] | Cold belts, many small separate hot patches | cluster | – | heat follows a many-pole field |

**What makes the good ones good:** features with a direction set by the flow; a wide range of brightness; dark lanes as much as bright ones; edges that dissolve; something behind. **What makes them bad:** round noise on a smooth shape, one brightness, hard rims.

## 2. Measured rules used

| Thing | Rule | Label |
|---|---|---|
| J0030 hot regions | a small spot a few degrees wide and a long crescent, both in the same rotational hemisphere; a second team finds two ovals, one very long | SECONDHAND [18] |
| Exact sizes and temperatures of those regions | ours (8° spot, 34° crescent, 1.75–1.9×10⁶ K) are chosen to resemble the maps, not copied from a table | PRIOR |
| Hot patches of tangled fields | 1.7–2.2 times hotter than the rest | SECONDHAND [17] |
| Mountains | ellipticity limit argued between 10⁻⁷ and 7×10⁻⁶, so 1 mm to 8 cm high. Far below a pixel in every view here, so not drawn | SECONDHAND [19]; height DERIVED |
| Rossby radius of the burning ocean | 0.6 km at 300 Hz (3 m deep layer) | DERIVED |
| Radius expansion | static layers reach 50–70 km, winds 100–1000 km; most bursts stay under 100 km | SECONDHAND [20] |
| Magnetar fireball | 0.1–1 MeV inside, a few stellar radii or less across, fed out near its base, shrinks as it cools | SECONDHAND [21] |
| Accretion columns | mound shaped, light leaves sideways, kHz oscillation | SECONDHAND [22]; column itself not drawn |
| IP Peg in outburst | two spiral arms; 5000 K outside to 9000 K inside; arms tighten as it cools | SECONDHAND [23] |
| Companion heat | half of the light absorbed (CO 4) | PRIOR |

Condensed iron surfaces and polarisation are not modelled.

## 3. How it is built

**Star (`ns.py`).** Each ray follows x″ = −3Mh²x/r⁵, the exact light path outside a non-spinning mass, by fourth-order steps. Emission angle, redshift, spin Doppler shift and aberration are applied at the surface. Star images behind come from a table of bend angles, so stars stay points and brighten correctly.
- *Crust:* B = dipole + one quadrupole + octaves of noise, each octave giving a radial part and its along-surface partner. T⁴ ∝ cos²Θ + k⁴ sin²Θ. Dark lanes are where the field lies flat.
- *Burst:* front from an ignition point, bright head, ash cooling and combed into bands.
- *Swollen photosphere:* density r⁻⁴, with streamers. The edge is where the optical depth passes one.
- *Fireball:* closed field lines in one sector, thick, with a scattering skirt; it lights the crust beside it.
- *Accretion:* marched disc cut off at the field, curtains along field lines with density B/v, arc-shaped spots.

**Pulsar (`wind.py`).** Unit: the light cylinder. Inside, the last closed field lines. Outside, the sheet is the surface where the *retarded* magnetic latitude is zero; that is the exact surface of the oblique split monopole. Ropes and knots are noise in (direction, r − ct), so they ride out for ever without history. Flow at 0.88c, boosted by D³. Real pairs are much faster, so a real view would show narrower patches. When the sheet crosses the line of sight the picture brightens strongly, twice a turn: the two pulses appear unforced (`clips/pulsar.mp4`).

**Binary (`feed.py`).** One density function: disc, two shocks, bulge, spray, stream, wind.
- Vertical temperature follows the Eddington law, so limb darkening and the soft rim need no extra rule.
- *Light from the centre:* slopes facing it are brighter; past the thickest ring (0.7 to 0.9 of the disc radius) the surface faces outward and gets 4.5%.
- *Stream:* exact ballistic path, noise in (flight time − t). It leaves at the companion's temperature and warms toward the impact.
- *Companion:* `stars-close` pattern on the exact Roche surface, gravity darkening, heat from 24 source points above and below the disc centre.
- *Wind:* scatters the inner disc's light once. Optical depth about 0.05 for the black hole system.

**Glow, by name.** Halo round every bright thing: telescope and eye glare, 25% of the light in r^−2.25 wings and 3% in a wide haze (chosen strong, not a measured telescope). Blue haze over a disc: light scattered by its wind. Skirt of the fireball: scattered light. Blue sheets of the pulsar: its own light.

## 4. Target list

| # | Feature | Shown |
|---|---|---|
| 1 | Crust with dark lanes and patches at three or more scales | yes |
| 2 | Spot and crescent with ragged, graded edges | yes |
| 3 | Far side visible round the limb; background stars bent | yes, bending shown best in the far view |
| 4 | Burning front with a bright broken edge, cooler ash | yes |
| 5 | Photosphere swollen, soft edge | yes |
| 6 | Fireball with field-aligned streaks, lighting the crust | yes |
| 7 | Disc cut off, curtains to arc spots | yes |
| 8 | Current sheet folded and torn; closed zone threads | yes |
| 9 | Disc rim with no hard edge, shaded | yes |
| 10 | Two spiral shocks | partly: easy to confuse with turbulence |
| 11 | Stream, impact spot, spray, overflow | yes |
| 12 | Shadow band with a penumbra on the companion | yes |
| 13 | Companion spots | yes; the generator's penumbra is large on fast-spinning stars |
| 14 | Companion granulation | no: cells are 1/1000 of the star, under a pixel |
| 15 | Wind | yes, black hole and neutron star systems |
| 16 | Accretion column with height, glitch | no |
| 17 | Magnetic white dwarf | no |

## 5. Structure at any time t

`shear()` in `common.py`. Radius is cut into rings of 0.35 in ln r. Each ring has two overlapping lives of 0.45 orbits. Within one life the noise is turned by the true orbital speed, so it is drawn out into trailing streaks; then it is replaced by a fresh pattern with a new seed. Weights sin and cos keep the variance at one. Cost: four noise stacks instead of one. Contrast and fineness are the same at t = 0 and t = 10⁶ (tested), and it never repeats, up to the 32-bit seed.

## 6. Agreement with the tested totals

18 tests: apparent radius with bending (0.5%); Doppler factor against `neutron.py`; lens images against the weak-field law; face-on disc light against its temperature law (within 25%, because an Eddington atmosphere is limb darkened and coloured, not a flat blackbody); mean of T⁴ under turbulence; Roche surface; stream energy; glare keeps all light. **Not yet tied:** burst, fireball, funnel and pulsar brightness are chosen so that they show; only their temperatures or ratios are physical.

**Sky.** Behind a surface of about 10¹⁰ cd/m² no star field would register. It is shown about 10¹¹ to 10¹² times too bright (DERIVED) in every picture.

## 7. What we must build

Step counts are DERIVED, measured at 320×180. One noise octave is about 90 operations; a gas sample of the disc is 24 octaves unlit and 40 lit.

| Piece | We have | Missing | Inputs, seed | Memory | Cost per pixel covered | Distances | Depends on | Cheapest that looks right → better |
|---|---|---|---|---|---|---|---|---|
| Bent rays round a star | `ns.py` `_row`; CO 3 design | WGSL in the march | mass, radius | none | 19 steps × ~150 ops | star > 3 px | CO 3 sphere | cosine rule at the surface, straight rays outside → full path |
| Crust heat | `ns.py` `crust` | cube map bake | field seed, age | 6×256² R16F = 0.8 MB | bake: 28 noises a texel; draw: 1 read | star > 20 px | – | baked map → live octaves when close |
| Burst flame | `flame` | schedule of bursts from the seed | ignition point, t | none | ~45 noises, once a pixel | star > 20 px | crust | 3 octaves → full |
| Star's plasma: fireball, funnel, envelope | `media` | bounds per part | rates, tilt | none | 50–230 samples × 10–15 noises | > 50 px | march primitive | 32 samples and 4 octaves → full |
| Pulsar wind | `wind.py` | true brightness per band | spin, tilt | none | 130 steps × up to 25 noises | cylinder > 20 px | – | sheet as a surface with one noise → volume |
| Disc, stream, wind | `feed.py` `gas` | WGSL field; half-size march | masses, period, ṁ(t), seed | T(r) 256 entries, path 420×6: 11 kB | 45–67 steps (99%: 126), of which about half in gas | disc > 30 px | one march | 24 steps, 3 octaves, no relief → full |
| Companion | `_donor`, stars-close | shared bake | mass, period | 2 maps 512×256 R16F = 0.5 MB | bake each 10° of orbit; draw 1 read | > 10 px | stars-close | tint by hemisphere → map |
| Below those sizes | CO 4 light laws | – | – | – | one point | any | point pass | mean light of the picture above |
| Glare and film | `common.py` `glare`, `film` | shared tool `cloud/glow` (not pushed yet) | – | – | engine's own blur | all | – | – |

At 24 steps and 3 octaves a lit disc costs about 24 × 12 × 90 ≈ 26,000 operations a pixel. That is heavy. It should be marched at half size and reused between frames. This is an estimate, not a timing.

**Build order:** 1 point light for each kind, from the mean of these pictures · 2 crust map and surface shading · 3 binary disc field in the march · 4 companion map with penumbra · 5 stream and spray · 6 pulsar sheet · 7 burst · 8 funnel, envelope, fireball. No new renderer or second octree is needed. The Roche star and the neutron star are the only hard surfaces; both are one closed-form or short root search inside the march.

## 8. Rounds

1. Star: field-shaped crust. Worst: no sky, marbled flame, fireball off frame. Binary: overexposed, shredded rims, cotton-wool spray.
2. Sky raised, spray stretched along the flow. Worst: stream drawn in rungs, stray blobs (the path looped round the disc), flat blue discs.
3. Path cut at closest approach, rounded rims, relief from the centre's light. Worst: flecks, bands on the far rim, torn shell on the fireball.
4. Jitter, softer fireball, pulsar sheet added. Worst: rim lit from nowhere, sheet too faint.
5. Rim shaded, sheet raised. Worst: noise at the rim, bright clumps in shade, stream brighter than its star.
6. Smaller steps at the rim, shade by position only, stream starts cool, companion heat corrected (it was half), background stars restored close to the star (the lens table had lost them).
7. Clips: camera and sky set at rest while the binary turns; pulsar camera moved out of the wind, which had fogged the view.

## Weakest points

Bright features outside discs and surfaces have chosen strengths (section 6). Discs can still read as cloud, because turbulence is noise and not a flow. Opacity is grey. Bulge and warp are shapes, not solutions. The flame has no shear instability, and its ash still looks a little like marbled paper. Large bright pulses of the pulsar need the display rule of CO 2.2.

## Sources

**1** 1502.03808 · **2** advances.realtimerendering.com s2015, s2017 · **3** ebruneton.github.io/black_hole_shader · **4** project pages on GitHub (descriptions only; no code read or run) · **5** svs.gsfc.nasa.gov/13326 · **6** astro-ph/0110058 · **7** Bridson et al. 2007 · **8** summaries in gamma.cs.unc.edu/turbulence · **9** Spencer et al. 1995 · **10** SIGGRAPH 2011, 2017 courses · **11** ApJ 823, 81; 1705.00779 · **12** astro-ph/9606038, 9709035 · **13** 1001.1520; MNRAS 366, 1399 · **14** 1303.4681, 0802.1759 · **15** 1707.04323 · **16** astro-ph/0108074; 1212.2872; 1912.04956; ApJ abee87 · **17** 2009.04331; ApJ abde3e; 2401.15711 · **18** 1912.05702; ApJL ab50c5 · **19** 2209.03222; 2612.13270; 2603.28857 · **20** 2103.08476; 2501.01488 · **21** 1605.08022; 1705.01130; 2312.14833 · **22** 2206.13759; 2307.02410 · **23** astro-ph/0203388, 0502072

**To ask for:** access to arXiv for this machine; the parameter tables of [18]; film and planetarium production notes in full.
