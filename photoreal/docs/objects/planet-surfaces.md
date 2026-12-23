# Planet surfaces: land, ice, lava and oceans

23 Dec 2026. Reference code: `photoreal/tools/objects/planet-surfaces/`. Pictures: branch `cloud/planet-surfaces-images`.

**Labels.** READ: full text opened. ABSTRACT: search text attributed to the paper or its record. SECONDHAND: another source quotes it. DERIVED: our arithmetic or a test here. PRIOR: from memory. OURS: a choice of our own. CODE: seen in this repository. **This session's network refused every outside site, so nothing is READ.** Numbers marked PRIOR or SECONDHAND need one look at the paper before they are frozen into a shader.

## 1. The hard surface: what has to be added

### What the renderer does today (CODE)

| Fact | Where | Consequence |
|---|---|---|
| The march runs at half resolution, jittered and averaged | `dust-volume-march.wgsl:819-834` | A cliff edge or horizon found there would be two pixels wide and would smear in motion. The surface must be found at full resolution |
| A march ray has no end distance of its own; it stops at the system's box or when the dust is opaque | `dust-volume-march.wgsl:841` (`ks_ray_geom`), `:314` | One number per ray is missing |
| What a ray hides is one grey dust depth, in eight knots | `tile-radiative-raster.wgsl:31-74` | An opaque wall cannot be a very large dust depth: knots of the four neighbours are blended, so stars would leak along every edge |
| Stars take the dust at their own depth | `tile-radiative-raster.wgsl:67`, used in `raster_tile` | They only need one more comparison, against the surface distance |
| Objects hang on octree nodes as records of a kind | `volume/layout.ts:62` (`VtPrimKind`), `volume/prims.ts:58` (`attachPrims`) | A planet is one more kind |
| Pages live in fixed pools with slots | `volume/pool.ts` | Height pages are one more group |
| The march uses 6 of 8 storage buffers | `vt-traverse.wgsl:82` | Surface work belongs in its own pass, not in the march's bindings |
| Near plane at least 1.5e-4 units (0.7 pc) | `renderer.ts:1473` | Nested frames come first (`docs/nested-frames.md` on `cloud/nested-frames`) |

### The choice

| | A. March height pages | B. Triangles with level of detail | C. Hybrid (triangles start the ray, or choose per tile) |
|---|---|---|---|
| Edges and silhouettes | exact to the pixel at any distance | exact to the triangle; needs about one triangle per few pixels | as A |
| Overhangs, caves | no; needs a distance field in a node | yes, but the generator must make them | as A |
| Shadows | same march toward the light, penumbra included | a second system: shadow maps from metres to 10,000 km | same march |
| Curved rays (lenses), reflections | any ray | camera rays only | camera rays only for the start |
| Volumes in front and behind | same ray, one distance | depth buffer copied over | both |
| Second hierarchy | none: pages are octree cells | yes: patches or a bisector tree | yes |
| Memory | pages only | pages, plus vertices, plus the tree | all |
| Portability | compute and one texture format | vertex pipeline; fine everywhere | both |
| Work | pixels x steps | triangles + pixels | least of all at grazing views |
| Reported | about 30 fps at 1920 x 1080 with under 1 px error on 2009 hardware (Dick, Krueger, Westermann 2009, ABSTRACT); scales better than triangles below a pixel | planet-wide bisector tree updated in under 0.2 ms on console-class hardware (Benyoub and Dupuy 2024, SECONDHAND) | 2 to 4 times faster than either alone (Dick et al. 2010, ABSTRACT) |

A 2026 WebGPU comparison of six ways to draw layered height fields found an adaptive triangle mesh fastest on every device tried (2608.17390, ABSTRACT). That map is flat, small and fixed, and its shadows are not from a 10,000 km horizon. It is still a warning: **if marching misses its budget on the M3, add triangles only as a ray start (C); never as a second world.**

**Recommendation: A, with last frame's distance as the ray start.**

### The smallest addition

