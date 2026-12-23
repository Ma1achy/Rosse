# Planet land: carved ground, stones, craters, coasts

23 Dec 2026, second pass (`cloud/planet-land-2`). Code: `photoreal/tools/objects/planet-land/`, built into `photoreal/tools/objects/planet-surfaces/`; rock faces and pebbles from `photoreal/tools/objects/terrain/`, owned by `terrain-shared` and copied unchanged. Pictures: `cloud/planet-land-2-images` (this pass), `cloud/planet-land-images` (first). Read `planet-surfaces.md` first: the choice of a marched height field, the pages and the light law stand as written there.

**Labels.** READ: full text opened. SEARCH: read only as a search summary. ABSTRACT: search text attributed to the paper or its record. SECONDHAND: another source quotes it. DERIVED: our arithmetic or a measurement of our own code. PRIOR: from memory. OURS: a choice of our own. **In both passes every outside site refused, so nothing is READ and no photograph could be opened; search summaries were all there was.** PRIOR and SECONDHAND numbers need one look at the paper before they are frozen.

## 1. In short

- Land is now made by a model, not by noise: uplift from plates, rivers that cut, sediment that settles, soil that creeps, slopes that fail, ice that carves, sea that drowned the valleys. It runs on the CPU, once, into maps.
- Maps are nested: a globe (26 km cells), then squares of 512 x 512 cells at about 3.1 km, 390 m, 49 m and 6 m. Each starts from the coarser ground, receives its rivers, and runs the same law. So a river seen from orbit is meant to be the river you stand beside; measured in the hardest corner found, 92 % of large-river cells are found again within 0.8 km in the next finer map and the rest within 2.1 km (81 % and 13 km before this pass, section 8).
- Below 6 m the detail is closed functions that follow the maps: gullies down the mapped slope, ledges of the same beds, dunes along the mapped wind, stones by measured counts.
- A river leaves where the coarser map says it does, and the broad height is held to the coarser map. Maps of a level are solved in four colours, each taking its finished neighbours' ground as given, so **neighbours are now equal to the last bit where they are blended** (section 5).
- Near the camera, what must stand upright is a solid: rock faces with beds and joints, stones, slabs, rubble. The height map no longer has to hold a wall.

## 2. How others draw ground

