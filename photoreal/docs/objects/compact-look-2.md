# Compact objects, second pass (23 Dec 2026)

Follows `compact-look.md`. Code: `photoreal/tools/objects/compact-look/`. Pictures, clips and every round: branch `cloud/compact-look-2-images`.

**Labels.** SECONDHAND: seen in a search extract, page not opened · DERIVED: computed or measured by our code · PRIOR: memory. **Nothing is READ.** The network rules again refused arXiv, journals and agency sites; only a search service answered. Check any SECONDHAND number before using it as a hard limit.

## Main results

1. **A real flow replaces noise in the disc.** A small gas simulation runs once per object (14 s on four cores) and is kept as looping maps. The renderer reads those same maps at up to three sizes, so fine detail is also flow. The marcher now does 16 map reads a sample, against 24 to 40 noise octaves before.
2. **One density function serves every feeding disc**, from the rim of a binary to three Schwarzschild radii from the hole, and round an X-ray pulsar (`gas.h`). Its inputs are in section 3.
3. **The view near a black hole bends light and is one-sided**, by exact paths and shifts. The dark disc has the right size to 3% (tested).
4. **Colour was hidden by white balance and by hot rims, not by the film curve.** The old balance, 6500 K, sat close to the rim's own colour, and the first systems had rims near 6000 K. A balance near the disc's mean (9500 K) and a dwarf nova late in outburst (4550 K rim) show the range. The old film curve bleached mid tones by under 20%. The new one prints the light's own red to blue ratio within 7% (tested), so nothing is painted.
5. **A bug had made discs 800 times too bright as lamps.** While this pass was being built, the disc's light was summed down inside the white dwarf. It lit companions wrongly until fixed; a test now holds the sum to GMṁ/2R.
6. **Strengths that were chosen by eye are now tied to physics** (section 5).

## 1. How others solved the same faults

| Fault | Source | What we take | Label |
|---|---|---|---|
| Companion surface | Roche tomography of AE Aqr and BV Cen, Watson and others [1] | 18% and 25% of the northern hemisphere spotted; a large high-latitude spot, off the pole; spots at nearly all latitudes; a chain down to the inner point | SECONDHAND |
| Disc texture | Shearing-box studies, Guan and others [2] | density is made of narrow filaments swept back into trailing spirals; the pattern is local; density lives longer than velocity or field | SECONDHAND |
| Disc shocks | Ju, Stone and Zhu 2016, 2017 [3] | spiral shocks matter most in hot discs, turbulence in cool ones; effective viscosity 0.02 to 0.05 | SECONDHAND |
| Moving texture | Water flow by Vlachos 2010 [4] | two copies half a cycle apart pulse. We carry neighbouring frames of one real flow toward each other instead, so nothing pulses | SECONDHAND |
| Near the hole | Bruneton 2020; NASA disc film [5] | stars stay points; knots shear into light and dark lanes; the side coming toward us is brighter | SECONDHAND |
| Star's heat | De Grandis; Igoshev [6] | many small hot regions far apart; hot regions deform along the field | SECONDHAND |
| Stream | Lubow and Shu, as cited in [7]; ZEUS-3D study [7] | narrow, nearly ballistic; the splash is uneven and part flows over the rim | SECONDHAND |
| Column | Zhang, Blaes and others [8] | a shock over a sinking zone; light leaves through the sides; the shock bobs at 10 to 25 kHz; photon bubbles | SECONDHAND |
| Magnetic white dwarf | HU Aqr maps; CYCLOPS [9] | the curtain rises from footpoints all along the stream | SECONDHAND |
| Nova shell | GK Per, Shara; Liimets; Harvey [10] | near a thousand comet-like knots pointing at the star, wavy tails, a boxy cylinder-like outline | SECONDHAND |
| Pulsar nebula | Porth and others 2014 [11]; `nebula-physics.md` | torus, ring, knot and jets from one flow; wisps leave the shock; threads hang inward | SECONDHAND |
| Glitch | Vela after large glitches [12] | no change above 3% was ever seen, so our heat is kept below that (tested) | SECONDHAND |

## 2. The flow (`flow.cpp`)

Two-dimensional gas in (ln r, angle) over the full circle and |ln r| < 0.5, thickness 0.055 r. Orbital motion is removed exactly by sliding rows; the rest is second-order finite volumes, so waves steepen into thin fronts. A heat tracer is carried along and cools.

**The approximation, by name:** magnetic turbulence cannot last in two dimensions. Its stress is replaced by random stirring of about one thickness that rides with the gas for about an orbit. Raw spread of ln(density): 0.39 (DERIVED).

**At any time, with no history.** The disc is cut into rings half a unit of ln r wide. Each runs the stored loop on its own orbital clock and two rings overlap. Between stored frames, the earlier one is carried forward and the later one back by the orbital speed. Tested: contrast and fineness are the same at t = 0 and 10⁶, wakes trail, eddies ride at the orbital rate within 12%, and the loop closes.

Maps: 20 frames × 160 × 1024 × 2 bytes = 6.6 MB. Half size in each direction and 10 frames is 0.8 MB, which is the version for the engine; not yet compared by eye.