1. **One record kind, `SOLID`,** on the octree nodes the body overlaps. It holds the body's frame, radius bounds, seed row and light list.
2. **The body is its own system of the same octree,** in its own frame, root cube just holding the body, down to 1 cm texels at level 25. Traversal, exits and cell keys are the ones the march has.
3. **Surface pages are columns of octree cells.** In the cube-face sector where axis *a* is the largest part of the direction, all cells with the same two other indices share one page. Its key is (frame, axis and sign, level, i, j). It holds the height of the surface over those two coordinates. The stretch is at most sqrt(3) (DERIVED). There is no quadtree beside the octree: a page is a slot word on the column's cell, as a dust brick is on its node.
4. **One full-resolution pass, `solid`, before the march.** It writes surface distance and coverage, then shades. The march reads the *farthest* distance of its 2 x 2 pixels and stops there. The star raster and background test against the pixel's own distance.
5. **One compositing rule:** pixel = march light in front + dust transmittance to the surface x coverage x surface light + (1 - coverage) x what is behind.
6. **Light is shared.** The surface asks the same star records and the same dust depth for its light, and the atmosphere job for sunlight, sky light and haze.

Far away there is no surface pass at all: a disc integral gives a point (section 7).

**Half-resolution haze over a full-resolution edge.** The march stops at the farthest of four pixels. A near pixel in the same block would then receive haze from beyond its own surface. The fix is to store the haze as a function of distance, as the eight dust knots already are, and evaluate it at the pixel's distance. For air, the atmosphere's own tables do that better.

## 2. Terrain

One height function of (direction, footprint). It returns height, the slope variance it left out because it is smaller than the footprint, and material weights. Every feature below is a closed function of place and seed; cells are looked up in a 3D lattice cut by the sphere, so there are no poles or seams.

| Feature | Rule | Basis |
|---|---|---|
| Relief limit | h g = constant for the same rock: about 10 km on Earth, 18-26 on Mars | Weisskopf's argument, SECONDHAND; Venus 11 km, Mars 21, Io 17 observed against 7.5, 18, 37 (SECONDHAND). It is a ceiling, not a prediction |
| Large scale spectrum | height power per degree falls as l^-2 from l = 5 to 100 for Venus, Earth, Mars | 2201.05636, ABSTRACT |
| Roughness exponent | H = 0.5 Earth and Mars, 0.3 Mercury, 0.2 Moon above 10 km; Moon below 1 km: 0.95 highlands, 0.76 maria | Landais et al. 2018 (1805.11249), ABSTRACT; Rosenburg et al. 2011, ABSTRACT |
| Crater numbers | Neukum polynomial of 11th degree, times N1(t) = 5.44e-14 (e^(6.93 t) - 1) + 8.38e-4 t per km2 | constants from 2303.17736 (ABSTRACT); polynomial from a package citing Ivanov et al. 2001 (first terms SECONDHAND, rest PRIOR) |
| Crater shape | depth 0.2 D for simple craters, flatter above the change at D ~ 1/g; Moon 15-19 km; icy moons 4 km at 1 m/s2 | Pike 1977 (ABSTRACT); 2309.03861 (ABSTRACT); fits 0.196 D^1.01, 1.044 D^0.301, rims 0.036 D^1.014, 0.236 D^0.399 PRIOR |
| Crater wear | diffusion at 5.5 m2/Myr for 1 km craters: 52 % of the depth left after 3 Gyr, 7 % for 300 m | Fassett and Thomson 2014, ABSTRACT; rate depends on size (Fassett et al. 2022, ABSTRACT) |
| Crowding | density stops at a few per cent of full packing, slope -2 | Gault 1970, SECONDHAND; 1902.07746, ABSTRACT |
| Plates | cells with rotation poles; age from distance to ridges; depth 2600 + 350 sqrt(age) m; mountains, trenches and arcs where they close | depth law PRIOR (Parsons and Sclater 1977) |
| Rivers | points linked to the lowest neighbour, then finer points to the network, distance to the tree carves valleys | in the family of Dendry (Gaillard et al. 2019: 10 s for 512 x 512 on four cores, ABSTRACT) and Genevaux et al. 2013. Analytic stream-power solutions exist but need a grid and iterations (Tzathas et al. 2024, ABSTRACT) |
| Hillslopes | gradients pile up at 30-35 degrees; mean seldom above 35-40 | Montgomery 2001, DiBiase et al. 2012, SECONDHAND |
| Dunes | first wavelength proportional to grain size x grain density / air density; giant dunes 300 m to 3.5 km, set by the boundary layer depth | Claudin and Andreotti 2006, Andreotti et al. 2009, ABSTRACT. 20 m on Earth PRIOR |
| Rocks | area covered by rocks wider than D: k exp(-(1.79 + 0.152/k) D) | Golombek and Rapp 1997, ABSTRACT |
| Ice shell | double ridges 1-2 km across, tens of metres to about 100 m high, rafts in low matrix | Galileo captions, ABSTRACT |
| Lava crust | surface temperature 303 - 140 log10(hours) C; crust grows as sqrt(t) | Hon et al. 1994, SECONDHAND; first seconds by conduction OURS |
| Small bodies | radius as a function of direction: ellipsoid, a few huge craters, then the same crater and rock layers | OURS; two-lobed bodies need two records |

