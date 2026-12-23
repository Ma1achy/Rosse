# One world: stand on a planet, see a nebula, fly to it

23 Dec 2026. Code: `photoreal/tools/objects/one-world/`. Pictures and clip: branch `cloud/one-world-images`. Read `nested-frames.md`, `planet-surfaces.md` and `planet-land.md` first.

**Labels.** READ: full text opened. ABSTRACT: search text of the paper or its record. SECONDHAND: quoted by another source. DERIVED: our arithmetic or a measurement of our own code. PRIOR: from memory. OURS: our choice. **This session could search the web but every paper site refused to open, so nothing is READ.** ABSTRACT numbers need one look at the paper before they are frozen.

## 1. In short

- One address, `OW1:4711/15.467.-227.-9.9/2@-28.0753,85.9366`, gives a galaxy, a star in it, a planet made for that star, and a place on the planet. The same text gives the same ground to the bit.
- From that place, at night, the sky is the galaxy: the renderer's own dust, gas and H II shaders, run on the CPU, plus the galaxy's own stars. Nothing is painted. The nebula over the mountain is region 284 of that galaxy, 445 pc away, and the flight ends inside it.
- Everything is in one unit of light. The sky's surface brightness comes out at about 3e-4 cd/m2 in the band against sunlight of 1.3e5 lux on the same planet (DERIVED), which is what a real dark sky gives (2 to 4e-4, PRIOR).
- Making it one world exposed faults that single pictures had hidden. Three are fixed here (section 6): a nebula that shone 300 times too bright, ground whose roughness depended on who asked first, and a twilight that never ended.
- The renderer's camera starfield cannot do this journey: its stars belong to the camera, not to the galaxy. Section 3 gives the replacement.

## 2. How others do it

| Source | What makes it work | Method, cost | What is wrong or missing for us | What we take |
|---|---|---|---|---|
| Axelsson et al. 2017, dynamic scene graph, OpenSpace (ABSTRACT) | no jitter at any scale | camera attaches to the nearest object, which becomes the origin; floating-point depth, no near or far plane | scenes are separate nodes; light is not carried between them | same idea as `rosse-core/frames.ts`; the test of frame changes |
| Fu and Hanson 2007, power-scaled coordinates (ABSTRACT) | human to universe in one renderer | a fourth coordinate holds the exponent | every shader must know it | nothing; frames are simpler |
| Klashed et al. 2010, Uniview ScaleGraph (SECONDHAND) | hand-over between scales in planetariums | parent scale swapped in flight | swaps are scene changes | names for the stages |
| Sagrista et al. 2019, Gaia Sky (ABSTRACT) | over 1e9 real stars | octree by brightness and space: bright stars in large top cells, faint ones deep; shown by solid angle, faded at the edge; floating camera | catalogue stars only; unresolved light is not made up | the ladder of section 3 has the same shape |
| SpaceEngine developer blog (ABSTRACT) | procedural galaxies with stars | 10-level octree, brightest stars on top | the author reports visible drops in star density in fast flight | the reason to keep the unresolved light |
| Elite Dangerous, 80.lv article (ABSTRACT) | everybody meets the same star | eight-layer sectors, 64-bit addresses, catalogue stars as seeds | sky is a box remade per system | short addresses |
| Schneegans et al. 2025 (ABSTRACT) | right star light at any size | light spread over the solid angle of the drawn dot; compute rasteriser; 50 M stars, about 22 M in view, about 8 ms at 4K on an RTX 4070 Super | stars only | light per solid angle; the cost |
| Alghamdi et al. 2025, Lactea (ABSTRACT) | true spectra of Gaia stars while zooming | multi-resolution map of incoming light that keeps spectra | seen from the Sun only | the cached sky may be mipped in light, not in colour |
| VIRUP 2021 (ABSTRACT) | dust in front of simulated stars | density map marched from star to camera, absorption only | no scattering or lines; one march per star | per-pixel depth knots do this for all stars at once |
| Jensen et al. 2001, night sky (ABSTRACT) | a night with right light levels | catalogue stars, a photograph for the Milky Way, moon, zodiacal light, airglow; airglow about one sixth of a moonless sky | the sky is a picture at infinity | list of components, and the check on airglow |
| Leinert et al. 1998; Masana et al. 2021 (ABSTRACT) | - | measured night sky; V about 21.9 to 22 mag per square arcsecond at a dark zenith | - | the level our sky must reach |
| Smith 2006, 2007, Carina (ABSTRACT) | - | 1e51 photons/s from the stars, 7 to 9e50 by radio; 15 % leaks | - | brightness check of our regions |
| Hillaire 2020 (ABSTRACT) | one air from ground to space | small tables, no high-dimensional ones | clear air only | `air.ts` follows it |
| Karis 2021, Nanite; Losasso and Hoppe 2004 (SECONDHAND) | no pop in detail | choose by pixel error, blend levels | - | blend of page levels |
| Film exposure and flicker work (ABSTRACT, several) | steady video exposure | log-average level smoothed over frames | reacts late | our exposure looks a little ahead, as an operator would |
| Eames "Powers of Ten", "Cosmic Eye" and planetarium flights (PRIOR) | the sense of scale | log flight, one direction, steady pace per decade | cross-fades between pictures at every change of scale | log pace; no cross-fade allowed |