| Source | What makes it look good | Method and cost | What is wrong or missing | What we take |
|---|---|---|---|---|
| Braun and Willett 2013, FastScape (ABSTRACT) | true river trees and slopes | stream power, implicit, O(n) per step | accuracy of the passing state depends on the step | the solver order |
| Yuan et al. 2019 (ABSTRACT) | plains and fans in front of ranges | adds deposition, still O(n), stable at large steps | iterates for the sediment flux | the term; we use its balance value, no iteration |
| Guerit et al. 2019 (ABSTRACT) | same | G about 0 cuts rock, above 0.4 behaves as transport limited | - | G = 0.4 globe, 0.6 maps |
| Cordonnier et al. 2016 (ABSTRACT) | ranges from an uplift map | stream graph, then landform kernels | kernels repeat; no beds | uplift as the control |
| Cordonnier et al. 2018 (ABSTRACT) | folded layers | layers bent with the uplift | interactive tool, not a planet | beds as a column |
| Schott et al. 2023 (ABSTRACT) | interactive carving | stream power on the GPU with approximate drainage area | area lags while it converges | a GPU route if maps are ever wanted there |
| Tzathas et al. 2024 (ABSTRACT) | no time stepping | closed solutions along rivers, multigrid | still iterates the tree | coarse-to-fine inside a map |
| Cordonnier et al. 2023, glaciers (ABSTRACT) | U-shaped and hanging valleys, lakes | learned high-order ice flow, own time scale for ice | says the shallow-ice law cannot make U shapes | the aim; our ice is a far cheaper envelope |
| Paris et al. 2023, meanders (ABSTRACT) | bends, cut-off lakes | vector channels moved by curvature, interactive | network given by the user | the same law on our rivers |
| Peytavie et al. 2019, riverscapes (ABSTRACT) | beds fitted to river type | carves channels, blends flow pieces for water | water is animation, not transport | channel depth by width |
| Paris et al. 2019, deserts (ABSTRACT) | barchans, long dunes, dunes held by plants | sand transport under a changing wind | patch sized | dune types by wind; ours are closed forms |
| Grenier et al. 2024 (ABSTRACT) | erosion patterns that follow the ground, real time | phasor noise turned to the slope, cascaded on the GPU | patterns do not join into rivers | gullies below the maps |
| Johansen 2026, erosion filter (ABSTRACT) | branching gullies at almost no cost | stripes along the slope, then again on the new slope | folds at crests; neighbours do not join | the second octave uses the slope of the first |
| Cortial et al. 2019, 2020 (ABSTRACT) | whole planets from plates, amplified on the GPU | rules for plates, controlled subdivision | rivers are templates | plates drive uplift |
| Galin et al. 2019, review (ABSTRACT) | - | compares procedural, simulated and example-based ground by variety, realism, scale and speed | - | choice in section 3 |
| Benyoub and Dupuy 2024 (ABSTRACT; time SECONDHAND) | planet-wide triangles | bisector tree updated in under 0.2 ms on console-class hardware | second hierarchy | ray start only, if marching is too slow |
| Karis 2021, Nanite (ABSTRACT) | film-density stones | clusters picked by pixel error | baked meshes; displacement cannot change topology | stones as solids near, statistics far |
| Tevs, Ihrke and Seidel 2008 (SEARCH) | exact height fields at speed | ray walks a pyramid of maxima, level chosen per pixel | first touch only; no overhangs | the quicker tracer |
| Cone step maps; Ban and others 2022 (SEARCH) | few steps | widest empty cone stored per texel | many steps at narrow cones; relaxed forms miss thin things | not taken: cones must be rebuilt for every page |
| Paris et al. 2019, implicit 3D features (SEARCH) | overhangs, strata | implicit solids set on a height field | authoring tool | rock as a solid beside the height field |
| World Machine on vector displacement (SEARCH) | cliffs that lean | sideways shifts stored in a map | one sheet: stretches again at strong shifts; they add separate cliff meshes | shift asked for at the ray, nothing stored |
| Cliff detail by tessellation, Eurographics short paper 2020 (SEARCH) | detail on faces | tessellate, then displace | needs a mesh | - |
| Journey: GDC 2013 talk, Zucconi's write-up (SEARCH) | sand that reads as sand | ripples as normals, chosen by the dune's steepness | ripples also on steep faces, by eye | the choice by slope, with the physical sign: none on slip faces |
| Benes and Roa 2004; GPU dune models 2023, 2024 (SEARCH) | moving sand | grains hopped between cells | patch sized, needs history | - |
| Peytavie et al. 2009, rock piles (SEARCH) | touching stones | aperiodic tiles of carved cells | same stones again and again | rubble as many solids at the measured cover |
| Terrain library, arXiv 2506.19751, 2025 (SEARCH) | rock fields for robot tests | sizes from a list, thinned by a mask | even spacing in a mask | a mask by cause: craters, ledges, drifts |
| Vanek et al. 2011; Stava et al. 2008 (SEARCH) | large eroded ground in tiles | tiles of several resolutions eroded apart | nothing said about water across tile edges | the gap that the four colours fill |
| Losasso and Hoppe 2004 (SECONDHAND) | no pops | nested grids round the viewer | height only | blend between two levels |

**What gives procedural land away** (PRIOR, and what the old pictures here showed): one size of bump everywhere; valleys that do not join or run uphill; no valley floors; ridges that ignore the rivers; snow by height alone; beaches of one width; rocks that are domes standing on the ground; craters with drawn outlines, smooth walls and bare floors; a sea of lava with a cut edge.

## 3. Ways to carry rivers down to fine detail

| Way | Rivers join | Cost | Verdict |
|---|---|---|---|
| Noise turned to the slope | no | about 1 k operations a sample | only below the maps |
| Links between random points (the old way here) | in plan, not in height | lists per page | rivers could climb; hills did not know them. Dropped |
| One simulation of the whole planet at 6 m | yes | 1.4e13 cells | impossible |
| **Nested simulation, coarse rivers handed to fine maps** | yes | about 5 s of one core per map (section 7) | **chosen** |

## 4. The model

