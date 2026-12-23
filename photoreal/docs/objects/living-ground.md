# Living ground: plants near and far

23 Dec 2026. Job `living-ground`. Code: `photoreal/tools/objects/living-ground/`. Pictures: branch `cloud/living-ground-images`.

**What to know first**

- Trees are now grown, not modelled: trunk, limbs, twigs and every leaf are real shapes, made from a species record, age, seed, light, wind history and gravity. There are 15 kinds of tree, 5 kinds for other worlds, 3 bushes and 32 ground plants, plus logs, leaf litter and stones.
- A grown tree is small to keep because it is a skeleton plus a list of places for shared shoots. Most kinds take 0.3 to 0.8 MB; the shoot shapes of all kinds together take 8.7 MB (DERIVED).
- One frame of a dense wood at 3024 x 1890 comes to **2.1 to 3.2 million triangles** (COUNTED on the CPU, section 5). Whether that is 3 ms has **not been measured**: nothing here has run on a graphics card.
- The pictures come from our own small path tracer. They show the shapes, colours and light we want. They are the reference for the engine, not a view of the engine.
- **No paper could be opened.** The network rules refused every site tried (algorithmicbotany.org, arXiv, gpuopen.com, GDC Vault, Epic, Guerrilla, Wikipedia). The brief's "read in full" is still owed. The method below rests on search summaries and memory.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: computed here. COUNTED: counted by our own code. OURS: our choice.

## 1. How others do it

| Source | Method | Cost reported | We take |
|---|---|---|---|
| Runions, Lane, Prusinkiewicz 2007, space colonisation (SEARCH) | points of free space pull the nearest twig; a twig that comes close removes its point | not in summary | the growth of all broad crowns |
| Palubicki and others 2009, self-organising trees (SEARCH) | buds compete for light and space, form emerges | not in summary | lit side, bare lower stem in a wood, dead shaded limbs. We do not run its bud-by-bud years |
| Weber and Penn 1995 (SEARCH) | crown from a parameter list, level by level | not in summary | main limbs set by rule, angles changing from foot to top |
| Halle and Oldeman's 22 models; Leeuwenberg's (SEARCH) | kinds of branching plan | - | joshua tree forks after each flowering; whorls for spruce; single stem for palm |
| Lindenmayer systems (PRIOR) | rewriting rules | - | not used: hard to make answer to light |
| Makowski and others 2019 (SEARCH) | plants from shared branch modules, up to 90 000 plants, interactive | - | shared shoots |
| Cook and others 2007, stochastic simplification (SEARCH) | draw a random part of the elements and correct the rest | - | fewer, larger leaves of the same total area |
| Unreal 5.7 Nanite foliage (SEARCH) | shared parts, voxels near pixel size far off, bones not vertex offsets; experimental | no time found | parts, cells, and no alpha masks |
| Wohllaib 2021, Ghost of Tsushima grass (SEARCH) | blades made in compute from Bezier curves; clumps; far blades twice as wide, half as many | 83 000 blades in 2.5 ms, third hand | same thinning for grass |
| McLaren 2022, Horizon Forbidden West (SEARCH) | deferred texturing to make alpha-tested leaves cheaper | not found | a reason to avoid alpha tests |
| Octahedral impostors (SEARCH) | atlas of views on a few faces | thousands of triangles saved, no time | not taken, see below |
| Habel and others 2009 (SEARCH) | branch hierarchy bent in the vertex shader, wind as a spectrum | - | bending by hierarchy |
| Pirk and others 2014 (SEARCH) | wind also shapes growth; 20 trees interactive | interactive | lasting lean and thin windward side, in closed form |
| Moore and Maguire 2004 (SEARCH) | sway frequency is linear in width over height squared, 602 conifers | - | trunk beat; the two numbers are PRIOR |
| Jackson and others 2019 (SEARCH) | that rule is poor for broadleaf trees | - | known weakness of ours |
| PROSPECT leaf model (SEARCH) | leaf light from pigments | - | same idea, two-stream slab, our own fitted pigment curves (PRIOR) |
| Kiang and others 2007 (SEARCH) | around M stars pigments may absorb further to the red | - | dark leaves under a red star |

