# Alien beasts

Animals on land and in the air that hold up close to the camera, move by mechanics and behave as living things do. Code: new modules in `photoreal/tools/objects/life-core/` (the one generator) and `photoreal/tools/objects/alien-beasts/` (places, pictures, clips, counts, tests). Pictures and clips: branch `cloud/alien-beasts-images`.

**Labels.** SEARCH: only a search summary was seen. READ: code or text was read. COUNTED: by our own program. DERIVED: arithmetic. PRIOR: memory. OURS: our choice.

## 1. In short

1. **One record, one generator.** `Genome.form` holds a body as numbers: a core, and outgrowths that differ only in what they do (bear load, hold a head, grip, carry skin). There is no list of kinds and no function per animal.
2. **A new seed gives a new body plan.** Seeds 1 to 24, none left out, give ring walkers, many-legged grazers, leapers, gas bags, skin-winged fliers, plated wheels, plant mimics and beasts with several necks.
3. **The skin is made once and carried by its bones.** It has its own scales, creases, marks, dirt and scars at each point, so nothing swims when it moves. It folds where it is measured to be pressed together.
4. **Feet that bear weight do not slide.** Each footfall is planned once on the real ground, and the leg is solved back from it. Tested for every walker among forty seeds, on uneven ground.
5. **Nothing has run on a graphics card.** The pictures come from our path tracer. Section 7 gives counts, not times.
6. **No photograph was opened, so nothing here was laid beside a real one.** The brief's test against five photographs is not done. Judging was by eye, by the one who made them.

## 2. Research

All entries were seen as search summaries only (SEARCH).

