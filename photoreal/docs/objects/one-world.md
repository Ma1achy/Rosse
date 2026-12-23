# One world: stand on a planet, see a nebula, fly to it

23 Dec 2026. Code: `photoreal/tools/objects/one-world/`. Pictures and clip: branch `cloud/one-world-images`. **Part B, at the end, is the second pass: land, sea, air and weather joined in one march.** Read `nested-frames.md`, `planet-surfaces.md` and `planet-land.md` first.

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

---

# Part B. One world joined: land, sea, air and weather in one march

23 Dec 2026, job `one-world-2`. Code: `photoreal/tools/objects/one-world/world/` (start with its README). Pictures and flight: branch `cloud/one-world-2-images`. Labels as in part A; **SEARCH**: read only as a search summary. Part A's journey to the stars is unchanged; its stand-ins for ground, air, cloud and sea are replaced here, but `journey.ts` has not been moved over yet.

## B1. In short

- Every part now answers to one record and one light. Planet-air's tables light the land, the sea, the clouds, the fog and the haze. One map says how much cloud stands toward the star, and one says how high the mountains' shadow reaches; all of them ask both.
- No part was rewritten. The land parts are asked for pages, the sea part for each sample the camera sees, the cloud part for its density at a point. The march itself is new, about 100 dense lines.
- The land speaks to the weather: air pushed up a slope is damper, so cumulus stands on the windward side; cold air pools in valleys and fogs.
- From orbit to 300 m nothing is swapped: the same pages, cloud field, sun and march make every frame.
- Joining exposed faults no part could see alone (B5). Some were mine; the others are listed for their owners (B6).

## B2. The shared record

`record.ts` and `src/record.rs` read the same `key=value` file; the march hands the merged record to the other programs, so no two can differ.

| Shared thing | Rule | Before |
|---|---|---|
| Radius | `R` in the record; the march refuses an air of another radius | clouds 6371 km fixed, land its own |
| Units | metres, seconds, W m-2 sr-1 um-1 at planet-air's 16 wavelengths; pictures in cd/m2. The cloud field alone is asked in km | clouds 10 wavelengths, sea and terrain RGB, land 10 others |
| Axes | body frame, +z the spin axis, longitude from +x; places in metres east and north of the site, equal distances outward | the sea had its own axes |
| Sun, moon | height and bearing at the site; a moon is a second, fainter star that all is asked for again | per view |
| Wind | the simulated wind at 10 m; a sea breeze and a squall line may be added, since the grid is 200 km. Sea and clouds read the same | sea: a set wind |
| Coast | `shore.ts`: signed distance, depth, sand or rock | a straight test beach; 160 m deep at the shore |
| Exposure | `whiteCard` of `terrain/exposure.ts`, for the ground the camera looks at, moving toward full sunlight with height; film of planet-air | four rules |

## B3. How it goes together

1. **Pages** (`bake.ts`). Squares of 2048 texels about a place, texels halving from 6 km to 0.76 m (Mars: to 2 cm). Each texel holds height, reflectance at 16 wavelengths, slope spread, fresh water, wood, sand. Height and colour come from planet-surfaces and planet-land; crowns, stones, tufts and rock beds from terrain-shared; the shore from `shore.ts`.
2. **Weather.** `Says`, a hook of two calls added to planet-clouds. `lift`: humidity grows by exp(dz / 1.8 km) for air raised by dz (DERIVED from the dry rate and Clausius-Clapeyron at 280 K); dz is the ground here less the ground 8, 18 and 36 km upwind. `seat`: bases follow half the ground's height.
3. **Light.** Shadow-top maps for both edges of the star, seven to nine squares, each fed at its edge by the next coarser. Cloud depth toward the star for each ground point at 15 heights along its own ray: exact for a round planet, so it holds at sunset. Sky seen by ground and water: 128 x 32 rays of the same march, clouds and all.
4. **March.** Air by nodes, cloud by planet-clouds' own stepping and two-depth light, rain and fog as further media. Light is kept as a function of distance, so nine samples of land share three rays, and in motion four pixels share one.
5. **Surfaces.** Land: sunlight past mountain and cloud, sky light by facing, light sent back by the ground around. Water: planet-ocean's slopes and foam under the drawn sky, glitter, bed seen through the water.

## B4. How it was judged

Photograph sites, NASA and paper hosts all refused; only search summaries could be read. So pictures were judged against LOOK.md, against measured numbers, and against memory of photographs. **The side-by-side with real photographs is still owed.**

Numbers taken from search (SEARCH): valley fog holds 0.2 to 0.4 g of water per cubic metre at its core (Strzyzow valley study 2023, and work cited there), so the fog here was thickened from a sight of 250 m to 150 m. Oxygen-poor seas with iron rust in them were probably green, bluish green under a Rayleigh sky (Matsuo and others 2025), which is the young world's sea.

