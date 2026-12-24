# Crags: cliffs and mountains with depth

24 Dec 2026. Job `crags`, owner of "Cliffs and mountains need depth" in `docs/briefs/COMMON.md`. Code: `photoreal/tools/objects/crags/` (Rust, no packages; Python for the camera and the measuring). Pictures: branch `cloud/crags-images`. Light, camera, air, land, water and plants are `photo-real`'s own files, used in place; only the rock is new.

**What to know first**

- The lake and valley walls are now solid rock: a worn-down massif, cut into joint-bounded blocks at every size from 60 m to a pixel, with roofs, clefts and chimneys that cast their own shadows. Five kinds of rock come from the same rule and differ only in a row of numbers.
- The cause of the flatness was measured before anything was changed (section 1). It was mostly **form and tone**, not haze.
- **Nothing here runs on a graphics card yet**, and nothing has been timed on one. Costs are counts.
- **Papers could not be opened**: this machine's network refuses their hosts. Every paper below was seen as a search summary only. Real **photographs** were found: 15 mountain and cliff pictures inside Ubuntu's wallpaper packages, used for looking and measuring, never committed.

**Labels.** MEASURED (here) · COUNTED (here) · DERIVED (worked out here) · SEARCH (a search summary) · PRIOR (memory) · OURS (a choice).

## 1. Why the lake cliffs looked flat

`relief.py` takes a box that holds rock only, brings it to 512 pixels, and measures it. *mid*: middle brightness on screen, 0 to 255. *dark*: share of the face darker than a third of its bright parts. *c2* to *c128*: contrast of detail that many pixels wide. *lined*: how far detail runs in lines, 0 to 1. MEASURED:

| Face | mid | dark | c2 | c8 | c32 | c128 | lined |
|---|---|---|---|---|---|---|---|
| **Our old lake wall** | **210** | **.12** | **.05** | **.09** | **.08** | **.10** | .38 |
| Our old valley headwall | 166 | .17 | .06 | .09 | .14 | .15 | .35 |
| Our old valley, near wall | 155 | .16 | .15 | .19 | .16 | .13 | **.61** |
| Photograph, limestone (Picos), two boxes | 85, 116 | .55, .29 | .21, .14 | .12, .13 | .15, .12 | .16, .13 | .35, .33 |
| Photograph, limestone (Dolomites) | 134 | .41 | .24 | .18 | .17 | .19 | .36 |
| Photograph, schist | 60 | .66 | .29 | .28 | .21 | .15 | .32 |
| Photograph, red sandstone | 64 | .63 | .52 | .27 | .25 | .22 | .27 |
| Photograph, granite, some km away | 93 | .31 | .07 | .08 | .09 | .14 | .38 |
| Photograph, limestone beyond hazy air, two | 114, 153 | .00 | .02, .01 | .03, .02 | .05, .03 | .06, .04 | .38, .32 |

What was missing, largest first:

1. **Tone.** The rock was far too bright. Half of that was a reflectance of .34 where weathered grey limestone is nearer .20 (PRIOR; the photographs agree). The other half was the exposure, set from the mean of a frame full of dark forest and water, which bleaches any sunlit rock.
2. **Shadow.** 12 % of the face was dark; close photographs have 29 to 66 %. The wall was one sheet facing the sun, wrinkled like a curtain, so nothing stood in front of anything else.
3. **Contrast at every size**, about half of the close photographs'. There was no one missing size.
4. **Lines.** The near valley wall had every bed drawn as a line along the whole face: .61 against .27 to .40 in every photograph.
5. **Not haze.** At 3 km the air takes about a tenth. The two hazy photographs have less contrast than our old wall and still look like mountains, because their ridges stand in front of one another.

Measured on form as well as on pictures: the old wall was a depth for each (place along, height), so no roof was possible. In the new rock COUNTED by `there_are_roofs`: rock hangs overhead within 20 m at 31 to 42 % of places on the five walls.

## 2. The rule

**The massif, 5 m and up (`relief.rs`).** Every place stands above the place its water and falling stone run to by a slope that is the least of two: the steepest its rock can keep, and the slope that debris cuts for the ground it drains (area to the power -.25, OURS within the published idea of debris-flow channels, sources 19 to 21). Solved in three grids, coarse to fine, with 78 passes in all; about 1 to 2 s on four cores for 600,000 points. Ridges, forked gullies, buttresses and stepped cliffs come out of it. Rock is weaker along old faults in two directions, so gullies follow them. No summit stands above the old land surface the massif was cut from.