| Piece | Rule | Basis |
|---|---|---|
| Rivers | dh/dt = U + G Um - K A^0.45 S, implicit up the tree; Um is the mean uplift upstream, the sediment load at balance | Braun and Willett 2013; Yuan et al. 2019 (ABSTRACT); 0.45 usual, median of many ranges 0.425 (Gailleton et al. 2021, ABSTRACT) |
| Units | K = 1 for ordinary rock, so U *is* the steepness index the rivers reach. 9-23 m^0.9 on platforms, up to about 230 in belts | OURS; real belts run to a few hundred (PRIOR) |
| Order, basins, lakes | one flood from the outlets gives order, receivers and filled level | priority flood, Barnes et al. 2014 (PRIOR) |
| Channel heads | below 0.25 L^2 water does not cut, L = (kappa/K)^(1/1.9) is where creep wins | DERIVED from the equation |
| Creep | kappa/K = 15000 in warm wet ground (slopes about 150 m long), 2400 dry, 600 frozen | OURS |
| Failing slopes | 0.72 soil to 1.05 bare rock, easing a little where water gathers | 30-40 degrees SECONDHAND; the easing OURS |
| Crust | uplift dies toward 8.2 km x 9.81/g | relief ceilings, `planet-surfaces.md` |
| Beds | a column of 3 km per region, layers 14-170 m, four rock types; folded with the belt, 22 km thrust sheets | OURS. Softness goes as hardness^-2, so hard beds stand as ledges on both sides of a cut |
| Ice age | snow line at -5.5 C yearly mean, 7 K colder in the past; ice gathered down the tree, melting over its own width; ground cut to the lower envelope of parabolas about each ice stream; present ice laid on top as the matching upper envelope | width 1.25 Q^0.4 and thickness 4 Q^0.25 (Q in m3 a year) OURS, set by one Alpine glacier (PRIOR). Not an ice-flow solution |
| Rivers in plan | width 4 sqrt(Q in m3/s) (PRIOR; exponent 0.5 over 13 decades ABSTRACT); bends grow by curvature felt downstream (Howard and Knutson 1984, form PRIOR); bends touch and cut off | wavelength near 10 widths ABSTRACT |
| Floodplain | everything the channel has crossed is laid level just above the water; ground beside it is cut back | OURS |
| Deltas | 0.6 % of the drainage area, spread over the shallowest sea first, channels along cheapest paths from the apex | real deltas 0.4-0.9 % (PRIOR, four rivers); best predictors are discharge, load and room offshore (Syvitski and Saito 2007, ABSTRACT) |
| Coast | rivers cut to a sea 35 m lower, then the sea rises: bays and islands follow the valleys | 120 m on Earth, mostly silted since (PRIOR) |
| Shelf | 2 % for 500 m, then 0.35 % | OURS |
| Stones | area covered by stones wider than D: k exp(-(1.79 + 0.152/k) D) | Golombek and Rapp 1997 (ABSTRACT) |
| Where stones are | cover k varies by place, 0.01 to 0.3: noise at 71, 19 and 4.7 m, more round young craters (falls off over 0.4 radii from the rim) and near ledges, almost none on drifts. The same law with a larger k also gives larger stones | the same curves fit from orbit and on the ground (Golombek et al. 2021, SEARCH); dense fields round craters 30-90 %, ground between 0-10 % (Phoenix sites, SEARCH); noise sizes OURS |
| Stone shape | four kinds: slab off a bed, block, worn, keeled by wind; height 0.18 to 0.78 of length; 8 to 80 % of the height buried, leaning; larger stones often lie among 2 to 8 pieces broken off them; sand tail of 3 to 7.5 radii downwind, hollow in front | OURS; no measured height ratio could be opened |
| Bedrock on Mars-like plains | patches of flat plates in two sizes (1.5 and 0.4 m), a few cm proud, sand in the joints | OURS |
| Dunes | slip face as long as its height needs at 33 degrees, whatever the spacing; lesser dunes only on the long side; a sand sea buries the valleys under it | 32-34 degrees SEARCH |
| Ripples | wind less 1.73 times the slope sets their direction; none on slip faces; 0.11 m on open sand, 0.33 m where coarse sand gathers in troughs, 2.1 m megaripples in patches between dunes | deflection under 17 degrees on slopes under 10 (Howard 1977, SEARCH); lengths OURS |
| Lava crust | ropy, slabby, blocky in patches with crooked margins; sheets lifted by melt with hollows between; ridges split along the top; fallen roofs 5-18 m wide; cooling cracks | tumuli 1-10 m high (SEARCH, Walker 1991 second hand); the rest OURS |
| Yardangs | blunt head, drawn-out tail, 2.4 to 5 times as long as wide; spacing with width, height with its square root | Lut 3.5, Qaidam mean 3.56 of 2.3-6.1, end state 4 (SEARCH); scaling Pelletier et al. 2018 (SEARCH) |
| Scree | at the foot of every chute a cone at 0.68 (34 degrees), highest of all cones wins; thins on ground too steep to hold it; larger stones toward the toe | about 35 degrees (SEARCH); a 2021 lidar study found sorting on only some cones (SEARCH) |
| Rampart craters | Mars-like, 3.5 to 60 km wide, three in four: lobed sheets to 1.6 or 2.2 radii, edge ridge 20-180 m, steeper outside; a quarter have two sheets | Mouginis-Mark and Baloga 2006 (SEARCH) |
| Volcano chains | arcs: cones 45-85 km apart on a line 230 km inland of a trench, 1.4-3.2 km high; hot-spot tracks: two lines, about 54 km apart along each, older ones lower | Hawaii 40-60 km along each line (SEARCH); arcs OURS. Cones are raised in the 3.5 km and 440 m maps and then worn like all other land |
| Craters | wall in 4 broken terraces, bites in the rim, peak cluster that opens into a ring above 130-230 km (lunar), hummocks on part of the floor, ridged blanket, outer ring above 300-500 km | ring half the rim width near 300 km: D_ring = 0.14 D^1.21 (Baker et al. 2011, ABSTRACT) |
| Ejecta | rim height x r^-3 | mean exponent 2.8 +- 0.1 over 73 craters (2024 study, ABSTRACT) |
| Secondaries | chains and clusters 2 to 6 radii out, up to 4 % of the parent, 0.6 of normal depth | PRIOR |
| Lunar plains | lava stands at one level: fills what is lower, buries older craters, younger ones land on top | OURS |
| Ice moon | nine families of long double ridges, each cutting the earlier; plates in rubble | ridges to 300 m high with 1.5 km between crests; rafts over 2 km, 100 m proud, peaks to 250 m (NASA captions and Open University text, ABSTRACT) |

