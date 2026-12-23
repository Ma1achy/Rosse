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

TESTS

## 5. What each picture shows, and what still gives it away

STATE

## 6. Rounds

ROUNDS

## 7. Cost

COST

## 8. Asked for and not done

NOTDONE

## 9. What we must build for the live renderer

| Piece | Here | Missing | Memory | Cost, as counts | Needed at | Cheapest; better |
|---|---|---|---|---|---|---|
| Two heights and wall distance in a page | `sheet.rs` | three more channels in the ground page, 16 bit each | 6 bytes a texel | one more read near walls | all | nearest wall only; nearest two |
| Break list for a page | `faults.rs` | worker port | 60 bytes a break, some thousands | about 4 to 20 breaks a texel at bake | under 30 km | long breaks only; all |
| Slip with rivers | `work.rs` | joined to the land worker's own steps | 6 MB for 1024^2 | 24 flood passes | under 30 km | no slip history; as here |
| Walls of pieces | `blocks.rs` | WGSL; near the eye in the march, farther as bumps in the page | none | 9 pieces a layer, 1 to 2 layers, 1 page read each | under about 200 m | one layer; two |
| Flows, lobe by lobe | `fire.rs` | worker port | 4 values a cell | 5000 lobes, about 1 s | under 50 km | outline only; as here |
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