## B5. Faults the joining exposed

| Fault | Seen as | Cause | Done |
|---|---|---|---|
| Unshaded ground got half its sunlight | nothing: only a test showed it | the softening of the shadow map straddled the surface | fixed here. `planet-air/src/land.rs`, a stand-in, has the same form (about a quarter of the light left at 1 m) |
| Combed lines on a storm's face | streaks toward the sun | every ray of the cloud map had its own random offset | one offset for all, finer steps, 3 x 3 blur |
| Plumb curtains in the sky over the range | pale vertical stripes | lifted water was handed to planet-clouds, which reads it as a deep front and draws its sheet as upright columns | hills now speak by humidity alone |
| Surf as contour lines | even white rings round every bay | crests followed distance to the shore | a swell with a direction, shelter behind land, crests that rise and die along the shore |
| A line in the sea 6 km out | step in depth | depth profile ended there | blended |
| Dead calm sea on a summer evening | glass | a 200 km grid has no sea breeze | breeze in the record (OURS) |
| The sea drained away with the newest land maps | lagoons and mud where the bay was | planet-land's v20 maps: glacier ice filled everything below sea level up to 0 m (a list that starts at 0), and every hollow a little | mended; planet-land found and mended the same in its v21, which is merged here. Our test for it stays |
| Legs under the edge of cumulus | one small cloud on stilts | bases were lifted over land only where a column held cloud, so a base jumped between neighbours | empty columns are lifted too |
| Ground of the first young-world site lay inland | no sea within 200 km | that site was chosen on the old globe map; land maps have changed since | home coast used instead |

## B6. What each part should take over

**planet-clouds**
1. Keep the hook `Says` (`clouds.rs`): `lift` before `column`, `seat` after.
2. Thick ice (depth over 4) and the smooth deep front are upright columns when seen from the side. They need slant or structure in height.
3. `cloud_to_star` here and the new `sunvol.rs` there do one job. Keep one. Along-ray storage stays exact at a star 5 degrees high; theirs has more levels.
4. Lumps on tall towers repeat at the size of the billow block.
5. A page costs about 0.15 ms a column on one core: 1.5 to 5 minutes a weather on four. It is the slowest part of a new place.
6. Squall lines and sea breezes are added by hand in the record; the climate stage could make them where land, sea and heat allow.

**planet-land, planet-surfaces**
0. The pictures were made on v20 maps with the ice mend; v21 was merged after them: baked again, the coast keeps its place (0.2 % of the cells of a 25 km square change between land and sea at 12 m, height differs by up to some 14 m in one cell of a hundred, on slopes). One small thing remains there: over land without ice a skin of up to a few metres can still fill small hollows (`land.ts`, ice depth is smoothed ground less ground; ours was multiplied by smooth(0.5, 6, coarse ice)).
0b. Part A's test of its mountain asks that the summit seen by a walker lies within 150 m of the one seen from a plane. On v20 maps the ridge's highest point moves 618 m between texels of 75 and 12 m, to a top 3 m lower, and the old top loses 120 m. **This test fails and was left failing.**
1. Near the shore the sea floor should be `shore.ts`'s: the maps drop to some 160 m within a cell or two.
2. `ahead` now takes a `World`. The cache folder is named by the world's name; two seeds with one name would share it (`record.ts` renames).
3. Bare rock is too pale and warm (limestone 0.32 at 0.55 micron, no weathering). A coat of 0.13 grey is laid over it here.
4. `Scene` asks for the ground at its eye when made, which solves fine maps even for a globe.
5. Deltas appear as bare land on 390 m maps and as channels from 97 m on: from high up the coast changes a little on the way down.

**terrain-shared**: at full density every crown stands: thinned to 0.8 here, with stands of differing tone. Steep rock (`faceOut`) is laid into the pages as height; true overhangs need the solid itself.

**planet-ocean**: `surf` wants a curved coast, direction and shelter as its own inputs (`sea.ts` works round it). From 130 m up the waves are slopes only; the crests do not hide each other.

**planet-wind**: a sea breeze near coasts without a hand-made page; note that its maps start at longitude 0, planet-clouds' at 180 W.

**planet-air**: four bands (its section 5) instead of 16 would cut the march's arithmetic by about three; `airs.py` adds the young world's record.

## B7. Rounds

