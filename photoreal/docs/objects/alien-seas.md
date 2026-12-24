# Alien seas

Water worlds with imagined life, from sunlit shallows to the dark. Code: `photoreal/tools/objects/planet-ocean/src/alien/` (CPU reference, Rust, no outside crates). Pictures and clips: branch `cloud/alien-seas-2-images` (first pass: `cloud/alien-seas-images`).

**Labels.** READ (page or paper text) · SUMMARY (only a search summary of the source was seen: the network here opens no paper sites) · COUNTED (by the program) · DERIVED (arithmetic) · PRIOR (memory) · OURS (chosen by eye).

---

## 1. In short

1. **Two numbers of the planet record switch it on**, `imagined_life` and `imagined_land`. Both are off by default. Nothing else asks whether a world is alien.
2. **Life also needs a fit world**: a liquid between its freezing and boiling points, warmth in which chemistry runs, and light or heat from below. A dry or boiling world with the switch on grows nothing.
3. **With both off every place is bit for bit what it was.** Tests, and `same.sh` against the older program.
4. **Second pass: no sea owns a list of animals.** A place is turned into 14 numbers (section 5). The shared generator `life-core` draws founding plans that suit them, branches kin, and lets a food web decide who is there, how many, and in what groups.
5. **One grower makes every animal** from its record: flesh as lofts that melt together (the code of the job earth-animals), a skin with mouth, slits, plates and folds, then fins, paddles, arms, gills, eyes and lamps.
6. **Nobody slides.** A stroke is counted from the way swum. Schools, hunts and the daily climb are closed forms of time, or run again from noon; any frame can be asked for alone.
7. **Reefs are grown, not drawn**: layer on layer by light and food in a small box. Domes, tables and fingers are what comes out.
8. **Colours come from causes.** A pigment is a band of absorption; tissue colour follows by Kubelka and Munk. No colour is typed in as RGB. Living light is counted in photons a second.
9. **One knob for detail**: the error allowed on screen, in pixels.
10. **Divers are a size reference of the picture tool** (`--divers`), off by default and no part of a world.

## 2. The two switches

| | `imagined_life` | `imagined_land` |
|---|---|---|
| Default | off | off |
| Acts when | on, and `World::habitable()` agrees | on |
| Gives | what `Make::fill` grows from seed, depth, light, ground | `Form::Hoops`; refused with a reason otherwise |
| Seed | the planet's: the same planet always grows the same life | the same |

`World` (`world.rs`) uses the names of `Rec` in `cloud/planet-climate:.../record.rs` (seed, radius, g, stars, day, locked, p0) and adds what a sea needs: solvent, depth, salt, acidity, ice, heat from below, whether high-pressure ice seals the sea from the rock, moons, plankton. **To join:** move the two switches and these fields into `Rec`, or into `BodyRecord` of `planet-architecture.md` 2.6. The job alien-lands had pushed nothing when this was written, so the names are this job's proposal. **Hook to the reef:** `Dive.life` holds the Earth-like corals of `reef-life`, `Dive.alien` the life of this job; both can stand in one scene.

`habitable()` gives a reason when it says no: no sea, frozen, boiled away, too hot (above 122 C, the highest growth known, PRIOR), no light and no heat from below. The last one matters for deep ocean planets, where ice under high pressure may cut the water off from the rock [1, 2, 3].

## 3. Worlds

| Name | What it is | Used in |
|---|---|---|
| anadyne | all sea, 5.2 km deep, orange star of 4900 K, two moons, 28 g/kg salt | most pictures |
| murex | no free oxygen; light is taken by purple bacteria | purple sea |
| lidded | small, under 1.9 m of ice where the picture is taken, thicker elsewhere | ice roof |
| natron | warm, pH 10, rich in carbonate: springs of hard water build towers | soda sea |
| gaze | one face to a red dwarf; open sea under it | red-dwarf shallows |

Moons raise tides by `3/2 (m/M) (R/d)^3 R` each. For Earth's Moon this gives .54 m, as it should (tested). For anadyne the two moons give some 19 m and 5 m at equilibrium (DERIVED): slow swells of depth in open sea, with no shore to flood.

Depth zones follow light (share left by wavelength), not a table: which pigments pay, whether leaves pay at all, and when own light is the brightest thing in view.

## 4. What is built

| File | What | Exact or approximate |
|---|---|---|
| `world.rs` | planet numbers, switches, fitness, tides, moons' width and month | tides and orbits exact; fitness a rule of thumb |
| `mesh.rs` | sheets, tubes, lathes, balls made for an error; box tree; copies | exact |
| `life.rs` | tissue, jelly, hits, shadows, openness, sun map, living light | shadows exact near a point, stored farther; stored light within 12 % of the full sum (tested) |
| `grow.rs` | stalks, blades, rafts, roots, baskets, combs, fans, shelves, plumed tubes, tufts, domes, curtains, hangers, a diver for size | shapes OURS |
| `../life-core/sea.ts` | conditions, laws of water, founding plans, kin, soundness test, food web | laws marked there; weights OURS |
| `plan.rs` | works out the conditions, asks the generator, reads its record | light, pressure, sight exact from the water's own numbers; food and oxygen PRIOR |
| `body.rs` | grows one body and bends it for a moment | forms OURS |
| `fauna.rs` | who stands where; schools, hunters, the great sifter and its riders | numbers from the web; places by seed |
| `reef.rs`, `stand.rs` | builders and their guests, ice roof, meadow of lamps | growth law from published models, weights OURS |
| `daily.rs` | the climb by night | light level exact; speed measured |
| `afloat.rs` | sails and pads on the surface | forms OURS |
| `swim.rs` | bells and barrel strings; the older fin swimmers and walkers, kept for the walking study | speeds from measured laws, forms OURS |
| `land.rs` | nine sea floors behind the trait `Land` of `dive/floor.rs` | forms OURS, from named causes |
| `brine.rs` | a lake on the floor: mirror, milk, slow waves | mirror exact; milk OURS |
| `globe.rs` | moons, and the planet from orbit laid over `planet-clouds` | moon light checked against the full Moon |
| `seas.rs` | places, what lives where, camera, clips | - |