| Source | What we take |
|---|---|
| [Biewener, scaling of limbs](https://biewenerlab.oeb.harvard.edu/publications/biomechanical-consequences-scaling) and [review](https://pmc.ncbi.nlm.nih.gov/articles/PMC5226675) | large animals stand straighter and so keep bone stress level; leverage rises as M^.25 to .26 |
| [Panarthropod gaits](https://arxiv.org/pdf/2104.01203) | waves from the hind end; share of time on the ground falls with speed, for any number of legs |
| [Fast cockroaches](https://pmc.ncbi.nlm.nih.gov/articles/PMC5719566) | waves again at high speed smooth the load |
| [Astley 2012, brittle stars, as reported](https://archive2.news.brown.edu/2007-2015/articles/2012/05/brittlestar.html) | a ring-shaped animal picks a leading limb and never turns its body |
| [Walking at other gravities](https://arxiv.org/pdf/1808.07417), [skipping](https://pmc.ncbi.nlm.nih.gov/articles/PMC3790481) | equal v2/(g h) gives like gaits; change to a run near 0.5 whatever the pull; leaps pay in weak pull |
| [Flapping in thin air and weak pull](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11852999/) | beat frequency against mass, pull, span, area and density (after Pennycuick) |
| [Flight on Titan](https://www.aero.psu.edu/avia/pubs/LanSch17.pdf) | dense air cuts the power needed for a wing loading |
| [Bat wing skin](https://pmc.ncbi.nlm.nih.gov/articles/PMC4032239), [skin and speed](https://arxiv.org/html/2410.01670v2) | the skin bellies under load; the wing folds a little on the up stroke |
| [Rolling caterpillars](https://www.nature.com/articles/37253) | a body bent into a wheel escapes many times faster than it walks |
| [Martins and others 2018, elephant skin](https://www.nature.com/articles/s41467-018-06257-3) | cracks follow the troughs between small bumps, by bending, not by drying |
| [Crocodile head scales 2013](https://www.cs.umd.edu/~zwicker/projectpages/CrocodileHeadScales-Science13.html), [folding](https://eprints.whiterose.ac.uk/id/eprint/222563/1/Self-organized%20patterning%20of%20crocodile%20head%20scales%20by%20compressive%20folding.pdf) | irregular plates come from mechanics of growing skin; so our pieces are cells that crowd each other |
| [Yan and others 2015](https://sites.cs.ucsb.edu/~lingqi/publications/paper_fur.pdf) | animal hair has a wide scattering pith: a matte rod with two sheens |
| [Strands by size on screen](https://arxiv.org/pdf/2405.10565) | fewer, thicker strands with the same cover, changed smoothly |
| [Separable subsurface scattering](https://graphics.unizar.es/papers/Separable-Subsurface-Scattering.pdf), [skin, real time](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/deon-efficient-skin.pdf) | red light wanders farthest and forgets small bumps |
| [Direct Delta Mush](https://www.ea.com/seed/news/siggraph2019-direct-delta-mush) | bone shares evened along the skin give smooth joints without work per frame |
| [Wrinkles from measured strain](https://escholarship.org/content/qt6rz0j7q2/qt6rz0j7q2.pdf?t=rbsi5r) | folds driven by how much the skin is pressed, not by a drawn map |
| [Hecker and others 2008](https://www.cse.chalmers.se/edu/year/2011/course/TDA361/Advanced%20Computer%20Graphics/027-hecker%20copy.pdf) | motion stated in terms of what a part does, then fitted to any body |
| [Wampler and Popovic 2009](https://grail.cs.washington.edu/projects/animal-morphology/s2009/) | gait and form belong together; it works for five legs too |
| [Ginelli and others 2015](https://ui.adsabs.harvard.edu/abs/2015PNAS..11212729G) | grazing flocks spread slowly and pack suddenly, by copying |
| [Vigilance by imitation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3078120) | a lifted head lifts others; more eyes, more time to eat |
| [Banks and others 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4643806) | level pupils for the hunted, upright slits for low animals that lie in wait |
| [Howland and others 2004, as reported](https://news.cornell.edu/node/281291) | eyes grow with bodies, but more slowly |
| [Breathing against mass](https://pdodds.w3.uvm.edu/files/papers/others/1966/stahl1966a.pdf), [new fit](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12400827/) | breaths fall as about M^-.26 (-.30 in a later fit) |
| [Army ant bivouacs](https://arxiv.org/abs/2110.09017v1), [fire ant links](https://hu.gatech.edu/Publications/Hu14-ct-scan.pdf) | hundreds of bodies can hold a shape; one ant bears some eight times its weight |
| [Division of labour in a colony animal](https://pmc.ncbi.nlm.nih.gov/articles/PMC4569723) | bodies of one colony do different jobs by where they sit |
| [Masquerade](https://pmc.ncbi.nlm.nih.gov/articles/PMC3081003) | a mimic is seen and taken for something dull; that is not the same as being hidden |

**Patent met, claims not read:** US 9659404, normalised diffusion profiles for skin. We do not use that profile. We only blend the slope of the skin by colour. A lawyer should look before release.

## 3. The record

`life-core/form.ts`. The older `beast` numbers stay as they were for those who read them.

| Part | Numbers |
|---|---|
| `core` | alike all round or two-sided; girth at six places; depth, arch, slope, hump, bands, sag |
| `reach[]` | how many round the body, rows, first and last place, length, width, taper, pieces, splay, bend; **what it does**: `load`, `web`, `grip`, `head`; toes, pad, claw, flesh |
| `face` | snout, jaw, beak, lip, eyes (number, size, stalk, pupil), ears, horns, feelers, frill, breathing slits |
| `hide` | scale size, how scaled, plated, creased, loose; hair; gloss, wet; four pigment numbers and the thickness of the fine layers; marks, socks, saddle, mask |
| `ways` | leaping, rolling, gas, wings, sitting as a plant, herding |
| `back`, `shell` | sail, spines or fronds; plates, ridges, spikes |

- `form(home, seed)` draws it. `bear()` bends it to its world: leg width by load and pull, wing area by air, gas by weight, neck by the way to its food, eye by size, haunches by the room between legs. `drift()` makes kin. `person()` makes one animal by age and sex.
- **To add a trait:** a number here, used where the body is made. Never ask for a name.

| World asks | Law | Label |
|---|---|---|
| leg width | equal bending stress, r ~ (m g L)^(1/3) | PRIOR |
| walk | stride 2.3 h Fr^.3, capped by what the leg can reach | PRIOR, DERIVED |
| time on the ground | .76 at a creep to .36 at a run | form SEARCH, numbers PRIOR |
| wing beat | 1.08 m^1/3 g^1/2 b^-1 A^-1/4 rho^-1/3 | SEARCH |
| breaths a minute | 53.5 M^-.26 | SEARCH, constant PRIOR |
| eye | size^-.38 of its share of the head | OURS after SEARCH |
| wheel | turns by way gone over its radius | DERIVED |

## 4. How a body is made and moved

| Module | What it does |
|---|---|
| `bones.ts` | one function, `stand()`, for rest and for every moment. A limb closes the gap to its foot with one factor on all its joints, for any number of pieces |
| `flesh.ts` | spindles for bone ends, muscle, fat and skull, melted into each other limb by limb, so two legs never run together |
| `body.ts` | the skin as triangles; bone shares evened along it; plates, bands, folds; then horns, claws, lids, eyes, webs, sails, fronds, threads |
| `paint.ts` | pigments and marks. The marks are two substances that feed and spread on the skin's own points, so there is no seam |
| `carry.ts` | takes the skin to a pose; muscle thickens as it shortens; the chest breathes; pressed skin folds; hair is laid on |
| `move.ts` | footfalls, trunk, late tail and neck, leaps, wheels, wing beats |
| `mind.ts` | herds: eat, step on, watch, copy, keep the young close, flee |
| `draw/src/beast.rs` | skin, eye and hair for the tracer |

- **Causes of colour.** Paler below against light from above; marks for cover; signals on face, throat and frill where kin look; mud at the feet; wear on plates; healed skin over scars.
- **Eyes.** A wet cornea bends the view onto an iris that lies deeper. The lid is a fold of skin of its own.
- **No loops.** Looks, breaths and shifts of weight come from the seed and the number of a time slot. Any moment can be asked for directly (test).
- **One new operator for colonies.** Places on the moving skin of a large form are held by small bodies. The large form is never drawn.

## 5. The animals shown

Each is found by asking the seeds of a world for what its place needs. The first twelve that qualify are on the candidate sheets; one was then **picked by eye**. That is a choice by taste, not a measure.

| Case | World | Idea and cause |
|---|---|---|
| grazers | sel, cold steppe | many short steps spare thin turf; the herd spreads, the young stay by their mothers |
| ringer | holm, great forest | no front, so it never turns round between roots |
| browsers | holm | several necks strip a crown without moving the trunk |
| leapers | lyre, dry gorges | sinew gives back most of a landing, so far water is near |
| rollers | pane, glass desert | noon ground burns: it folds its feet away and lets the slope carry it |
| giant | holm | pillars for legs; small ring walkers live on its back |
| hider | holm | fronds are flaps of skin; it lies down among bushes |
| fliers | holm | two pairs of skin wings; thick air, weak pull |
| drifters | rove | hydrogen in a ribbed bag; the dense body hangs below |
| colony | holm | hundreds of bodies hold on to each other and walk as one |
| drink, nest | holm, lyre | some drink while others watch; a clutch and hatchlings |

## 6. Rounds

| Round | Worst faults seen | What was changed |
|---|---|---|
| 1 | all tan; knobbly legs; small deer heads; bags like beach balls | pigments and fine layers; calmer joints; larger, more varied faces; a slung body under the bag |
| 2 | eyes torn out of their sockets; scales smeared over the chest; marks not visible | lids as their own fine skin; stretch counted inside each cell; marks set by their share of the skin |
| 3 | legs in long rows grown together; tails sticking out of wheels; stalk eyes in the air; the mimic standing up | haunches no wider than their spacing; necks and tails coil inside; stalks join the skull; mimics lie down |
| 4 | leapers like clay; threads broken into beads; the colony a herd of shrimps; draped hills | haunch set deep in the hip; threads as tubes; bodies cling in the shape of one walker; broad hills |
| 5 | toy eyes on large beasts; clotted coat; square wing tips; straight-edged frills | eye size by body size; looser locks; tapering wing bones; rounded lobes |

ROUND6

## 7. Counts at 3024 x 1890

COST

Notes on the counts:
- **Per pixel** (READ from `beast.rs`, near form): three asks of the relief, one for the height and two for its slope. Each ask is up to six cell searches of 27 cells and about eight noise reads. That is some 480 cells and 25 noise reads a pixel. **Too much for the engine.** Bake the relief into a tile for each kind (height, tone, seam) and read it twice; keep the live form for portraits only.
- **Per frame, near animal:** each point is carried by four bones and then compared with about six neighbours for folds. With 260 000 points that is about 1.6 M neighbour reads. Bake the folds for a dozen moments of the stride.
- **Making a skin** takes 5 to 40 s on one core today, most of it in the marks and the bone shares. It is done once per kind and kept.
- **One knob.** Cell size and strands follow length on screen. **The change between levels is a switch, not a blend, and no clip shows it.** The brief asks for no pop; that is not yet met.

## 8. What works, what does not

WORKS

## 9. What the engine must build

| # | Piece | Exists | Missing | Inputs | Memory | Needed at | Cheapest | Better |
|---|---|---|---|---|---|---|---|---|
| 1 | Skinned mesh pass with bone matrices | `Hull` is laid out for it | the pass | hull, up to 100 bones | 5 to 18 MB a near kind, shared by its herd | under 200 m | four bones, linear | dual quaternions, as here |
| 2 | Skin material | `beast.rs` | a tile baked from it; its place in the shared material record | aux bytes at each point | 4 MB a kind | over 60 px | tile only | tile and live relief near |
| 3 | Eye | `beast.rs` | port | iris numbers | none | over 6 px an eye | dark ball with a glint | as here |
| 4 | Hair | `coat()` | shells or cards; strands near | aux length and direction | see section 7 | over 70 px | tinted skin and fringe | strands with levels |
| 5 | Footfalls | `plan()`, `footAt()` | ground asked at the finest height in memory | track, ground | 32 bytes a step | over 30 px | walk in place by speed | as here |
| 6 | Herds | `flock()` | placing from food, water and climate maps; reaction to the camera | seed, maps | 24 bytes a member and second | all | still groups | as here, in a worker |
| 7 | Levels that blend | cell by size | fade over a range of sizes; a gain for each kind | - | - | all | dither over a second | matched means |
| 8 | Prints, nests | `marks.ts` | fields in `ground-history` that press the ground in | steps | pages | under 50 m | decals | real relief |
| 9 | Thin skin lit from behind | tracer | transmission in the light pass | thickness | none | over 100 px | one-sided wrap | shadow map depth |

**Order:** 1, 2, 5, 3, 6, 7, 4, 9, 8.

**Joining:** in shared files this job changed only `living-ground/kit.ts` (a tail in the scene file) and `draw/src/scene.rs` and `main.rs` (skins, hair and a file `beast.rs`). `same.ts` gives the same bytes as the tracer of `cloud/alien-lands` on three plain views. `earth-animals` has its own hair rods in its copy of the tracer; the form here follows it and one of the two should go.
