# Ground close: rocks, loose ground and the bare surface

23 Dec 2026. Job `ground-close`. Code: `photoreal/tools/objects/ground-close/` (Rust, no packages). Pictures: branch `cloud/ground-close-images`. Read `planet-land.md` and `terrain-shared.md` first.

**What to know first**

- **Cliff, block, stone, gravel and grain are one family.** One lattice gives every piece, one law says how much ground each size covers, one routine makes the shape and one paints it. A piece is a solid near the eye, a bump on the ground farther off, then only its share of the colour.
- **A rock is a record of numbers**, 34 of them so far: minerals, grain, how it parts, what weather does to it. Its past is three more numbers: carried by water, blasted by sand, years outdoors. A river cobble is granite with a past, not a new kind.
- **The ground sheet no longer tries to hold walls.** Every attempt gave ribs or curtains (section 9). Bare rock is made of joint blocks bedded in the slope.
- The pictures come from our own path tracer on the CPU. They are the reference for the engine, **not a view of the engine, and nothing here has run on a graphics card.**
- **No photograph and no full paper could be opened.** The network refused every picture host tried (section 2). Judgement was against search summaries and memory. The side-by-side comparison that `LOOK.md` asks for is still owed.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: computed or tested here. COUNTED: counted by our own code. OURS: our choice.

## 1. What is built

| File | What |
|---|---|
| `kinds.rs` | reflectance of 38 minerals, their mixing, 34 rock records |
| `stone.rs` | a stone as a solid: joints, chips, bites, beds, skins, pits, honeycombs, flutes, wear by water and wind; its mesh |
| `paint.rs` | colour and gloss at a point: crystals, beds, pebbles, veins; then rind, rust, varnish, lichen, moss, dust, rime, wet |
| `place.rs` | the size laws, the lattice, how a piece comes to rest |
| `pat.rs`, `soil.rs` | cells, crack nets, wave trains; crumbs, ripples, curled plates, tracks |
| `land.rs` | the ground as one sheet of points about a pixel apart, and rays against it |
| `draw.rs`, `heaven.rs` | light: sun, sky, bounces, light inside ice and snow, glints, airless soil |
| `places*.rs`, `ladder.rs` | the places drawn |
| `land.ts`, `wood.ts` | bring in solved land from `planet-land`, and plants from `living-ground` |
| `m.rs`, `bvh.rs`, `sky.rs`, `scene.rs`, `develop.py` | copied from `living-ground`, which owns them; `develop.py` drops the half stop added there for leaves |

**Kept from others:** mineral names and most fields of a record are those of `land-kinds/matter.ts`; the Mars size law is that of `planet-land/rocks.ts`; exposure is the shared rule of `terrain/exposure.ts`; the ladder views stand on `planet-land`'s own maps, unchanged.

## 2. Research

Two rounds of search, 33 questions. Direct requests to upload.wikimedia.org, commons.wikimedia.org, mars.nasa.gov, photojournal.jpl.nasa.gov, speclib.jpl.nasa.gov, usgs.gov, images-api.nasa.gov and api.polyhaven.com were **all refused** by this session's network rules. So every row is SEARCH: a summary, not the paper.

### Rocks and how they lie