| Round | Worst faults seen | Changed |
|---|---|---|
| 1 | coast in milk: haze far too thick for the light; surf like contour lines; land from orbit flat | planet-air's haze as recorded; swell with a direction and shelter; more page levels |
| 2 | storm face combed toward the sun; pale curtains over the range; fog a grey lid | one offset for the cloud map; hills speak by humidity; fog thickened to measured water |
| 3 | cloud over land stippled; line in the sea 6 km out; Mars-like ground a black slab; night too bright, sea without moon glitter | several marches a pixel where there is cloud; depth blended; exposure for the ground looked at; moon as a second star |
| 4 | exposure jumped between the ground's rule and the orbit's; young world a copy of home in brown | rule moves with height; gullies on bare ground, black sand, green sea |
| 5 | with the parts' newest versions the sea vanished; one cloud on legs; a kink in the surf; Mars-like sky burnt out | ice mend; empty columns lifted; crests ignore corners far out; graduated filter, stated |

It got worse once, in round 5, and only because the parts were fetched again: no test of the land showed it then, one picture did. It has a test now.

Against LOOK.md's list: one air and one sun in every picture, checked by tests; no hard edge between haze and sky; no swap between orbit and ground. What fails the list is in B10.

## B8. Tests and the flight

| Suite | Result |
|---|---|
| `one-world/world`: `cargo test --release` | 9 of 9: the drawn sky sheds the light the air part promises; haze joins sea and sky without a line; a mountain shades as far as it should; the shared cloud map agrees with marching; cloud dims what lies under it; air rises to windward; pages cross over without a step; exposure runs smoothly from orbit to ground; the camera's curve |
| `one-world/world/tests/coast.test.ts` | 4 of 4 |
| planet-clouds with our hook | 18 of 18 |
| planet-land, with a new test (no ice on the sea floor), and planet-surfaces | 26 of 26, 29 of 29 |
| planet-ocean, planet-wind, terrain | 11, 8 and 12, all pass |
| Part A, `one-world/tests/world.test.ts` | **13 of 14.** The summit test fails on the v20 land maps (B6); not run again on v21 |

**The flight:** 360 frames, 1280 x 720, 24 a second, from 6000 km to 300 m, one march for each two by two pixels. `watch.py` compares every frame with the mean of its two neighbours on the light itself, before exposure, in 16 x 9 tiles; all 360 frames were also looked at on contact sheets, and the worst ones side by side at half size.

| | Measured |
|---|---|
| Whole picture, frame to frame | median 0.010 stops, largest 0.035 (frame 263, passing the high cloud) |
| A tile against its neighbours in time | median 0.003 stops, 99 % under 0.087, largest 1.13 |
| Frames above 0.5 stops | 9 frames: clouds leaving at the lower edge (299 to 312), the skimmed cloud (320), the wooded headland coming in at the corner (339) |
| Seams between page levels, pops of land or cloud | none found |

Two faults were found this way. The first version turned a full circle between 9 and 12 s, because the heading went from 6 to 352 degrees the long way; the program now takes the short way. The second remains: at frame 320 the camera skims a cumulus, and for one frame its rim is a straight upright pane.

## B9. Cost at 3024 x 1890

5.72 million pixels. **Operation counts from this reference, one march a pixel; nothing was timed on a graphics card.** The reference itself, on 4 cores at 1600 x 900 with up to three marches a pixel, takes 1 to 13 minutes a picture.

| View, 640 x 360, one march a pixel (counted) | Land ray steps | March steps | of these in cloud | Air nodes | Cloud column reads |
|---|---|---|---|---|---|
| Orbit, 400 km | 5 | 86 | 6 | 50 | 45 |
| 10 km | 16 | 176 | 34 | 55 | 207 |
| Coast, 300 m | 26 | 109 | 12 | 34 | 73 |
| Valley with fog | 15 | 38 | 5 | 30 | 0 |
| Storm | 33 | 240 | 92 | 43 | 536 |
| Mars-like, standing | 44 | 40 | 0 | 41 | 0 |

In the table below the work is that of the coast; the storm stands in brackets. "Shared" assumes the list under it: marches at half size each way with a quarter of the rays a frame, so 0.36 million rays. All its totals are DERIVED.