## 3. Inputs of the shared disc function

`rd, rin` size · `hr` thickness · `tau` depth at the rim · `tex, heat, levels, dtex` strength and sizes of eddies, torn atmosphere · `shock` spiral arms · `bulge, phi_i, r_i, spot_T, spray, over` landing stream · `warp, warp_ph` · `lit` share of heat from the centre · `Tr` temperature table · `wind` · `line` hydrogen light · `mag…` magnetic white dwarf · `M, bh` hole, bending and shifts · `shutter` motion blur · `step_k` cost. Only `Tr`, `hr`, `tau` and `M` should need to change for a giant hole.

## 4. What was built

| Piece | How | Exact or approximate |
|---|---|---|
| Companion | shape of its lobe; surface from `stars-look`; spots thinned at the pole, added at lower latitudes and in a chain to the inner point; gravity darkening; shadow band; heated face without a hard edge | shape exact; spot layout made up to fit tomography |
| Stream and splash | four braided strands that break into beads; thrown-up gas on tilted orbits, so it arcs and rains back half a turn on | path exact; strands approximate |
| Hydrogen glow | thin gas shines in Balmer lines, opaque gas does not | strength chosen |
| Neutron star | field of about 5600 poles buried along arcs; T⁴ follows the field's angle; heat spread sideways by 80 m; hot spots with soft edges | field exact for its poles; layout made up |
| Glitch | heat along one slipped fault | shape made up, total held below 3% |
| Fed poles | curtains, a shock at 2.9 km, an opaque glowing wall below with rising bubbles, light on the crust | paths exact; column approximate |
| Magnetic white dwarf | each point of the stream feeds the field line through it | dipole exact; taking-over approximate |
| Nova shell | knots a hundredth of the radius across, with wavy tails | made up to fit GK Per |
| Pulsar in its nebula | threads baked in one volume; ring, wisps, torus, jets, knot; `wind.py` inside; one path over ten decades | light totals tied to the Crab |

## 5. Where the strengths come from (`brightness.py`, tested)

| Thing | From physics | Drawn |
|---|---|---|
| Burst flame | 2.55×10⁷ K, Eddington limit for helium | 2.35×10⁷ |
| Swollen star at 66 km | 1.03×10⁷ K, same limit | 0.8×10⁷ |
| Fireball | 1.27×10⁸ K for 3×10⁴¹ erg/s | 0.83×10⁸ |
| Column wall | 6.0×10⁷ K for 2.5×10³⁸ erg/s a pole | 5.0×10⁷ |
| Curtain of the magnetic white dwarf | as bright as a 4200 K surface | set near that by its depth, not measured |
| Pulsar and nebula | 6×10³³ and 1.3×10³⁶ erg/s of visible light (PRIOR) | scaled to them |

The nebula and the pulsar's own light differ by some 10¹⁸ in surface brightness, so each has its own exposure; in the dive clip it closes smoothly.

**Still not true:** stars behind bright surfaces are shown far too bright, as before.  The hydrogen glow, wind haze and torus-to-filling ratio are chosen.

## 6. Rounds

| Round | Worst faults found | Cause and fix |
|---|---|---|
| 1 | furry fine detail; streaks standing up at the rim; flat colour | fine eddies too strong; structure stood in columns, so it now leans with height |
| 2 | beige colour; combed hair on the rim wall; companion lit from everywhere | film curve; lean had the wrong sign; a flat disc sends little light along its own plane |
| 3 | skirt-like rim, hair worse | sign fixed, blunter rim |
| 4 | pink everywhere | hydrogen light only where gas is thin |
| 5 | companion white hot | luminosity bug (result 5) |
| 6 | spots only at the pole; fins at the splash | spots spread to fit tomography; smoother bulge |
| 7 to 9 | camera inside the disc; all red | thinner disc near the hole, X-ray white point at the disc's own temperature |
| 10 to 13 | curtain too bright and pink; stream with a blunt, lumpy start | energy budget; path runs on under the star's surface and gives its own direction |
| star 1 to 3 | polka dots; lanes fully black; column hidden | poles along arcs; lanes at 0.44 of the hot parts; softer bands |
| nebula 1 to 9 | fog; flower-like (kept as `nebula-round-4-worse`); grain; arch over the ring | less filling; middle setting for thread direction; no detail finer than the grid; wisps kept round the ring; torus shown in X-rays |

Clips are 800×450 at 24 frames a second, 10 s each. In the first 60 frames of the hole clip and the first 81 of the disc clip mean brightness stays within 2 to 3% and the change from frame to frame is even, so nothing pulses. The dive clip uses one ray a pixel inside 1.2 parsecs.

## 7. Target list