| Source | What it says | What we do with it |
|---|---|---|
| [Domokos and others 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7414180) | broken rock is on average a box: six faces, eight corners | a piece starts as six skewed faces, then loses corners |
| [Domokos and others 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3922984) | rivers take edges first with the axes unchanged, then size | `round` blends to an egg of the same axes |
| [Miller, Szabo and others, summary](https://earth.sas.upenn.edu/content/quantifying-significance-abrasion-and-selective-transport-downstream-fluvial-grain-size) | over a third of a pebble's mass can go by wear; sorting makes most of the fining | size from sorting, shape from wear, set apart |
| [Roundness charts, Zheng and Hryciw](https://par.nsf.gov/servlets/purl/10213181) | Krumbein's nine steps; Zingg's four forms part at axis ratios of 2/3 | axis ratios are drawn round each kind's mean |
| [Golombek and others 2003](https://ntrs.nasa.gov/citations/20030111177), [2021](https://doaj.org/article/98ae1be227d846ee84e6d8001674918b) | cover of rocks wider than D is k exp(-(1.79 + 0.152/k) D); 0.6 to 5 % at InSight | `Law::Mars` |
| [Lunar boulders, Watkins and others](https://ntrs.nasa.gov/api/citations/20170001954/downloads/20170001954.pdf), [Shoemaker and Morris 1970](https://pubs.usgs.gov/publication/70227167) | power laws, exponent from -1.5 to -4 by site; more blocks where the soil is thin | `Law::Broken` with its own exponent; blocks gather round craters |
| [Goehring and Morris 2008](https://www.physics.utoronto.ca/~nonlin/preprints/GM_JGR08.pdf) | column width and its chisel bands scale together, both inversely with cooling rate; five, six and seven sides lead | columns are cells of one net; bands 0.09 m on columns 0.44 m wide |
| [Goehring 2012](https://ar5iv.arxiv.org/html/1211.6762) | first drying gives T-joints; repeated wetting turns them to 120 degrees in about four rounds | two crack nets: `Plates` (in order, square) and `hexes` (three to a corner) |
| [Spheroidal weathering, Japan 2015 and Buss](https://www2.jpgu.org/meeting/2015/session/PDF/H-GM02/HGM02-02_E.pdf) | shells 2.5 to 5 cm thick whatever the core's size; joints 2 to 6 m apart | peeling skins of 3 cm; tor joints 1.7 to 3.8 m |
| [Karren study](https://ir-api.ua.edu/api/core/bitstreams/eb73d99e-d78a-4273-b304-237db47e6243/content) | grooves 2 to 3 cm wide, 1 to 2 cm deep | flutes of 2.2 cm by 1.1 cm on limestone |
| [Honeycomb weathering](https://en.wikipedia.org/wiki/Honeycomb_weathering), [Adamovic](https://www.irsm.cas.cz/materialy/acta_content/2011_01/3_Adamovic.pdf) | salt; pits deepen at their floors; faces sheltered from rain keep them | cells with thin walls, on steep and lower faces only |
| [Ventifacts at Pathfinder](https://pubs.usgs.gov/publication/70021742) | about half the rocks are wind-cut; flutes share one direction; hard rock gets facets, soft rock flutes | up to three facets that meet in a keel. The shared direction is **not** kept |
| [Luckman 1973](https://macsphere.mcmaster.ca/bitstream/11375/29253/1/Luckman_Brian_H_1973_May_phd.pdf), [scree summary](https://www.wikipedia.org/wiki/Scree) | size grows down the slope as a logarithm, irregularly; slopes near 35 degrees | middle size from 4.5 cm at the crag to 62 cm at the foot, broken up by chutes |
| [Imbrication](https://en.wikipedia.org/wiki/Imbrication_(sedimentology)) | flat pebbles lean upstream, best where they touch | `Rest.flow` |
| [Desert pavement, Wood and others 2005](https://www.resolutionmineeis.us/sites/default/files/references/wood-graham-wells-2005.pdf) | over 65 % cover; stones lifted by dust beneath | four sorted sizes, half buried, on dust with bubbles |
| [Kessler and Werner 2003, summary](https://news.ucsc.edu/?p=33058) | circles 3 m wide, 4 m apart; stripes as the slope grows | not built; `land-kinds` has circles |
| [Lichen growth](https://publications.aston.ac.uk/id/eprint/38458) | 0.07 to 0.8 mm a year, least on cold faces | discs to 5 cm radius; aspect not used yet |

### Surfaces and light

| Source | What it says | What we do with it |
|---|---|---|
| [Lapotre and others 2016](https://authors.library.caltech.edu/68829) | Mars has decimetre ripples and metre ones that Earth lacks | two ripple trains on Mars |
| [Ripple marks](https://en.wikipedia.org/wiki/Ripple_marks) | length over height falls with coarser grain; coarse grains gather on crests | height 0.05 to 0.10 of length |
| [Warren and Wiscombe 1980](https://ui.adsabs.harvard.edu/abs/1980JAtS...37.2712W/abstract), [Dadic and others](https://digital.lib.washington.edu/researchworks/handle/1773/37324) | snow to blue ice: broadband 0.80 down to 0.57 as air leaves it | crust, bubbly and clear ice as steps of one colour path |
| [Kaskawulsh crevasses](https://cambridge.org/core/journals/journal-of-glaciology/article/primary-transverse-crevasses/A3B53BEAD225C3D7FE991C7ADBC68D2C) | spacing 2.7 to 3.3 times depth, 30 to 96 m | ours are closer (8.5 m, an icefall); **too close for calm ice** |
| [Sato and others 2014](https://zendy.io/title/10.1002/2013je004580) | Hapke's numbers for the whole Moon, with the glow at full phase | airless soil law with shadow hiding |
| [Johnson and others 2006](https://pubs.usgs.gov/publication/70028858) | Mars outcrop brighter than soils; red edge steeper in dust | Mars dust and sand spectra (values PRIOR) |
| [Soil colour, Purdue](https://docs.lib.purdue.edu/dissertations/AAI8825533) | iron oxides darken and colour; over 2 % humus hides them; wet is darker at all wavelengths | soils mixed from minerals |
| [Huygens site, ESA](https://sci.esa.int/cassini-huygens/55229) | rounded cobbles 10 to 15 cm on darker fine ground | Titan: sorted, mid width 8.5 cm |

### How others draw ground

| Source | Method, reported cost | We take |
|---|---|---|
| [Nanite landscapes and tessellation, Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine) | ground clusters displaced while drawing; no time given | triangle size follows the pixel |
| [Van Muijden 2017, Horizon](https://www.guerrilla-games.com/media/News/Files/GDC2017_VanMuijden_GPUBasedProceduralPlacementInHorizonZeroDawn.pdf) | density maps against a threshold pattern; 100 000 objects, about 0.25 ms | same idea: a fixed random number per cell against a density |
| [Chen 2015, Far Cry 4](https://gdcvault.com/play/1021761/Adaptive-Virtual-Texture-Rendering-in) | blended ground baked into pages near the eye, 10 texels a cm | pages for all that is not a solid |
| [Heitz and Neyret 2018](https://hal.archives-ouvertes.fr/LJK/hal-01824773v1) | patches of a texture blended without losing contrast | not needed: nothing is a texture |
| [Zirr and Kaplanyan 2016](https://research.nvidia.com/publication/2016-02_real-time-rendering-procedural-multiscale-materials.md), [Deliot and Belcour 2023](https://arxiv.org/pdf/2306.05051) | glints as a random count of facets under a pixel | our `glint`, same mean as a smooth gloss |
| [LEAN](https://userpages.cs.umbc.edu/olano/papers/lean/) and [LEADR](https://perso.liris.cnrs.fr/victor.ostromoukhov/publications/pdf/SAsia2013-LEADR.pdf) | slope spread kept in two maps and added to roughness | asked of the engine's pages; **our sheet does not do it yet** |
| [Micro-meshes, NVIDIA](https://github.com/nvpro-samples/vk_displacement_micromaps) | displacement on a base mesh; archived, no longer pursued | not used: not portable |
| [Ghost of Tsushima, second hand](https://hashnode.com/posts/what-we-can-learn-from-grass-in-ghost-of-tsushima-renders/69e130b2ffbb787634eb9ef4) | tiles of 512 texels choose what grows | - |
| [Scan libraries, 80.lv](https://80.lv/articles/antique-shop-how-to-make-a-scene-with-dozens-of-props-using-photogrammetry-ue5) | the same scans show again; much hand work | the reason for shapes made from numbers |

Found nothing usable on: recent Frostbite ground, Red Dead Redemption 2, light inside snow in games.

## 3. Rocks

**Shape** (`stone.rs`), in the order things happen to a rock:

1. *Parting.* Joints give six skewed faces, sheets a flat slab with ragged rims, cooling a prism, glass a body of shallow bowls with ripples round the blow. Soft bodies (pillow, nodule, meteorite) are joined eggs.
2. *Chipping.* Where two faces meet, an edge loses chips of two sizes. Without it every stone looked cast.
3. *Inside.* Hard and soft beds, sloping laminae, pebbles that stand out, veins, bubbles.
4. *Weather.* Skins that peel, solution grooves below crests, honeycombs, thumb hollows on iron.
5. *Transport.* Water takes edges, then all marks. Sand cuts facets.

Edge wear is a length, not a share: a seven-metre block with a pebble's rounding looked like a sugar cube.

**The size law.** `Broken`: number falls as width^-f. `Mars`: Golombek's. `Sorted`: a bell in the logarithm of width, for beaches and pavements. Each class is half the last, from 8 m down.

**Colour** starts from minerals, mixed by Kubelka and Munk. The same function paints a cliff and a chip. Crystals have a true size, so a pebble of granite shows a few crystals and a boulder shows thousands.

**All kinds:** granite, basalt, basalt column, pillow lava, scoria, pumice, obsidian, welded ash, limestone, chalk, flint, three sandstones, shale, slate, gneiss, garnet schist, marble, conglomerate, vein quartz, veined greywacke, peridotite, laterite, iron meteorite, lunar breccia, mare basalt, Mars basalt, Mars mudstone, water ice, tholin ice, sulphur crust, rock salt, quartz crystals. Corestones, cobbles, shingle and ventifacts are these with a past.

## 4. Where pieces lie

- **Density by cause:** foot of slopes, streams, crater rims, chutes. A piece is there if its own fixed number is under the density, so changing the density never moves a piece.
- **Coming to rest** (`drop`, then settling in `scenes.rs`): roll to the lowest place near; lie on what is there; lean with it, or against the current; sink by a random share. Once shapes are known, a piece on others is put down again on their **true faces** by rays, largest first. One that finds no hold is dropped.
- **Banked soil** (`bank`): soil rises against each piece, with a hollow to windward and a tail behind.
- **Blocks in place:** `Rest.joints` keeps the turn of the joints and the dip of the beds.
- Leaves, twigs, logs, moss and ferns come from `living-ground`. This job only decides where 52 000 single leaves come to rest.

**Not built:** bones, shells, seaweed, driftwood, cones and seeds as separate things, termite mounds, burrows, glass beads. Animal tracks exist (`tracks`) and are used only on the snow.

## 5. The surface

| Surface | How |
|---|---|
| Soil | lumps in halving sizes, with fines between; under half a millimetre a pixel, round grains of four sizes in silt |
| Dry clay | plates cut in order, dished, rims lifted, walls darker, crumbs in the cracks |
| Limestone pavement | plates of the same net as real blocks within 15 m, a sheet beyond |
| Salt | plates that meet three at a corner, rims thrust up and broken |
| Sand | ripples that wander, join and end; none where stones shelter it |
| Snow | wind ridges, steps, a moat before a rock and a tail behind; blue light spreads farther inside than red |
| Ice | crust, clear veins, bent crevasses, holes with dust, dirt bands; blue by depth |
| Airless soil | bowls in halving sizes, older ones worn; brightest with the star behind the eye |
| Titan, Europa, Io | damp tholin fines; frost, salt stains and blocks; pale sulphur, frost, dark flows |

Not built as kinds of their own: peat, laterite soil, volcanic ash falls, firn, sea ice, worm casts, patterned ground.

## 6. Light

- Sun with its true width, sky, three bounces. Rough dull faces after Oren and Nayar; gloss with less glancing shine on rough faces.
- **Light inside** ice, snow, salt and marble: it comes in some way off from where it leaves, by an exponential reach, longest for blue. Approximate: one probe, no volume.
- **Smoothing:** only the light of the sky is evened between neighbours on one surface. Sunlight, shadow edges, colour and glints stay as sampled.
- Three colour bands (610, 550, 465 nm), as in `living-ground`. Land and rock are therefore slightly more saturated than a full spectrum would give (PRIOR).

## 7. Results

`cargo test --release`: 16 tests, all pass. All values DERIVED.

| Asked | Test | Found |
|---|---|---|
| Size law | share of ground each size class covers, by throwing pieces | within 4 % of the law in every class above 0.4 % cover; numbers fall as width^-2.50 for a wanted 2.5; Mars cover adds up to 0.160 for k = 0.16 |
| No repeats | neighbour pairs of the lattice over 2.1 km | none alike in 4.8 million |
| | near pairs that share a shape on the beach, and lie the same way at the same size | 9 of 4177. Shapes **are** shared: 6 to 12 a kind and size |
| Same colour at every level | mean brightness of six places at 2 cm to 1.5 m a sample | 0 to 6 % spread. It was 33 % before two faults were found, below |
| | each of the 34 kinds from 0.2 mm to 30 cm a sample | all but two within 10 %; lunar breccia 18 %, laterite 11 % |
| Stones touch | gap to whatever carries a piece, on the ground as drawn, four places | worst 3 % of the width |
| Nothing hangs | blocks of the crag held by others; no piece past the edge of the ground | 1 of 303 blocks poorly held; none past the edge |
| No curtains | steps of 0.2 mm across four places | at most 7 in 60 000 steeper than 14 |
| Shape | how round by area: fresh, half carried, far | 0.74, 0.78, 0.83 |
| Columns | sides in the cooling net | 71 % six, 16 % five, 13 % seven |
| Closed bodies | open edges over all kinds | none, in all 34 kinds |

**The clip** (`descent.mp4`, 144 frames, 1500 m to 10 cm, `jumps.py`): each frame enlarged to the scale of the next and compared by coarse shapes changes by 4 of 255 at the median and 12.5 at worst, near 1.2 m, where near stones slide past far ones. The large changes form one broad hump; no single frame stands out. **What this does not show:** a stone still changes from bump to solid within one frame, at 6 pixels wide. That is too small for this measure, and there is no cross-fade yet.

**What the colour test found.** Stones drawn as bumps covered 30 % less ground than the same stones as solids, so they would shrink at the change. Cracks grew wider with the pixel but not fainter, so far ground went dark. Overlap of crowded stones was missing from the far mean. All three are cured.

**Not measured:** roughness from far. The sheet drops slope finer than its points and does not add it to the gloss, so the brief's "same average roughness" is **not met** (section 11, ground pages).

## 8. The engine: speed

**No GPU version exists. These are counts from the reference, not timings.**

One frame of 3024 x 1890 (5.7 M pixels), pieces from 6 pixels up, one triangle for four pixels of a piece and never fewer than 24 (`cost`, COUNTED):

| Place | Pieces in view | By width: under 12 / 24 / 60 / 200 / wider, px | Triangles, M | The same at full detail, M | Layers of pieces over the frame | Shapes | Shape memory, MB |
|---|---|---|---|---|---|---|---|
| spot-1m | 16 744 | 7364 / 6388 / 2566 / 401 / 25 | 2.33 | 53 | 2.7 | 300 | 154 |
| spot-10m | 10 520 | 7629 / 2130 / 334 / 314 / 113 | 5.02 | 122 | 1.9 | 300 | 154 |
| spot-100m | 11 730 | 5124 / 4723 / 1681 / 200 / 2 | 1.31 | 635 | 0.4 | 132 | 132 |
| pavement | 234 538 | 190 151 / 37 859 / 6282 / 245 / 1 | 8.74 | 1753 | 2.4 | 256 | 88 |
| shingle | 121 174 | 87 289 / 26 140 / 7047 / 688 / 10 | 6.89 | 854 | 2.1 | 248 | 41 |
| scree-middle | 126 126 | 100 088 / 18 274 / 6097 / 1501 / 166 | 13.15 | 3270 | 4.4 | 652 | 854 |
| mars | 25 157 | 20 287 / 3663 / 1030 / 169 / 8 | 1.54 | 673 | 0.5 | 152 | 88 |
| moon | 46 888 | 37 268 / 7699 / 1696 / 218 / 7 | 2.46 | 1544 | 0.8 | 76 | 52 |

Hidden pieces are **not** taken out, so triangles and layers are upper bounds. Memory is 14 bytes a face with all coarser levels.

**What it says.** An M3-class card is said to set up on the order of a thousand million triangles a second (PRIOR). On that footing Mars, the Moon and the spot need 1.3 to 5 ms for pieces alone, pavement and shingle 7 to 9, the scree 13. **So 4 ms for the whole ground is not met by this plan in stony places.** Four fifths of the pieces are under 12 pixels wide. Default setting, in this order:

1. Pieces become solids at 12 pixels, not 6: pavement goes from 235 000 pieces to 44 000. The bump takes over with the same place, area and colour (section 7).
2. Hide by the last frame's depth: scree has 4.4 layers.
3. One triangle for eight pixels: halves what is left.
4. Joint blocks of a crag share 12 shapes instead of one each: scree from 854 MB to about 150 (DERIVED from the counts of the other places). Budget for shapes: 100 MB.

| Item | Made on the CPU, in a worker | Every frame |
|---|---|---|
| Shapes | 0.1 to 3 s of a core each, once, kept on disk; about 200 for a place | triangles above |
| Placement | tile by tile; rays that settle a piece, about five each | cull and pick a level: 10 to 200 thousand entries of 24 bytes |
| Ground page, a texel | per load and size class: 9 cells looked up, about 4 loads x 3 classes; soil lumps 9 cells x up to 9 sizes; 6 to 20 noise calls | 2 reads of a page (height and colour), 1 more for slope spread |
| Light inside, glints | - | only on ice, snow, sand near the eye |

**How levels hand over.** Solid (over 6 to 12 px) -> bump in the page, same cell, place, size and tone (over 1.6 to 3.4 px, fading) -> share of colour. Far rocks therefore end as colour in the ground page, on the one octree; there are no cards and no second tree. Three settings: *reference* 6 px and 4 px a triangle; *default* 12 and 8; *cheap* 20 and 12, no settling, no light inside.

**Portable WGSL:** instanced draws from storage buffers, 16-bit places, 8-bit normals; no mesh shaders, no 64-bit atomics, no bindless.

**The reference itself** takes 1 to 5 minutes for a 1680 x 1050 picture at 16 samples on four shared cores, plus the shapes the first time.

## 9. Rounds

| Round | Worst faults seen at full size | Cause, and what was done |
|---|---|---|
| 0 | square holes in rocks; smooth glossy faces; clean edges | blocks of the mesh skipped too eagerly; no chips. Corners are now checked; edges chip |
| 1 | everything looked wet; clay cracks on a grid; water like frosted glass | a "no tide" depth so large that a small addition was lost, so all was under water; first cracks followed the square; ripples too steep |
| 2 | combed ribs down slopes; curtains on walls; cone-shaped valley sides; white stones far too common | one frame turned with the slope (now short packets, each with its own slope); steps without width; two draws from one hash went together |
| 3 | stones hovered; walls still ribbed whatever was tried | pieces were laid on a coarser ground than the one drawn; a sheet cannot hold a wall. **Bare rock became blocks under the same law** |
| 4 | crag like brickwork, blocks like sugar cubes; straight cliffs in the soil | even courses (now panels, each with its own beds); wear as a share of size; banked soil cut off at the edge of a search cell |
| 5 | at a hand's width: pebbles above the rock, grains like mosaic | pieces were set on an egg in place of the true shape; now settled by rays. Grains are round bodies in silt |
| 6 | crystals like camouflage; rock faces like clay; a block in the sky | crystals are domes under a rind; stronger fine relief; blocks need others under them, and no piece lies past the edge of the ground |
| 7 | colour drifted with distance (found by test, not by eye) | the three causes in section 7 |

What failed, so that nobody tries it again: pushing a height sheet sideways to get beds on a wall. Neighbouring points fold over each other and draw rows of teeth.

## 10. What still gives it away

Worst first. Nobody outside has judged any picture.

1. **The crag** (`scree-middle`, `scree-far`) stands as separate towers of stacked blocks, not as one cliff: a block that is not carried is left out, and nothing fills the gap. It still looks piled by hand. It wants closed joints, stains and rock behind the blocks.
2. **Ice walls** in the crevasses are smooth curtains with streaks; no layers of old snow, no icicles. Crevasses are closer together than in calm ice. The ice surface lacks the light cracks and rotten crust of real glaciers.
3. **Snow** has one trail that shows as two round pits; rims of the scoop at rocks tear in the nearest view. Sparkle is weak.
4. **White stones** (vein quartz, pumice) are too clean and too bright beside slate and obsidian.
5. **Pebbles on boulders:** settled ones lie everywhere on top of large stones as if sprinkled. Rain and wind would leave them in the hollows.
6. **Europa** is a field of white blocks; no salt stain, frost or ridge can be read. **Io** is one yellow. **Titan's** cobbles are too even and too smooth.
7. **Horizons** of the flat places are straight and bare. Air is thin there on purpose, but the line is still too clean.
8. **Limestone pavement:** some stones throw shadows that look like dark discs.
9. **Moss** in the wood is too yellow; stones there wear moss as round patches.
10. **Obsidian** is dull where the sun does not strike; it should mirror the sky more.
11. **Pillow lava, marble and salt crystals** are named only with help: the hollows between salt cubes are too deep.
12. Edge of cracks in Mars bedrock is ribbed: that part is still a sheet.

What was asked for and is **not done**: peat, laterite soil, ash, firn and sea ice as grounds; worm casts, bones, shells, seaweed, driftwood, termite mounds, burrows; ejecta rays and glass beads; sorting of ventifact facets by one wind; lichen by aspect. Some of these are only new loads or records.

## 11. What we must build

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest; better |
|---|---|---|---|---|---|---|---|---|
| Shape library | `stone.rs`; no such thing in the engine | worker port, four levels each, packing | record, past, seed | see section 8 | 0.1 to 3 s of a core a shape, once | pieces over 6 px | - | 4 shapes a kind; 8 |
| Placement | `place.rs` lattice; reference in `planet-land/rocks.ts:23` | compute pass, or worker by tile | seed, density pages | 24 B a piece | one hash a cell, one density read | under 400 m | land pages | no heaps; heaps from a worker |
| Settling | `scenes.rs` | runs in the worker by tile, not per frame | shapes, ground | none | about five rays a piece | near tiles | library | egg shapes only; rays |
| Piece pass | none: needs the raster pass `living-ground` asks for | shared pass, surface record | lists above | 2 MB lists | section 8 | under 400 m | that pass | no shadows; with |
| Ground pages | pages of `planet-surfaces.md` | grit, banked soil, slope spread | loads, seed | as pages | per texel, section 8 | all | page baker | colour and height; plus spread |
| Light inside ice and snow | none | blur of light in the page or on screen, per colour | depth of clear ice | none | 8 to 16 reads on snow and ice only | under 50 m | light pass | tint by curvature; blur |
| Glints | none | the count of section 6 | grain, share | none | one hash, one power | under 30 m | light pass | none; as here |

**Build order:** 1 ground pages with grit and mean colours. 2 shape library in the worker. 3 placement and piece pass, shared with plants. 4 settling. 5 glints and light inside ice. 6 joint blocks for bare rock, taking over from the wall solids of `planet-land`.

**Downloads to ask for:** network access to upload.wikimedia.org, images-api.nasa.gov, photojournal.jpl.nasa.gov, speclib.jpl.nasa.gov and usgs.gov, to compare with real ground and to replace the mineral spectra typed from memory.