| Part | What a frame would do | Work a pixel, reference | A frame at full size | Shared or cached | With that, a frame | Memory |
|---|---|---|---|---|---|---|
| Land: finding the ground | march through height pages | 26 (33) height reads | 150 M (190 M) | start from last frame's depth, some 8 reads (PRIOR) | 46 M | land pages: 14 squares of 1024^2 x 12 B, 176 MB (the reference holds 1.4 GB) |
| Land: colour and light | one pass | colour, normal, two maps, sky: about 12 reads | 41 M (60 % land) | sky light in the page | 41 M | in the pages |
| Air and haze | in the one march | 34 (43) nodes x 16 wavelengths | 195 M nodes (246 M) | half rate, four bands | 12 M nodes (15 M) | tables 0.5 MB |
| Cloud | in the one march | 73 (536) column reads, about 6 texture reads each | 2.5 G texture reads (18 G) | half rate | 0.16 G (1.15 G) | weather pages 110 MB (planet-clouds) |
| Fog, rain | in the one march | a few steps more | in the above | same | same | none |
| Cloud depth toward the star | compute, by slices | - | 1.3 M ground points x 15 heights = 20 M | a sixteenth a frame | 1.3 M points | 20 MB at 8 bits |
| Mountain shadow tops, two edges | compute, by slices | - | 9 squares of 1024^2 x 2 = 19 M cells | 1 in 64 a frame | 0.3 M cells | 38 MB |
| Sea | one pass, tiles made before | about 30 tile reads (planet-ocean) | 67 M for 39 % of the picture, 470 M flops of transforms | only bands a pixel can show | about 40 M | 42 MB |
| Mirror and shade panorama | compute | - | 4096 rays x 110 steps | a quarter a frame | 0.1 M steps | 0.03 MB |
| Glare, film, exposure | as the renderer does now | - | - | - | - | - |

**What must be shared or kept for 60 frames a second on a laptop** (16.7 ms for everything, so some 10 ms for the planet):

1. **One march for air, cloud, fog and rain,** at half size each way, a quarter of its rays each frame, the rest carried over from the last frames. Full rate for cloud is out of reach: planet-clouds' own estimate for the ground view is several times the budget (its section 13).
2. **One map of cloud depth toward the star,** read by land, sea, fog, haze and the clouds themselves. Without it each of them would march to the star.
3. **One shadow-top map of the land,** read by the same five. It changes only as the star moves.
4. **Pages of land and weather made ahead by workers.** One page here is seconds of CPU; a fast descent needs the next ones asked for before they show.
5. **Air tables in four bands,** made once a planet.
6. **One small panorama of the drawn sky** a few times a second: the sea's far mirror, the light on shaded ground, the glow on cloud bases.
7. **Sky light stored in the land page,** and land rays started from last frame's depth. planet-land finds a third of its reads left after that (DERIVED there).
8. **Wave tiles for the sea,** and only the bands a pixel can show.

Missed first: standing under a storm, then cloud from an aircraft, then ground at grazing angles. Orbit is likely safe.

## B10. What still gives it away

Judged from the pictures, worst first.

1. **Nobody has held them beside photographs.** The network refused every picture source.
2. Storm: soft upright drapery in the shaded middle of the towers, lumps of one size, no shelf cloud under the front.
3. Surf: crests are still thin drawn lines, now broken and turned, but without bulk; from 300 m a crest does not hide what is behind it.
4. Woods: crowns are bumps in a height map, too alike, without trunks or gaps of light at the edge.
5. Slopes of rock beyond some 2 km are pale and soft like cloth; page texels are too coarse there.
6. Young world: steep gullied ground breaks into needles and lace where a height map cannot overhang; the near ground is smooth like clay.
7. Fair-weather cumulus are of similar size and evenly strewn, seen best from orbit.
8. The Mars-like floor is short of small stones and ripples near the feet; mountains far off are plain shapes.
9. Night: random stars, not the galaxy of part A; airglow is one even shell and too tidy.
10. River mouths have no plume of mud; the delta's channels are clear water.
11. Weather is frozen during the flight; only the sea moves.
12. Set by hand: fog's depth, sea breeze, shear, squall line, height of swell.
13. The coast changes a little between 390 m and 97 m maps on the way down.
14. A cloud that touches the camera can show one straight edge (flight, frame 320).

## B11. What must be built, next pass

| Piece | Exists | Missing | Depends on |
|---|---|---|---|
| The one march in WGSL | `src/march.rs` | port; half rate with carry-over; four bands | page pools |
| Page pool | `bake.ts`, `src/ground.rs` | worker that fills it ahead of the camera; height, colour, masks in 12 bytes | planet-land in a worker |
| Star maps | `src/ground.rs` (shadow tops), `src/join.rs` (cloud depth) | compute passes, renewed in slices | pages |
| Weather by coast and hill | `Says` | breeze, squall and fog from the climate stage | planet-clouds, planet-wind |
| Sea mesh near the shore | slopes only | crests as geometry, breaking | planet-ocean |
| Journey from the stars | part A's `journey.ts` | use this planet, its exposure rule and part A's sky at night | both |

**Next pass:** photographs first; then towers, surf and crowns; then the journey of part A through this air.

**Downloads to ask for:** commons.wikimedia.org and upload.wikimedia.org, eol.jsc.nasa.gov, images.nasa.gov, mars.nasa.gov, arxiv.org.