**Choice between far levels.** Impostor cards cost least per pixel but show one frozen view with frozen light, and need alpha tests. Cells made from the same tree turn, take any sun and any season, and use the engine's march. We chose cells. If they prove too dear on the card, impostors are the fallback for 80 to 500 m.

## 2. What is built

| Part | File | Rule | State |
|---|---|---|---|
| Leaf colour | `light.ts` | green, yellow, red, brown and dark pigment in a two-stream slab, 395 to 720 nm, weighed by the eye under the star's own colour. Oak at 550 nm: 0.14 back, 0.12 through | approximate |
| Leaves, needles, fronds, shoots | `leaf.ts` | outline function, fold, curl, veins; spiral, two-row, paired or tufted set; cones, blossom, thorns; four levels | shapes by eye |
| Skeleton | `grow.ts` | space colonisation in clumps for broad crowns; whorls; palm; forking; ribbed column. Thickness by the pipe law, its power solved so the foot has the asked width. Thin wood sags. Flare, surface roots, stilts | approximate |
| Bark | `bark.ts` | nine kinds of relief on a square that repeats; near trunks are really displaced by it | shapes by eye |
| Species | `species.ts` | one record each | sizes PRIOR |
| Ground plants | `plants.ts` | 32 kinds: 6 grasses and sedge, reed, cattail, 3 ferns, moss, heather, 11 flowers and herbs, bramble, nettle, thistle, 3 succulents, lichen, 2 fungi, seedling, twigs | shapes by eye |
| Where they grow | `place.ts` | below | OURS |
| Far cells | `levels.ts` | light stopped per cell, corrected for bunched leaves | calibrated |
| Wind | `sway.ts` | below | approximate |
| Land | `sites.ts` | heights, streams, soil and climate of `planet-land` | reads the planet's maps |
| Pictures | `draw/` (Rust, no packages), `develop.py` | path tracer; the shared exposure rule and curve of `terrain/exposure.ts`, with 0.45 stop added for foliage; shaded places are metered in the shade | reference |

**What shapes one tree**

- *Crowding*: a closed wood makes it up to 22 % taller, about half as wide, bare below, with dead limbs.
- *Side light*: at an edge the crown fills the open side.
- *Wind history*: it leans to leeward and its windward side is thin.
- *Gravity*: height goes as g^-0.33 and width as g^0.25 (OURS, from the wish that a stem should not buckle). At 0.45 g trees are tall and thin, at 2.1 g squat.

**Where things grow**

1. A species' fitness is a bell curve in yearly warmth and wetness, times slope and soil. Wetness rises along streams, from the water map.
2. Clearings come from `stand` in `terrain/forest.ts`, so near and far woods share their outline.
3. Three passes of size: large trees first, fitter ones keep the ground, then middle trees, then young ones where light is left. The young of shade-bearing kinds do better under trees.
4. Shade under the crowns decides the herbs, moss, litter and bare soil.
5. Nothing is stored. A window asked twice, or from another side, gives the same trees (test: over 98.5 % inside a 10 m margin; the rest differ because the order of claims can reach across a border).

**Wind.** The shared `planet-wind` code is used unchanged. A trunk is a damped spring. Its bend now is the wind of the last few seconds weighed by the spring's own answer. Since that wind can be asked for any moment, no state is kept. Limbs have ten beats of their own, shoots tremble, grass leans with the gust.

- `Wind` must be told it stands over rough land. Left at its default it is open sea and has almost no gusts.
- Eddies finer than the map are put back from its `left` value.

## 3. Levels, and how well they match