**Same planet, same maps, everywhere.** The solver uses only + - x / and square root, which IEEE arithmetic fixes, with our own powers (`det.ts`); step counts are fixed; ties in the flood break by cell number; no result depends on which worker ran first. What remains: the plate and climate inputs still call the engine's `exp`, `acos` and `sin`. They must move to `det.ts` before two machines can be promised equal rivers.

## 5. Levels of detail

One continuous scheme. The wanted texel is one pixel (or 1.5); the two nearest page levels are blended by the fraction, so a change of level is a slow morph over a factor of two in distance.

| Distance between samples | Height comes from | Lost detail goes to |
|---|---|---|
| over 26 km | globe map | slope variance; a rise in the mean, below |
| 26 km to 6 m | the finest map whose cells are finer than the texel | same |
| 6 m to 5 mm | gullies, beds, dunes, ripples, lava toes, broken rock as closed functions | slope variance, octave by octave |
| stones | under 3.5 texels wide: nothing drawn; 3.5 to 6.5: bump on the page; over 7 to 10 pixels: a solid of its own | colour share on the page |

- **Mean height.** A coarse cell holds the river, not the ground between the streams, so finer maps would stand higher. Each level therefore adds the height its children will gain, min(3.2 U, 0.12 cell) (fitted to free runs, OURS), and children are held to it.
- **Same bent coordinates.** A finer map reads its parent slightly beside the place, so square river steps become curves. The renderer must read the coarser map the same way; before it did, ground moved by 4.3 texels rms at the 24 to 12 m step, now 1.0 (DERIVED).
- **Handing rivers down.** The crossing of the frame must be tested *after* the bend of the coordinates, small streams must not open outlets, and outlets beside an entry that carry far less than what enters must be shut. Before these three rules **only 5 % of large-river cells reached the finer map**: rivers were dropped at the frame or left at once by a side door, and a river seen from high up became a dry flat on approach. The statistics of section 8 did not show it, since they judge each map alone. `carry.ts` now measures it and a test guards it.
- **Joins.** Maps carry 96 spare cells on each side; neighbours blend over 60. Maps of a level have four colours, `(i & 1) + 2 (j & 1)`, solved in that order.
  1. A map takes from every *edge* neighbour of a lower colour all cells out to 40 past the join. They keep their height and the cell they drain to, and they are part of the drainage tree: water runs through them, in and out as often as the neighbour's river does. What the neighbour's river brings from beyond the frame enters where it does there.
  2. Corners need no rule: the four colours meet at every corner, and 1 and 2 both copy colour 0 there. So a map rests on at most the 3 x 3 block about it, never on a chain across the planet.
  3. Over the next 48 cells the neighbour's ground is what the later map starts from, rivers and divides alike, and the two are mixed over 26 after each grid.
  4. The coarser map's main divides are handed down as well as its rivers: ground is numbered by the way out it belongs to, and water changes sides only if its own way out would drown it deeper than 0.12 of a cell. A divide steeper than rock can stand gives way. A number is used only if its way out really is in this map; without that check basins silted up to their passes and stood as mesas.
  5. Ice streams cross joins and frames like rivers (two more planes in a map: ice carried in the ice age and now).
  What failed first, so that nobody tries it again: treating the given cells as outlets and inlets. A river that weaves over the join then drains into given ground that sends it back upstream, and its water is lost; rivers carried fell from 81 to 42 %.
  Along the edges of the six cube sectors each level still fades into its parent; the four colours do not reach across.