**What gives such flights away** (PRIOR): a sky that does not move until a cut; stars that all grow or fade together; a galaxy photograph that turns into dots; planets lit by nothing; a nebula that is bright from inside; exposure that never changes.

## 3. The stars belong to the galaxy, not to the camera

Found in the code: `stellarLevels` and `SORTED_CELL_OFFSETS_5X5X5` (`camera-starfield.ts`) fill cells of 15 sizes, two cells deep round the camera. A star of level 10 exists only while the camera is within two level-10 cells of it. So the home star vanishes behind a leaving camera, its neighbours are different from outside, and constellations are remade rather than changed. That is fine for decoration and wrong for a place one can return to.

**The ladder** (`ladder.ts`):

- 37 rungs, one per half magnitude of absolute G from -2.5 to 16. A rung's stars live in cells of the one octree lattice, at the level where a cell near the solar circle holds about six. Levels 5 to 10.
- Count, place, brightness and temperature follow from the hash of galaxy seed, rung and cell. Address: `rung.x.y.z.rank`.
- Density and the luminosity function are the renderer's own (`evalLocalGalaxyDensity3D`, `star-counts.ts`).
- An observer walks each rung out to where its stars reach the flux limit. Between one and two times the limit a star fades in.
- **The light that is not drawn as stars is left in the smooth light**: one table, unresolved share against limit x distance squared, for old and for star-forming places, in three bands. Sum of both is 1 to 1e-12 at any limit (test). The 0.5 % of light in stars fainter than M = 16 always stays smooth.
- Brighter stars (M < -2.5) and cluster stars are fixed lists already (`generateBaseStars`, `regionStars`).

At the old home: 5970 stars brighter than 6.5 (the real sky: about 9000), 41 000 brighter than 8, 272 000 brighter than 9.5; 0.3, 1.3 and 8.9 s on one core with no cache.

| | Camera starfield now | Ladder |
|---|---|---|
| Same star for two observers | no | yes |
| Light kept as the limit changes | approximately | exactly |
| Cells near the solar circle for limit m = 9.5 | up to 15 x 125 | 130 000 over all rungs (20 000 for m = 8); 3000 new ones per 10 pc flown (900) |
| Popping | cell edges | none; fades by flux |

## 4. What we must build

