# Faults and fire: ground made by moving plates and rising melt, 10 km to 1 cm

23 Dec 2026. Job `faults-and-fire`. Code: `photoreal/tools/objects/faults-and-fire/` (Rust, no packages; it uses planet-geology's modules as they are). Pictures: branch `cloud/faults-and-fire-images`.

**What to know first**

- **Every break and every volcano reads its cause from planet-geology's maps.** The plates' speed over the age of the ground gives how much opening there is to share out; a published law shares it among breaks. Where nothing pulls, nothing breaks (tested).
- **A wall is a wall.** A page cell holds two heights and the distance to the nearest wall between them, so a crack has sides, a floor and a true depth. Walls are built of the pieces their joints cut: columns, squared blocks, or fractured massive rock. Nothing is read from above, so nothing is drawn out down a face.
- **Rivers and slip run together.** Bent streams, faceted spurs and ponds come out of the same steps; none is drawn.
- **No photograph and no full paper could be opened.** Every outside host tried was refused. Sources are search summaries, and the pictures were judged against memory and against measured facts. **The sheet beside five real photographs that the brief asks for is not done.**
- Nothing has run on a graphics card. Costs are counts, and CPU seconds on a shared 4-core machine.

**Labels.** SEARCH: read as a search summary. PRIOR: memory. OURS: our choice. DERIVED: computed or tested here.

## 1. How it works

| Step | File | What it does |
|---|---|---|
| Cause | `cause.rs` | reads opening, closing, rift and trench distance, shortening, floor age; works out sliding edges and parting speed again from the plates |
| Laws | `laws.rs` | one function for each published law, source beside the number |
| Breaks | `faults.rs` | how many, how long, how far moved; rows of parts that step aside, pass each other and join |
| Slip with rivers | `work.rs` | a square where faults move and streams cut, step by step, with planet-geology's river solver |
| Fire | `fire.rs` | cones, sunk craters, lakes of melt, necks with dikes, flows laid lobe by lobe, ropes, furrows |
| Pages | `sheet.rs` | nested pages, each four times finer; the coarse one holds the mean of the fine one |
| Pieces | `blocks.rs` | walls as standing and fallen pieces; loose stones |
| Gas | `gas.rs` | ash column, steam, lightning |
| Pictures | `draw.rs` | the reference tracer |
| Places | `scenes.rs`, `scenes2.rs` | each place is found by its cause |

**The page cell** is 21 numbers. Four make the shape: `lo` (ground on the low side), `hi` (ground on the high side), `d` (distance to the wall, positive on the low side), `lean`. Each is smooth by itself, so a wall stays sharp at any cell size. Far from a wall `lo` and `hi` close on each other. The rest is state: years since this surface was made, loose cover, stones and their largest size, melt skin, ash, heat above the air, standing water, red scoria, pale salts, kind of rock, slope, and which way the wall faces.

**Whether a piece stands** is decided once, at the piece's own middle. An earlier version asked from the ray's position; pieces then flickered and rays fell through walls.

## 2. Causes read, and what was missing

| Needed | From planet-geology | Done here meanwhile |
|---|---|---|
| Speed of sliding between plates, and distance to that edge | **not kept** | `Slide`: the plates are run again and the edges read off. **Asked for: a `slide` map beside `rift`** |
| Speed of parting on ocean floor | **not kept** (`open` is for continents only) | same place. The slope of the floor-age map was tried first and gave 88 km/Myr where the plates part at 5.5 |
| Which plate a fine cell belongs to | thrown away after use | the same vote is taken again. **Asked for: keep `own`** |
| Lakes in dry basins below sea level | every place under 0 is sea | sea only where the 4 km mean is under 0 |

**World used:** record `terra` with seed 4 (`terra4`). Seed 21 has no sliding edge on land and no ridge above the sea; 20 seeds were tried and nothing was placed by hand.

## 3. Laws and numbers

| What | Number | Source |
|---|---|---|
| Slip over length, grown faults | .001 to .1; we use .02 | Kim and Sanderson and later compilations, SEARCH |
| Opening and drop of a crack in young lava | 68 m and 40 m on 7.7 km | Gudmundsson, Thingvellir, SEARCH |
| Lengths in that swarm | 57 m to 7.7 km, mean 620 m | same |
| Number longer than L | L^-1.7 | exponents vary over nearly the whole possible range (Bonnet and others 2001, SEARCH); 1.7 PRIOR |
| Overlap over step where tips pass | mean 4.2, scatter about threefold | Long 2011, SEARCH |
| Broken zone beside a fault | grows with slip from zero | Faulkner and others 2011, SEARCH; half the slip, PRIOR |
| Scarp in loose ground | diffusion, 1.1 to 16 m2 per thousand years; free face lasts hundreds to a few thousand years; 50 to 90 degrees falls to 30 to 37 | Hanks and others 1984; Wallace 1977, 1978, SEARCH |
| Column width | Peclet number near .2, so width = .12 of depth under the cooling face | Goehring, SEARCH; the step to depth DERIVED |
| Sinking and rising of a ridge swarm | 5 to 20 km wide | SEARCH |
| Cone profile | upper half straight, lower half logarithmic | Karatson and others 2010, SEARCH |
| Cinder cone | height .18 of the base, down to .08 with age | Porter 1972; Wood 1980, SEARCH; crater .40 PRIOR |
| Dike | 2900 m long, 2.3 m mean and 7.2 m most thick | Delaney and Pollard 1981, SEARCH |
| Flow thickness | yield stress over (density x gravity x slope) | Hulme 1974, SEARCH |
| Ropes | folds of a stiff skin; second set 5 times longer on basalt | Fink and Fletcher 1978 and a 2018 abstract, SEARCH |
| Lake crust | moves about .5 m/s; parts along zigzag seams | USGS, Halemaumau, SEARCH; ours .12 m/s OURS |
| Heat of the skin by age | 1356, 1222, 969, 577 K at 1, 10, 100, 3600 s | `planet-lava/thermal.ts` |
| Ash column | rate = 140 H^4.14 (kg/s, km) | Mastin 2014, SEARCH |
| Ice ridges | to 300 m high, under 5 km wide | SEARCH |

Stretched beyond their range: the lava opening law on ice; Earth's cone shapes on other worlds.

## 4. Tests

`cargo test --release`: 14 tests, all pass, about 3 s once the globe is on disk. Values DERIVED.

| Asked | Test | Found |
|---|---|---|
| Every fault lies on a cause | no pull gives no break; breaks stay where the pull is; the ridge has a parting speed behind it and quiet ground far from any edge has none | pass |
| Lengths follow the law | whole breaks longer than 250, 500, 1000, 2000 m on ten squares | exponents 1.57, 1.72, 1.78 for a wanted 1.7 |
| Openings add up to the pull | widths times lengths against the stretching asked for | 1.22 of it: **22 % too much**, from the scatter given to each break |
| The Thingvellir swarm | mean length from its shortest and longest by our law | 134 m; **measured 620 m.** One law from 57 m up makes too many short breaks. The test only asks for the right order of size |
| Tips that pass | overlap over step, 522 pairs | median 3.4 (published mean 4.2) |
| No seams | the same ground asked from two squares 6 km apart, 6000 places | none differ by over 5 cm. Only breaks over 150 m: shorter ones are made near the middle of a square only, so **two squares do differ in small cracks** |
| Levels agree | wide cell against the mean of its fine ones | equal to rounding |
| Same seed, same ground | every bit of two bakes | equal |
| Walls keep rays out | 0.7 of the distance given, in random directions from 3900 places | 31 of 54 922 steps end in rock (0.06 %); seen as rare dots |
| Columns | sides counted on 240 cells | five 22 %, six 63 %, seven 12 %, four 3 % |
| Streams bend | 80 m of sliding | they bend by 80 m; without it 0 |

## 5. What each picture shows, and what still gives it away

Judged by us only, against memory. Nobody outside has looked. Worst fault first in each row.

| Picture | Cause that placed it | What still gives it away |
|---|---|---|
| `ridge-stand` a crack to stand beside | plates part at 5.5 km/Myr | lava top too even and grey, with little moss for so wet a place; column rows too straight |
| `ridge-down` a crack looking down into | same | water a flat teal with no floor to be seen; near rim cut in saw teeth |
| `columns` | the largest drop of that swarm | too many short rows of columns at one height; few fallen columns at the foot |
| `scarp` fresh step across a plain | slip of the last 6000 years | the bank is one brown mass without layers of gravel; stones too much of one kind; a few thin slivers hang over the lip and some dashes float far off |
| `rift-air` | 5 km/Myr of pull, 2 million years of slip | a long wall at one height along the main fault; ground soft and pale; no plants; furrows of one size |
| `rift-fly` clip, 96 frames, 960 px wide | same | as above. Checked frame by frame: the change from one to the next stays even (mean 9.0 of 255, most 10.4) and brightness never jumps by over 0.8, so nothing pops. Narrower than the 1600 px asked of still pictures |
| `mud` | widest dried pond of the rift | clods stand upright at some corners; crack edges have small teeth; no curled flakes |
| `ridge-air` ridge above the sea | parting plates | flows are blurred patches from this height; ground lacks forms of 10 to 100 m |
| `maar` | melt meeting wet ground on a crack | wall thin and even; no layers of ash |
| `lake`, `skylight` | largest crack; young flow | crust is cells and not moving plates; ledges almost black; wall in the skylight smeared |
| `rope`, `rope-close` | youngest smooth flow | ropes comb-straight in places; at 10 cm the skin looks like cast metal, with dimples too round |
| `slip`, `slip-stand` | plates slide at 9 km/Myr, 45 000 years | hills round and like fur; washes one pale ribbon; the trace itself hardly shows from the air |
| `folds` | country shortened by 22 km of thickening | seen as a cut plateau: the folds' noses do not read. **Beds, folds and wear are planet-geology's**, only drawn by us |
| `cone` at dawn | young arc volcano on land | less steep than the finest real cones; no forest; far hills like cloth |
| `ash` | same volcano, 3 million kg/s, 11 km high | cloud edge too much like cotton balls; no ash falling out |
| `neck` | the one vent on land older than 1.5 Myr | dikes are rows of pillars and not walls; plain too bare; body lacks upright jointing |
| `shield-space`, `shield-rim` | giant shield on a still lid | flows are plain rays; crater rims drawn thin; rim ground ridged like bark |
| `wrinkle` | a cooling still lid. **Its place and strike are ours, not read from a map**, for planet-geology keeps no stress there | lost among craters; ridge broken up |
| `ice` | main ridge of the ice shell | blocks as clean as cut glass; no rubble in the slot; light inside ice is only a tint |
| `io` | foot of the highest block | mountain smooth as clay; flow edge without lobes; plain pale, not varied |
| `ladder-0` to `-4` | the ridge | places agree; from orbit there is no cloud and coasts are hard |

**Common to all:** clean sky without cloud; no plants; colours of rock too alike within a picture; loose ground lacks grass, tracks and drift.

**Not from a cause:** which side of a break is higher (86 % toward the middle, OURS), the number of cones in a row, the neck's height and its four dikes, the four sunk craters of the giant shield, and which hour the volcano erupts.

## 6. Rounds

| Round | Worst faults | Cause, and cure |
|---|---|---|
| 1 | speckled walls; ridge opening at 88 km/Myr; camera inside the crack | speed read from the slope of a rough map; now from the plates |
| 2 | pepper on every wall | each piece was judged from where the ray stood, and the noise that shapes alcoves was cut off below its own size. Judged at the piece's middle, noise bounded |
| 3 | pyramids for cones; columns in loose soil; brick neck; pale fog from the air | heaps added up instead of the higher one standing; loose ground and massive rock got their own faces |
| 4 | loose scarp like television noise; neck sliced into plates | a pattern's scale changed from place to place; steps too long beside near-upright ground |
| 5 | flakes hanging in cracks | layers thinner than the ray's stop distance passed for a touch |
| 6 | slots pitch black; more flakes, from capped distances and from grain laid on empty air; white continents and a square island from orbit | light rays too wide to enter a slot, now narrow; the whole globe had been given one place's climate; wide pixels stopped high above the sea |

Only the last rounds were kept as pictures (`rounds/` in the images branch); the earlier drafts were overwritten.

## 7. Cost

**No graphics card has run this.** Counts are from the reference tracer, for one eye ray at 1600 x 1000; a frame of 3024 x 1890 is 5.7 M pixels.

| Place | Steps, eye ray | steps to the sun | steps for sky light | walls asked | stones asked | s to make ahead | s to draw |
|---|---|---|---|---|---|---|---|
| `rift-air` | 178 | 79 | 84 | 7 | 4 | 23 | 231 |
| `slip` | 79 | 56 | 77 | 0 | 14 | 32 | 192 |
| `folds` | 81 | 40 | 63 | 17 | 3 | 2 | 227 |
| `cone` | 95 | 55 | 36 | 0 | 6 | 13 | 54 |
| `ridge-air` | 140 | 58 | 97 | 4 | 22 | 5 | 89 |
| `ridge-stand` | 156 | 119 | 108 | 137 | 43 | 7 | 367 |
| `ridge-down` | 81 | 164 | 161 | 319 | 41 | 7 | 690 |
| `columns` | 138 | 85 | 105 | 137 | 38 | 6 | 306 |
| `scarp` | 113 | 52 | 81 | 93 | 50 | 18 | 187 |
| `mud` | 91 | 68 | 101 | 9 | 2 | 5 | 114 |
| `rope` | 15 | 101 | 135 | 0 | 55 | 13 | 214 |
| `lake` | 86 | 84 | 144 | 134 | 52 | 3 | 248 |
| `neck` | 168 | 70 | 84 | 10 | 35 | 2 | 119 |
| `ice` | 59 | 59 | 107 | 130 | 36 | 4 | 331 |
| `io` | 114 | 50 | 54 | 1 | 63 | 2 | 120 |
| `shield-rim` | 239 | 62 | 91 | 7 | 17 | 14 | 113 |

Times are wall seconds on 4 shared cores for 1600 x 1000 with 4 rays a pixel (9 for `rift-air`, `slip`, `folds`), some while other work ran. Sun and sky counts include those of the second ray. **For 3024 x 1890 multiply an eye ray's counts by 5.7 million:** beside a crack that is 460 to 890 million steps for the eye alone and 780 to 1800 million wall questions with sun and sky, far past any frame budget; see below.

A *step* reads one page (four cells of 21 numbers). A *wall* asks for 9 pieces in one or two layers; whether a piece stands is remembered, so most cost a hash and a table look-up. *Stones* looks up four cells for each halving of size that a pixel can show.

| Item | Made on the CPU | Memory |
|---|---|---|
| Pages of 1024^2, six levels | 4.2 s on 4 cores | 84 bytes a cell as floats: 88 MB a level. Packed for the engine we estimate 14 bytes, 15 MB a level (OURS, not built) |
| River square 1200^2, 24 steps | 17.6 s, mostly one core: **the dearest item** | 24 bytes a cell, 35 MB |
| Lava flow, 5200 lobes on 1040^2 | 0.13 s, one core | 16 bytes a cell, 17 MB; can be dropped after the bake |
| Break list, 7140 breaks | 0.8 s, one core | 64 bytes each, 0.5 MB |
| Ash column, 200 cells wide | 2.8 s on 4 cores | 12 bytes a cell, 96 MB as floats; about 1/12 packed |
| Edges of plates (`Slide`) | 6 s, once a world, kept on disk | 25 MB |

**Where it is too dear.** Beside a crack an eye ray asks for a wall 100 to 290 times, bounce and shadow rays included. In the engine, walls near the eye should be marched only for the eye ray and the sun, with sky light from the page, and beyond about 200 m they should be bumps in the page. That cut is not built or shown here, nor are the three settings LOOK.md asks for.

**One knob:** a piece, stone or grain is drawn while it is wider than a set number of pixels (2.5 for blocks, .75 for stones, 2 for grain), each fading over a range of sizes.

## 8. Asked for and not done

**Built but shown in no finished picture:** thrust faults (`Kind::Thrust` exists; the fold belt is planet-geology's own ground drawn by us).

**Not built:**
- Pulling apart: hot springs, mud pots, vents and pillow lava on the sea floor. `landforms-fire` has first versions.
- Pressing together: overturned beds, uplifted shore terraces, a thrust scarp of its own.
- Cracks: frost wedges and drying after repeated wetting. Joint sets are only the walls' own.
- Volcanoes: domes, tuyas, tubes beyond their roof holes, glowing rivers of lava, fountains.
- Worlds: Io's sunk craters up close, torn ice bands, long troughs on a still lid.
- A clip of long time running fast; earth movement is only a formula of the clock.
- The common light module, water module and noise of the plan: light here is this tracer's own, with one sun.

## 9. What we must build for the live renderer

| Piece | Here | Missing | Memory | Cost, as counts | Needed at | Cheapest; better |
|---|---|---|---|---|---|---|
| Two heights and wall distance in a page | `sheet.rs` | three more channels in the ground page, 16 bit each | 6 bytes a texel | one more read near walls | all | nearest wall only; nearest two |
| Break list for a page | `faults.rs` | worker port | 64 bytes a break, some thousands | about 4 to 20 breaks a texel at bake | under 30 km | long breaks only; all |
| Slip with rivers | `work.rs` | joined to the land worker's own steps | 6 MB for 1024^2 | 24 flood passes | under 30 km | no slip history; as here |
| Walls of pieces | `blocks.rs` | WGSL; near the eye in the march, farther as bumps in the page | none | 9 pieces a layer, 1 to 2 layers, 1 page read each | under about 200 m | one layer; two |
| Flows, lobe by lobe | `fire.rs` | worker port | 4 values a cell | 5000 lobes, 0.13 s | under 50 km | outline only; as here |
| Lava lake | `fire.rs` `Lake` | planet-lava's moving plates in its place | none | 2 cell lookups | under 5 km | as here; moving plates |
| Ash column | `gas.rs` | bake to bricks; light on the same bricks | 11 MB | 8 to 150 steps a ray | to orbit | half the steps; as here |

**Build order:** 1 wall channels in the page. 2 break list in the worker. 3 pieces in the march near the eye. 4 slip joined to the land worker. 5 flows and cones as page recipes. 6 gas bricks.

**Earth movement over long time:** all shapes here are closed forms of the clock (slip = speed x time), but the pictures show single moments. The river square must be solved again for each moment.

## 10. Sources

Read only as search summaries.

Faults and cracks: [displacement and length, revised compilation](https://frontiersin.org/articles/10.3389/feart.2022.907543/full), [review and critique](https://spiral.imperial.ac.uk/entities/publication/f18d69e1-7740-4a7b-9c88-32c9835c20c0), [scaling of fracture systems, Bonnet and others 2001](https://www.research.ed.ac.uk/en/publications/scaling-of-fracture-systems-in-geological-media/), [Thingvellir and Icelandic fissures](https://www.preprints.org/frontend/manuscript/59c88c571d5459806bc302784dc3d11b/download_pub), [relay zones, Long 2011](https://etheses.durham.ac.uk/id/eprint/872), [relay scaling](https://geospatial-research.com/?p=3925), [damage zones, Faulkner and others 2011](https://repositorioslatinoamericanos.uchile.cl/handle/2250/9273197).
Rifts, scarps, sliding: [East African border faults](https://orca.cardiff.ac.uk/id/eprint/112226/1/2018hodgemsphd.pdf), [scarps by diffusion, Hanks and others 1984](https://pubs.usgs.gov/publication/70013604), [range fronts, Wallace 1978](https://pubs.usgs.gov/publication/70156385), [Wallace Creek](https://authors.library.caltech.edu/36532), [Iceland's rift zones](https://par.nsf.gov/servlets/purl/10150035), [abyssal hills](https://pmc.ncbi.nlm.nih.gov/articles/PMC9282452).
Fire: [columnar joints, Goehring and Morris 2008](https://www.physics.utoronto.ca/~nonlin/preprints/GM_JGR08.pdf), [Goehring, Mahadevan and Morris 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2615021), [columns, National Park Service](https://www.nps.gov/subjects/volcanoes/columnar-jointing.htm), [shape of stratovolcanoes, Karatson and others 2010](https://ui.adsabs.harvard.edu/abs/2010JVGR..193..171K), [scoria cones, review](https://www.frontiersin.org/articles/10.3389/feart.2025.1667680/full), [Ship Rock's dikes, Delaney and Pollard 1981](https://pubs.usgs.gov/publication/pp1202), [flows, Hulme 1974](https://academic.oup.com/gji/article-pdf/39/2/361/1711595/39-2-361.pdf), [ropes, Fink and Fletcher 1978](https://pure.psu.edu/en/publications/ropy-pahoehoe-surface-folding-of-a-viscous-fluid/), [lake crust, USGS](https://www.usgs.gov/news/photo-and-video-chronology-kilauea-october-23-2013), [column height, Mastin 2014](https://pubs.usgs.gov/publication/70059037).
Other worlds: [Europa's double ridges](https://news.stanford.edu/?p=43390), [wrinkle ridges on the Moon](https://www.frontiersin.org/journals/astronomy-and-space-sciences/articles/10.3389/fspas.2023.1037395/pdf), [Io's plains and flows](https://ntrs.nasa.gov/api/citations/20080041016/downloads/20080041016.pdf).

### How others draw such ground

| Source | Method | We take |
|---|---|---|
| [Paris and others 2019, terrain with implicit 3D features](https://hal.archives-ouvertes.fr/hal-02273097) | height field plus solids built from primitives | solids only where a height cannot hold the shape |
| [Paris and others 2020, rocky scenery with implicit blocks](https://perso.liris.cnrs.fr/aparis/public_html/projects/paris2020_Blocks.html) | cliffs cut into blocks by joint sets | same aim; ours judges each block once from the wall's distance |
| [Peytavie and others 2009, rock piles](https://diglib.eg.org/handle/10.2312/CGF.v28i7pp1801-1809) | cells of a stretched distance, tiles without repeat | cells stretched by the joint sets |
| [Peytavie and others 2020, planets in real time](https://searchworks.jioinstitute.edu.in/articles/edsair__edsair.doi.dedup.....855e4c4c58423e469a844facd4c39993) | subdivision by rules on the GPU | detail that agrees with the coarse level |
| [Kedadry and Cordonnier 2024, lava with Green's functions](https://diglib.eg.org/handle/10.2312/sca20241172) | depth-averaged flow, real time | not needed: our flows are finished ones |
| [Volcanic Skies 2024](https://diglib.eg.org/handle/10.1111/cgf15034) | coarse plume, fine detail added after | same split |
| [Infinigen](https://arxiv.org/pdf/2306.09310) | liquid solver for lava | too dear here |
| [Nanite, SIGGRAPH 2021](https://advances.realtimerendering.com/s2021/Karis_Nanite_SIGGRAPH_Advances_2021_final.pdf) and [a volcanic scene with it](https://80.lv/articles/shaping-peaceful-volcanic-environment-with-unreal-engine-5-houdini) | clusters of triangles by size on screen; hand-made ground | size on screen as the one rule |
| [Large terrain, Activision 2023](https://advances.realtimerendering.com/s2023/Etienne%28ATVI%29-Large%20Scale%20Terrain%20Rendering%20with%20notes%20%28Advances%202023%29.pdf) | vertices on a quadtree grid | nested pages |

None of the summaries gave a frame cost.

**Downloads to ask for:** network access to upload.wikimedia.org, images-api.nasa.gov, photojournal.jpl.nasa.gov, pubs.usgs.gov and the journals above.
