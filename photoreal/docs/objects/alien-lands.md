# Alien lands

Imagined land and life for habitable planets. Code: `photoreal/tools/objects/alien-lands/` (places, islands, worlds) and `photoreal/tools/objects/life-core/` (the shared generator of plants and animals). Both extend `living-ground`; the tracer is its `draw/`. Pictures and clips: branch `cloud/alien-lands-images`.

**Labels.** READ: the page or paper text was read. SEARCH: only a search summary was seen. COUNTED: by our own code. DERIVED: arithmetic here. PRIOR: memory. OURS: our choice. INVENTED: no measurement can exist.

## 1. In short

1. **Two numbers of the planet record** switch it on: `imaginedLife` and `imaginedLand`. Both are off by default. One function asks each question: `grows()` and `lifts()` in `world.ts`.
2. **With both off nothing changes.** A test builds a planet with the switches off, without them, and with them on where nothing can act: the scene files are the same byte for byte. Five scenes of `living-ground` (an oak leaf, a saguaro, the ground plants, savanna, meadow) also give the same bytes as the code from before this job (COUNTED).
3. **Floating land has one invented cause**: rock over certain ore belts is pinned to the planet's magnetic field, as a superconductor is. Height, largest size, crowding, tilt and drift all follow from it by ordinary mechanics.
4. **Life is grown from a plan of numbers** (`life-core`). Same seed, same life. A new seed gives a plant or animal nobody here has seen. Animals that fall over, cannot feed or cut through themselves are thrown out by measure, not by taste.
5. **Living light is stored by wavelength in photons** and is dim: 0.005 to 0.045 cd/m2. It lights ground, leaves and fog through real lamps.
6. **Nothing has run on a graphics card.** The pictures come from our path tracer and show what the engine should look like. Section 9 gives counts, not times.

## 2. The two switches

| | `imaginedLife` | `imaginedLand` |
|---|---|---|
| Default | off | off |
| Acts when | on, and `unfit(world)` gives no reason against | on, and the planet has a magnetic field |
| Gives | plants, fungi, animals, living light | floating pieces |
| Seed | the planet's | the planet's |

`unfit()` answers with the reason: no air; the solvent frozen or boiled away at that pressure; hotter than 122 C; no liquid at the ground; under 5 W/m2 of light. Solvents are water, ammonia and methane, with freezing point, boiling point and heat of vaporisation (PRIOR), and the boiling point moves with pressure by the Clausius-Clapeyron law.

The names are those that `cloud/alien-seas` proposed (`imagined_life`, `imagined_land` in its Rust `World`). **To join:** move both switches and the fields `field`, `solvent`, `air` into the one body record of `planet-architecture.md` 2.6.

## 3. Research

The network refused most paper sites, so most entries are search summaries.