**What procedural versions usually get wrong** (PRIOR, and what the tests here are for): noise with one roughness everywhere; craters all of one age and pasted on top of each other in the wrong order; crater counts that fade out below a chosen size; valleys that do not join; mountains with no relation to coasts; detail that brightens or darkens as it is filtered away; seas that glitter at a distance; a sharp terminator in the wrong place; snow painted by height alone.

## 3. Materials

Reflectance curves at ten wavelengths from 0.35 to 2.2 micron for basalt, anorthosite soil, mare soil, Mars dust, quartz sand, granite, wet soil, grass, forest, coarse and fine snow, blue ice, salt-stained ice, sulphur and glassy lava. Typed from memory of library spectra: PRIOR. They are scaled so that the Moon's and Mars's measured albedos come out right.

| Effect | Rule | Basis |
|---|---|---|
| Airless soil | Hapke: single scattering with backward lobe, shadow-hiding surge B0/(1 + tan(g/2)/h), multiple scattering | nine-parameter lunar maps exist (Sato et al. 2014, ABSTRACT); numbers used are PRIOR |
| Snow | dark at 1.03 micron as grains grow; visible hardly changes | Wiscombe and Warren 1980, ABSTRACT |
| Rough rock and soil | slopes smaller than a pixel become a slope variance; the plain law is averaged over that distribution with its shadows | exact up to the single-bounce, uncorrelated-height assumption; energy-keeping fits exist (Portsmouth et al. 2025, 2410.18026, ABSTRACT) |
| Rough regolith in heat | 20-30 degrees rms at the smallest scales | Diviner, EGU2013-10871, ABSTRACT |

## 4. Liquids

| Piece | Rule | Basis |
|---|---|---|
| Wave energy | fully grown gravity waves by wind and gravity, plus a short-wave part, cut at the capillary scale | Elfouhaily et al. 1997, ABSTRACT for the structure; constants PRIOR |
| Total slope | 0.003 + 0.00512 U; along the wind 0.00316 U, across 0.003 + 0.00192 U | Cox and Munk 1954; 3.16e-3 SECONDHAND, rest PRIOR. Satellite check nearly linear too (2210.05456, ABSTRACT) |
| Waves against slopes | waves longer than the pixel are geometry, shorter ones are slope variance in the reflection | Bruneton, Neyret, Holzschuch 2010, ABSTRACT |
| Foam | 3.84e-6 U^3.41 of the area, reflectance 0.22; none below about 3.7 m/s | Monahan and O'Muircheartaigh 1980; Koepke 1984; Callaghan et al. 2008, SECONDHAND |
| Water colour | absorption least at 418-420 nm (0.0062 /m) | Sogandares and Fry 1997, ABSTRACT; Pope and Fry 1997 numbers PRIOR |
| Methane | waves start at 0.4-0.7 m/s; grown height 0.2 U^2 m | Hayes et al. 2013; Lorenz and Hayes 2012, ABSTRACT/SECONDHAND |
| Sea ice | open water 0.07, bare ice 0.5-0.7, snow-covered 0.6-0.85 | Perovich, ABSTRACT |

## 5. Heat and night

Every surface point has a temperature and glows as a Planck spectrum times emissivity, from radio to visible. Airless ground follows a one-dimensional heat equation with thermal inertia 55 J m-2 K-1 s-1/2 and a 7 cm density scale (Hayne et al. 2017, 1711.00977, ABSTRACT). Observed: near 400 K at noon, under 100 K at night (Diviner, ABSTRACT). Io sends out about 62 TW from volcanoes, half of it from 1.2 % of its surface (Veeder et al. 2012, ABSTRACT). Night light comes from the same light list as the day: moons, parent planet, star field, airglow and aurora from the atmosphere job.

## 6. Climate

