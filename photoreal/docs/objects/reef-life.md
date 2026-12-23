# Reef life: corals and the other living things of the sea floor

23 Dec 2026. Job `reef-life`. Code: `photoreal/tools/objects/reef-life/`, drawn by the plant tracer in `photoreal/tools/objects/living-ground/draw/`. Pictures: branch `cloud/reef-life-images`.

**What to know first**

- One reef, from lagoon to wall, is grown from numbers and a seed: 19 kinds of stony coral, 23 other kinds (fans, sponges, anemones, clams, weeds and more), kelp, seagrass, 19 body plans of fish, a jellyfish, a ray, a turtle, a whale, vent life and glowing drifters. No model, scan or photo texture is used.
- Who lives where is not typed in as zones. Each spot has light, water movement, slope and sand, and kinds compete for it. Zones come out, and a test holds that.
- Surfaces hold pigments and proteins by wavelength in 16 bands. The water takes the red out by itself. Blue light can come back green or red.
- It is the plant system, not a second one: same meshes, scene file, tracer, shared parts, far forms and sway by phase.
- **No paper and no photograph could be opened.** The network refused every host tried. All 26 sources are search summaries. "Looks like a photograph" is judged by eye and memory, not beside a real picture.
- **Nothing has run on a graphics card.** Costs are counts. As the reference draws it, a full reef view is over budget; section 8 says by how much and what to do.
- **The water is a stand-in.** `cloud/underwater` had one commit and no hand-over document when this was built. Section 7 says how to swap it.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: worked out here. COUNTED: counted by our code. OURS: our choice. INVENTED: no measurement can exist.

## 1. Sources