**Near the camera: solids beside the height map.** One height for a place cannot hold a wall, so nothing that stands upright is asked of it.

| What | How | File |
|---|---|---|
| Rock and ice faces | where the slope over 5 m passes 0.8 (1.35 on ice) and a pixel is under 3.2 m, a ray that enters the ground goes on until it meets the face, asked for at the point in space (`terrain/face.ts`). Beds, joints and blocks are cut sideways into the ground and never stand out of it, so none can float over a crest; the normal is the solid's own gradient. Nothing is read from above, so nothing is drawn out | `walls.ts` |
| Stones, slabs, rubble | solids of 6 to 16 faces in a grid, down to 7 pixels wide; below that a bump on the page, then a share of its colour | `rocks.ts` |
| Pebbles under 7 cm | the shared floor | `terrain/floor.ts` |
| Lava crust | heights without a step anywhere: a face is as wide as its height needs; what must be upright is a stone | `lavafield.ts` |

Two walls in the first pictures were not a limit of heights at all but steps in the maps: the finest map took a glacier's edge from the coarser one at full thickness (the stretched white wall), and each lobe of lava carried an offset that changed at its border (the saw-tooth rows). A test now walks the crust at a tenth of a millimetre and finds no step.

### 5b. Steps against error, and what a pixel costs

`cost.ts`, rays spread over a 3024 x 1890 frame. Error is the distance between the point found and the one found by a walk ten times finer on the same heights, across the ray, in pixels. Counts, not times: **nothing here has run on a graphics card.** A page read is one bilinear read of one page level; a height is two.

| View | Walk, steps and reads a ray: pace 0.4 | 0.9 | 1.1 | 1.4 | Ladder of maxima | Error at 1.1, 97 % of rays |
|---|---|---|---|---|---|---|
| Mars-like crater from 24 km | 26.7, 53 | 11.3, 22 | 9.4, 19 | 8.2, 16 | 30.4, 33 | 0.02 px |
| Lava plain from 75 m | 61.0, 126 | 29.1, 60 | 24.6, 51 | 20.6, 43 | 49.5, 60 | 0.08 px |
| Mars-like plain, standing | 90.5, 217 | 42.4, 102 | 35.3, 85 | 28.5, 69 | 105, 153 | 0.02 px |
| Snowy range from 7 km | 30.2, 60 | 13.3, 26 | 11.3, 23 | 9.8, 19 | 34.0, 37 | 0.04 px (0.23 at pace 1.4) |
The first version walked at 0.72 with nine halvings: 44.6 reads on the first view. No ray ended on the wrong side of the horizon.

| View | Reads a pixel: reference | default | cheap | Split of the default | Reads a frame at 3024 x 1890, default |
|---|---|---|---|---|---|
| Crater from 24 km | 146 (first version 168) | 93 | 88 | finding the ground 24 %, shadow 38, sky light 27, slope and colour 11 | 0.53 G |
| Lava plain from 75 m | 165 | 117 | 112 | 41, 29, 21, 9 | 0.67 G |
| Mars-like plain, standing | 200 | 166 | 164 | 61, 28, 8, 3 | 0.95 G |
| Snowy range from 7 km | 95 | 65 | 60 | 33, 26, 29, 12 | 0.37 G |

50 to 80 rays a view, sky included. The first three rows were counted at pace 0.9 and before the slope behind walls was read without jumps (four reads near steep ground, not one); the range is the final code at pace 1.2.

