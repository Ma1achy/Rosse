# Plant kinds: variety, and a look that passes for a photograph

23 Dec 2026. Job `plant-kinds`, second pass on vegetation. It builds on `living-ground.md`, which still holds for the grower, the wind and the way into the engine. Code: `photoreal/tools/objects/living-ground/`. Pictures: branch `cloud/plant-kinds-images`.

The last `living-ground` (18:48) is merged. Its new far-grass colour and thinning rim came after most of our pictures were drawn. `ground-close` was pushed late in this job: its document was read, its rocks and soil are **not joined yet**. Its importer copies our scene reader; our scene file changed (blend shares), so it is now marked `LIV2` and the old reader will refuse it.

**What to know first**

- There are now **66 known trees and shrubs** (18 before) and **110 small plants** (32 before), from rainforest to tundra and the sea floor. All come from numbers and a seed.
- A new herb is one line of traits. A new tree is a known build with its own numbers. A third way, `invent.ts`, makes a species from its climate and star, for places nobody has listed.
- The grain is gone, crowns are dense, petals are bent sheets, and woods are lit by green light with sun beams in mist.
- Trees far off now match near ones to about 1 to 5 % in cover and brightness for the kinds measured, fir 10 to 14 % (oak was 30 % too bright before). Levels blend, they do not switch.
- **The 4 ms target is not shown to be met.** Nothing has run on a graphics card. Trees come to 1.1 to 3.1 M triangles a frame in temperate woods but **12.5 M in the rainforest**, and a dense meadow as the reference draws it is 43 M. Both are far too many; section 7 says what the engine must do instead.
- **No paper or photograph could be opened.** The network refused all 18 sites tried. The research below rests on search summaries. The judgements "like a photograph" are by eye and memory, not beside a real picture.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: computed here. COUNTED: counted by our own code. OURS: our choice. INVENTED: no measurement can exist.

## 1. The faults of the first round

| Fault named by the reviewer | Now | What changed |
|---|---|---|
| Grain over leaves and trunks | mostly gone at 20 samples a pixel; bright specks stay on far crowns and in lens blur | light from bounces is filtered apart from surface colour (`draw/src/calm.rs`) |
| Wood almost black inside | gone | 8 bounces, bark cracks no longer painted dark, a light meter, a shadow lift like a camera's |
| Oak and maple sparse, leaves like stuck-on paper | gone | half the twigs fill the whole crown and not only clumps; about twice as many twigs |
| Willow a few strings | gone | leaves run the whole strand; 2.3 times the twigs |
| Baobab a bag | gone | folds, taper, foot that swells into its roots, normals from the real surface |
| Poppies and buttercups flat | gone | `bloom.ts`: petals as bent, dished, ruffled sheets with veins |
| Bark cracks like pen lines | gone near, some left at middle distance | cracks take 30 % of the bark's own colour; relief and shade do the rest |
| Grass clumps on bare soil | mostly gone | a mat of short grass, dead blades and small leaves lies under everything (`sward`) |
| Mushrooms like toys, brackets afloat | mostly gone | real gills, uneven caps, rings; brackets are set into wood by its own surface |
| Moss a green ball | gone | ragged pads of 700 to 2 300 leafy stems, three kinds |

## 2. Research

### How plants are built