| Source | Used for | Label |
|---|---|---|
| [Kiang and others 2007, II](https://arxiv.org/abs/astro-ph/0701391) | photon supply under F, G, K, M stars; dark leaves under red dwarfs | SEARCH |
| [Gale and Wandel 2017](https://arxiv.org/pdf/1510.03484) | steady light on a locked planet lets plants settle where the light suits them | SEARCH |
| [Habitability of planets of M stars](https://arxiv.org/pdf/1610.05765) | how far the red edge might move; that it is uncertain | SEARCH |
| [Koch and others 2004](https://link.springer.com/article/10.1038/nature02417) | 122 to 130 m limit on Earth, from lifting water against gravity | SEARCH |
| [Tree scaling and Euler buckling](https://pmc.ncbi.nlm.nih.gov/articles/PMC524850) | height for a width goes as (E / rho g)^(1/3) d^(2/3) | SEARCH |
| [Crook, Ennos and others on buttresses](https://pmc.ncbi.nlm.nih.gov/articles/PMC2634430) | planks work in tension, larger on the side away from the lean | SEARCH |
| [Rowe and Speck on climbers](https://pmc.ncbi.nlm.nih.gov/articles/PMC2685309) | young shoots stiff, old lianas limp: a stiff length, then a rope | SEARCH |
| [Heavy elastica between supports](https://arxiv.org/pdf/2506.11875) | outside a thin layer at the hold, a slung stem is a catenary | SEARCH |
| [Runions and others 2007](https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf) | growth of crowns, in `living-ground` | SEARCH |
| [Oliveira and others 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382382) | fungi glow by the clock, more at night | SEARCH |
| [Fungal oxyluciferin and spectra](https://pmc.ncbi.nlm.nih.gov/articles/PMC5406138) | all known glowing fungi peak at 520 to 530 nm | SEARCH |
| [Latz laboratory, dinoflagellates](https://latzlab.ucsd.edu/?p=1149) | blue flash near 475 nm on touch, by rate of strain | SEARCH |
| [Jacquemoud and Baret 1990](https://www.ipgp.fr/~jacquemoud/publications/jacquemoud1990.pdf) | light through a leaf from its pigments | SEARCH |
| [Chen, Ciarletta and Dai 2021](https://link.aps.org/doi/10.1103/PhysRevE.103.022412) | cap shape as growth of a bent sheet: our `lift` and `turn` | SEARCH |
| [Iapichino and others 2019](https://arxiv.org/pdf/1904.08127) | gill spacing set by how far a spore is thrown | SEARCH |
| [Fischer and Money](https://www.davidmoore.org.uk/Assets/Printed_documents/my_reprints/1996_Moore_inside_developing_mushroom.pdf) and Moore | gills of several lengths fill the ring; up to 20 times the area | SEARCH |
| [Turbulent jets, breakup](https://arxiv.org/pdf/2411.05426) | length to breakup grows with speed | SEARCH |
| [Villermaux and Bossa 2009](https://www.nature.com/articles/nphys1340) | drops over 6 mm burst in air | SEARCH |
| [Raindrops in other atmospheres](https://arxiv.org/pdf/2102.09570) | drop size and fall speed by pull and air | SEARCH |
| `cloud/rivers-lakes`, `Drop` | water followed by the moment it left the lip; sheet parts near 6 q^0.32 m | READ |
| [Brandt 1990, rigid levitation](https://ntrs.nasa.gov/api/citations/19920012392/downloads/19920012392.pdf) | a pinned superconductor hangs still, stable in every direction and tilt | SEARCH |
| [Peytavie and others 2009, Arches](https://perso.liris.cnrs.fr/egalin/Articles/2009-arches.pdf); [Paris and others 2020](https://hal.archives-ouvertes.fr/hal-02926218v2/file/2020-rocks-author.pdf) | overhangs need a solid, not a height map; rock as blocks | SEARCH |
| [Wrenninge and others, Oz](https://fpsunflower.github.io/ckulla/data/oz_volumes.pdf) | several weaker, softer orders of scattering stand for the rest in fog | SEARCH |
| [Bitterli and others 2020](https://cs.dartmouth.edu/~wjarosz/publications/bitterli20spatiotemporal.html) | thousands of lamps by resampling; reported 3.4 million emitters under 50 ms | SEARCH |
| [Van Muijden 2017](https://www.guerrilla-games.com/media/News/Files/GDC2017_VanMuijden_GPUBasedProceduralPlacementInHorizonZeroDawn.pdf) | placing 100 000 plants by rule on the card, about 0.25 ms | SEARCH |
| [Hecker and others 2008](https://www.chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies) | gait from the number and length of legs | SEARCH |
| [Sims 1994](https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/sims.pdf) | bodies as instructions that can be reused | SEARCH |
| [Alexander; Donelan and Kram 1997](https://www.sfu.ca/locomotionlab/assets/dynsimwalk1997.pdf) | walking speed by v2 / g h, across size and gravity | SEARCH |
| [Ferwerda and others 1996](https://en-cg-web.coecis.cornell.edu/pubs/1996/FPSG96.pdf) | what the eye does in the dark. Not used: the night pictures are a camera's | SEARCH |
| [A film's jungle, trade press](https://www.cgw.com/Publications/CGW/2009/Volume-32-Issue-12-Dec-2009-/CG-In-Another-World.aspx) | plants grown by rule, up to a million faces; volumes for depth. Method only; no form was taken | SEARCH |

**What was not found:** a measured brightness for glowing fungi in absolute units. Ours is OURS.

## 4. Floating land

**The one invention.** Rock over certain ore belts keeps a grip on the planet's magnetic field at ordinary warmth, as a superconductor does when cold. Such a body hangs still and springs back when pushed, whichever way (Brandt; SEARCH). No known rock does this. Everything after this line is ordinary mechanics (DERIVED), with the numbers in `LAW` (OURS).

| Question | Rule | On `holm` (g 6.4, field 9 Earths) |
|---|---|---|
| How high | lift `M dB/dz` with `B = B0 exp(-z / L)` meets weight at `z = L ln(M B0 / (rho g L))`, counted from the ground that holds the ore | 300 to 1 180 m over 18 km square (COUNTED) |
| How thick at most | the foot is pulled harder than the top; stress `rho g t2 / (2 L)` must stay under the strength of cracked rock | 686 m |
| How many of each size | broken-rock law, thinned for small ones | 63 pieces over 18 km square, 1.26 km wide down to 21 m (COUNTED) |
| Where | along ore belts; splinters hang near the piece they broke from, at its height | belts cover a ninth of the land (COUNTED) |
| Tilt | lever arm of an uneven load over `L`, and a common lean along the strike | half under 4 degrees, nine in ten under 12, the largest 33 (COUNTED) |
| Drift | spring `sqrt(g / L)`; wind against the mass | beat of 77 s; a 10 m/s wind moves the largest by 7 mm, a 10 m block by .9 m |
| Water | rain on its top and fog combed out by its trees | .10 m3/s in dry weather, 3.3 m3/s after a storm, for the largest (DERIVED) |

Without the switch, without a field, or under a field as weak as Earth's, nothing floats (tests).

**The rock is a solid, not a height map** (`body()`): a worn top, a rim, and hanging wedges between the joints that opened when it broke away. Two sets of upright joints and the beds cut it into blocks of four sizes; each block has kept its place, stepped out or fallen. That alone gives flat faces, square corners, ledges and overhangs. The first version used smooth noise and looked like coral.

**Its skin** (`rock()` in `more.rs`) is asked at the point in space, never in plan, so walls cannot stretch: beds of uneven thickness, joints that stop at beds, laminae, a break whose height falls as length^0.8, stains down steep faces, moss where it faces up, crusts of lichen. Detail finer than a pixel is dropped and its mean kept.

**Hanging things** are ropes: the catenary between two holds, and a free strand with a stiff length at its hold that then hangs. A strand swings in the modes of a hanging chain. Roots thin fast, fork three times and end in hair.

**Falls** follow `Drop` of `cloud/rivers-lakes`: every piece is followed by the moment it left the lip. This job carries it on past the sheet. Clots fall with drag toward 24 m/s, drops break and slow to 5 m/s, the share that is mist grows as `1 - exp(-(h / 24 l)^1.6)` with `l` the breakup length (OURS), and wind takes the mist. Loss of light is `3 x water share / drop width`, so a fall is white where drops are fine and thin where water is little.

**Cloud** gathers on the windward side and round the waist, where damp air is lifted.

## 5. Life from a plan

The record and its use are in `life-core/README.md`. One operator makes every leaf, blade, cup, fan and cap: a sheet that sweeps round its stem (`wrap`), leaves it at an angle (`lift`) and turns on its way to the rim (`turn`). One skeleton with blended flesh makes every animal.

| World asks | Law | Label |
|---|---|---|
| stem width | buckling, `H ~ (E / rho g)^(1/3) d^(2/3)`, at a quarter of the limit | SEARCH, numbers PRIOR |
| leg width | same bending stress, `r ~ (m g L)^(1/3)` | PRIOR |
| wing area | `2 m g / (rho v2)` at the glide speed of that mass | DERIVED |
| gas bag | hydrogen that carries the mass in this air | DERIVED |
| walk | speed from `v2 / g h = .16`, stride `2.3 h Fr^.3`; feet on the ground do not slide (test) | SEARCH, PRIOR |
| pigments | near black under a red dwarf, pale and screened under a hot star | SEARCH |
| height of trees in thick air | falls as `(g air)^-.55` | OURS |

**Coats** grow by two substances that feed and spread (Gray-Scott) on a map round the body. The band where spots, mazes and nets live was found by a scan of 42 pairs of numbers. Colours are three pigments: melanin, warm pigment and pale tissue, with fine layers that send back blue.

**Thrown out by measure** (`score()`): falls over, cannot reach the ground to feed, legs cut through each other while walking, or no clear outline on 64 cells. Of seeds 1 to 51, 3 were thrown out (6 %): two for legs that cut through each other, one that could not reach the ground (COUNTED). The sheet shows the 48 that stayed, in seed order; no plant was thrown out.

**Great caps** are calm: a wide sheet has to carry itself, so waves, lobes and splits that stand in a thumb-sized cap shrink with size (OURS). **Spores** leave ripe caps as a plume that drifts level, widens and thins by its cross-section, because a spore sinks only millimetres a second (PRIOR).

**Trees** are kinds that `invent.ts` of `plant-kinds` makes from climate and star. This job adds one giant for wet worlds with weak pull: 118 m on `holm`, with plank roots, gardens on its limbs and lianas between trunks.

## 6. Living light

Stored as photons per square metre, second and steradian, with a peak and a width, and turned to the band when drawn.

| Lamp | Peak, nm | Brightness, cd/m2 (COUNTED) |
|---|---|---|
| fungus | 526 | .027 |
| moss | 497 | .005 |
| vein | 478 | .006 |
| lure | 562 | .045 |
| ember | 598 | .020 |

A full moon on a white card gives about .08 cd/m2, so these are far below moonlit snow. They are some hundred times brighter than real foxfire (OURS). **The night pictures are what a camera with a long exposure records, not what an eye sees.**

- *Two forms of one light.* The eye sees the glowing skin; everything else is lit by a lamp that stands for that skin, so no light is counted twice.
- *Many lamps.* Each point tries up to 25 lamps, most from the cells about it, and keeps one by its true share of light.
- *It answers.* `rest` is the share that always shines. A touch (place, reach, strength) adds to it, rises in a tenth of a second and fades in under two. An animal's footsteps are a list of touches.
- *It keeps hours*: `nightly()`.

## 7. Worlds of our own

| World | Idea | Cause |
|---|---|---|
| `holm` | floating mountains, great forest, fungus wood | strong field, iron belts, weak pull, damp air |
| `sel` | crystal steppe | hot star, cold dry ground, water full of silica: grasses let it harden round them as a pane against frost; the spars outlast the plant |
| `vesper` | forest of one long evening | one face to a red dwarf: the star never moves, so leaves face one way and are nearly black |
| `lyre` | wind-harp canyons | thick air forced through gorges bores soft rock; plants string cords across to catch what drifts by. A cord sings at `.2 U / d`: 25 to 137 Hz here |
| `rove` | wandering reed mats | food lies in patches on a shallow lake bed; mats float, sail and let down roots |
| `pane` | glass desert with shade-plants | an old impact melted the sand; at noon bare glass kills, so each plant is first a roof, with its young beneath it |
| `keel` | the forest that let go | twice the pull keeps the ground low; three times the air lifts gas bags on cords |
| `umbra` | meadow of the daily eclipse | a moon facing its giant: at noon the star goes behind it for two hours, and flowers open then |

## 8. What was added to the shared system

| Place | Added | When absent |
|---|---|---|
| `living-ground/kit.ts` | materials that give off light; lamps; fog; a frame for things that stand on a floating piece | the scene file has no tail |
| `living-ground/draw/src/more.rs` | lamps by resampling, marched fog and falls, rock in space, melt glass, soft tissue, night sky with stars and other bodies | never called |
| `living-ground/draw/src/main.rs` | several pictures from one scene; clear crystal | - |
| `living-ground/store.ts` | grown trees, skins and far cells kept on disk | off unless a folder is named |
| `living-ground/place.ts` | smallest tree worth setting out; skip ground out of view; one library for many calls; store bounded by content | as before |
| `planet-surfaces/render.ts` | other plant spectra for a planet from orbit | the usual spectra |

This branch holds `living-ground` and `plant-kinds` merged. Two late fixes of `living-ground` that `plant-kinds` lacked were kept.

**For the engine.** Following `planet-architecture.md`:
- *A floating piece is a hard surface with sides.* The solid pass marches a height field and cannot hold it. Smallest addition: the raster pass that `living-ground` already asks for plants also takes rock meshes, made on the CPU from `body()` and kept as pages. Far pieces share 24 shapes.
- *Falls and cloud* are primitives of the present march.
- *Living light* needs what alien-seas also asked for: a field of small lights in cells beside the `LightList`, read by `light_at`.
- *Life* is instances in the row "Plants, scatter". Near animals need a pose each frame; far ones are still shapes.

## 9. Detail and cost

**One knob**, `err`: the error allowed on screen in pixels. Rock cells, plant levels, how far plants are set out, animal levels, strands and lamps all follow from size on screen. No rule names a distance in metres, except the tree levels of `living-ground`, which this job uses as they are.

| Size on screen | Rock | Plants of `life-core` | Animals | Lamps |
|---|---|---|---|---|
| very near | cell to 12 cm | level -1: 220 x 44 faces a cap | body in 105 cells | each organ |
| near | cell of 1.5 pixels | 0: whole | 48 | nine a plant |
| middle | same | 1: a tenth of the faces | 22 | one a plant |
| far | under 40 pixels: 24 shared shapes | 2: few faces, to 2 pixels | 11, no eyes or crest | one for 4 to 12 plants, light added up |
| from orbit | too small to see | mean colour of the crown from the same pigments | - | - |

Counted by `cost.ts` at 3024 x 1890. "In view" is a cone round the frame, with nothing removed for being hidden.

| View | `err` | Objects in view | Triangles, M | Leaf-cell boxes | Shapes | Shape memory, MB | Lamps | Fog bodies | Fog steps a pixel, at most |
|---|---|---|---|---|---|---|---|---|---|
| dawn | 1 | 28034 | 23.35 | 27915 | 124 | 120.3 | 0 | 118 | 106.9 |
| falls | 1 | 12938 | 4.1 | 12017 | 85 | 84.3 | 0 | 50 | 94.2 |
| fungus | 1 | 11717 | 15.9 | 0 | 107 | 47.2 | 0 | 88 | 225.8 |
| patch | 1 | 169 | 5.86 | 0 | 48 | 28.9 | 94 | 0 | 0 |
| world-sel | 1 | 7419 | 2.56 | 0 | 76 | 10.1 | 0 | 0 | 0 |
| world-rove | 1 | 8268 | 42.39 | 0 | 46 | 16.5 | 0 | 0 | 0 |
| world-pane | 1 | 1012 | 9.93 | 0 | 80 | 57.9 | 0 | 0 | 0 |
| world-keel | 1 | 11367 | 66.61 | 824 | 506 | 98.6 | 0 | 0 | 0 |
| stand | 1 | 30254 | 41.64 | 24554 | 605 | 212 | 0 | 112 | 243.3 |
| below | 1 | 863 | 21.19 | 33 | 147 | 44.6 | 0 | 23 | 51.8 |
| dawn | 2 | 25520 | 21.49 | 25478 | 90 | 93.9 | 0 | 118 | 106.9 |
COST_MORE

- *Reads.* The skin of rock, soft tissue and glass is worked out in space and reads no texture. A mapped bark reads one 512 x 512 skin.
- *Lamps.* Up to 25 are weighed for each point lit; one gets a shadow ray.
- *Fog* is the dearest part. A pixel that looks along several bodies at once takes the steps of them all; the marcher stops at 220. At half height and width, with reuse over time, the count falls by four or more (DERIVED).
- *Triangles* are far above what a frame should hold. Hiding what is behind rock and trees, and levels by pages, are needed before this runs live.
- *The knob* does little for the dawn view (23.4 to 21.5 M triangles at `err` 2), because the tree levels of `living-ground` still go by distance. That is a fault against the rule of one knob.

## 10. Rounds

| Round | Worst faults | Cause that was changed |
|---|---|---|
| 1 | island like coral; falls in scraps; small pieces like evenly spread birds; clouds like pancakes; animals all one tan maze; fat clay plants | rock cut by joints and beds, not by noise; falls followed by birth time with drag; splinters hang beside the piece they broke from; softer edges of cloud; posture, pigments and marking added to the record; stems as thin as the weight allows |
| 2 | camera under ground; checks in the falls; caps with facets and no skin; glow like neon; heavy world with tall trees; canyon like clay | heights counted from the ore below; noise turned a different way for each size; soft tissue with fibres, scales and bruises; fewer, joined lamps and a darker exposure; wind load of thick air; canyon in joints |
| 3 | one lonely mountain at dawn; forest hiding the view from the rim; drifters like potatoes; mats like one hedge; stray shelf over the lens | hilltops searched for six pieces in frame; a gap where the rim slipped; bags as thin ribbed film; higher eye and wider water; a log without shelves |
| 4 | glow flat and burnt out; plank tips in the air; fungus wood of crumpled cloth; eclipse meadow inside a wood, with neither flowers nor giant in sight | glow uneven by age and thread, less where skin turns away; the foot of a giant set by the lowest ground under its planks; great caps calmer, because a wide sheet cannot carry small waves; trees kept out of the meadow; spores under ripe caps |

| 5 | under-side with neither trees nor vines; gliders too near and like planks; gas bags like loaves; far trees as smoke; a sun seen through boxes; moss as floating plates | a smaller piece, where a tree is a fair share of it; curtains of vines; gliders at 200 m, wings on rays; bags as clear film; leaves kept to 235 m in two worlds; moss laid along the log |

Round 5 was drawn at full size, and the pictures with faults were drawn again. Small sheets of every round are on the images branch.

## 11. What we must build

Order is by picture gained for work spent. Memory and counts are at 3024 x 1890.

| # | Piece | Exists | Missing | Inputs | Memory | Distances | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| 1 | The two switches in the body record | `world.ts`, tests | the fields in the engine's body record and settings page | planet seed, field, air, solvent, star | under 1 KB a planet | all | body record | flags only / with the reason shown to the player |
| 2 | Raster pass for grown meshes | asked for by `living-ground` | the pass itself, in the depth of the march | mesh pages, instances | see section 9 | leaf to 3 km | - | opaque, one shadow map / light through leaves |
| 3 | Floating rock as pages | `body()`, `bake.ts` | cutting it into pages by error; streaming; the shader form of `rock()` | piece seed, belt | near piece 5 to 40 MB, 24 far shapes shared | from 40 pixels up | 2 | one mesh a piece / pages by error |
| 4 | Shadow and sky shade of a piece on the land | tracer only | a height interval (foot, top) in the shadow march | list of pieces | 64 bytes a piece | all | 1 | an ellipsoid / the interval map |
| 5 | Plants of the plan on the card | `life-core`, `sow.ts` | placing on the card, by the same hash | plan, ground, light | shapes shared by kind | to 2 pixels, then colour | 2 | placed on the CPU by cells / on the card |
| 6 | Falls and cloud as march primitives | `more.rs` | port to the shader | lip, flow, air, wind | 64 bytes each | all | march | a still fall / drops by birth time |
| 7 | Lamps by resampling | `more.rs`, one frame, no history | reuse over time and neighbours | lamps in cells | 32 bytes a lamp | near lamps, then joined | alien-seas asks for the same | 16 nearest / resampling with reuse |
| 8 | Animals | `beast.ts`, gait, `herd.ts` | bones on the card, a mind, sound | plan, ground, time | 1 to 4 MB a near kind | to 2 pixels | 2, 5 | still shapes swapped / skinned with feet on the ground |
| 9 | Colour from orbit | `orbit.ts` | the same spectra in the live planet shader | star, plant pigments | none | orbit | body record | mean colour / with season and hour |

**Cheapest version that still reads as the place:** 1, 2, 3 with one mesh a piece, 6 with still falls. Glow, animals and plans on the card can follow in any order.


## 12. What still gives each picture away

| Picture | Tell |
|---|---|
| dawn, both | trees over 140 m are soft clouds of cells; cloud by the rock is cotton with no fine edge; far hills lack single trees |
| below | open joints are black slits with straight sides; some vine leaves seem to hang without a stem; the grey rock is one stone everywhere |
| below-wall | small square holes where thin blocks met; hardly a plant for scale |
| stand | plants of one family repeat a shape; the turf ends in bare patches with no roots or litter |
| falls | the top of the fall is grain, not water; it has no wet rock beside it |
| floor by day | bare soil is too smooth and too clean of leaves; one slung stem ends in the air by the trunk |
| floor by night | the glow is one pure green, and the brightest gills are nearly flat; real skin would vary more |
| fungus wood | stems have broad soft mottling and no fine skin; gills stop in a saw edge at the rim |
| hand-sized patch | caps are lumpy like clay; moss is one repeated frond |
| `sel` | all crystals have the same six sides and clean edges; few are broken |
| `vesper` | leaves of the fan plants fold in straight facets |
| `lyre` | cords are smooth wires at a distance; the floor has little fallen rock |
| `rove` | the edge of a mat is a row of steps; bags are all of one build |
| `pane` | plates of glass are too even in size; sand lacks ripples |
| `keel` | stumps are all of one kind and stand too evenly; bags have no wear |
| `umbra` | the ring is even all round, with no cloud bands in it; flower lamps are too weak to matter |
| animals | bodies are lumpy, with no hair, wrinkle at the joint or weight in the foot; heads are small and alike |
| from orbit | some lakes near the glint show as flat grey patches; forest and sea are close in tone; `vesper` has the cloud bands of a turning planet, not the one great cloud of a locked one |

**Bands.** The forest floor is drawn in visible light, near infrared and thermal infrared. In near infrared leaves are bright and bark dark, as they should be. The thermal picture has one air temperature and a guess of heating by sun; it is a sketch.

## 13. Weakest points

1. No part of this has run in the engine or on a graphics card.
2. Tree levels still change by distance, not by the knob.
3. Falls and fog are too dear as marched here.
4. Animals are plausible from far and weak within ten metres.
5. Most sources were seen as search summaries only. The numbers for growth, wind load and brightness of glow are ours.
6. Weather on the islands is a balance of water, not a flow of air: cloud is placed by rule.