**Hooks in shared files.** `dive/trace.rs`: `Dive.life`, `Dive.brine`, and calls in `lit` and `water_ray`. `dive/floor.rs`: trait `Land`, field `Place.land`. `dive/scenes.rs`: extra absorbers, milk, moons. `sky.rs`: moons. `planet-water`: the floor of `gamut` went from 1e-12 to 1e-30, because it turned light as dim as living light grey.

### 4.1 Tissue
Reflectance of thick tissue is `R = 1 + x - sqrt(x^2 + 2x)`, with `x` = absorption over scattering, summed over pigment bands. A film lets `0.62 exp(-x d)` through and is lit from both sides, which gives leaves their amber glow against the light.

*Which pigment.* The catcher sits on the short side of the wavelength with most photons left at that depth (`best_light`), with a second in the blue and a third in the red. Plants under other stars are expected to follow the photon peak [4, 5]. It lets the long side pass, so leaves look gold to rust. Under a red dwarf the peak moves to longer waves and little is left to send back. Purple bacteria take 805, 865 and 592 nm, and their carotenoids 505 nm [6]; what they leave is violet and red.

*Jelly* is a skin with a small scattering depth, thicker seen edge-on, so rims are bright and middles clear. Up to 14 films a line of sight.

### 4.2 Living light
`photons()` turns a rate, a peak and a width into light at 1 m by band. Most sea animals peak between 440 and 506 nm [7, 8]; single-cell algae flash 1e9 to 1e11 photons a second [9].

| Source here | Photons a second | Label |
|---|---|---|
| one cell in a wake | up to 8e10 | inside the measured range |
| one lamp of a fin swimmer, at its peak | 2.5e12 | OURS, for an animal of 2.3 m |
| a meadow lamp at the crest of a pulse | about 1e12 to 1e13 | OURS, high: an organ 1 to 8 cm across |

A lamp of 1e12 photons a second gives .3 billionths of sunlight at 1 m (DERIVED), a ten-thousandth of the full Moon's light. **The dark picture is therefore what a low-light camera would record, not what an eye would see**: roughly f/1.4, 1 s, ISO 400 000 (DERIVED, to a factor of two).

It lights its surroundings through a store of cells: sources farther than two cells are summed once a cell, nearer ones one by one, and the share passes smoothly from one to the other.

### 4.3 Movement
- **Stroke from way.** Phase of a stroke = way swum over the way of one stroke: .7 body lengths a beat for a waving body, about one span for wings, and so on (`body::stroke`). A test asks that a beat ends where it began.
- **Drives.** Wave: swing .02 - .0825 u + .1625 u2 along the body, one to one and a half waves. Wings: the tip follows the foot and the blade twists; real rays lie on a line from .4 waves on the fin (flappers) to 1.3 (ripplers) [40]. Rippling fins: 1 to 5 waves. Paddles: each .22 of a beat after the next; krill use about that lag and it gives the most thrust [37]. Jets: squeeze, slow opening, rest [13, 14].
- **Marks stay on the skin.** A body is grown at rest and then bent. Patterns, scars and rays are read at the resting point.
- **School** (`fauna::member`). Each member keeps its own spot in a ragged cloud, wanders round it, and keeps about .85 of its length from others.
- **Hunt.** The hunter swims a figure of eight through the school's middle. All within reach of its line move straight away from it, so a hole opens before it and closes behind: the fountain seen in real schools [38]. A test asks that none is run over and none leaps faster than 9 m/s.
- **Daily climb** (`daily.rs`). Drifting eaters keep to one light level. Its depth is `ln(light above / level) / k`. The layer follows it no faster than 5.5 cm/s; lantern fish were measured at 3 to 4 cm/s [31]. On anadyne it lies at 185 m at noon and at 10 m by night (DERIVED).
- **Sway.** Soft rooted things lean with the swell near the surface and slowly in the current below. One wave runs through a bed. Stalks and fans lean less.

### 4.4 Depth and scale
A black thing is lost to sight at about 4.8 over the beam loss [15]: 40 to 70 m in the clear water here. The giant is placed inside that distance and against the light, a diver between. Fog and outlines do this work in games and films too [16, 17].

## 5. Who lives where: conditions, laws, web

### 5.1 The conditions
Each place hands these to `life-core/sea.ts`. Nothing in the list is a name.

| Condition | From |
|---|---|
| light left, its best wavelength, sight | the water's own absorption and scattering by band; sight = 4.8 over the beam loss [15] |
| depth, height above the floor, pressure | place, gravity, density |
| warmth | the world's surface, falling to cold deep water over some hundreds of metres (PRIOR) |
| oxygen | the world's record; thinner when warm, half used up by 1000 m (PRIOR) |
| lime | acidity and depth |
| food made above, food from springs | plankton pigment and starlight; heat from below |
| shelter, ice roof | kind of place; ice |