- **What was slow was not the walk but its end.** Nine halvings (18 reads) followed every hit. The two last clearances say where the ground is; three or four secant looks find it to 0.03 pixel. On a hilly test view (`trace.test.ts`): 55 reads a ray before, 33 after.
- **Longer steps cost nothing in accuracy** up to 1.4 times the clearance over the fall, once the end is found that way. Default 1.2.
- **A second tracer** walks the page's pyramid of maxima (Tevs and others 2008) and climbs to coarser pages while it is high up. It cannot step over a thin crest, but needs as many reads or more. It stays as the check on the walk.
- **Three settings** (`Scene.care`). *Reference* blends both page levels everywhere. *Default* reads the nearer level for shadow beyond the first three steps and for sky light: a sixth to a third fewer reads, light off by 0.02 to 0.34 % rms. *Cheap* also takes longer shadow steps and looks four ways for the sky.
- **Next cuts,** by size: start the walk from last frame's depth (most of a standing view's steps lie in the first metres and the skim to the horizon); keep sky light in the page, since it does not change with the view; one shadow ray for four pixels where the ground is smooth.
- At 60 frames a second the default asks for some 22 to 57 G page reads a second at full resolution. That is more than a laptop card can spend on land alone (PRIOR). With shared shadow, stored sky light and a start from the last frame, about a third is left (DERIVED from the split; to be measured).

## 6. What we must build

Counts are from the reference code. "Screen" is 3024 x 1890. **No GPU version exists and no time here is a GPU time.**

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Distance | Needs | Cheapest that looks right; better |
|---|---|---|---|---|---|---|---|---|
| Land worker | none; host for workers not started | queue by need, levels in order, cancel, disk cache | record, plates, climate, seed | 25 MB of working arrays a map | section 7 | under 100 radii | `planet-kinds`, `planet-clouds` for rain | TypeScript as here; Rust to WASM |
| Globe map | reference `Globe`, `planet-land/land.ts` | none | same | 6 x 384^2 x 6 values, 16 bit: 11 MB | once | globe | worker | 6 x 128^2 |
| Nested maps | reference `Land.map` | GPU upload, 16-bit packing | coarser map | 704^2 x (height 32 bit; water, ice, silt 8 bit; area 16 bit) = 4.5 MB; 60 in use = 270 MB, or 512^2 without margins after use: 140 MB | none per frame | under 30 radii | globe map | one level fewer |
| Page baking from maps | pages of `planet-surfaces.md`; slots `photometric/volume/pool.ts:55`, residency `residency.ts:65` | read map with cubic, bent coordinates, slope vector | map, cell key | as pages | about 16 reads and 8 noise calls for the map, 9 stripe cells x 8 per gully octave: 3 to 6 k operations a texel | pages | maps | two gully octaves |
| Beds | reference `beds.ts` | table upload | region seed | 3 kB a region | 1 read, 4 noise calls | texels under 30 m | - | no folds |
| Stones as solids | reference `rocks.ts`; no such pass | grid of instances, ray test in the `solid` pass or instanced hulls | same lattice as pages | 32 B a stone; 20 to 60 thousand near = 2 MB | about 12 facets x 4 operations a step, 8 to 15 steps, only where a grid cell holds one | under 400 m | solid pass | hulls of 24 triangles; then marched skin near |
| Dunes, lava toes, ice ridges | reference `height.ts` | port | place, seed, wind | none | 4 to 9 noise or cell calls an octave | texels under 100 m | shared wind field | - |
| Crater relief | reference `craters.ts` | per-page lists | place, seed, age | 64 B a crater, 200 to 600 a page | about 20 noise calls inside one large crater | all | - | drop hummocks beyond 40 texels |
| Water, ice and silt masks | in maps | hand to the ocean, plant and lava jobs | - | in maps | 1 read | all | - | - |

**Needed from others:** rain and temperature maps (`planet-clouds`), wind (`planet-ocean`), the record (`planet-kinds`), plants (`planet-plants`), rock kinds and their spectra (`planet-elements`). **Given to them:** height, drainage area, water, ice, silt, slope, rock hardness and kind, sea depth.

### Build order

1. Move plate and climate functions onto `det.ts`; freeze globe map and seed tests across machines.
2. Worker with queue and disk cache; globe map on a sphere.
3. Page baker reading maps, with the slope vector; level 6 and 9 maps. This alone gives ranges and rivers from orbit to 100 m.
4. Gullies, beds, soil and rock colour by slope.
5. Craters and stones as page bumps, then stones as solids.
6. Glaciers, meanders, deltas, coast; water handed to the ocean job.
7. Rust port of `solve.ts` and `shape.ts`; this is what makes a fast first visit possible.

## 7. Costs of the maps

One core of a 2.1 GHz Xeon, TypeScript on Node 22, measured with other work running (`stages.ts`).