| # | Source | What we take | Label |
|---|---|---|---|
| 1 | [Kaandorp and others 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1634949), branching coral *Madracis* | strong flow gives compact forms, weak flow open forms with thin branches | SEARCH |
| 2 | [Merks and others 2004](https://dare.uva.nl/id/889d29a2-6bac-4217-8f3d-0a85f4494428), growth polyp by polyp | branching needs no branching rule; polyp spacing sets branch thickness | SEARCH |
| 3 | [Filatov, Kaandorp and others 2010](https://dare.uva.nl/id/43863d1c-8462-41bf-994f-d1f0f013d819) | branch thickness and spacing go together: we never vary one alone | SEARCH |
| 4 | [Wallace and others 2012](https://treatment.plazi.org/GgServer/html/03AA87CAFFB6FFE2FE53FF30FC654E9E), *Acropora hyacinthus* | sprigs 2.5 to 4.9 mm thick, under 25 mm long; end cup 1 to 2 mm wide | SEARCH |
| 5 | [Budd and others 2012](https://publication.plazi.org/GgServer/html/B26DA91C6D031727E3F8FF71D51AF924), brain corals | valleys 3.75 to 6 mm wide, 14 to 40 walls a centimetre | SEARCH |
| 6 | [Madin and Connolly 2006](https://coraltraits.org/traits/137) | waves break large tables off exposed crests | SEARCH |
| 7 | [Storlazzi and others 2003](https://pubs.usgs.gov/publication/70025305), Molokai | spurs 0.7 to 1.6 m high, 71 to 104 m apart. **Ours stand 15 m apart**, closer than that reef | SEARCH |
| 8 | [Williams and others 2013](https://peerj.com/articles/81) | hard coral 20 to 74 % of the ground, pink crust 10 to 36 % | SEARCH |
| 9 | [Laverick and others 2020](https://doi.org/10.1111/geb.13140) | shallow kinds give way near 36 m, deep ones near 62 m | SEARCH |
| 10 | [Pizarro and others 2017](https://peerj.com/articles/4119) | light fades by 0.041 to 0.165 a metre; ours 0.065 | SEARCH |
| 11 | [Hochberg and others 2004](https://link.springer.com/doi/10.1007/s00338-003-0350-1) | coral throws back about 2.5 % at 400 to 500 nm and 8 % at 550 to 650 nm | SEARCH |
| 12 | [Kuehl and others 1995](https://pure.mpg.de/pubman/item/item_3154399_1/component/file_3163696/Kuehl_1995.pdf) | pigment peaks: 435 and 675, 460 and 635, 485 nm | SEARCH |
| 13 | [Mazel 1997](https://doi.org/10.1117/12.266450) | strong coral proteins give back 4 to 6 % of what lights them | SEARCH |
| 14 | [Review, Front. Mar. Sci. 2023](https://frontiersin.org/articles/10.3389/fmars.2023.1204843/full) | glow peaks at 485, 516 and 579 nm | SEARCH |
| 15 | [Wangpraseurt and others 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5030289) | light travels about 1 mm in tissue before it is turned round | SEARCH, length DERIVED |
| 16 | [Jacques and others 2019](https://opus.lib.uts.edu.au/handle/10453/136184) | tissue scatters 1.9 times as much as skeleton | SEARCH |
| 17 | [Enriquez and others 2005](https://doi.org/10.4319/lo.2005.50.4.1025) | the white skeleton makes algae absorb 2 to 5 times more: we count light through the pigment there and back | SEARCH |
| 18 | [Hurd and Pilditch 2011](https://researchcommons.waikato.ac.nz/handle/10289/5172), kelp blades | sheltered blades are wide with 2 to 5 cm waves at the edge | SEARCH |
| 19 | [Infantes and others 2012](https://int-res.com/abstracts/meps/v456/p63-72), seagrass | about 600 shoots a square metre | SEARCH |
| 20 | [Ghisalberti and Nepf 2002](https://pangea.stanford.edu/research/Oceans/GES205/Ghisalberti_JPR_Mixing%20layers%20and%20coherent%20structures%20in%20vegetated%20aquatic%20flows.pdf) | beat of waves running over a bed of grass. **Not built** | SEARCH |
| 21 | [Couzin and others 2002](https://www.cs.princeton.edu/courses/archive/fall24/cos597C/bib/couzinKJRF.pdf) | keep off, line up, close up | SEARCH |
| 22 | [Pitcher and Partridge 1979](https://link.springer.com/article/10.1007/BF00395444) | fish in a school keep about one length apart | SEARCH |
| 23 | [Videler and Hess 1984, through a later paper](https://www.cambridge.org/core/product/D4A179E5066040D1B98253839EE6C814/core-reader) | body swing 0.02 - 0.0825 x + 0.1625 x^2 of the length | SEARCH |
| 24 | [Upadhyaya and Amir 2018](https://arxiv.org/pdf/1801.07923) | uneven stacks of thin plates make scales silver at all colours | SEARCH |
| 25 | [Gaill and others 1997](https://archimer.ifremer.fr/doc/00458/56984), tube worms | tubes grow from 14 to 160 cm a year | SEARCH |
| 26 | [Haddock and Case 1999](https://link.springer.com/doi/10.1007/s002270050497) | glowing drifters peak between 440 and 506 nm; ours 470 and 506 | SEARCH |

**How others drew it** (all SEARCH, none read in full): Finding Nemo layered "bone, velvet and polyp" on its corals ([interview](https://beforesandafters.com/2020/07/31/retro-renderman-shading-on-finding-nemo/)). Finding Dory baked its light nets and put drifting specks in nearly every shot ([talks](https://history.siggraph.org/?p=87612)). Luca moved its sea plants by rule and kept simulation for the nearest ones ([talk](https://history.siggraph.org/?p=76815)). A 2022 poster grew coral groups that compete for free space ([poster](https://unpaywall.org/10.1145%2F3550082.3564171)). No render hours were found.

**Not found:** branch angle and spacing of *Acropora*; reflectance of bleached coral, pink crust, weeds, sand and seagrass by wavelength; cover zone by zone; kelp sizes and numbers; drag of sea fans; reflectance of fish scales. Our numbers for these are PRIOR or OURS.

## 2. How a coral is made

| Form | Kinds | How it grows | File |
|---|---|---|---|
| Bush | staghorn, corymb, fingers, cauliflower, needle, hood, finger-porites | tips lay down skeleton, lean to the light, keep a set distance from each other, fork when there is room and stop when crowded or shaded | `coral.ts`, `grow` |
| Table | table *Acropora* | the same rule held flat, joining where tips meet; upright sprigs on top | `grow`, `sprig` |
| Dome | boulder, star | a body by direction, with lumps | `colony` |
| Cells | honeycomb | every polyp keeps the ground nearest to it; shared walls and ribs | `netted` |
| Valleys | brain, big brain | near neighbours help and further ones hinder, which makes winding grooves; fine walls run across them | `field.ts` `maze`, `combs` |
| Plates | leaf plate, deep plate | thin shelves in tiers with growth rings and a pale rim | `sheet` |
| Others | pillar, mushroom, torch, sun cups | columns, ribbed discs, fleshy crowns | `colony`, `crown` |

- **Place changes shape.** Strong water thickens branches (power 0.55 to 0.95 of the change in flow), lowers and crowds the colony; dim light opens and flattens it. The powers are OURS. A test holds that the same kind is over 1.4 times as thick and under 0.8 times as high in surf.
- **Branches are one body.** They are melted together as a field of distance and then turned into triangles, so joints have no seams and bases swell as real skeleton does.
- **Cups are shapes.** Tubes with a lip, rings with inner walls, warts, crowns of arms. Kinds with cups under 1.5 mm use relief instead.
- **Growing ends are pale**, because few algae live there yet; host pigment is strongest there.
- **Death.** The shaded inside dies first and grows over with turf or pink crust. Bleaching takes away 93 % of the algae and most host pigment, and leaves the glow. Broken colonies lose limbs and leave rubble.

Exact: surfaces to about half a cell; pigment sums. Approximate: growth is a rule of thumb for the papers' models, not a solution of food and flow; valleys are Turing's rule, not budding polyps.

## 3. Colour

A surface is a base, two pigments, a protein and a glow, each in 16 bands of 20 nm (`stuff.ts`).

- Light goes through the pigment, off the skeleton and back: `base x exp(-(a p1 + b p2))`.
- `algae` was set to the measured mean of source 11. A test holds it: under 5 % in the blue, 8 to 16 % from 550 to 650 nm. That is at the bright end of what was measured.
- Glow is folded back along each light path, so blue light can turn green or red after any number of bounces. The share is at most 6 %.
- **Wet tissue hardly shines.** Tissue and water bend light alike, so gloss facing the surface is about 0.1 %. Shine is left for scales, shells, eyes and clam flesh. This is why kinds do not all shine alike.
- Light creeps about 1 mm in tissue and comes out a random step away, round corners too. That gives thin tips their soft edge.

## 4. The rest

| Group | What is there |
|---|---|
| Soft life | net fan, red fan, plume, whips, leather coral, soft tree |
| Sponges | tubes, barrel, ropes, crusts; holes are cut out of the body |
| On the ground | anemone, giant clam, two urchins, starfish, feather star, sea cucumber, fan worms, snails, mussels, barnacles |
| Weeds | kelp with holdfast, a float on every blade; seagrass; *Halimeda*, *Sargassum* with floats, sea lettuce, brown and red weeds |
| Fish | 19 plans, silverside to shark: outline, fins, scales and markings are numbers and small functions (`swim.ts`) |
| Large | ray, turtle, humpback |
| Vents | chimneys with rust and white mats, black smoke, tube worms, mussels, shrimps, white anemones |
| Drifters | jellyfish, comb jelly, chain drifter, sparks |
| Other seas | `other.ts`: off unless a world is said to have life. Pigments follow the star. INVENTED |

**Barnacles** exist as a shape but stand in no picture, since no tidal rock was drawn. **Fish scales** are single mirrors with their own tilt. They do not yet hang upright inside the flank as real plates do (Denton, PRIOR).

## 5. Motion

- Waves push to and fro by linear wave theory: `u = pi H / T x cosh(k(z + h)) / sinh(k h)`. Three trains run together so no two beats are alike.
- A bending thing follows the water up to its own limpness, a little late toward its tip, and comes down as it leans.
- Eight poses of each shape are shared; a plant takes the pose of its place in the wave. The engine should bend in the vertex shader instead.
- Fish swim by a body wave (source 23) and school by three rules. A test holds that a school lines up and keeps 0.5 to 1.8 lengths apart.

## 6. Where things live

`zone.ts`. One section, bent along a wandering line, holds the whole reef. For each size class, from 2.4 m down to 10 cm, the ground has its own lattice that belongs to the place and not to the eye. At each point:

1. light, water movement, slope and sand are read;
2. every kind gets a score from its liking for those, times its own patches;
3. one is drawn; it needs room, but may lean over its neighbour, and small ones may live under tables.

**One field, six forms**, picked by size on screen with one knob: every cup a shape; fewer sides; cups as relief; then three steps in which corners that share a cell become one (`thin.ts`), down to some forty triangles. Thin twigs become crossed strips as wide as their skin says. A test holds outline and tone to within 25 %. Below that a colony is a share of ground (`cover`), with colour, height and roughness. Tests hold that the near and far forms have the same share of coral to within 0.10, and that the same colonies stand there from another eye.

## 7. The water we used, and how to change it

`living-ground/draw/src/sea.rs`. Absorption and scattering come from the shared `planet-water` crate. Ours: a wave field that repeats every 16 m, light nets on level sheets, a closed form for light scattered many times, bubbles near the crest, a flat mean surface. To join `cloud/underwater`, replace four functions: `beam` (sun at a point), `glow` (light from the water along a ray), `open` (surface from below) and `froth`. Materials and shapes stay.

## 8. Cost

All COUNTED by `budget.ts` for 3024 x 1890, except where marked. **These are counts, not timings.** Nothing hidden is taken out: every colony in the view cone out to 42 m is counted, seen or not. Fish and the bed are not in the table.

| View | Knob | Colonies placed | Triangles | of which cups as shapes (levels 0 and 1) | Levels 2 to 5 | Shared shapes | Their memory |
|---|---|---|---|---|---|---|---|
| Garden from 10 m | 5 | 35 600 | 67 M | 29 M | 38 M | 314 | 100 MB |
| | 8 | 28 000 | 42 M | 20 M | 22 M | 306 | 83 MB |
| Garden from 2 m | 5 | 28 800 | 497 M | 456 M | 42 M | 374 | 221 MB |
| | 8 | 23 000 | 316 M | 292 M | 24 M | 360 | 178 MB |
| Reef flat, eye 1 m up | 5 | 29 300 | 345 M | 312 M | 33 M | 370 | 191 MB |
| | 8 | 23 500 | 239 M | 219 M | 20 M | 362 | 161 MB |

The knob is how many pixels wide a thing must be to be a shape. Level 0 is taken as three times level 1 (an estimate). The list of what stands where is under 1 MB.

**What this says**

1. **It is far over what a frame can carry.** `plant-kinds.md` works with 2 to 3 M triangles for all plants.
2. **Cups as shapes are the trouble**, not the number of colonies. Close up they are over nine tenths of the count. The engine should draw them as relief (level 2) and keep shapes for the one or two colonies within arm's length.
3. **Far colonies are nearly solved.** 24 000 of them at level 5 are 4 M triangles. Before the merged levels existed the garden from 10 m came to 688 M.
4. **Hiding is needed.** A reef covers itself many times over. How much a depth test would save has not been measured.
5. Other pieces: the bed near the eye is 1 to 2.7 M triangles as drawn here (7.5 M at 20 cm); the engine's own ground replaces it. A far fish is under 260 triangles.

**Per pixel in the reference:** 12 to 20 samples, up to 6 bounces, one shadow ray and one ray inside tissue at each hit, 16 bands. A cup relief looks at 27 cells, a pigment is one `exp` a band. For the engine we expect one relief read, one pigment read and one glow term a pixel (DERIVED, not tried).

**Switching bands** redoes light only. Shapes and places stay.

## 9. What we must build

| Piece | Exists | Missing | Inputs, seed | Cost | Needed at | Depends on | Cheapest | Better |
|---|---|---|---|---|---|---|---|---|
| Colony shapes | `coral.ts`, `soft.ts`, `weed.ts` | port to the engine's worker | kind, light, flow, seed | 0.1 to 9 s a shape on one core, once | near | shape store | 1 shape a kind | several, by place |
| Cups as relief | `sea.rs`, skin 4 | WGSL port | cup width | about 27 cell tests a pixel | 1 to 20 m | material record | stored tile of cups | as now |
| Hiding | nothing | depth pyramid test | last frame | one read a colony | all | plant pass | tiles | each colony |
| Far cover | `cover`, `chart` | link to planet maps of depth, warmth and waves | sea maps | one read | over 100 m | `planet-land`, `planet-ocean` | one colour | shares and roughness |
| Pigment light | 16 bands on the CPU | table by band set and depth | pigments | one read | all | star list, water | 3 bands | 16 |
| Glow | exact in the reference | one term: light in the blue, times share | protein | one multiply | near | light at the point | none | with bounced light |
| Schools | `school` on the CPU | compute pass, or paths made ahead | seed, goal | about 30 neighbours a fish | under 60 m | bed height | fixed paths | live |
| Sway | poses | vertex bend | swell | one cosine set a vertex | near | shared waves | one train | three |

**Build order:** far cover, colony shapes with levels, relief cups, hiding, sway, fish, glow.

## 10. Rounds

Judged by eye and memory. Small pictures of each round are in `rounds/` on the images branch.

| Round | Worst faults | Cause and fix |
|---|---|---|
| 1, single kinds | bushes of a dozen bare sticks; domes with a point; glow like paint; cups that did not touch | forks came too late and starts were too few; domes were taller than wide; glow set to the measured 4 to 6 %; cells with shared walls |
| 2, first garden | toys set out evenly on sand; blue-white sky; 2 800 starfish in view | sand lay too high; missed rays returned 1 instead of water; ground animals were rated like corals; young corals of every kind added; stronger patches |
| 3 | flat yellow boulders; vent hidden behind a hill; wall drowned in pink fog; kelp black | pigments halved; ground lowered; lamp light scattered back the wrong way round in the code; sun moved behind the camera |
| 4 | table corals like mushrooms; tan warts on pink branches; orange cup corals as smooth balls; square foam | sprigs were buried in the plate; cups had no host pigment; far form too coarse for crowns; finer lace |
| 5 | far colonies cost 14 000 triangles each; stretched ground on the wall; pink too pure | merged corners; lower lumps on steep ground; host pigment halved |

Two bugs were found by tests and not by eye: every branch surface was inside out, so its cups grew inward; and the far form held half the coral of the near one.

## 11. What still gives each picture away

Checked by eye at full size, not beside photographs. Most telling first in each row.

| Picture | What gives it away |
|---|---|
| Garden, 10 m | leaf-like yellow leather corals too plain; one blue-green cast over everything; no drifting specks; light nets hardly seen |
| Garden, 2 m | the lumpy boulder in front has no visible polyps and looks like sandstone; brain corals of one brown; too few small fish, shells and algae in the gaps |
| Garden, 20 cm | warts even in size and spacing; no polyps out; sand too clean; no slime, bite marks or tiny animals |
| Reef wall | ground between the colonies is smeared on steep faces, since the bed is one sheet pushed outward; orange cup corals still round; too few fans and whips hanging out |
| Crest in surf | foam under water is a soft fog, without curls or streams of bubbles; olive boulder too smooth; plates very large for a crest |
| Bleached patch | whites take on the water's cyan more than cameras usually leave; whole colonies bleach evenly, few half-bleached ones |
| Kelp forest | blades all lean one way at even gaps, so the plants look combed; the bottom is rocks with patches of colour, not a real understorey |
| Seagrass | one kind of blade, clean and evenly green; no crusts or fine weed on the old tips; bed lies too flat |
| Fish school | fish spread as an even ball with a clean edge; one size; ray and reef life stand still in the clip |
| Vent colony | edges of the white and orange mats are square at full size; worms too straight and clean; smoke too thin to look black |
| Night, blue light | whole kinds glow and their neighbours do not; a real reef has every degree |
| Drifters | jellyfish glows all over, where most real ones light at the rim; threads too straight |
| Air | foam is cut with a sharp edge; no lines of swell coming in; coral heads one tan |
| Orbit | patch reefs in the lagoon all of one shape; foam ring too even; no cloud |
| Single kinds | anemone stands on a bare foot like a vase; giant clam hides its coloured flesh from this side; feather star arms like wire; fish eyes too large and too alike |

**Weak in general**

- Colours rest on measured numbers for brown coral only. Every other pigment strength is PRIOR.
- Swaying things take one of a few poses, so a slow clip can step from pose to pose. In the surge clip only the seagrass moves; turtle and fish hang still.
- The clip of rising from the garden into the air is written (`clip.ts`, `rise`) but was not drawn, so "no visible change between levels" rests on the tests of cover, outline and tone and on stills, not on film.
- Fish scales do not hang upright, so silver fish darken when they roll.
- Nothing grows over its neighbour in shape: colonies touch and lean, but have no fight line between them.

## 12. Tests and tools

22 tests: `node --test tests/*.test.ts` in `reef-life/` (Node 22.18 or later, no packages), and 3 in Rust: `cargo test --release` in `living-ground/draw/`.

**On this branch two test files of `living-ground` cannot start** (`kinds`, `place`): they import `planet-land`, which `cloud/ocean-2` does not hold. The other 17 plant tests pass. `living-ground` is a copy of `cloud/plant-kinds` with four changes in `draw/`: `sea.rs`, a hook in `main.rs`, a tail in `scene.rs`, and the link to `planet-water`. Land scenes take the old path as before; none was redrawn to prove it.

```
(cd ../living-ground/draw && cargo build --release)
node run.ts OUT garden-2m                      # any view of views.ts and scenes.ts; key=value overrides
node clip.ts OUT surge 48                      # or kelp, school, rise
node budget.ts garden close                    # counts at 3024 x 1890
```

Grown shapes are kept in `out/cache` (or `REEF_CACHE`) and can be thrown away. The first run of a reef view takes minutes; later runs take well under one before drawing.

## Downloads to ask for

- Hochberg, Atkinson and Andrefouet 2003, reflectance of 12 kinds of reef bottom: it would replace most PRIOR pigments.
- Access to `pmc.ncbi.nlm.nih.gov`, `peerj.com`, `frontiersin.org`, `arxiv.org` and `upload.wikimedia.org`, to read the papers in full and to put real photographs beside ours.