### 5.2 The laws

| Law | Effect on a body | Source |
|---|---|---|
| Hunting by sight pays less as light and sight fall | slow lives, weak muscle, wide mouths and jelly in the deep; fast forked tails in the light | [30] |
| Breath limits activity, more so when warm | no quick hunters where oxygen is missing; outer gills | [41] |
| Eyes grow through the dusk and shrink again below it | eye size; blind kinds with feelers | [32] |
| Food sinking past depth z falls as `(z/100)^-.86` | few and small animals in the deep | [34] |
| A tenth is passed on at each rung (3.7 to 12.4 % measured) | few hunters | [33] |
| Eaters outweigh their food by hundreds to thousands | who eats whom | [33] |
| Lime | plates only where it can be laid down and something hunts | PRIOR |
| Three in four open-water animals can glow | lamps, shown only below a ten-thousandth of daylight | [36] |
| Hiding: red or black in blue light, clear or mirrored in open water, patterns in lit thickets | pigments, jelly, silver, dark back and pale belly | [35] |
| Room, stiffness of the water, shelter | which drive pays: wings in the open, ripplers in thickets, paddles in cold water | OURS |

### 5.3 The web
Kin of six founders at many sizes try for a living in three passes. Unsound plans go first: too little or too much blade, parts that cut through each other, no outline, bad trim. Of the first 58 seeds 10 were rejected (COUNTED). Then food goes up the rungs, numbers follow from what one body burns, near twins compete for one trade, and kinds too rare to meet a mate drop out. Hunted kinds school where hunters can see.

Tests: two seas share no kind; a change of one cause changes its own result (light, oxygen, sight, lime); no food, no life; carbon burnt stays under what the food gives; the slope of numbers against mass lies between -.55 and -1.6; hunters stand above their prey.

**What a picture shows is a lucky moment.** Numbers in view are thrown by chance from the web. A picture waits until at least six kinds are about (`--lucky 6`; 0 gives the plain odds). In the dark it waits for kinds that glow, since the rest cannot be seen. `WHO=1` prints the conditions, the kinds and which of them were lucky.

What came out (COUNTED; light is over that above the water, food in gC a square metre a day):

| Sea | Light | Sight, m | Warmth, C | Oxygen | Lime | Food | Who is about in the picture |
|---|---|---|---|---|---|---|---|
| Shallows | .63 | 43 | 21 | .93 | 1.0 | .20 | schools of small wavers and ripplers, a deep-bodied hunter of 1.9 m |
| Stalk forest | .26 | 20 | 21 | .93 | 1.0 | .20 | small schools, paddlers, one waver of 5.8 m |
| Rafts | .59 | 52 | 21 | .93 | 1.0 | .20 | chains of glass barrels, ripplers, wavers to 5 m |
| Open water with the great sifter | .32 | 75 | 20 | .94 | 1.0 | .20 | the sifter of 22 m, winged schools, a pair of hunters |
| Twilight slope | .0028 | 66 | 17 | .98 | 1.0 | .20 | large schools of 4 to 10 cm, long-armed hunters, glassy ripplers |
| Brine lake | 5e-8 | 111 | 5 | .80 | 1.0 | .20 | bells, ripplers to 5 m, lamp-bearing paddlers |
| Vents | 2e-7 | 190 | 3 | .61 | .97 | .20 and springs 3 | crowds: paddlers of 1 m, trailing-armed wavers, banded ripplers |
| Dark meadow | 2e-9 | 111 | 4 | .69 | .98 | .20 | bells, glass bodies with a lure, a rippler of 7.8 m |
| Ice roof | .006 | 54 | -2 | 1.2 | 1.0 | .008 | paddlers, small schools, a slow swimmer of 1.5 m |
| Soda sea | .53 | 42 | 35 | .75 | 1.6 | .70 | feelers-behind swimmers, spotted ripplers, a plated hunter |
| Purple sea | .51 | 27 | 30 | 0 | .04 | .99 | bells and slow ripplers with outer gills, none with plates |
| Red dwarf's shallows | .53 | 42 | 15 | 1.0 | 1.0 | .22 | paddlers and wavers to 3.8 m |


### 5.4 Reefs
`reef.rs` holds a box of 84 x 84 x 58 cells. Each step a layer is laid with thickness `light x sky seen + food x room - cost`, uneven by the skin's own vigour. Food is less where neighbours crowd. This is growth limited by supply, as published for corals [39]; the builders here are no corals, and reefs by microbes and sponges are known from the rocks and from today's sea [42]. Where light is dear a layer is spread sideways, which makes a foot and then a table. Each point keeps when it was laid and whether its skin lives. The skin ends in a pale lip; behind it lie bare layers with yearly bands, a film of turf, holes of borers and old wounds that show older layers. Shells, fans and tufts settle on the bare parts only. Light goes a little way into the living skin, red farthest; in measured coral tissue the pale skeleton below spreads it [43].

### 5.5 Water
Sheets of cloudier water lie at given depths (`strata`). They are .35 to 2.5 m thick; thin layers of 10 cm to 3.5 m have been measured, and thicker cloud near the floor [44]. Slow waves run along them. Light is still absorbed and scattered in eight bands along every line of sight. A lamp within a few metres brings back red; farther away red is lost, as it must be.