| Stage | Globe, 6 x 384^2 | Map at 3.5 km | 440 m | 55 m | 7 m |
|---|---|---|---|---|---|
| Inputs and start surface | in total | in total | 1.6 s | about 1.8 | 1.9 |
| Erosion, coarse to fine in the map | in total | in total | 4.0 | about 3.7 | 4.5 |
| Ice | - | - | 1.5 | about 1.7 | from the 55 m map |
| Rivers, mouths, dams, lakes; scree at 7 m | - | 0.3 | 1.4 | about 1.3 | 2.2 |
| **Total for one map** | **18 s** | **4.3** | **8.6** | **10.4** | **8.7** |

The 55 m column's split is a third of the time for that map and two neighbours made with it. One map costs what it did; four colours and wider rivers change how many are needed, not each one. **Maps a view rests on, first visit: glacier 174 (59 before), dunes 176, range 277.** With four threads on this machine each took about 14 s of a core, so a first visit is 6 to 16 minutes here.

- **Disk:** 19.8 MB a map as stored here (10 planes of 32 bits); about 5.5 MB packed as in section 6, with the two ice planes at 8 bits.
- **Fast descent, 1000 km to 2 m in 60 s, 3024 x 1890, one texel a pixel** (`descent.ts stream`, geometry only): 6,300 pages in view with two levels blended, about 500 new pages a second (8 a frame) after the first view, 3,100 in the worst second. At 1.5 pixels a texel both fall by about 2.2. At 16 bytes a texel one-to-one sharpness is 450 MB of pages; **1.5 pixels a texel and 8 packed bytes, 100 MB, is the sane target.**
- The same descent asks for 401 land maps, 111 in one second. At 8 s each that is close to an hour of one core. **This does not keep up.** Until a finer map is ready the coarser one carries on (with its slope variance), so nothing is missing or wrong, only smoother. Three remedies, in order: start on the likely landing place early; make a first visit use one level fewer; port the solver to Rust.
- **Twenty planets near:** each needs only its globe map: 20 x 13 s and 220 MB at full size, or 20 x 1.4 s and 24 MB at 6 x 128^2. Nested maps are made for the one being approached.

## 8. Results

`node --test tests/*.test.ts` in `planet-land` (25 tests), `planet-surfaces` (29) and `terrain` (11) pass.

| Quantity (`measure.ts`, four places) | 440 m map | 55 m map | Measured on Earth | |
|---|---|---|---|---|
| Hack exponent, length against area | 0.53-0.56 | 0.43-0.47 | 0.5-0.7, or 0.45-0.7 (ABSTRACT) | good; low side at 55 m, where basins are cut by the map |
| Concavity, slope against area | 0.27-0.45 | 0.25-0.32 | median 0.425 (ABSTRACT) | **low**: the ground is still adjusting, and is held to the coarser map |
| Drainage density | 0.15-0.17 km/km2 for channels over 20 km2 | 1.0-1.2 for channels over 0.5 km2 | 1-10 by map scale (PRIOR) | plausible; set mostly by the threshold |
| Hypsometric integral | 0.22-0.30 | 0.34-0.50 | 0.3-0.6 in young ranges, less in old (PRIOR) | fair |
| Slope, median and 95 %, wet range | 13, 29 degrees | 22, 43 | threshold 30-40 (SECONDHAND) | cliffs of bare rock pass it |
| River links that run uphill | 0-2.6 % | 0.1-3.8 % | 0 | over ice-carved hollows and lakes; few on the plain |
| Difference between neighbours across the blend (`join.ts`, 12 joins at six places) | before: median 98 m, 95 % 632 m, worst 1,911 m. **Now 0.0, 0.0, 0.0** | same rule | 0 | equal by construction; no step has moved into the later map either (mean step across the line where given ground ends is that of its surroundings) |
| Large-river cells at a join that are missing in the neighbour | before 34 of 94. **Now 0 of 82** | - | 0 | |
| Large-river cells found again one level finer within 14 cells, 0.8 km (`carry.ts 9 12`, the four maps about one mountain corner) | - | before 81 % of 779, worst 13 km. **Now 92 % of 629, worst 2.1 km** | 100 % | the rest are shifted, not lost |
| Height change between page levels, rms | - | - | 0 | under 0.2 texel everywhere on Moon, Mars and ice, 1.0 on Earth at the 24 to 12 m step |
| Slope variance kept between levels | - | - | same | within 8 % (Moon), 5 % (Mars), 20 % at worst (ice at 95 m, Earth at 97 m) |