| Level | What it is | Used for |
|---|---|---|
| 0 | every leaf whole, about 40 triangles; displaced bark near the eye | leaf wider than about 45 pixels |
| 1 | every leaf, 8 triangles | 13 to 45 pixels |
| 2 | a quarter of the leaves, four times the area, 2 triangles each; needles one in fourteen | 3.6 to 13 pixels |
| 3 | one shoot in four at twice the size, with few leaves | to about 80 m |
| 4 | cells, 64 along the tree | 80 to 480 m |
| 5 | cells, 20 along the tree | to about 2.5 km |
| 6 | colour, height and openness of the ground itself | beyond |

The same tree at every level in the same light, over level 0 (`measure.py`, 400 x 400, tree about 280 pixels tall; COUNTED):

| Level | Oak cover / green | Spruce | Birch |
|---|---|---|---|
| 1 | 0.99 / 1.00 | 0.99 / 1.01 | 0.97 / 0.99 |
| 2 | 1.06 / 1.04 | 1.05 / 1.07 | 1.03 / 0.98 |
| 3 | **1.17 / 1.31** | 1.11 / 1.10 | 0.97 / 1.03 |
| 4 | 1.05 / 1.12 | 1.09 / 1.05 | 0.98 / 1.01 |
| 5 | 1.06 / **1.31** | 1.07 / 1.08 | 0.95 / 0.99 |

**Not met:** a dense crown such as the oak is about 30 % too bright at levels 3 and 5. Few large leaves, or even cells, shade each other less than thousands of small ones in bunches. The levels share fixed factors now. In the fly-in the mean tone of the picture never moves by more than 3.2 of 255 between two frames (COUNTED), and no tree is seen to switch. The cure is a factor per species, measured when its shapes are baked. Levels 3 and 6 were not seen in motion: the reference clips go from level 2 to 4.

Each tree changes level at its own distance, spread over 28 %, so no line of change crosses the ground. There is no cross-fade in the reference; the engine should dither over that same band.

## 4. How it enters the engine

**Said plainly: this needs something new.** The engine's solid pass marches a height field. Leaves cannot be marched one by one. The smallest addition is **one small raster pass for plants**, writing the same surface record (depth, normal, colour, light let through) that `solid-trace.wgsl` writes, before the ground is lit. Everything beyond about 80 m stays in the present march.

| Piece | What | Memory |
|---|---|---|
| Shape buffer | all shoots and ground plants, 4 levels, 16 bytes a corner (place 3 x 16 bit, normal 2 x 8, leaf coordinate 2 x 8, colour 4 x 8, openness 8, spare 24), 16 bit indices | 8.7 MB shoots, 27 MB ground plants (DERIVED); load only kinds that live here |
| Tree pool | 16 grown trees for each of about 6 kinds near the camera, plus the nearest dozen grown for their own spot; 12 bytes a placed shoot | about 75 MB at 0.7 MB a tree; conifers 4 MB, so fewer of them |
| Cells | 16 trees x 6 kinds, 2 bytes a cell, both sizes | 25 to 45 MB |
| Bark | 512 x 512 x 4 bytes with smaller copies, one a kind | 1.4 MB each, 8 MB |
| Draw lists | 200 000 visible shoots and tufts x 8 bytes, arguments | 2 MB |
| Shadow map for plants | 2048 x 2048 x 2 cascades, 32 bit | 34 MB |
| **Sum** | six kinds in view | **about 160 to 190 MB**, target 200 |

**One frame**

1. *Compute, trees.* Up to 4 000 trees: frustum, level, and 12 springs each. Each spring reads the wind map 14 to 26 times. About 1 M reads.
2. *Compute, shoots.* For the near trees only: size on screen picks the level; last frame's depth pyramid drops what is hidden. Up to 1.3 M shoots tested in a spruce wood (COUNTED). This is the step to watch: cull limbs in groups of 64 first.
3. *Compute, grass.* Tiles of 2.5 m round the camera write tufts by the same rules as `floor`, from the page of wetness and light.
4. *Raster.* One indirect draw per level and buffer: 4 for shoots, 3 for ground plants, 3 for wood. Corners are fetched from the storage buffer by index, so there are no vertex layouts. No alpha test and no discard: shapes are real outlines.
5. *Shadow.* The same draws two levels coarser into the cascades, one cascade a frame.
6. *Ground light pass, as now.* A leaf adds light let through from its back, a gloss, and sky light times stored openness.
7. *Cells* are met inside the present solid march: a box test, then cells crossed until the light is stopped.