### 5.6 Other bands
`--band nir` (700 to 900 nm) and `--band uv` (300 to 400 nm) draw the same world, in stretched false colour. Near infrared dies in a few metres of water: reefs close by still show, the great one is gone, and sails on the surface are white on black. Near ultraviolet carries far in clear water, and haze takes the contrast away. Pigments are bands of absorption and reach into both, but no measured value says what imagined tissue does outside the visible: those tones are OURS.

### 5.7 On the surface
Sails and pads stand on the waves at their own place and gather in lines along the wind. A sail is set 40 degrees to its float, left or right handed, as in *Velella* [45]. Bodies above the water are lit by the star, the sky and the sea, with light through thin sails.

## 6. How others do it, and what is taken

| Source | Method | Taken | Not taken |
|---|---|---|---|
| Abzu, as told in the Godot manual [16] | schools as copies of one still mesh, bent in the vertex shader by a few waves, each with its own phase | the same idea for the live version: 12 stored steps of one beat stand in for the shader here | - |
| Abzu's talk [17] | clear places with their own light, colour and outline | zones as places | painted colour and fog |
| Runions et al. 2007 [18] | branches compete for marked empty space | considered for roots | one recursive rule is enough here and cheaper |
| Sims 1994, and the review of Lai et al. 2021 [19, 20] | bodies from graphs of repeated parts | plates, legs, lobes and barrels as repeated parts with numbers | evolution of bodies: too slow, too wild |

## 7. Detail and cost

**The knob** is `--err`, the error allowed on screen in pixels. A shape is asked for with the error in metres at its place, which sets sides, segments, orders of branching and which small parts are made at all. It is made once for each halving. There is no distance in it (tested).

**Down the sizes:** solid with pores and small parts, solid without them, branches left out below a fifth of the error, then a share of cover in the floor's own colour (`Ground.film`, `other`), then the mean colour of the sea. **Not done:** the last solid step does not yet hand its cover to the floor's share by a fixed law, so a far slope is a little barer than a near one. From orbit the sea has one colour; blooms of `planet-ocean` are not joined to `bloom` of the world.

COUNTED for a picture of 3024 x 1890, with the option `--count --high 1200 --k 1.575`. Nothing hidden is dropped.

| Place | Error, pixels | Shapes kept | Triangles kept | Memory | Copies in view | Triangles in view | Small lights | A line of sight: boxes, triangles tested |
|---|---|---|---|---|---|---|---|---|
| Shallows | .35 | 612 | 4.77 M | 305 MB | 28 471 | 48.4 M | - | 119, 4.1 |
|  | 1 | 600 | 2.29 M | 153 MB | 28 965 | 14.9 M | - | 115, 4.4 |
|  | 2 | 600 | 1.30 M | 90 MB | 29 305 | 9.9 M | - | 112, 4.5 |
| Stalk forest | .35 | 443 | 4.21 M | 278 MB | 1 603 | 18.5 M | - | 352, 10.8 |
|  | 1 | 429 | 1.95 M | 136 MB | 1 603 | 9.6 M | - | 353, 12.2 |
|  | 2 | 429 | 1.23 M | 89 MB | 1 603 | 7.0 M | - | 355, 12.8 |
| Great sifter | .35 | 251 | 1.18 M | 73 MB | 2 987 | 4.6 M | - | 37, 2.1 |
|  | 1 | 246 | 0.36 M | 23 MB | 3 020 | 1.8 M | - | 37, 2.2 |
|  | 2 | 246 | 0.25 M | 16 MB | 3 095 | 1.6 M | - | 37, 2.1 |
| Dark meadow | .35 | 66 | 0.39 M | 24 MB | 3 266 | 0.9 M | 2966 | 32, 0.3 |
|  | 1 | 66 | 0.10 M | 7 MB | 3 265 | 0.6 M | 2966 | 32, 0.3 |
|  | 2 | 66 | 0.04 M | 3 MB | 3 265 | 0.5 M | 2966 | 32, 0.3 |
| Vents | .35 | 178 | 3.46 M | 210 MB | 3 013 | 10.7 M | 170 | 93, 3.1 |
|  | 1 | 179 | 1.20 M | 76 MB | 3 012 | 5.7 M | 170 | 92, 2.9 |
|  | 2 | 179 | 0.65 M | 43 MB | 3 012 | 4.5 M | 170 | 92, 3.0 |
| Twilight slope | .35 | 579 | 5.76 M | 382 MB | 2 442 | 12.7 M | - | 71, 3.3 |
|  | 1 | 595 | 3.10 M | 219 MB | 2 441 | 6.3 M | - | 70, 3.7 |
|  | 2 | 595 | 2.51 M | 180 MB | 2 438 | 4.9 M | - | 69, 3.8 |
| Ice roof | .35 | 604 | 4.45 M | 281 MB | 3 862 | 5.6 M | - | 62, 3.1 |
|  | 1 | 594 | 2.44 M | 157 MB | 3 388 | 2.3 M | - | 57, 3.0 |
|  | 2 | 555 | 1.14 M | 76 MB | 3 296 | 1.5 M | - | 53, 2.6 |
| Soda sea | .35 | 370 | 2.26 M | 136 MB | 2 763 | 4.0 M | - | 45, 1.5 |
|  | 1 | 367 | 0.38 M | 25 MB | 2 763 | 1.2 M | - | 44, 1.5 |
|  | 2 | 367 | 0.20 M | 14 MB | 2 763 | 1.0 M | - | 43, 1.4 |
| Rafts | .35 | 249 | 1.86 M | 118 MB | 5 411 | 5.0 M | - | 112, 8.0 |
|  | 1 | 258 | 0.71 M | 47 MB | 5 407 | 1.7 M | - | 104, 8.0 |
|  | 2 | 258 | 0.28 M | 20 MB | 5 403 | 1.0 M | - | 101, 7.0 |
| Cave garden | .35 | 579 | 3.98 M | 265 MB | 4 024 | 21.5 M | - | 124, 6.6 |
|  | 1 | 575 | 1.40 M | 100 MB | 4 018 | 6.6 M | - | 110, 5.2 |
|  | 2 | 575 | 0.99 M | 71 MB | 4 013 | 2.9 M | - | 106, 4.6 |
| Brine lake | .35 | 190 | 1.65 M | 102 MB | 3 572 | 4.5 M | 175 | 74, 2.9 |
|  | 1 | 185 | 0.63 M | 41 MB | 3 572 | 2.5 M | 175 | 74, 2.8 |
|  | 2 | 185 | 0.43 M | 30 MB | 3 572 | 2.1 M | 175 | 73, 2.7 |
| Sea without oxygen | .35 | 806 | 8.33 M | 530 MB | 21 502 | 48.1 M | - | 117, 5.2 |
|  | 1 | 809 | 2.71 M | 183 MB | 21 510 | 13.8 M | - | 115, 5.5 |
|  | 2 | 809 | 1.72 M | 121 MB | 21 531 | 9.7 M | - | 114, 5.6 |
| Red dwarf's shallows | .35 | 608 | 6.25 M | 392 MB | 24 737 | 44.8 M | - | 113, 4.2 |
|  | 1 | 607 | 2.56 M | 169 MB | 24 980 | 13.7 M | - | 113, 4.5 |
|  | 2 | 607 | 1.51 M | 104 MB | 25 250 | 9.3 M | - | 108, 4.4 |
| Surface | .35 | 239 | 0.97 M | 62 MB | 1 538 | 3.9 M | - | 27, 0.5 |
|  | 1 | 248 | 0.55 M | 36 MB | 1 538 | 2.7 M | - | 26, 0.5 |
|  | 2 | 248 | 0.41 M | 28 MB | 1 538 | 2.7 M | - | 26, 0.5 |
| Daily climb | .35 | 82 | 0.34 M | 21 MB | 783 | 1.2 M | - | 9, 0.2 |
|  | 1 | 84 | 0.18 M | 11 MB | 783 | 0.7 M | - | 9, 0.2 |
|  | 2 | 84 | 0.12 M | 8 MB | 783 | 0.6 M | - | 9, 0.2 |