**Blocks, 60 m to a pixel (`mass.rs`).** For each size, space is cut into blocks: by bedding and two joint sets, or into irregular many-sided pieces, in shares set by the rock. A block stands or has fallen **as a whole**:

    solid(p) = depth(p) x rest + sum over sizes [ keep x depth(middle of p's block) + luck of that block ] - open joints  > 0

- `depth` is the way into the massif. `keep` is the share of the question that size decides; what no size has decided stays with `rest`.
- Faces are joint planes, corners are true corners, a block that outlasts the one below it is a roof, an opened joint is a chimney.
- Sizes below about two pixels leave their share to `rest`, whose mean is the same. That is why nothing moves when finer sizes join.
- Smaller blocks gnaw only near the faces of larger ones. Without this the whole inside of a doubtful block turned to rubble (round 0).
- Joints come in swarms: a slow field makes some ground sound and some crushed.
- Chips are lost from every face, down to 3 mm: a displacement constant over each chip.
- Columnar lava: every larger question is put for the whole column, so big faces are ribbed by its sides.
- Soft beds are eaten back in proportion to their thickness.

**The rocks** are rows of 14 numbers (`Rock`), plus how steep each layer stands (`layers`):

| Rock | Layers, and the angle they keep | Block shape (joint, joint, bed) | What it shows |
|---|---|---|---|
| Massive limestone | 95 m at 77°, 38 m at 58°, 13 m at 41° | 1.1 : .9 : .8, mostly irregular | towers, clefts, ochre roofs, grey washed faces |
| Bedded limestone (the valley) | 62 m at 79°, 20 m at 58°, 17 m at 35° | 1.3 : .9 : .55, mostly jointed | bands, benches |
| Granite | one body at 74° | 1.5 : .9 : 1.9 | large sheets, corners, rounded edges, crystals |
| Red sandstone | 34 m at 83°, 16 m at 60°, 20 m at 38° | 1.5 : 1.1 : .62 | stacked ledges, deep undercuts, fine laminae |
| Folded schist | 56° and 66°, folds 34 m high, 210 m apart, leaning | 1.7 : 1.1 : .24 | thin plates that follow the folds |
| Basalt | 24 m flows at 80° with 5 m rubble between | columns 2 m wide | ribbed bundles, uneven cross joints |

The angles, sizes and shares are OURS, inside the ranges the sources give; no number was set for one scene.

**What lies on it (`crag.rs`).** Rubble where the massif is gentler than about 44 degrees. Snow by hollow, height, slope and sun, and steeper in gullies that avalanches feed: studies found snow at every slope angle, with no fixed limit (sources 24, 25). Both are bodies with their own surface, not paint. Colour has causes: grey where rain washes, ochre under roofs where it does not (asked by looking for rock 1.6, 5 and 13 m overhead), pale scars where a whole neighbouring block has gone, black runs below gullies, lichen on wet old faces, turf on ledges below the tree line.

**The skin (`net.rs`).** A grid of directions and of steps in distance that grow with distance, so cells are about a pixel wide everywhere. Surface nets with exact crossings. Every point answers "rock or air" and "no face nearer than this"; the search steps by the second answer. The test `safe_means_safe` caught that height above ground is a false measure of distance before a tall wall; the bound now comes from the highest and lowest ground within eleven widths.

**The light** is `photo-real`'s path tracer: sun with its true disc, sky, and every bounce from rock, snow, water and ground, without a denoiser. Shadows at every size come from the true form. Exposure is now by the light that falls on open ground (`develop.py`), as with a hand-held meter; the lake has +.9 stop, the rock views +.5, the valley +.4.

## 3. Rounds
@@ROUNDS@@

## 4. Measured again
@@AFTER@@

## 5. Cost, as counts at 3024 x 1890
@@COST@@

## 6. What works, what does not
@@WORKS@@

## 7. What the engine must build
@@BUILD@@

## 8. Sources

All SEARCH: seen as search summaries on 23 and 24 December 2026, none opened in full. The numbers taken from them are the ones quoted here; everything else in the code is OURS or PRIOR.

**Cliffs, joints and blocks**
1. Selby 1982, rock mass strength and slope form (Earth Surface Processes and Landforms 7): joint spacing carries the most weight, 30 %. Used: slope limit by layer.
2. Dussauge and others 2003, statistics of rockfalls (JGR): volume exponent .5 ± .2 on steep cliffs, alike for granite and limestone. Used: scars at several sizes in groups.
3. Guerin and others 2020, forty years of rockfall in Yosemite (Geomorphology 356): 235 falls found on two walls.
4. Gross and others 1995; Penn State pages on joint spacing: spacing goes with bed height, joints stop at bedding. Used: joints are drawn anew for each bed and end at it.
5. Ji 2022 (Polytechnique Montreal): spacing against bed thickness flattens for thick beds.
6. Chemenda and others 2021 (JGR): the same relation is not a straight line.
7. USGS Open-File 80-23: joint spacing in sandstone, shale and limestone near Pittsburgh.
8. Candela and others 2012 (JGR): roughness of fault faces as a power law over many sizes.
9. Aubertin 2025 (ETS Montreal): rock face roughness from lidar with a Hurst exponent, four sites.
10. Physics Today on Martel's sheeting joints: sheets open where the surface is convex and pressed. Wikipedia, exfoliation joint: spacing grows with depth, centimetres to metres.
11. Goehring and Morris 2008, columnar joints in basalt (JGR): width goes with the inverse of the cooling rate. Used: one width for a flow.
12. Scarp retreat (Wikipedia; a dryland caprock study at par.nsf.gov 10508902): hard over soft gives an upright cap over a gentler slope.

**Mountains, ice and debris**

13. Augustinus 1988 (Waikato): trough form goes with joint spacing, not with the strength of the stone.
14. Krabbendam and Glasser 2011: joint spacing and hardness steer glacial erosion.
15. Cordonnier and others 2016, terrain from uplift and rivers (Computer Graphics Forum). The idea of solving along the drainage tree.
16. Tzathas and others 2024, analytical erosion (Computer Graphics Forum): steady solutions with landslides, coarse to fine. The nearest to ours; our solution was written without seeing its equations.
17. Schott and others 2024 (SIGGRAPH): terrain amplification that keeps its rivers.
18. French Alps talus study (IRD): slopes near 35 degrees, two-part profile below high walls. 
19. Marchi and others 2008, rocky headwaters in the Dolomites: width of couloirs does not follow the area drained.
20. Gully systems in the Austrian Alps (Studia Geomorphologica 37): 4 to 13 % of the area.
21. Debris-flow incision, Earth Surface Dynamics preprint 2022-47: slope against area departs from rivers' law in steep small basins.
22. Bithell and others 2014: scree lies below its angle of repose under high cliffs.

**Snow, colour**

23. Bloeschl and Kirnbauer 1992 (through source 24): usually bare above 60 degrees.
24. Wirz and others 2011 (The Cryosphere 5): no simple relation of snow depth and slope on rock.
25. Sommer and others 2015 (Frontiers in Earth Science): snow stayed at every angle; ground steeper than 60 degrees held 10 % of it.
26. USGS 1971, reflectance of selected rocks: weathering and lichen change it strongly. No table could be read.
27. National Park Service on mineral-stained bluffs and on lichens in Yosemite: dark streaks by wet organisms and minerals, black crusts on seasonally wet faces.

**Drawing it**

28. Paris and others 2020, rocky scenery with implicit blocks (The Visual Computer): blocks from fracturing, set on a coarse terrain. Closest published idea to ours; it places blocks from a tile, we ask one sum with no tile.
29. Paris and others 2019, terrain with implicit 3D features (ACM TOG). Peytavie and others 2009, Arches.
30. Horizon maps: Max 1988 (through Wikipedia); Snyder and Nowrouzezahrai 2008; Fourier-compressed horizon maps, HPG 2025.
31. Crack-free levels of volume terrain, RWTH Aachen 2013 (VMV).
32. Pixel-sized triangles in a browser: `nanite-webgpu` (page only, no code taken); Chrome's December 2026 note on 64-bit atomic minimum, an **optional** feature that we may not rely on.

**Photographs** (checked against, not committed): Ubuntu packages `lomiri-wallpapers-16.04` (Picos de Europa, Aizkorri), `ubuntu-wallpapers-cosmic` (Parnassus), `-eoan` (Dolomites), `-artful` (Grand Canyon), `-bionic` (Rubihorn), `-lunar`, `xubuntu-community-wallpapers-jammy` and `-xenial` (Dolomites, Matterhorn, Garden of the Gods), `ubuntu-mate-wallpapers-artful` (schist) and `-photos` (Half Dome).