| Source | What we take | Label |
|---|---|---|
| [Palubicki and others 2009](https://www.algorithmicbotany.org/papers/selforg.sig2009.html), self-organising trees | buds compete for light or space; shaded branches are shed. We keep the result (bare lower stems, dead shaded limbs), not the year-by-year run | SEARCH |
| [Tomlinson 1983](https://harvardforest1.fas.harvard.edu/publications/pdfs/Tomlinson_AmScientist_1983.pdf) on Halle and Oldeman's 23 models | oak and rubber tree: Rauh; flat branches overtopped in turn: Troll. Not every tree fits one model | SEARCH |
| [Massart's model](https://greenlab.cirad.fr/GLUVED/html/P1_Prelim/Bota/Bota_typo_018.html) | upright stem, flat whorled branches: our `whorl` build | SEARCH |
| [Synthetic silviculture 2019](https://research.google/pubs/pub49196/) | up to 90 000 plants from shared branch parts, nine plant ecologies | SEARCH |
| [Peytavie, Gain and others 2024](https://people.cs.uct.ac.za/~jgain/wp-content/papercite-data/pdf/peytavie2024.pdf) | millions of trees by parting the ecosystem from the tree shapes, as we do | SEARCH |
| [Wind and light sculpt trees](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5715076/) | wind loads and light together give self-similar trees | SEARCH |
| [Runions and others 2005](https://www.algorithmicbotany.org/papers/venation.sig2005.html), leaf veins | veins grow toward sources; closed kinds form loops. We draw main and side veins by rule and the finest net as cells | SEARCH |

### Climate and form

| Source | Number used | Label |
|---|---|---|
| [Wright and others 2017](https://researchers.mq.edu.au/en/publications/global-climatic-drivers-of-leaf-size/), 7 600 species | leaves are larger where it is warm and wet; over much of the world night frost sets the limit | SEARCH |
| [Leaf margins](https://www.digitalatlasofancientlife.org/learn/paleoecology/paleoclimate/lma/) | 1 % more smooth-edged kinds for each 0.306 C of yearly warmth | SEARCH; the offset 1.14 C is PRIOR |
| [Hay meadow, type MG5](https://publications.naturalengland.org.uk/file/6496007) | 12 to 38 kinds in 4 square metres; upland hay 60 to 80 cm tall | SEARCH |
| [Old-growth temperate woods](https://core.ac.uk/download/148786541.pdf) | 20 to 40 % of dead wood still stands | SEARCH |
| [Rainforest structure](https://courses.botany.wisc.edu/botany_422/Lecture/pdf/Rainforest2b.pdf) and others | canopy 30 to 35 m, giants above 60 m, 1 to 2 % of light at the floor, 1 600 lianas in one hectare | SEARCH |
| [Sun flecks](https://en.wikipedia.org/wiki/Sunfleck) | 37 to 68 % of the light under closed woods, each 4 to 6 minutes, seldom full strength | SEARCH |
| [Kelp and seagrass](https://link.springer.com/article/10.1007/s00227-009-1238-6) | 100 to 200 blades on a grown frond; 50 to 1 300 eelgrass shoots a square metre | SEARCH |

### Light in leaf, petal and bark

| Source | What we take | Label |
|---|---|---|
| [PROSPECT-D example](https://rtm-suite.wur.nl/python/t03-leaf-models.html) | 0.134 of light thrown back at 550 nm for a common leaf; ours gives 0.14 | SEARCH |
| [Stavenga and van der Kooi](https://pmc.ncbi.nlm.nih.gov/articles/PMC4698304) | a petal is a pigmented, scattering layer. Poppies are very thin, dense in pigment and scatter strongly; smooth petals shine, bumpy ones are matt | SEARCH |
| [Buttercup gloss](https://pmc.ncbi.nlm.nih.gov/articles/PMC5332578) | a thin film near 2.7 micrometres. **Not built**: our buttercup has only a plain gloss | SEARCH |
| [Lee and others 2003](https://harvardforest1.fas.harvard.edu/publications/pdfs/Lee_EcologicalResearch_2003.pdf), autumn leaves | yellow is left when green goes; red is made new in autumn; oak and beech browns are tannin | SEARCH |
| [Juola and others 2022](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8928865/), bark of ten trees | bark differs little in visible light and most in the near infrared | SEARCH |
| [Kratt and others 2015](https://cs.purdue.edu/homes/bbenes/papers/Kratt15CGF.pdf); [Federl and Prusinkiewicz 2004](https://algorithmicbotany.org/papers/fracture.iccs2004.pdf) | bark cracks because wood grows under a skin that does not. We draw the crack pattern, not the stress | SEARCH |
| [Jackson and others 2019](https://pubmed.ncbi.nlm.nih.gov/31164076/) | a beam predicts the sway of conifers, not of broad trees; leaves slow the beat. Our broad trees keep the beam rule, a known weakness | SEARCH |

### How films and games do it

| Source | Method and reported cost | What we take | Label |
|---|---|---|---|
| [Nanite foliage, Unreal 5.7](https://dev.epicgames.com/documentation/unreal-engine/nanite-foliage) | shared parts, voxels near pixel size far off, bones for wind. No official time found; one user reports 5.8 ms for shadows alone | parts plus cells, no transparent cut-outs | SEARCH |
| [Cook and others 2007](https://graphics.pixar.com/library/StochasticSimplification/paper.pdf), Pixar | drop elements by size on screen, enlarge the rest to keep the area; used for plants in Cars | same rule for leaves and grass | SEARCH |
| [The Good Dinosaur 2015](https://history.siggraph.org/wp-content/uploads/2022/10/2015-Talks-Garcia_Environment-Rendering-Optimization-for-Pixars-The-Good-Dinosaur.pdf) | the same idea with a distance factor; saved about 5 GB in some shots | - | SEARCH |
| [Weta: Lumberjack and Totara](https://www.cgw.com/Press-Center/Web-Exclusives/2017/Growing-a-CG-Forest.aspx) | whole forests grown by competition; branches are the shared part | shared shoots | SEARCH |
| [Weta plant motion, Avatar](https://www.wetafx.co.nz/assets/Uploads/PDFs/plantsPaper.pdf) | full plant simulation for the sequels | not affordable live | SEARCH |
| [Horizon Zero Dawn placement](https://www.gdcvault.com/play/1024120/GPU-Based-Run-Time-Procedural) | over 500 kinds, 100 000 objects, about 0.25 ms on the card | the size of budget to expect for placing | SEARCH |
| [Horizon Forbidden West](https://www.gdcvault.com/play/1027553/) | deferred texturing for leaves with cut-outs | a reason to use real outlines | SEARCH |
| [SpeedTree manual](https://docs.unity3d.com/speedtree-modeler/manual/materials-and-maps.html) | colour and amount maps for light through leaves; openness kept per corner | openness per corner | SEARCH |
| [Loubet and Neyret 2017](https://hal.archives-ouvertes.fr/hal-01468817v1) | large surfaces stay meshes, small parts become a volume at each scale | cells for crowns; its known fault, blurred leaves, is ours too | SEARCH |
| [Rousselle and others 2012](https://history.siggraph.org/?p=208023), [2013](https://www.cs.umd.edu/~zwicker/publications/RDFC-CGF13.pdf) | each half of the samples filters the other | our grain filter | SEARCH |

## 3. Variety

**Three ways to a species**

| Way | File | What a new one needs |
|---|---|---|
| Known tree or shrub | `species.ts`, `flora.ts` | the nearest build and the numbers that differ |
| Known herb | `herbs.ts`, table `HERBS` | how leaves sit, how flowers are gathered, one flower, what place it wants |
| From climate | `invent.ts` | warmth, yearly swing, wetness, wind, fire, browsing, gravity, air, star |

Mosses, fungi, cacti, corals, epiphytes and the like have makers of their own in `herbs.ts`.

**Where they live**

| Place | Trees and shrubs | Small plants |
|---|---|---|
| Rainforest, cloud forest | kapok, mahogany, strangler fig, cecropia, acai, fan palm, tree fern, banana, bamboo, laurel, kinds from climate | philodendron, heliconia, ginger, begonia, bromeliad, nest fern, tree orchid, beard lichen |
| Mangrove, swamp | mangrove, swamp cypress | samphire, sedge |
| Savanna, scrub, desert | acacia, baobab, olive, cork oak, dragon tree, quiver tree, joshua, saguaro, ocotillo, creosote, tamarisk, lavender, rosemary | feather grass, prickly pear, hedgehog and barrel cactus, sand verbena, desert lupin, desert marigold, agave |
| Temperate wood, hedge | oak, beech, ash, linden, maple, birch, aspen, rowan, plane, ginkgo, yew, holly, hawthorn, blackthorn, elder, dog rose, hazel | bluebell, anemone, primrose, ramsons, ferns, mosses, five fungi |
| Meadow, steppe | apple, poplar | some 20 flowers, grasses |
| Bog, heath, tundra | bog spruce, dwarf birch, arctic willow, gorse, juniper | sphagnum, cotton grass, sundew, pitcher plant, reindeer lichen, cloudberry, bilberry |
| Taiga, high ground | spruce, fir, larch, pine, dwarf pine, monkey puzzle | gentian, edelweiss, aster, saxifrage, arctic poppy |
| River, lake, shore, dune | willow, alder, palm, sea buckthorn | reed, cattail, iris, water lily, marsh marigold, marram, sea holly, thrift |
| Under water | - | kelp, seagrass, wrack, sea lettuce, three corals, sea fan, sponge, anemone |

**No two alike.** `life()` in `place.ts` gives each tree its past from its climate and its own number:

- storm damage: limbs or the top torn off, with stubs left;
- dead boughs in old crowns; whole dead trees with shelf fungi;
- a browse line where animals eat;
- ivy where it is mild; bromeliads, orchids, ferns and lianas where it is warm and wet; beards of lichen where it is cool and wet;
- moss on the wet side and foot, crusts of lichen above. "Wet side" is fixed to +y (OURS); it should come from the wind and the star's path;
- spots and burnt edges on leaves, more in autumn.

A test holds that no cause leaves no mark: a tree without storms is the same tree as before.

**Seasons.** `Look` has spring (bud to full leaf), flower, autumn (pigments, not painted colours), leaves fallen, and snow. Snow is a change of colour on surfaces that face up. It has no thickness.

## 4. Other worlds (INVENTED)

Same code, other numbers. Reasons:

| World | What comes out | Why |
|---|---|---|
| Red star, 3 150 K | nearly black leaves with brown and red tints | little light in blue and green, so a leaf that keeps nearly all of it wins (Kiang and others 2007, SEARCH) |
| 0.45 g, air 2.5 times as dense | trees to 90 m, thin and wide; bladders on tethers | height goes as g^-0.5 here (OURS); dense air floats a light gas bag |
| Strong steady wind, white star | leaves in mats a few centimetres high, trees under 6 m | drag; the slow air is at the ground |
| White star, 7 600 K | pale green, much yellow pigment | more blue and ultraviolet than a leaf can use |

The bladder's size against its lift has not been worked out. Treat it as a picture idea.

## 5. How places are put together

- **Layers.** Canopy, middle and young trees, bushes, herbs, moss and litter, each placed by what the larger ones leave over.
- **Meadow.** 18 kinds of flower in drifts of 3 to 6 m over four grasses and the mat. MG5 has 12 to 38 kinds in 4 square metres; our count in one such square has not been tested.
- **Woods.** Old or grazed woods have few young trees: `young` and `bushy` say how few. 3 to 7 % of larger trees stand dead (OURS).
- **Spring wood.** Bluebells need the light before the leaves open, so that wood is drawn with leaves half open.
- **Hedge.** Two rows, 0.85 m apart, kinds in runs of about 5 m, a grown tree every 20 m.

## 6. Light

- **Grain filter.** Light that has bounced is kept apart from what the sun does directly, divided by surface colour, and filtered with weights learnt from the other half of the samples. Leaf edges and bark are not blurred. It cuts the samples needed from 48 or 96 to 20.
- **Beams.** One point on each ray through mist asks for sun and for bounced light. Trunks and leaves shade it.
- **Leaves** have a net of fine veins, seen against the light, gloss, and light through them.
- **Camera.** A meter sets exposure for each place, and a mild lift opens shade (0.22 of the way to the middle, on large areas only). Both are camera effects, not physics; the saved linear picture has neither.
- **Other bands.** `band 1` is the near infrared with typical values: leaf 0.47 back and 0.44 through, bark and soil raised from their visible brightness (PRIOR). `band 2` is temperature: air 17 C, leaves up to 3 C warmer in the sun, bark 9, soil 21 (OURS, not solved). No ultraviolet values were found, so there is no ultraviolet picture.

## 7. Cost

All are **counts, not timings**. `node budget.ts meadow beech wood rainforest`, 3024 x 1890.

| View | Trees to 170 m | Triangles, leaves and wood | Ground plants drawn | Their triangles, as the reference draws | With a triangle never under 12 pixels |
|---|---|---|---|---|---|
| Meadow edge | 1 096 | 2.7 M | 25 300 | **43 M** | 5.5 M |
| Beech wood | 1 307 | 1.1 M | 8 800 | 12 M | 2.4 M |
| Oak, birch, maple | 1 116 | 3.1 M | 10 700 | 12 M | 1.7 M |
| Rainforest, 13 kinds | 443 | **12.5 M** | 900 | 1.0 M | 0.1 M |

What this says:

1. Temperate trees are near the budget. The rainforest and the ground are not. Rainforest leaves are large and many on each shoot, so they stay at the finer levels too long: the level rule must go by triangles on screen, not by leaf width.
2. Ground plants in the meadow would cover 124 M pixels on a screen of 5.7 M: each pixel is painted 22 times. Triangles alone will not save this. The engine must drop hidden plants, front to back, against last frame's depth.
3. The three thinnings of each plant (1, 2, 4) are too few. It needs five or six, picked by size on screen, ending in cells for grass past about 20 m.
4. On the PRIOR figure of a thousand million triangles a second, 2 M triangles are about 2 ms before shading and shadow. So 4 ms for all plants looks possible only with points 2 and 3 done. This is an estimate.

**Memory** (COUNTED, packed as in `living-ground.md` section 4): 29 to 86 MB for 32 grown trees of each kind in view (**218 MB** for the rainforest's 13 kinds, over the 200 MB aim: keep 8 of each there), 13 to 25 MB for ground plants' shapes, 0.1 to 0.3 MB for the draw list.

**Growing a tree** takes about 0.17 s (middle of 66 kinds; palms 1 ms, cork oak 0.94 s). This was measured while pictures were drawing on the same machine, so it is an upper guide. All 110 ground plants in 4 seeds and 3 thinnings would take 220 MB, so load only the kinds that live nearby.

**What far plants turn into**

| Distance | Tree | Ground plant |
|---|---|---|
| near | every leaf | every blade |
| middle | the same leaves with fewer triangles, then a quarter of them at four times the area | half, then a quarter, wider |
| past 80 m planned for the engine (100 to 145 m in these pictures) | 64 cells along the tree | colour of the ground |
| past 480 m | 20 cells | - |
| past 2.5 km | colour, height and roughness of the ground | - |

Levels against the whole tree, cover and brightness, after `calibrate.py` (COUNTED, 300 x 300):

| Kind | 64 cells: cover / brightness | 20 cells |
|---|---|---|
| oak | 1.00 / 1.00 | 1.00 / 1.01 |
| beech | 1.01 / 1.03 | 1.00 / 1.02 |
| maple | 1.01 / 1.03 | 1.00 / 1.02 |
| mahogany | 1.00 / 1.02 | 1.00 / 1.03 |
| kapok | 1.00 / 1.01 | 1.00 / 1.01 |
| willow, birch, olive | 1.00 / 0.98 to 1.00 | same |
| pine | 1.00 / 1.02 | 1.00 / 1.03 |
| spruce | 1.00 / 1.05 | 1.00 / 1.05 |
| acacia | 1.03 / 1.05 | 1.02 / 1.05 |
| **fir** | 1.00 / **1.10** | 1.00 / **1.14** |

Only these 12 kinds were measured. The other 54 use the mean correction and have not been checked. Oak's middle levels (fewer, larger leaves) stand at 1.02 to 1.04 in cover and 0.97 to 0.98 in green light, before this pass's last changes.

**Clips** (`jumps.py`). From the air to one leaf, 72 frames, 1 600 m down to 0.42 m: no switch is seen; the largest odd step in mean green is 3.6 %, where small plants fade in; change between frames never exceeds 1.04 times its neighbours. It is a coarse test: small local pops could hide in it. The tree in a gust: 1.11 times. The meadow in wind: 1.4 times, on alternate frames near the start, so **its motion judders slightly**; the cause was not found.

Two levels of one tree blend by letting each sample see one or the other. The shares add up to one, so nothing is drawn twice and nothing jumps. The engine should do the same with a dither.

## 8. What we must build

| Piece | Exists | Missing | Inputs, seed | Cost | Needed at | Depends on | Cheapest | Better |
|---|---|---|---|---|---|---|---|---|
| Plant pass in the engine | nothing live | one small raster pass, see `living-ground.md` section 4 | shape buffers, tree ids | 1 to 3 M triangles for trees | under 80 m | depth shared with the solid march | trees only | with ground plants |
| Hiding ground plants | nothing | depth pyramid test in compute | last frame's depth | one read a plant, 25 000 plants | under 60 m | plant pass | whole tiles | each plant |
| Thinning ladder | three steps, `plants.ts` | steps 8, 16, 32 and grass cells | size on screen | see section 7 | 3 to 60 m | plant pass | fewer kinds far off | cells with mean flower colour |
| Species from climate | `invent.ts` | link to the planet's climate maps | climate, star, seed | under 1 ms a kind | all | `planet-land` | 6 kinds a region | families that share an ancestor |
| Tree's own past | `life()` in `place.ts` | wind and wet side from the maps | climate, tree id | none a frame | under 500 m | wind field | as now | - |
| Leaf and petal light | `light.ts`, `bloom.ts` | table by pigment, band and star | pigments | one read | all | star list | one colour a kind | by age and height |
| Mist beams | reference only | join to the air march | shadow map | part of the air's cost | woods | `planet-air` | none | shaded steps |
| Snow on plants | colour only | thickness, bent boughs | snowfall | none | near | weather | as now | mesh offset |

**Build order:** plant pass with trees; hiding; thinning ladder with grass cells; blending; climate link; mist.

## 9. Rounds

| Round | Worst faults | Fix |
|---|---|---|
| 0 | the reviewer's list, section 1 | filter, crowns, trunks, petals |
| 1 | eye inside a branch; pine wood too dense; oak wood black | keep plants from the lens; fewer young trees; half-open leaves; a light meter |
| 2 | brown cones in the forest from above; hedge in its own shade; camera deep in grass | they were the test land's small bumps made 26 m high: broad hills instead; sun side; higher eye |
| 3 | bare tundra; thin kelp; dark lumpy snow; bare ground round the dead tree | denser mats; wider blades that stream one way; exposure and smooth snow; litter |
| 4 | ferns like strings of beads; crumpled shelf fungi; pointed caps; bare oak wood | leaflets joined along the rib; new shapes; litter and wide bluebell drifts |
| 5 | full-size pictures and close-ups | leaf spots that had never been drawn (a failed edit) now are; birch marks no longer repeat; whole litter leaves; closed mushroom caps; filter for lens blur |

## 10. What still gives it away

1. **White flashes on leaves.** Maple and beech leaves near the lens mirror the sun too strongly.
2. **Specks.** Single bright points on far crowns and in lens blur.
3. **Bare soil** between plants in tundra, savanna and the oak wood is smooth clay, with no crumbs, roots or stones.
4. **Apple in blossom** is a solid pink cloud. Real ones are whiter and thinner.
5. **Oaks in autumn** are too even and too yellow.
6. **Grass far off** stops looking like grass past about 40 m.
7. **Snow** has no thickness. Boughs do not bend under it.
8. **Mountains** behind the alpine meadow are fluted cliffs from a stand-in; `planet-land` should supply them.
9. **Pine and oak bark** at arm's length look a little like clay: too rounded, no thin flakes.
10. **Coral reef** looks like a set of models: too tidy, no rubble, no fish or light ripples.
11. **Saguaros** stand too close and are too alike.
12. **Birch in the gust clip** is thin, and only gently moved.
13. **Trees** still pass through each other's branches, and with one seed unrelated kinds grow the same odd arm (found by `living-ground`): the species should enter the seed.
14. **Broken boughs** end in a square cut; one hangs before the lens in the beech wood.
15. **The dead tree** shows shelf fungi but too little decay, and its bark is speckled at shadow edges.
16. The gale world has no finished picture: its mats were too slow to draw (over 45 minutes).

**Next pass should try:** a leaf gloss measured by angle, thinning steps by size on screen, ground from `ground-close` under the plants, and real photographs beside every view.

## 11. Tests and tools

`node --test tests/*.test.ts`: 31 tests, 8 of them new, all pass (the folder form given in `living-ground.md` runs nothing on Node 22). New ones hold the number and difference of kinds, finite shapes at each thinning, colours no petal exceeds, that damage only takes away, that climbers need warmth and sitters damp, and that made-up kinds follow their world.

`python3 calibrate.py OUT kinds...` matches far cells to whole trees and writes `gains.json`. `node check-shapes.ts` lists the triangles of every small plant.

## Downloads to ask for

Allowing `algorithmicbotany.org`, `arxiv.org`, `pmc.ncbi.nlm.nih.gov`, `upload.wikimedia.org` and `dev.epicgames.com` would let the next pass read the papers in full and put real photographs beside ours. Tables that would help: PROSPECT-D absorption, LOPEX leaf spectra, the 2022 bark spectra (Mendeley Data `pwfxgzz5fj`).