- `.35` is the reference, `1` the default meant for the live renderer, `2` the cheap one. The pictures use `.35`.
- At 1 pixel, eight of the fifteen places stay under 3 million triangles in view; a laptop should spend perhaps 2 million a frame here (OURS). **The three reefs of the lit seas (shallows, oxygen-free sea, red dwarf's shallows) are too dear at any setting**: 14 to 15 million at 1 pixel, 9 to 10 million at 2. That is more than in the first pass, since the colonies now have real layers and holes, and turf and guests grow on them. The forest (9.6 M) and cave (6.6 M) are next. From 1 to 2 pixels little is saved, because tufts and blades have a least number of parts. They need a far form for whole clumps, and hidden ones dropped.
- A sample of a picture also costs 40 light steps and, by place, 1 to 60 steps to find the floor; those belong to the water job.
- Copies cost 72 bytes each, and a shape is made in under a tenth of a second, in the background.

**For the live renderer.** The counts are of the CPU reference, which traces rays. On a GPU the copies would be drawn as instances; "in view" is before anything hidden is dropped. What must be made each frame: poses of the few near animals, the store of living light (90 000 cells), the sun map (640 x 640 x 16) and openness (44 x 44 x 28). The first can be a vertex shader; the others change slowly and can be spread over frames. A band switch changes only tissue and light by band, no shape. All of this is DERIVED; nothing here has run on a GPU.

**Against the plan** (`planet-architecture.md`):
- Life is instances and cells of the row *Plants, scatter* (2.2). Placing by seed and ground fits; nothing is placed by the camera.
- `LightList` (2.5) is a short sorted list of suns, moons and discs. **A meadow of ten thousand lamps does not fit it.** Proposal: a second kind of source beside the list, a *field of small lights* stored in cells as here, that `light_at` adds as soft light. Lava, fire and town lights need the same thing.
- Tissue should become a `Substance`: pigment bands with sources, not eight fixed bands.
- The openness and sun maps belong with *star depth*: one store of what stands in the way, for leaves, cloud and mats alike.

## 8. What changed in the second pass, and the rounds

- **Animals per sea.** 14 stated conditions go in, plans, kin and numbers come out. The shared swimmer and the two shared jellies are gone.
- **One animal system.** The record is that of `life-core`, with one optional field `sea`; flesh and skin come from the crate `animals`. No second system was written.
  Before finishing, `animals/` and `life-core/beast.ts` were brought up to their newest state on `cloud/earth-animals` (703e433) and `cloud/alien-lands` (538e685). On joining the branches git will report both sides adding `genome.ts` and the `README.md` of `life-core`: take the ones from here, which only add to the others.
- **Food web** decides who is present, how many, and in what groups; seeds whose web does not stand are refused (10 of 58).
- **Schools, hunts, daily climb** as closed forms or runs that can be asked for at any moment.
- **Shallows:** layered colonies with living edges, bites, holes, guests, and light in the tissue.
- **Great sifter:** a body with skin, folds, scars, riders, an eye, a line of pressure pits along the head, a fan of arms growing out of the tail, thin fins that pass light, and a bent pose.
- **Ice:** every strand is rooted at its own point of the ice; beds, mixed ages and sizes. Each bed stands on a mat of root cells that follows the ice, with a faint film, runners and young spots round it.
- **Water:** layers of different clarity in vents, soda, window and twilight; absorption and scattering by band.
- **Twilight:** baskets with thick walls; crowns of feathered arms in place of the flat combs; real colour near the lamp.
- **Dark:** same look; lamps now stand in colonies with gaps, lanes, runners and ages.
- **Surface:** three views with waves, sails and pads, and the line between air and water.
- **View modes:** who lives in a sea is asked of its visible light, whatever band is drawn. Until the last day the near infrared view showed other animals; a test now holds all three bands to the same life in the same places.
- **Divers** are an option of the picture tool, off by default.
- **Tools:** `pair.py`, `--hour --divers --lucky --first --high --fast`, study sheets of plans, bodies and growth.


| Round | Worst faults | Cure |
|---|---|---|
| 1 | leaves pale grey; glowing meadow like snow; vents in blue fog with tubes on chimney tops; giant hardly there; cave without light and shade; deep water violet | pigments moved to the short side of the light; lamps in patches, most at rest; ground rule for tubes; giant inside the sighting distance |
| 2 (close views) | walkers with faces like toy beetles; hammered skins; mint-green growths; swimmers gone from the frame | shields with plates and a skirt, no face; relief at three sizes; duller bone; motion counted from the picture's own moment |
| 3 | bounce light in the cave ignored the roof; violet at depth; soda sea a green fog | bounce follows openness; dissolved matter takes the violet; clearer water |
| 4 | living light grey and orange; purple too blue; moons lost in the day sky | the 1e-12 floor in the shared colour function; stronger green absorption; evening light |
| 5 | the same swimmer in four seas; curtains hanging below the ice; dull cave; rafts with clean scalloped rims; giant's paddles cut off square, mouth like a shuttlecock; beads for skin | animals chosen by world and place; strings begun inside the ice; lamps and a denser garden; fringes; rounded worn paddles, basket of plates; weaker cups |

Second pass (sheets `rounds/round-1.png` to `round-5.png`, OLD left and NEW right in `compare/`):

| Round | Worst faults | Cure |
|---|---|---|
| 1 | one swimmer and two jellies in every sea; growths like plastic boulders; colonies grown into square boxes | generator, web and grower; layered growth; growth slowed by a colony's own size |
| 2 | giant seen from behind and dark; soda and window one tint; baskets like cut paper | giant placed side on; sheets of cloudier water, clearer sea between; thick quilted walls |
| 3 | combed streaks on the giant; jellies like lamps in the dark; floaters lost in the distance; schools like eggs | riders in beds, softer light; dimmer jelly; eye near the water; ragged schools |
| 4 | every colony still a dome; dark too empty; night sea bright blue | tables and fingers; the picture waits for lit kinds; true night light |
| 5 | all places reported 27 C; growths did not start in two of five builders | warmth from the planet and depth; growth step fixed |
| 6 | strands ended in the ice with nothing to show it; near infrared view changed the animals; combs of the slope still like cut paper, a school burnt white by the lamp | root mats on the ice; life asked of visible light in every band; feathered arms; flash of silver sides spread and the lamp moved |

One bug worth remembering: the sine of pi is slightly negative in 32 bits, and a fractional power of it is not a number. One such point made rays run for ever, and drawing some 60 times slower. Shapes now drop such points and a test counts the work of a ray.

## 9. What still gives each picture away

Second pass, judged at full size. Weakest first.

- **Body plans in the lit seas lean on one drive.** Waving bodies pay best where light and oxygen are plentiful, so many swimmers there still read as fish at first look. The dark, the vents and the sea without oxygen are stranger. The weights in `ways()` are OURS and are the first thing to move.
- **Cave garden** shows it worst: its swimmers are plain fish with forked tails, all level and evenly lit, on an otherwise good wall.
- **Stalk forest and rafts** changed least. Leaves are still clean and whole; the mat's underside is dark and plain. In the chains of barrels neighbours point every way, so a chain falls apart into beads near the eye.
- **Water line** (`line.png`): nothing floats in it, and the surface shows ringed patterns where it bends the floor below.
- **Purple sea** is still close to a filter. Its animals are right for a sea without oxygen; its light is one hue.
- **Twilight:** hatched patches of shade on the rock at the left, where lamp light grazes it; the slope between the growths is still rather bare, and the two hunters pass very close to each other.
- **Shallows:** near the eye every living skin has the same kind of cup; tall sifters in the back are dark drums. Colonies meet the sand without a drift or shade line.
- **Great one:** its eye is a dark spot at this distance, and sail and skin have no fine wear below about 10 cm.
- **Ice:** root mats look flat and hard at the rim, as light from inside the ice does not pass through them; the ice itself still lacks fine crystals close by. Animals under a bright roof are only outlines, as they would be.
- **Dark meadow:** bells are dim glass and their rims hardly glow. The lamps of a colony are still round dots far off.
- **Climbing layer:** thinly peopled, as the web gives it; at dusk it reads as a few groups and scattered specks and not as a layer.
- **Soda:** the towers have form now, but turf on them is thin.
- **Surface views:** clear sky without cloud; far sails are small copies of the near ones; no spray or foam at their foot.
- **Schools:** members in the far form share 24 poses, so a slow look finds twins.
- **Orbit, moons, hoops** were not touched in this pass.

## 10. Next

1. Judge pictures beside photographs. This network opens no paper or photo site, so none was laid beside ours.
2. Widen the drives of the lit seas; add drives not yet drawn: rolling, sailing in the current, crawling. Walkers of the first pass should become plans of the same record.
3. Join with earth-cousins: `Sea.kinship` is read by nobody yet.
4. Let plants and builders come from the shared plant record of `life-core`; today only the animals do.
5. Hand cover from the last solids to the floor's share by a law, and blooms to the orbit colour.
6. Shadows of living light. Today it passes through bodies.
7. Far form for whole reef colonies and tufts (section 7).
8. Tissue between the pigment bands, and any near infrared value of imagined life, is not known; the interface must say so.


## 11. Sources

No paper site could be opened from here. Everything marked SUMMARY was seen only as a search summary, and the numbers taken from it are marked by that. Open the paper before relying on one.

1. Rigby and Madhusudhan 2024, On the Ocean Conditions of Hycean Worlds. https://arxiv.org/abs/2402.12330 SUMMARY
2. How Deep Is the Ocean? 2021. https://arxiv.org/abs/2106.02061 SUMMARY
3. The unstable CO2 feedback cycle on ocean planets, 2015. https://arxiv.org/abs/1507.01727 SUMMARY (title only)
4. Kiang et al. 2007, Spectral signatures of photosynthesis II. https://arxiv.org/abs/astro-ph/0701391 SUMMARY
5. Constraints on Aquatic Photosynthesis for Terrestrial Planets Around Other Stars, 2019. https://arxiv.org/abs/1912.04301 SUMMARY
6. Coelho et al. 2024, Purple is the new green. https://arxiv.org/abs/2404.10105 SUMMARY; the band positions are PRIOR
7. Haddock, Moline and Case 2010, Bioluminescence in the Sea. https://core.ac.uk/download/19158042.pdf SUMMARY
8. Haddock and Case 1999, Bioluminescence spectra of shallow and deep-sea gelatinous zooplankton. https://link.springer.com/doi/10.1007/s002270050497 SUMMARY
9. Ocean Optics Web Book, Bioluminescence. https://oceanopticsbook.info/view/light-and-radiometry/level-2/bioluminescence SUMMARY
10. Gazzola, Argentina and Mahadevan 2014, Scaling macroscopic aquatic locomotion. https://www.doi.org/10.1038/NPHYS3078 SUMMARY; the factor .03 is PRIOR
11. Sanchez-Rodriguez, Raufaste and Argentina 2023, scaling of swimming speed. https://arxiv.org/abs/2301.10466 SUMMARY
12. Bale et al. 2015, Convergent Evolution of Mechanically Optimal Locomotion. https://pmc.ncbi.nlm.nih.gov/articles/PMC4412495 SUMMARY
13. Jellyfish propulsion, jetting and rowing. https://pmc.ncbi.nlm.nih.gov/articles/PMC6458386 SUMMARY
14. Gemmell et al. 2013, Passive energy recapture in jellyfish. https://pmc.ncbi.nlm.nih.gov/articles/PMC3816424 SUMMARY
15. Zaneveld and Pegau 2003, Robust underwater visibility parameter. https://misclab.umeoce.maine.edu/ftp/classes/OO2017/readings/Zaneveld_visibility_OX2003.pdf SUMMARY
16. Godot manual, Animating thousands of fish. https://docs.godotengine.org/en/stable/tutorials/3d/vertex_animation/animating_thousands_of_fish.html SUMMARY
17. Nava 2017, Creating the Art of Abzu. https://gdcvault.com/play/1024409/Creating-the-Art-of-ABZ SUMMARY (existence only)
18. Runions, Lane and Prusinkiewicz 2007, Modeling Trees with a Space Colonization Algorithm. https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf SUMMARY
19. Sims 1994, Evolving Virtual Creatures. https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/sims.pdf SUMMARY
20. Lai et al. 2021, Virtual Creature Morphology, a review. https://eprints-gro.gold.ac.uk/30008/1/review_virtualcreatures_cameraready.pdf SUMMARY
21. NOAA, The Brine Pool. https://oceanexplorer.noaa.gov/explorations/02mexico/background/brinepool/brinepool.html SUMMARY: a surface, a shoreline, mussels along it
22. NOAA, How sulfide chimneys grow. https://pmel.noaa.gov/eoi/nemo/explorer/concepts/sulfides.html SUMMARY: a collar of anhydrite first, sulfides inside later, over 10 m high, then collapse
23. New type of hydrothermal vent looms large (Lost City, to 60 m). https://www.sciencenews.org/article/new-type-hydrothermal-vent-looms-large SUMMARY
24. Kempe et al. 1991, Largest known microbialites, Lake Van. https://www.nature.com/articles/349605a0.pdf SUMMARY; a 2023 study found 9 and 15 m: https://archimer.ifremer.fr/doc/00859/97072
25. Ikaite tufa towers in Ikka Fjord. https://archives.datapages.com/data/sepm/journals/v72/data/071/071001/0176.htm SUMMARY: to 18 m
26. Hu and Yang 2014, ocean heat transport on tidally locked planets. https://pmc.ncbi.nlm.nih.gov/articles/PMC3896211 SUMMARY: open water stretched along the equator
27. Johnsen 2005, The Red and the Black. https://complete.bioone.org/journals/integrative-and-comparative-biology/volume-45/issue-2/45.2.234/The-Red-and-the-Black--Bioluminescence-and-the-Color/10.1093/icb/45.2.234.full SUMMARY: deep animals red, black or clear
28. Ice algae and platelet ice. https://www.sciencelearn.org.nz/resources/antarctic-life-microalgae SUMMARY
29. Giant kelp canopy: .03 to 8 m2 of blade a m2 of sea, light under it down to 10 %. https://int-res.com/abstracts/meps/v375/p101-112 SUMMARY

Added in the second pass. All SUMMARY: each was read as a search summary, not as a full paper.

30. Childress and Mickel 1985, Seibel and others, visual interactions hypothesis. https://pmc.ncbi.nlm.nih.gov/articles/PMC2442854 : metabolism of open-water animals falls with depth as hunting by sight falls. The view has critics (Ikeda 2006)
31. Diel migration along a light level. https://pmc.ncbi.nlm.nih.gov/articles/PMC8364114 and https://link.springer.com/content/pdf/10.1007/s00227-012-1973-y.pdf : layers follow one light level; fish climb at 3 to 4 cm/s
32. Warrant and Locket 2004, Vision in the deep sea. https://cambridge.org/core/journals/biological-reviews/article/vision-in-the-deep-sea/3A8B971B023A9FDC48E4B863B3B801FF ; eye size rises to 1000 m and falls below: https://www.frontiersin.org/articles/10.3389/fevo.2022.787315
33. Barnes and others 2010, predator and prey sizes. https://ueaeprints.uea.ac.uk/id/eprint/31489/ ; North Sea transfer 3.7 to 12.4 %, mean ratio 109:1: https://int-res.com/abstracts/meps/v240/p11-20
34. The Martin curve. https://en.wikipedia.org/wiki/Martin_curve ; range of the exponent .70 to .98: https://pmc.ncbi.nlm.nih.gov/articles/PMC7101343
35. Johnsen 2014, Hide and seek in the open sea. https://scholars.duke.edu/publication/962047
36. Martini and Haddock 2017, 76 % of open-water animals glow, at every depth. https://pmc.ncbi.nlm.nih.gov/articles/PMC5379559/
37. Ford and others 2019, paddling in a wave. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6837200/
38. Escape of schools, the fountain, 2024. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11603345/
39. Kaandorp and others, growth of stony corals limited by supply. https://pmc.ncbi.nlm.nih.gov/articles/PMC1634949 and https://pmc.ncbi.nlm.nih.gov/articles/PMC3542083
40. Rosenberger 2001, rays from flapping to rippling. https://pmc.ncbi.nlm.nih.gov/articles/PMC2739381 (a later paper that reports it)
41. Deutsch and others 2020, metabolic index. https://www.nature.com/articles/s41586-020-2721-y.pdf
42. Reefs of sponges and microbes. https://en.wikipedia.org/wiki/Sponge_reef and https://pmc.ncbi.nlm.nih.gov/articles/PMC7443946
43. Wangpraseurt and others 2012, light in coral tissue. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3427877/
44. Thin layers and nepheloid layers. https://en.wikipedia.org/wiki/Nepheloid_layer , https://www.wikipedia.com/wiki/Thin_layer
45. Francis 1991, sail of Velella. https://cob.silverchair.com/jeb/article-pdf/158/1/117/3284054/jexbio_158_1_117.pdf
46. Monzon and others 2024, Real-time underwater spectral rendering. https://diglib.eg.org/handle/10.1111/cgf15009 : single scattering in view-shaped cells, many-times scattered light from measured downwelling loss, over 60 frames a second on a GTX card
47. Akkaynak and Treibitz 2018, light lost and light added need different factors. https://openaccess.thecvf.com/content_cvpr_2018/html/Akkaynak_A_Revised_Underwater_CVPR_2018_paper.html : holds here by itself, since each band is followed alone
48. Dudash, Animated crowd rendering, GPU Gems 3. https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch02.html : poses kept in a texture, near 10 000 animated figures at 30 frames a second
49. Horvath 2015, wave spectra; Dupuy and Bruneton 2012, whitecaps. https://unpaywall.org/10.1145%2F2791261.2791267 , https://liris.cnrs.fr/Documents/Liris-5812.pdf
50. Strands of *Melosira* under ice floes, metres long and attached; brine channels. https://en.wikipedia.org/wiki/Ice_algae
51. Lingam and Loeb 2018, life in sunless seas may be starved of phosphorus. https://arxiv.org/pdf/1806.00018 : a reason to keep such seas thinly peopled
52. Riders and scars on whales. https://www.frontiersin.org/articles/10.3389/fmars.2022.846558

READ in the repository: `COMMON.md`, `LOOK.md`, `PLANETS.md`, `planet-architecture.md`, the code of `underwater`, `planet-ocean` and `planet-water`; in part `universe-architecture.md`, `reef-life`, `planet-clouds` and `planet-climate`.