It uses only default WebGPU limits: 4 storage buffers in the vertex stage, no optional features. `drawIndirect` is core. Mesh shaders, bindless and 64-bit atomics are not needed.

**Making.** On one core of this shared machine a tree takes 40 to 340 ms, a conifer about 100 (DERIVED). A 512 bark square takes about half a second. All of it suits a worker; about 100 trees are ready in roughly 10 s of one worker, nearest first, and cells stand in until then.

## 5. Cost of a frame, counted

`node budget.ts`, 3024 x 1890, from inside each wood. Shoots behind crowns already dense are dropped.

| Wood | Trees in view to 170 m | Shoots drawn | Hidden | Triangles, M: leaves + wood |
|---|---|---|---|---|
| Oak, birch, maple | 1 116 | 41 600 | 122 000 | 1.93 + 0.13 = **2.1** |
| Spruce, birch, pine | 3 610 | 56 900 | 1 077 000 | 1.68 + 0.41 = **2.1** |
| Redwood | 685 | 206 000 | 72 000 | 2.99 + 0.18 = **3.2** |

- Ground plants come on top: about 0.5 to 1 M triangles by the counts of the meadow view. Not yet counted per frame.
- Cells: the trees between 80 and 170 m would cover 11 to 34 M pixels if none hid another. Hidden ones must be skipped by depth, or this is the dearest part.
- An M3-class card is said to set up on the order of a thousand million triangles a second in practice (PRIOR). On that footing 3 M triangles take about 3 ms **before** shading and shadows. So the target is **at the edge, not met with room**. This is an estimate.
- First savings if it is too slow: level by one step (half the triangles), cells from 50 m, shadows only for the nearest 40 m.

Three settings: *reference* as counted; *default* leaf sizes one step coarser, cells from 60 m; *cheap* no level 0 or 1, cells from 35 m, grass to 25 m.

## 6. What we must build

| Piece | Exists | Missing | Inputs, seed | Cost | Needed at | Depends on | Cheapest | Better |
|---|---|---|---|---|---|---|---|---|
| Grower in a worker | `grow.ts`, `leaf.ts`, runs in Node | packing, a queue, eviction | species, age, tree id | 40 to 340 ms a tree | under 2.5 km | - | 8 trees a kind | the nearest grown for their own spot |
| Plant raster pass | nothing | pipelines, surface record, depth pyramid | buffers above | 2 to 4 M triangles | under 80 m | depth shared with the solid march | trees only | grass and shadows |
| Cells in the march | `levels.ts`; tracer `Vol::pass` | WGSL | tree id | 10 to 30 cells a pixel | 80 m to 2.5 km | solid march | 20-cell size only | both sizes, dithered |
| Canopy as ground | `canopy` in `terrain/forest.ts:18` | mean colour and openness from the same trees | density map | none added | beyond 2.5 km | page baker | present code, new colours | relief from crowns |
| Placement on the card | `place.ts` | cell-by-cell form of the size passes | climate, soil and water pages | about 60 reads a candidate | all | `planet-land` pages | made in the worker, one tile at a time | compute |
| Wind map | `planet-wind` | page of wind near the camera, 12 a second | place, time | 64 x 64 a step in a worker | under 500 m | `planet-wind` | one map | with the lee of hills |
| Leaf light | `light.ts` | table by pigment and star | species, season | none, one read | all | star record | one colour a kind | by age and height |

**Build order:** worker and packing; raster pass with trees, no wind; cells; wind; grass; shadows; placement on the card.

## 7. Target list

Judged by eye against memory of photographs. No photograph could be opened beside them.