| Feature | Shown |
|---|---|
| Grooves of many widths, joins, curls, clumps that shear | yes |
| Temperature seen with radius | yes where the rim is cool; an 8 hour black hole system is hot to its rim and stays blue-white |
| Two spiral shocks | weak |
| Stream as a thread, beads, uneven splash, overflow | yes |
| Spots with ragged penumbrae in groups, high-latitude cap, chain | yes |
| Granulation | only when close: cells are under a pixel here |
| Faculae, prominences, filaments | faculae faint at the limb; **no prominences**, though `stars-look` can draw them in H-alpha |
| Bent light, photon ring, one-sided light | yes |
| Belts, sharp dark lanes, small hot patches, soft spot edge | yes |
| Column with height, bubbles, light on the crust | yes; bubbles are lost in the glare |
| Curtain with no disc | yes |
| Comet-like knots | yes; tails faint |
| Threads inward, ring, torus, wisps, jets | yes; jets faint |
| Glitch | yes, made up |

## 8. Cost

Measured on four CPU cores at 960×540, 4 rays a pixel, the disc filling the view. These are CPU times, not GPU forecasts.

| Setting | Steps a ray | Time | Mean difference from reference |
|---|---|---|---|
| Reference: 3 sizes of eddies, steps × 0.45 | 142 | 47 s | – |
| Default: 2 sizes | 87 | 24 s | 0.3% of full scale |
| Cheap: steps × 2.4, no wind, no torn atmosphere | 52 | 7 s | 0.6% |

At normal contrast the three look the same. At 30 times the contrast the cheap one lacks the wind haze and is a little brighter in the middle. **Checked still only, not in motion.**

- *One disc sample:* 16 bilinear map reads and about 150 operations, or 8 reads without relief (DERIVED). The biggest cost is the wind: it keeps every ray busy in nearly empty space. Take it from a small separate map, or drop it below 300 pixels.
- *Near the hole:* 39 to 41 steps a ray, 11 to 15 of them in gas.
- *Neutron star without gas:* no marching. One map read a ray; the map takes under 2 s to make and 4 MB at 2048×1024 as 16-bit.
- *Nebula:* 144 to 242 steps a ray through one 352³ volume. That is 700 MB as floats here, far over budget. Per-direction maps (`nebula-physics.md`, row 1) must replace it.

## 9. What we must build

| Piece | We have | Missing | Inputs, seed | Memory | Cost per covered pixel | Distances | Depends on | Cheapest → better |
|---|---|---|---|---|---|---|---|---|
| Flow maps | `flow.cpp` | WGSL compute, or shipping a few made ones | seed | 0.8 to 6.6 MB, shared by all discs | none; made once | disc > 30 px | – | one set for all → one per object |
| Disc density | `gas.h` | WGSL field in the march | section 3 | T(r) 512 entries, path 434×6 | 20 to 50 samples × 8 to 16 reads | > 30 px | flow maps | cheap setting → default |
| Bent light near a hole | `feed2.cpp` | the engine's one lensing system must supply the ray | M | none | about 25 operations a step | hole > 3 px | lensing | table of bend angles → stepped rays |
| Companion | `stars-look` surface, spot list, heat map | shared bake | masses, period, star seed | 2 maps 512×256 | 1 read | > 10 px | stars | tint → map |
| Neutron star heat | `star2.cpp` `crust` | bake on the GPU | field seed, spots, fault | 2 to 4 MB | 1 read | > 20 px | – | 1024×512 → 2048×1024 |
| Columns, curtains | `feed_star`, `curtain` | bounds in the march | tilt, cut-off radius, rate | none | 60 to 90 steps, about 15 noises in gas | > 50 px | disc | wall as a surface → volume |
| Nebula | `nebula.cpp` | per-direction maps | age, power, seed | must fall 100-fold | 144+ steps | > 30 px | nebula-physics | – |
| Nova shell | `place`, `knots` | sprites for knots | age, seed | 32 bytes a knot | points | > 10 px | point pass | dots → comets |

**Build order:** flow maps · disc in the march at the cheap setting · companion bake · neutron star map · rays from the lensing system · curtains and columns · knots as sprites · nebula after `nebula-physics`. No second tree and no new renderer.

## Weakest points

1. **No source was read in full**, and no picture was compared beside a real photograph; the machine cannot reach any.
2. The flow has no magnetic field and no depth. Its stirring size and strength are chosen.
3. Burst flames are unchanged from the first pass and still look like marbled paper.
4. The nebula's inner threads read as loose red clots, and its outline is too tidy.
5. Discs of hot systems still have little colour, which is right but plain.
6. Bending in `gas.h` is for holes that do not spin.

**Next pass:** a burst front run in the same flow solver on a sphere · prominences from `stars-look` · real pictures beside ours once access is open · the cheap setting checked in motion.

## Sources

**1** arxiv astro-ph/0602393, 0707.0739, 1407.6148 · **2** 0901.0273 · **3** 1604.00715, 1705.00779 · **4** Vlachos, SIGGRAPH 2010 course · **5** 2010.08735; svs.gsfc.nasa.gov/13326 · **6** 2009.04331, 2101.08292 · **7** 0805.0338, astro-ph/9709035 · **8** 2206.13759, 2506.02288, 2012.10501 · **9** astro-ph/9811141, astro-ph/0009411, 0905.3483 · **10** 1204.3078, 1210.5884, 1601.00923 · **11** 1310.2531 · **12** astro-ph/0004015

**To ask for:** access to arXiv, journals and the NASA and ESA picture archives from this machine.