A one-dimensional energy balance by latitude (infrared loss A + BT, heat diffusion, ice and cloud albedo) gives the zonal temperature at any sunlight and tilt. Low tilt gives polar caps, high tilt ice belts (Rose et al. 2017, ABSTRACT). A = 203.3, B = 2.09, D about 0.6 are PRIOR. Height, distance from the sea and rain shadow act on top. Temperature and rain then choose sea ice, snow, desert, grass, forest (Whittaker's diagram, SECONDHAND) and hand a cloud fraction to the weather job, so deserts and clear sky agree.

## 7. Far away: point, disc, globe

- **Point.** Flux = p x phase(angle) x (R/d)^2 x starlight, plus Planck light of the day-side and night-side temperatures. The phase curves of section 9 are the table: 9 angles x bands per body, made once from the globe. The planet's light is reflected starlight, so nothing is debited from the galaxy; it is under 1e-9 of the star.
- **Disc, 1 to 30 pixels.** The coarsest six pages (64 x 64 texels each) shade a smooth sphere. Slope variance stands for all relief.
- **Globe and closer.** The full march. Every level hands its missing detail on as slope variance, so nothing pops and nothing brightens (section 9).

## 8. What we must build

Operations are counted from the reference code. A noise octave is about 150 (as in `docs/nested-frames.md`). "Screen" is 3024 x 1890, 5.7 M pixels. No GPU version exists; **no timing here is a GPU timing.**

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Distance | Needs | Cheapest that looks right; better |
|---|---|---|---|---|---|---|---|---|
| Body frame and speed | nothing in this tree; frames on `cloud/nested-frames` (`src/rosse-core/frames.ts` there) | star-system and body frames as content, near plane per frame | system record | 0.5 kB per system | CPU only | all | nested frames merged | body fixed to stars; then spin |
| `SOLID` record | record kinds `volume/layout.ts:62`, attach `volume/prims.ts:58` | the kind, radius bounds, light list | planet list of the star | 96 B record + 1 kB rows | one sphere test per ray | under 1e6 radii | body frame | sphere only |
| Large-scale maps | none | plates, climate, regions, basins (`worlds.ts`, `climate.ts`) | mass, radius, age, star, seed | 6 x 256^2 x 16 B = 6 MB per body near by | 40 to 60 octaves a texel, once; the energy balance on the CPU | globe and closer | record | bake once; animate climate never |
| Surface pages | slots `volume/pool.ts`; residency `volume/residency.ts` | a 2D page group, column keys, feedback of missing pages from the ray | maps + cell key + seed | 67^2 texels x 8 B packed = 36 kB; **2048 to 3072 pages = 74 to 110 MB, and only with the savings below the table** | bake 3 to 8 k operations a texel, 15 to 35 M a page; at most 8 a frame = 0.3 G | under 100 radii | maps | parent page resampled + one new octave (about 5 times cheaper) |
| Per-page lists | cloud attach on nodes `prims.ts:58` | craters, river links, cracks, stones per page, by CPU worker or a list pass | cell key + seed | 2 to 8 kB in flight | 10^3 to 10^4 cells per page | as pages | pages | craters and rivers first |
| `solid` pass | ray set-up `dust-volume-march.wgsl:819` | full-resolution march over pages; last frame's distance as start; writes distance, coverage, normal, material | pages | 5.7 M x 16 B = 91 MB, or 46 MB packed | 100 operations a step; 2-12 steps from orbit, 20-50 at the ground without a start, aim 6 with one: 3.4 G a frame | under 1e4 radii | pages | half resolution inside, full on edges |
| March stop | `dust-volume-march.wgsl:841`, knots `tile-radiative-raster.wgsl:31` | read farthest distance of 2 x 2, end the ray there | solid distance | none | 4 loads a ray; saves all steps behind the ground | any | solid pass | - |
| Stars and background behind | dust depth `tile-radiative-raster.wgsl:67` | multiply by 1 - coverage beyond the surface | solid distance | none | 1 load a pixel, 1 comparison a star | any | solid pass | - |
| Sunlight and shadow | point light from stars; no surface light | star disc light, page-baked sun visibility, short march near by | light list | 1 more channel a page | 30-80 steps a point; baked and refreshed at 8 pages a frame: 0.2 G | globe and closer | pages, air tables | horizon from coarse pages |
| Ground light law | none | soil law, rough facets, spectra by band (`materials.ts`) | page channels | 24 spectra x bands: 1 kB | 9 facets x 40 operations x bands, about 1.5 k a pixel: 8.6 G; one-facet fit 5 times cheaper | all | solid pass | fitted rough law; nine facets as raw mode |
| Air on ground | none | sunlight, sky light, haze, sky by direction | atmosphere job | theirs | theirs | all | `planet-atmospheres` | our plain version (`air.ts`) |
| Sea | none | spectrum table, drawn waves, glint, foam, ice (`sea.ts`) | wind, gravity, liquid | 160 floats; wave texture 3 x 256^2 x 8 B = 1.6 MB | reference: 110 waves x 25 = 2.8 k a point; with wave textures about 200; glint and sky 1.5 k a pixel | 0-20 km drawn, beyond that variance only | solid pass, air | variance only, no drawn waves |
| Heat | dust infrared per band, `volume/dust-ir.wgsl` | temperature table, Planck by band, lava ages (`heat.ts`) | flux, albedo, day | 5 x 128 x 4 B | 30 operations a pixel | all; infrared bands from any distance | ground light | day and night values only |
| Point and disc | point raster | phase table and hand-over | globe, once | 200 B per body | as a star | far | record | plain Lambert phase |

**Page demand, counted.** The reference reads two blended levels, at about one texel a pixel, for the camera, shadow and sky rays. Distinct pages, one ray a pixel, Mars-like:

| Pixels | Standing height | 90 km up |
|---|---|---|
| 400 x 250 | 760 | 224 |
| 800 x 500 | 2006 | 711 |
| 3024 x 1890 (extrapolated along the same power law) | about 13,000 | about 6,500 |

That would be 470 MB at 8 B a texel, so the reference must not be copied as it is. Three savings, estimated and not tested: read one level and blend by dither over frames (about 2 to 3 times fewer); one texel per two pixels with slope variance carrying the rest (about 2.6 times, from the power law above); shadow and sky rays read only pages two levels coarser (their share was not counted). Together they aim at 2000 to 3000 pages. At 8 pages a frame a cold start takes 4 to 6 seconds at 60 frames a second, so coarse parents must stand in meanwhile.

**Dependencies on others:** clouds, weather, haze and aurora from `planet-atmospheres`; ring shadow and moons as lights from `rings-small-bodies`; star disc size and spectrum from `stars-close`.

### Build order

1. Merge nested frames; star-system and body frames; a smooth sphere as `SOLID`. Proves the distance, the march stop, stars behind, and the light law. No pages.
2. Large-scale maps and six coarse pages: globes of all kinds.
3. Page pool, keys, noise and craters: Moon-like body from orbit to standing. The simplest world and the best tested here.
4. Baked sun visibility and the soil law with filtering.
5. Air tables from the atmosphere job; Mars-like.
6. Rivers, plates, climate; the sea with filtered glint; Earth-like and ocean worlds.
7. Ice cracks, lava, heat, night lights from moons.
8. Triangles as a ray start only if step 3 misses its budget.

## 9. Results of the reference code

`node --test "tests/*.test.ts"` runs 26 tests; all pass. `node measure.ts ...` prints the table.

| Quantity | Generated | Measured | |
|---|---|---|---|
| Moon craters over 1, 5, 20 km | 1.94 M, 45,000, 7,800 | 1.30 M, 83,000, 6,972 (Robbins 2019, ABSTRACT) | expected counts before younger craters bury older ones, so the first is an upper value |
| Mars craters over 1 km | 514,000 | 384,343 (Robbins and Hynek 2012, ABSTRACT) | same |
| Median slope at 17 m, lunar highland and mare | 7.4, 2.4 degrees | 7.5, 2.0 (Rosenburg et al. 2011, ABSTRACT) | not tuned to |
| Mars northern plains at 1 km | 0.2 degrees | under 0.5 (Aharonson et al. 2001, ABSTRACT) | |
| Growth of height difference with distance, 30-300 km | exponent 0.66 Earth, 0.65 Mars | 0.5 (Landais et al. 2018, ABSTRACT) | too smooth at the small end |
| Earth: land share, mean land, mean sea floor | 0.27, 630 m, -4000 m | 0.29, 840 m, -3000 to -4000 (SECONDHAND) | land share is set, the rest is not |
| Mountain slopes, Earth, median at 17 m | 22 degrees, 95 % under 37 | threshold 30-40 (SECONDHAND) | |
| Geometric albedo 0.55 micron: Moon, Mars, icy | 0.155, 0.16, 0.57 | 0.12, 0.17, 0.67 (SECONDHAND; Europa PRIOR) | material scale set to land near |
| Bond albedo: Moon, Mars, icy, Earth | 0.09, 0.20, 0.60, 0.28 | 0.11, 0.25, 0.68 or 0.42, 0.306 | rough mean of four bands |
| Earth geometric albedo | 0.18 | 0.434 | **miss**: our stand-in clouds send light out evenly, not back |
| Lunar noon, end of night | 387, 95 K | about 400, under 100 (ABSTRACT) | |
| Ground brightness as pixels grow from 20 to 600 m | largest change: Mars 0.6 %, Moon 2 %, ice 8 %, Earth mountains 10 % | 0 | two sun and view angles each |
| Sea with sun glitter, one ray a pixel against 64 rays with eight times finer waves | total light within 2.5 %, blocks of 40 x 16 pixels within 6 % rms | 0 | compared after the display curve was undone roughly; sheet `glint-check` |
| 32-bit noise at 1.7 cm on an Earth-sized body | error under 0.002 with cell and remainder apart; over 0.5 without | - | of a unit-size wave |

**Exact in the reference:** crater draw, order of overlap, page keys, conservation of slope variance, Planck light, glint for normally distributed slopes, wave slope split. **Approximate:** every shape profile; river valleys carved by distance, not by water balance, so a valley floor can run uphill between two link points; ambient light from five horizon directions; one bounce of light off nearby ground; ground is one height per direction (no overhangs or caves).

**A result worth keeping:** on the day side of a lava world the melt looks like dark rock to the eye. At noon under this star its glow is 4 % of the light it reflects at 0.55 micron and 25 % at 0.65; it passes the reflected light near 0.8 micron and is over 200 times brighter at 2.2 (DERIVED, crust and cracks as generated). It shines to the eye at night and near the terminator.

**Steps counted while drawing** (1600 x 1000, no reuse of the last frame): camera march 2-6 steps a ray for globes, 7-14 from orbit, 18-30 from 25 m to 1500 m, 50-56 at standing height; shadow march 1-12, 11-30, 23-59 and about 45-60 steps a point. Lava near the terminator needs 75. These are the reason for the last-frame start and for baked sun visibility.

## 10. Weakest points

1. **Nothing was READ.** Every outside number is from search text or memory. First to check: the crater polynomials, the lunar soil numbers, the reflectance spectra, the wave spectrum constants.
2. **Page demand at the ground is the main risk.** Copied directly, the reference would need about 13,000 pages (section 8). The savings, the pool, the bake rate and the parent-reuse trick must be tried on the GPU first.
3. **Earth from space.** Clouds are flat stand-ins; geometric albedo is less than half the measured one. The atmosphere job must replace them.
4. **Land forms.** Rivers have no water balance, lakes do not fill, plates do not drift, coasts have no cliffs or deltas, forests are colour and not trees. Mars's volcanoes and rift are placed by hand in the maps, not drawn from a population.
5. **One height per direction.** Rock sides are stretched (visible in `mars-down` at 2 m); no arches, caves or overhanging ice. A distance field in a node is the next addition if wanted.
6. **Crater counts between 2 and 10 km** on the Moon are about half the mapped ones; secondary craters are not modelled.
7. **Lava light on nearby ground** is missing. Level ground beside a level lake gets none directly, but walls and plumes would.
8. **Costs are counts, not timings.**

## 11. Downloads to ask for

Sizes and licences not checked. USGS spectral library (selected spectra), RELAB lunar soils, Pope and Fry water table, LOLA and MOLA height grids at low resolution and one high-resolution strip each, Robbins crater tables, LROC soil-law maps, ETOPO at 1 degree, a Europa height strip. Papers: Dick et al. 2009, Benyoub and Dupuy 2024, Bruneton et al. 2010, Elfouhaily et al. 1997, Rosenburg et al. 2011, Fassett and Thomson 2014, Hayne et al. 2017.

## 12. Sources

arXiv: 1805.11249, 2201.05636, 2303.17736, 2309.03861, 1902.07746, 1711.00977, 2407.02215 (Benyoub and Dupuy), 2608.17390, 2410.18026, 2210.05456, 1904.00120, 2308.05717. Others by name and year in the tables; all through search text on 23 Dec 2026.