**Exact:** the balance profile of a lone river (0.1 %), the water balance, the order of drainage, the lower envelope behind troughs and floodplains, the same map from the same input. **Approximate:** everything in section 4 marked OURS; ice (no flow solved); sediment (balance value, not followed in time); time itself (the maps show ground near balance, not a dated history).

**Targets, from photographs as remembered:**

| Must show | Shown |
|---|---|
| Main valleys, side valleys and spurs that agree | yes |
| Flat valley floors, fans, salt flats | yes |
| Trough valleys with joining ice streams | yes |
| Ledges of one bed along a slope | faint |
| Cliffs with scree below | yes, cones at chute mouths; seen only from within some 5 km, where the finest maps are read |
| Meanders with cut-off lakes | yes, on plains |
| Delta with splitting channels | yes, small |
| Drowned coast, beaches only in places | yes |
| Dunes with crest, slip face and smaller dunes riding | yes |
| Half-buried, dusted, angular stones of many sizes, in clusters, with sand tails | yes |
| Bedrock showing through soil | yes |
| Ripples that keep to wind and slope, none on slip faces | yes |
| Ropy, slabby and blocky lava side by side, ridges with clefts, fallen roofs | yes |
| Crater terraces, bites, peak cluster, hummocks, secondaries | yes |
| Flooded plains with drowned craters and ridges | yes |
| Double ridges that cut each other | yes |
| Yardangs, rampart craters, volcano chains | yes |
| Pedestal craters, plateaus of flood lava on Earth | **not built** |

## 9. Weakest points and next pass

What still gives it away, worst first:

1. **Mars-like ground:** soil between the stones is one smooth skin; real soil has crusts, clods, and lag gravel sorted by wind. Stones all carry the same rock.
2. **Lava:** seen standing, shadows between the ropes are beaded: the last of the saw-tooth rows, from relief as fine as a few texels read bilinearly (cubic reads, or ropes as a shape at the ray, would end it). Sides of some slabs are smooth and streaked, since rock faces are too coarse for them. Rubble between the drawn stones is one even lumpiness; it needs many more small solids.
3. **Snow and ice from the air:** snow is one white with soft noise; no wind crust, avalanche tracks or dirty bands, and glaciers lack moraine lines where streams join.
4. **Range from 7 km:** crags are bumps of one family; faces need the beds and gullies that only show from nearer than 2 km now.
5. **Dunes at standing height:** ripples are even over tens of metres; real ones break up near footslopes and stones.
6. **Rampart crater:** the plain round it is bare and evenly coloured; real ones are streaked and cratered.
7. **River country:** from 1100 m the river is lost in the near half of the valley and shows as a dry trench, and pale streaks lie on some crags. **Water** seen from near is tinted ground, for `planet-ocean`; grass at a kilometre is an even speckle, for `planet-plants`.

What the model still lacks, in the order to do it:

1. **A first visit is slower than before.** Four colours mean a map waits for up to four neighbours and they for theirs: views now rest on about three times as many maps (glacier view 174 against 59, range 277). Each map costs the same. Cures: ask for whole blocks of 2 x 2 (a block of four needs few more than its own four), solve one level fewer on a first visit, port the solver to Rust.
2. Joins along the edges of the six cube sectors still fade into the coarser level. Colours could reach across once the frame of a map can hold cells of another sector.
3. Eight per cent of large-river cells still lie more than 0.8 km from the coarser map's course, on plains where the bends are free.
4. Concavity is low; more steps at the finest grid or an analytic river pass would fix it.
5. Scree exists only in the finest maps, so cones appear as one comes within some 5 km.
6. Sky light and shadow are still a third to two thirds of all reads. Shadow could be kept from the last frame, sky light kept in the page (section 5b).
7. Plate and climate inputs, and the places of volcanoes, still use the engine's `exp`, `acos` and `sin`; they must move to `det.ts` before two machines can be promised equal rivers.
8. Wind is plain zonal wind. Dunes, ripples, sand tails and yardangs should all read `planet-ocean`'s shared wind field.
9. Not built: pedestal craters, plateaus of flood lava on Earth, star dunes, sorted stone rings.

Older faults still there: shallow water shows as pale patches; the curves on terraces inside some craters look like contour lines.

**Downloads to ask for:** one Copernicus DEM tile each of a wet range, a dry range and a plain (30 m; about 25 MB each), to run `measure.ts` on real ground; the papers in section 2.