| Piece | Exists (checked) | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest that looks right / better |
|---|---|---|---|---|---|---|---|---|
| Star ladder | density and star counts (`camera-starfield.ts:235`, `star-counts.ts`) | cells by rung in the worker; the unresolved table read by the stellar field | galaxy seed, rung, cell | 32 B a star; 300 k stars 10 MB | per star as now; the march gains one table read a step | everywhere outside air by day | none | m < 8 and the table / m < 11 with a disk cache |
| System and body frames | `rosse-core/frames.ts` | systems from star addresses, orbits, spin; speed and near plane by frame | star address | under 1 kB a system | CPU, a few conversions a frame | inside 2000 AU | ladder | as in `address.ts` / tides, precession, eccentric orbits |
| Planet in the frame | pages, ground, air (`planet-surfaces`), land maps (`planet-land`) | GPU version; a transmittance output beside radiance | body record | 125 kB a page; about 1200 pages for five views (150 MB on disk here) | section 7 | under 300 radii | ground design in `planet-surfaces.md` | - |
| Sky behind the ground | dust march and star raster | a sky buffer read where the ground is open; stars multiplied by the air | frame | cube 6 x 1024 x 1024 x 8 B = 50 MB | see section 5 | air and orbit | all above | cached cube with live stars / live march |
| Night light on the ground | constant in `render.ts` | the cube's own irradiance, 9 numbers | cube | none | none | ground at night | cube | constant / cube |
| Exposure through 8 decades | meter in the renderer | look-ahead, slow in night, glare metered with the picture | frame | none | none | whole flight | - | `film.py` |
| Hand-over disc to point | `compose.py` | same in the raster | orbit, albedo | none | none | 300 radii | frames | lit ball / phase curve from the maps |

**Build order:** ladder and its table; system and body frames with speed by frame; sky cube; planet pages on the GPU; exposure; disc hand-over; aurora, weather and the other planets as their jobs finish.

## 5. The night sky

What is in it: smooth starlight with the renderer's dust field in front (all octaves down to the pixel), single stars, the 331 H II regions with front maps for the larger ones, 64 named clouds, diffuse ionised gas, dust scattering, moon, planets, airglow, and the planet's air in front. Stars rise and set because the sky is asked for in the turning body frame.

Approximate or absent: mean light for dust scattering is a coarse table by radius and height; giants' temperatures are a simple relation (PRIOR); no zodiacal light; no neighbour galaxies yet; the bright stars of a cluster light its nebula through the front map, not one by one; no refraction near the horizon.

**A cached sky is allowed for a while.** The nearest star of the ladder is a parsec or two away. A camera with 0.35 mrad pixels sees it move by one pixel after 3.5e-4 of its distance: about 70 AU. Inside the home system the cube therefore needs no remaking, only stars drawn live if perfect points are wanted.

## 6. Proof

`tests/world.test.ts`, 14 tests, and `measure.py`.

| | Asked | Found (DERIVED) |
|---|---|---|
| a | same ground from orbit, plane, standing | one height function. Height differs by less than 1.05 x texel. The summit (4.1 km high, 16 km from the place) stays within two cells of the map each texel size reads. At an earlier site it moved 605 m between the 390 m and the 49 m map, which a careful eye can see: finer maps run the erosion law again |
| b | nebula's direction and light | direction from the turning ground equals the galaxy's to 2e-9 rad. Its line light, summed over the picture and times distance squared, stays the same with distance: 0.765, 0.753, 0.749 at 600, 1250, 5000 pc (an older region: 0.506, 0.511, 0.518). But that is only 31 % of what its photons give (77 % for the older one): 40 % goes in the clump factor `vt_ion_clumps`, whose mean is taken as one although the gas round this region is thin, the rest mostly where the map's own directions use fewer photons than its mean says |
| c | nothing jumps | planet as ground against planet as disc at 299 radii: within 3 % in three bands at phases 30, 80, 120 (`hand.py`; a guessed albedo had been 1.9 times too bright); frame changes agree to 1e-9 of the distance; largest camera turn under 6 degrees a frame at 480 frames; stars move by their parallax only. In the rendered clip (360 frames) the median sky changes by at most 0.11 stops a frame from the star field to the end; the exposure by at most 1.5 stops a frame, once, as the lit planet leaves the picture |
| d | out and back | same height and all channels, to the bit |
| e | 1 cm and 10 kpc in one frame | 1 cm held to 1e-8 m beside a point 1e4 pc away |

**Faults this found**