| Feature | Shown in our views |
|---|---|
| Limbs seen through gaps in the crown | yes |
| Foliage in clumps, sky between | yes |
| Leaves lit from behind glow yellow-green | yes |
| Gloss on leaves turned to the sun | yes |
| Dark inside of the crown, dappled ground | yes |
| Each bark known at arm's length | mostly; pine and joshua a little like stone |
| Dead limbs, logs, litter of the trees overhead | yes |
| Edge of a wood: bushes, saplings, tall herbs | yes |
| Flowers in drifts, grass of mixed kinds and heights | yes |
| No even spacing, no repeats seen | yes at eye level; not proved from the air |
| Two seasons in one place | yes |
| Gusts crossing grass, stems with their own beat | in the clip; a gust front crossing a field is weak |
| Far woods with the same tone as near ones | yes beyond 2 km; see the table above between |
| Dew, insects, damage, disease, moss on one side | only moss |

## 8. Rounds

| Round | Worst faults | Fix |
|---|---|---|
| 0 | stems like snakes; crowns narrow; conifers thin | wander returns to its line; growth no longer stalls; more side shoots |
| 1 | bark in rows like paving; oak leaf like ivy; shade metered as sun | cracks from zero lines of noise; new outlines; meter in the shade |
| 2 | wood everywhere, no open land; flat planet site; desert too full | broad pattern of wood and open land; site chosen for relief |
| 3 | far trees black (a comment had swallowed a line); seeds afloat; paper petals; wire-like hazel | fixed with a test; stalks; curved petals; stems fan from the base |
| 4 | crowns folded inward by sag; ruler-straight twigs | only thin wood sags; growth wanders |
| 5 | far canopy smooth and bright; grey blotches; large leaves too near; redwood bark checkered | canopy shaded as rough as crowns; deeper soil; level 2 from 66 m; new furrows |
| 6 | levels 3 and 5 too bright | calibrated; oak still off |
| 7, from the fly-in | valley floor cut out near the ground (a box too tight); herbs ended at a hard rim on greener ground | exact box for the ground; herbs thin out to their rim, far grass nearer the meadow's own colour |

All stills but `heavy` were drawn before round 7, so their far grass is a little greener than the present code gives. Pictures of each round are in `rounds/` of the images branch.

## 9. What still gives it away

1. Leaves are perfect: no holes, spots, tears or half-dead twigs. Every leaf of a kind has the same outline.
2. Roots enter the trunk with a hard seam. Branch forks have no collar or bark ridge.
3. Open-grown broad trees have odd lone arms, and bare thin wood shows between tufts. With one seed, unrelated kinds even grow the same arm: the seed must also take in the species.
4. The autumn oak is too orange. Real ones are duller, browner and more mixed.
5. Grass tufts stand on bare soil too cleanly. The turf between them is missing.
6. Far crowns at 150 to 500 m look soft, like a slight blur, where real ones are crisp.
7. Streams and bare rock on the planet site are painted, with no banks, water or scree.
8. Clouds are a painted sheet; `planet-clouds` is not joined.
9. Trees do not know each other's branches. Neighbours can pass through one another.
10. Haze between trees is not shaded, so there are no true shafts of light.
11. Bark has no climbers, scars or water marks; stones are all of one kind.

**Next pass should try:** one turf mesh under the tufts, leaf damage in the leaf coordinates, a branch collar, the per-species level factor, and the raster pass on a real card, since the 3 ms is still only an estimate.

## 10. Costs of the reference itself

A 1600 x 1000 picture at 48 samples takes 1 to 5 minutes on four cores. Tests: `node --test tests/` in the tool folder, 23 tests.

## Downloads to ask for

Runions 2007, Palubicki 2009, Weber and Penn 1995, Makowski 2019, Cook 2007, Habel 2009, the Ghost of Tsushima and Horizon talks, the Nanite foliage pages, and the PROSPECT absorption tables. Allowing `algorithmicbotany.org`, `arxiv.org`, `gdcvault.com` and `dev.epicgames.com` in the environment's network settings would cover most of them.