1. `hii-march.wgsl`: the hot wind's folded inner surface could be deeper than the shell it folds. Regions with thin shells (w = 1 over a quarter of the sky of region 204) gave about 300 times the light of their photons. Fixed: a fold is at most 0.4 of the shell. This is in the live renderer's shader; nebulae there become fainter and must be looked at again on a GPU.
2. `planet-surfaces/height.ts`: the first question about a place made land maps, whose noise counted into the roughness of that place (0.6 instead of 0.005). Fixed.
3. `planet-surfaces/air.ts`: sky light tables never reached zero, so night cloud glowed blue at night exposure. Now bounded by measured twilight.
4. `vt_hii_glow` and `hii-build.wgsl` read the dust field at galaxy coordinates after the merge with nested frames. Fixed.
5. A land-map seam still shows as a thin straight wall in the 10 km picture, lower left (`planet-land`).
6. Plate edges in the first terrain made 2.5 km walls; `planet-land` has replaced them.

Reported, not changed, because the change moves every cluster of every galaxy: `birthplace.ts` and `hii-gpu.ts` call `dustField` without the galaxy's rotation table, the march reads it with the table. At 4000 points the two fields differ by a median factor of 25, so clusters are born in, and regions carved from, clumps that are not where the march draws them. With the table, the twin and the shader agree (median 0.3 %, largest 1.1 %, `run.ts field`).

Also seen: long straight edges in the dust at a few hundred parsecs, in every variant of the march (step, regions, clouds). The shader equals its twin there, so they belong to the lattice noise of the field, not to this code.

Still open: a region's far glow (from its catalogue values) and its map differ in light by up to a factor of 2 until the map has been built once. `cloud/planet-surfaces` brings seven failing catalogue snapshots (`abi-v2`, `galaxy-scene`, `ism-continuity`) that also fail on that branch alone.

## 7. Cost for 3024 x 1890

Operation counts from this code. **Nothing here was timed on a GPU.** Ray counts at half resolution where the renderer marches so today (1.43 M rays).

| Stage | Passes | Work a pixel or ray | Streaming | 60 fps on an M3? |
|---|---|---|---|---|
| Standing | ground march, shade, air, sky cube, stars | about 70 height steps and 35 shadow steps, each two page reads; 24 air steps | pages, then nothing | the ground march is the risk: 5.7 M rays at full size |
| Air, 10 km | same | fewer near steps, more pages | about 200 pages of 45 ms a core when a new region comes in: must be made ahead | same |
| Orbit | same, planet part of the picture | 20 to 40 steps | coarse pages | likely |
| System | discs and points, sky cube | almost none | none | yes |
| Star field, 0.1 to 400 pc | galaxy march, stars | 270 to 330 march steps of 1 to 16 octaves; 60 to 150 k stars | new cells for m = 8: 900 per 10 pc, so 9000 a second at 100 pc/s: the limit must rise with speed | the march as today |
| Nebula, near | march with region | 320 to 530 steps, up to 12 regions | maps: 7 passes each, 2 of 512 | the worst stage: 2 to 3 times the field's march |
| Inside | same | 250 to 280 steps | none | as above |

Where 60 fps would be missed first: nebula filling the view, then ground at grazing angles. The named savings: hold the galaxy march in the sky cube while inside the system; march the nebula at half rate with the renderer's accumulation; start ground rays from a coarse depth.

CPU time of this reference, 4 cores: sky at 800 x 500 rays 25 to 60 s; ground 1600 x 1000 a few minutes the first time, 3 s to 1 min once its pages are on disk.

## 8. Weakest points

- The clouds are the old single shell, thinned round the site so that this night is clear; from orbit that shows.
- Plants, water and weather near the ground are only those of `planet-surfaces`.
- The clip is 640 x 400 with one ground ray a pixel; the exposure and a turn of the head do much of the work between orbit and stars.
- Time stands still during the flight.
- Real photographs could not be opened here, so the pictures were compared with memory only.
- The nebula's light sits in a smooth core plus 24 stars per cluster; from inside the core is a visible ball.

**Next pass:** births on the field the march draws (section 6), then look again at every nebula; the cluster's smooth heart as stars once it is wide on the screen; neighbour galaxies and zodiacal light; weather from `planet-clouds`; a slower exposure from planet to stars; the clip at 1600 x 1000.

## 9. Downloads to ask for

Open access to arxiv.org, diglib.eg.org, aanda.org, apod.nasa.gov and eso.org, to read the papers above and to set pictures beside photographs.
