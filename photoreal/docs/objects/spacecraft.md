# Spacecraft: everything that flies in space, grown from its task

Status: 24 December 2026, first full pass, nine rounds. Code: `photoreal/tools/objects/spacecraft/`. Pictures and two clips: branch `cloud/spacecraft-images`. Everything stands under `people` or `imaginedPeople` and is off by default; nothing here touches the engine.

A craft is a record: a task (what to bring, from where to where, with whom, at what level of technology, built by whom). A maker works out stages, tanks, engines, wings, coolers and legs, flies or sums it to see that it closes, and only then grows a form. The same task at another date, or for another body, gives another craft.

## 1. Two things to know first

1. **The research is from search extracts.** This machine may search the web but could not open any page: each of the six hosts tried (NTRS, arXiv, DLR, UMD, Wikipedia, a developer's page) was outside its allowed network. So no paper was read in full. Numbers below are labelled SEARCH (taken from a search extract), DERIVED (worked out here), PRIOR (from memory) or OURS (a guess of this job). None is labelled READ.
2. **All pictures are offline drawings** by a path tracer on the processor. No WGSL was written.

## 2. What was learnt, and what it became

| Subject | What sources say | What the maker does |
|---|---|---|
| Three-stage moon rocket [1, 2] | First stage 33.4 MN on five engines, kerosene; upper two on hydrogen; 10.1 m and 6.6 m wide (SEARCH) | Fuels are not given. In 1968 the search itself picks kerosene below and hydrogen above, five engines on the second stage and one on the third |
| Winged orbiter, tank, boosters [3] | 2 030 t in all; tank 46.9 x 8.4 m; boosters 12.5 MN each; span 23.8 m (SEARCH) | Hold sized by its goods, wing by landing speed, tank by what is left: 2 239 t, tank 9.0 m, span 24.2 m |
| First tall rocket [4] | 14.03 m long, 1.65 m wide, fin span 3.56 m, about 13 t (SEARCH) | 11.0 m, 1.46 m, 10.2 t |
| Mass of tanks and frames [5, 6] | Tank about .0148 of kerosene, .128 of hydrogen, .0287 of methane by mass; thrust frame 2.55e-4 of thrust (SEARCH); .0107 of oxygen (PRIOR) | Used as they are, times one factor for the level; a fifth is added to all (OURS) |
| Coming back on fire [7] | Nine engines, legs folded on the hull, lattice fins, about 30 % spare fuel, second stage given up for reuse (SEARCH) | Number of engines follows from landing: one alone at its lowest setting may not outpull the empty stage |
| Tiles [8, 9] | Silica, 94 % air; black below to 1 260 C, white above; about 20 000 of them; carbon over the hottest edges (SEARCH) | Belly black, back white or quilted, nose and wing edges carbon, by the way each face points |
| Cabins [10, 11] | Lift to drag .30 to .37 from weight set off the middle; side slope 32.5 to 33 degrees (SEARCH) | Slope is a number: .57 rad steers best, .12 holds most |
| Frost [12] | Bare oxygen tanks take frost from damp air and it serves as their cover; it is shaken off on the way up (SEARCH) | Frost only where the tank is cold, bare, on a pad, in damp air above 240 K |
| Plumes [13, 14, 15] | Soot burns in the shear layer; burning on with air is the main source of light at the ground; hydrogen flames shine mostly in the ultraviolet (SEARCH) | Section 5 |
| Shocks in jets [16] | Distance to the first disc goes with the root of the pressure ratio (SEARCH) | Cell length 1.22 d sqrt(M^2-1) (PRIOR, after Prandtl) |
| High plumes at dusk [17] | Jet spreads because outside pressure is gone; ice in it catches the sun (SEARCH) | Opening angle from the Prandtl-Meyer turn; not yet drawn as its own picture |
| Pads [18] | Trench 13 m deep and 18 m wide; 300 000 gallons of water in 41 s (SEARCH) | Table, wedge, banks and trench sized by bell and thrust; the steam is that water |
| Lander [19] | 4.5 t above, 10.1 t below, legs 9.4 m across, 43.9 kN, wrapped in film (SEARCH) | 10.8 t, 9.9 m across, 30.5 kN |
| Dust under a lander [20] | Leaves in a sheet 1 to 3 degrees over the ground (SEARCH) | Not built |
| Soft rooms [21] | Core of 3.4 m, wall of about 60 layers, 8.2 m wide when blown up (SEARCH) | Soft home with straps over a cover, for levels 2030 to 2300 |
| Nuclear heat [22] | 875 to 950 s, truss and drop tanks, tank in line (SEARCH) | 8 900 m/s, shield, coolers, tanks, goods, people in that order |
| Small bombs [23] | Plate, ring-shaped bags, long shock legs (SEARCH) | The same chain, sized by mass |
| Fusion near home [24] | 1 690 t takes 172 t to the great planet in 118 days; 240 m long (SEARCH) | `torch`: 219 m, 5 384 t for 200 km/s and about 90 t of home and goods. Three times heavier; our engine and cooler weights are guesses |
| Fusion to a star [25] | 54 000 t, two stages, 12 % of light, 250 small explosions a second (SEARCH) | `star-needle`: 53 550 t, one stage, 10 % |
| Antimatter [26, 27] | Exhaust .33 c in one study and .69 c in a later one; coolers of hundreds to thousands of km (SEARCH) | .33 c. Our cooler is about 1 km because only .16 % of the jet is taken as heat aboard (OURS), far below that study. Treat `last-word` as hopeful |
| Sails [28, 29] | Films of 2 to 7.5 um; beams of up to 100 GW on 4 m (SEARCH) | Area from push and weight; heat checked |
| Loops of current as brakes [30] | 50 to 100 km across, about 100 t (SEARCH) | `beam-disc` carries a hoop of 90 m: only a sign of the idea |
| Long homes [31, 32] | 98 people at least by one count, tens of thousands by another; 224 m radius for 500 (SEARCH) | 1 200 people, 730 m radius at one turn a minute |
| Coolers [33] | 5 to 10 kg/m2 now, 1 to 1.5 in carbon (SEARCH) | 6 to .3 kg/m2 by level |
| Heavy worlds [34] | Fuel for a load grows as 3.3 exp(g) (SEARCH) | `squat-hammer`: 479 t for 1.5 t of load |
| Shells of moving space [35] | A shell with ordinary matter needs to be pushed and is disputed (SEARCH) | `still-heart`: rule named, no claim made |
| Docking [36] | .3 m/s, then .03 m/s inside 10 m, in a teaching example (SEARCH) | The clip's last metre |
| Wheels [37] | Wire mesh won on weight, ride and obstacles; about 700 kg loaded, 210 kg empty (SEARCH) | Mesh where there is no air; size from stones and what the ground bears |
| Counts [38] | 321 to 329 launch tries in 2025; 12 000 to 16 900 working craft, by who counts (SEARCH) | 325 and 14 000 |

How others draw plumes: a flight simulator marches a jet whose width follows outside pressure, with standing shocks [39]; games march a volume with noise; film tools run a flow solver first. We take the first, and replace its colours by heat and grit.

## 3. The record

One readable file each in `records/`, an index in `records/index.json`. The envelope is that of `cloud/space-builders` (`v`, `id`, `base`, `people`, `seed`, `kind`, `craft`, `need`, `place`, `state`), read by its reader, and its peoples can be named. We add `step`, `when`, `look` and `rule`. The large works stay with that job; ours are craft and the ground they leave from.

- `need`: load kg, crew, days, `to` orbit or high, `more` m/s after orbit, `back` no, legs, wings or cloth; for ships `speed`, `burn` days, `gravity`.
- `craft`: `level` (a year), `join` bolt, weld, spun, grown or cast, `sym`, `thin`, `lift`, `side`, `core`, `drive`; `fuel` only where a design wants to insist.
- `place`: pull, radius, air, pressure, height scale, warmth, turning, `start` height.
- `look`: which stuff on tank, skirt, nose, frame, band. No emblems, names or flags anywhere.
- `state`: `pad`, `flights`, `age`, `legs`, `open`, `done`, `cold`.
- `rule`: for step 7, the one broken rule, in words.

## 4. How a craft is worked out

1. **Level to skill.** Chamber pressure, engine thrust over weight, hull mass, largest engine, cooler weight and heat, all by year, blended between twelve rows (`size.rs`, PRIOR).
2. **Search.** Every fuel that exists by then, one to four stages, up to 340 ways of sharing the speed. The cheapest wins: what stands on the pad, what is thrown away, a price for each stage and each extra kind of fuel. About 23 000 ways for the moon rocket, in about a second.
3. **Shape.** Tanks from volume, hull from hoop and column loads, bells from thrust, pressure and area ratio, girth from what must fit under it.
4. **Flight.** A two-dimensional ride: up, a small tip, along its own path through the air, then a falling steering line. If fuel runs short the design is made again with more. All 21 orbital records close, with 109 to 2 348 m/s to spare.
5. **Ships that never land.** Speed and burn time give flow, push and jet; the jet's lost share gives heat; heat and temperature give cooler area; all weigh something, so it is solved round and round until it stands. What does not close is refused.
6. **Order along the push.** Hot and deadly at one end, people at the other, tanks and coolers between, coolers widening inside the shield's shadow.
7. **Bodies.** Door, reach, step, height, limbs, sight and medium change hatches, rails, ladders, windows, room, symmetry. Those without eyes get no windows; swimmers carry water at 2.2 times the cabin weight.

Everything that decides a design uses + - * / and root, and our own sine, exponential and logarithm (`det.rs`). The mesh itself still uses the library's sine and is for pictures only.

## 5. Flame, smoke and heat

- A flame's light is `B(wavelength, T)` times how much grit stands in it. Kerosene carries 1.2 % soot and is thick and yellow-white; methane .03 % and thins to violet; hydrogen none and hardly shows; solids 30 % alumina, which also throws light aside.
- Shape comes from pressure at the mouth over pressure outside. Shock cells, a burning rim, a dark film at old kerosene bells.
- Not from a law: the faint light of gas bands is hand-set by fuel (PRIOR), as is the glow of air at entry.
- Smoke is puffs born at fixed moments, each a formula of its age, put in a net once a frame; sun, sky and flame are worked out there. Thick white cloud hands light on by the two-stream answer 1/(1 + .28 depth). Creases between billows are shaded by a stand-in.
- Coolers glow because they are at 1 500 K. The shield's heat follows Sutton and Graves with 1.74e-4 (SEARCH).
- Burnt, sooty, frosted, aged: one `Wear` on any piece, by place on the craft.

## 6. The ladder

Printed by `craft table`. "Left" is speed still in the tanks after the flown ride. Mass 0 at step 7 means no mass was claimed.

| Record | Step | High or long, m | Wide, m | Full, t | Push, kN | Stages: fuel, bells, radius | Left after the ride, m/s | Triangles |
|---|---|---|---|---|---|---|---|---|
| hop-1 | 1 | 1.4 | 0.1 | 8.023e-3 | 9.838e-2 | alcohol 1x r0.03 | rides up only | 21088 |
| tall-fins | 1 | 11.0 | 2.2 | 1.018e1 | 1.249e2 | alcohol 1x r0.73 | rides up only | 40020 |
| weather-dart | 1 | 9.9 | 0.5 | 5.241e-1 | 3.085e1 | solid, 1x r0.12; solid, 1x r0.08 | rides up only | 62708 |
| two-step-dart | 1 | 7.8 | 1.1 | 1.966e0 | 2.411e1 | alcohol 1x r0.36; alcohol 1x r0.19 | rides up only | 42036 |
| one-hop | 1 | 15.3 | 1.9 | 1.011e1 | 1.240e2 | alcohol 1x r0.64 | rides up only | 38604 |
| first-moonlet | 2 | 20.7 | 3.8 | 1.028e2 | 1.077e3 | kerosene 4x r0.64; kerosene 1x r0.82 | 659 | 192584 |
| first-round | 2 | 31.2 | 4.1 | 1.335e2 | 1.604e3 | kerosene 4x r0.67; kerosene 1x r0.91; kerosene 1x r0.56 | 553 | 226732 |
| pair-in-orbit | 2 | 40.6 | 3.6 | 2.709e2 | 3.322e3 | hydrazines 1x r1.77; hydrazines 1x r0.95 | 560 | 72096 |
| three-to-the-moon | 2 | 98.1 | 8.1 | 1.937e3 | 2.376e4 | kerosene 4x r3.98; hydrogen 5x r3.98; hydrogen 1x r1.93 | 448 | 251940 |
| heavy-throw | 2 | 56.9 | 7.5 | 2.766e2 | 5.271e3 | solid, 2x r0.80; hydrogen 1x r1.81; hydrogen 1x r1.19 | 240 | 127580 |
| moon-lander | 2 | 6.0 | 9.9 | 1.077e1 | 3.054e1 |  |  | 43202 |
| winged-carrier | 3 | 59.9 | 24.2 | 2.239e3 | 3.444e4 | solid, 2x r1.82; hydrogen 4x r4.49 | 222 | 186434 |
| winged-small | 3 | 43.3 | 14.2 | 7.949e2 | 1.227e4 | solid, 2x r1.13; hydrogen 2x r3.18 | 127 | 154070 |
| winged-four | 3 | 50.7 | 24.8 | 1.957e3 | 2.542e4 | kerosene 4x r1.66; hydrogen 2x r3.76 | 632 | 311526 |
| winged-light | 3 | 32.7 | 12.3 | 3.119e2 | 4.871e3 | solid, 2x r0.83; hydrogen 1x r2.34 | 168 | 145946 |
| winged-great | 3 | 73.5 | 34.4 | 4.196e3 | 6.471e4 | solid, 4x r1.76; hydrogen 5x r5.56 | 166 | 289590 |
| comes-back | 4 | 67.5 | 4.9 | 5.313e2 | 7.558e3 | kerosene 21x r2.17; kerosene 2x r1.29 | 520 | 375900 |
| comes-back-crew | 4 | 58.0 | 4.7 | 4.451e2 | 6.332e3 | kerosene 21x r1.87; kerosene 1x r1.21 | 517 | 362984 |
| whole-ship | 4 | 86.6 | 18.0 | 2.563e3 | 3.645e4 | methane 21x r4.50; methane 3x r4.50 | 485 | 478288 |
| methane-seven | 4 | 59.2 | 7.2 | 5.550e2 | 7.895e3 | methane 21x r2.45; hydrogen 1x r2.45 | 531 | 353228 |
| small-return | 4 | 24.7 | 1.9 | 2.625e1 | 3.733e2 | kerosene 21x r0.72; kerosene 2x r0.39 | 653 | 218464 |
| mars-atom | 5 | 60.5 | 8.9 | 2.288e2 | 1.505e2 | jet 6.699e8, cool 3.204e1, ratio 1.621e0, arm 0.000e0, closes 1.000e0 |  | 58120 |
| mars-spin | 5 | 46.4 | 39.9 | 2.862e2 | 2.174e2 | jet 9.676e8, cool 2.356e1, ratio 1.794e0, arm 2.109e1, closes 1.000e0 |  | 118518 |
| slow-freight | 5 | 48.5 | 208.4 | 1.068e2 | 2.607e-2 | jet 4.432e5, cool 1.677e2, ratio 1.229e0, arm 0.000e0, closes 1.000e0 |  | 149508 |
| moon-hauler | 5 | 7.7 | 13.7 | 4.244e1 | 1.203e2 |  |  | 40802 |
| bomb-ship | 5 | 120.6 | 19.1 | 2.147e3 | 3.910e3 | jet 1.173e11, cool 5.695e2, ratio 1.649e0, arm 0.000e0, closes 1.000e0 |  | 51758 |
| torch | 6 | 219.1 | 45.6 | 5.384e3 | 1.579e2 | jet 2.739e10, cool 5.301e3, ratio 1.780e0, arm 1.781e1, closes 1.000e0 |  | 146272 |
| star-needle | 6 | 373.5 | 137.9 | 5.355e4 | 4.907e3 | jet 2.454e13, cool 1.217e4, ratio 2.009e1, arm 0.000e0, closes 1.000e0 |  | 144256 |
| sun-sail | 6 | 7.2 | 159.4 | 2.461e-1 | 0.000e0 | area 1.154e4, hot 2.515e2 |  | 88738 |
| beam-disc | 6 | 362.0 | 484.4 | 1.146e0 | 0.000e0 | area 1.828e5, hot 2.769e2 |  | 20362 |
| long-home | 6 | 1571.0 | 1601.0 | 2.446e5 | 5.109e3 | jet 2.555e13, cool 1.050e4, ratio 1.822e0, arm 7.295e2, closes 1.000e0 |  | 174642 |
| last-word | 6 | 1053.7 | 376.4 | 1.114e4 | 1.163e4 | jet 5.817e14, cool 3.753e5, ratio 1.822e0, arm 7.916e1, closes 1.000e0 |  | 330284 |
| still-heart | 7 | 426.1 | 320.6 | 0.000e0 | 0.000e0 | size 1.600e2 |  | 69648 |
| mountain-lamp | 7 | 1339.1 | 1416.8 | 0.000e0 | 0.000e0 | size 7.000e2 |  | 611752 |
| runaway-pair | 7 | 1208.4 | 258.0 | 0.000e0 | 0.000e0 | size 4.200e2 |  | 57000 |
| starling | 7 | 1748.2 | 454.1 | 0.000e0 | 0.000e0 | size 5.000e2 |  | 240000 |
| carried-door | 7 | 145.2 | 375.8 | 0.000e0 | 0.000e0 | size 1.200e2 |  | 61984 |
| moon-car | 2 | 2.5 | 3.2 | 8.005e-1 | 0.000e0 |  |  | 23190 |
| red-crawler | 4 | 2.3 | 2.2 | 2.205e-1 | 0.000e0 |  |  | 9926 |
| moon-home-car | 5 | 3.7 | 8.4 | 8.529e0 | 0.000e0 |  |  | 12234 |
| yard-tug | 5 | 4.5 | 15.5 | 7.141e0 | 5.244e0 |  |  | 39720 |
| five-car | 2 | 2.0 | 2.5 | 1.091e0 | 0.000e0 |  |  | 34808 |
| reed-hop | 1 | 4.2 | 1.3 | 5.881e-1 | 4.117e0 | alcohol 1x r0.26 | rides up only | 70806 |
| float-up | 2 | 28.9 | 4.0 | 1.817e2 | 3.597e3 | kerosene 3x r1.94; hydrogen 1x r1.94 | 449 | 112792 |
| five-round | 2 | 29.6 | 5.4 | 1.370e2 | 9.315e2 | kerosene 5x r0.64; hydrogen 1x r1.23 | 270 | 220028 |
| squat-hammer | 2 | 38.2 | 7.8 | 4.789e2 | 1.261e4 | kerosene 2x r3.56; hydrogen 2x r3.56; hydrogen 1x r1.85; hydrogen 1x r1.25 | 2348 | 181032 |
| snow-lantern | 2 | 9.9 | 1.9 | 1.633e1 | 2.757e1 | kerosene 1x r0.91 | 109 | 57384 |
| five-down | 2 | 5.1 | 8.6 | 7.651e0 | 1.473e1 |  |  | 67360 |
| kite-home | 3 | 31.9 | 28.2 | 4.726e2 | 3.572e3 | kerosene 2x r1.31; hydrogen 1x r2.18 | 305 | 384438 |
| ice-return | 4 | 37.1 | 4.6 | 1.809e2 | 2.361e3 | methane 16x r1.93; methane 1x r1.25 | 575 | 264068 |
| kiln-barge | 5 | 64.4 | 18.8 | 5.695e2 | 1.261e2 | jet 5.610e8, cool 3.852e0, ratio 1.754e0, arm 0.000e0, closes 1.000e0 |  | 62332 |
| hung-reef | 5 | 54.4 | 38.2 | 1.018e3 | 6.936e2 | jet 3.086e9, cool 7.516e1, ratio 1.658e0, arm 0.000e0, closes 1.000e0 |  | 181564 |
| seed-of-many | 6 | 779.9 | 185.9 | 4.535e5 | 2.077e4 | jet 1.038e14, cool 4.684e4, ratio 2.460e0, arm 0.000e0, closes 1.000e0 |  | 167872 |
| wind-petal | 6 | 64.3 | 2213.6 | 3.802e0 | 0.000e0 | area 6.682e5, hot 2.515e2 |  | 47672 |
| quiet-flock | 7 | 3301.0 | 835.9 | 0.000e0 | 0.000e0 | size 9.000e2 |  | 840000 |
| grown-shell | 7 | 1598.0 | 1204.4 | 0.000e0 | 0.000e0 | size 6.000e2 |  | 53880 |
| stone-boat | 1 | 2.0 | 0.0 | 7.239e-4 | 4.235e-2 | solid, 1x r0.01 | rides up only | 11504 |

Steps: 1 first rockets, 2 stages thrown away, 3 wings, 4 back on its fire, 5 near future, 6 far future, 7 one rule broken. Five or more of ours at each; the others beside them are named in the index with their people. Step 3 has one other people, step 4 one.

Bold ideas that are ours: oxygen as the rare fuel under a burning sky, hung from a balloon (`snow-lantern`); a cabin full of water that lets its riders bear a hard start (`float-up`); tanks as strings of balls in a net, because a ball holds pressure with least stuff (all `spun` craft); bundles of pipes by those who cannot roll wide sheet (`squat-hammer`); nothing joined, because nothing is hard to move (`starling`); silicate bodies that need no cooling and no hurry (`kiln-barge`).

## 7. Life of a craft

On the pad with breath and arms closed; lift-off; staging; orbit in hard sun; entry; a used booster on its legs; a wreck with ribs bare; a yard with a ship half done. `state.age` makes any of them long abandoned. Not drawn: the high spreading plume at dusk, dust under a lander, splashdown under cloth, an abandoned craft in space.

## 8. Traffic

`traffic.rs`, by level: launches a year, craft circling, people aloft, trips to a moon, to other worlds, to stars. Tied to 1957, 1970, 2000 and 2025; after that a guess (OURS). Craft stand in six shells, each for a reason, the high ring found from the world's own turning. Craft k of a people has one orbit from (seed, k) and a place at any moment directly. Launches come from numbered windows of time.

| Level | Launches a year | Craft circling | People aloft | To a moon a year | To other worlds a year |
|---|---|---|---|---|---|
| 1957 | 1 | 2 | 0 | 0 | 0 |
| 1970 | 130 | 250 | 3 | .1 | .4 |
| 2025 | 325 | 14 000 | 13 | .7 | 4 |
| 2050 | 6 000 | 120 000 | 4 000 | 210 | 90 |
| 2100 | 100 000 | 1 000 000 | 170 000 | 10 000 | 3 000 |

## 9. Cost and nearness

Counts, not timings. Faces that cover a pixel or more when the craft is so many pixels tall (`craft cost`):

| Record | Faces | at 80 px | at 800 px | at 8 000 px |
|---|---|---|---|---|
| tall-fins | 40 020 | 160 | 14 120 | 40 020 |
| three-to-the-moon | 251 940 | 0 | 14 576 | 215 660 |
| winged-carrier | 186 434 | 56 | 67 214 | 172 868 |
| whole-ship | 478 288 | 4 | 32 030 | 243 244 |
| torch | 146 272 | 584 | 18 624 | 122 676 |
| quiet-flock | 840 000 | 0 | 159 848 | 820 368 |

Seams, tiles, bolts, ribs and stains are patterns that fade to their mean below a pixel. **Levels of detail for the hull itself are not built**: at 80 px nearly all faces are finer than a pixel. The live version needs coarse hulls grown from the same record (profiles with 12, 32 and 96 sides), and a point of light below 3 px. A jet costs up to 44 steps of 6 octaves a pixel here, smoke 110 steps; live, a jet should be a table of (distance, radius) for each pressure plus one noise read, about 16 steps, and smoke half as many into the shared net.

## 10. What we must build for the engine

| Piece | Exists | Missing | Cheapest that still looks right |
|---|---|---|---|
| Record and search | `size.rs`, `ship.rs` | port to TypeScript; numbers already plain | run at load, 1 s each, in a worker, kept by address |
| Hull meshes | `kit.rs`, `grow.rs`, `small.rs`, `pad.rs` | three coarser growths, hand-over | profile hulls and one normal map per stuff |
| Stuffs and wear | `mats.rs`, `skin.rs` | WGSL | tiles, weld, foil, soot, frost only |
| Jets | `fire.rs` | WGSL primitive in the one march | table of gas by distance and radius |
| Smoke | `fire.rs` | shared net with weather | 64 cubed net, 24 steps |
| Traffic | `traffic.rs` | place in the point pass | formula in the vertex step |
| Journey | shared record on `cloud/orbital-travel` | our `ride` as a `ground` piece | fit six numbers to it |

Order: record, points of light, coarse hulls, stuffs, jets, smoke, sites.

## 11. What can be remixed

- **Records:** all 57. Loose numbers and their ranges are in `mix.rs` (`LOOSE`): load .45 to 2.4 times, crew .6 to 1.9, slimness .72 to 1.4, lift, largest engine, wing, speed .75 to 1.10 and others. Each is answered by a new craft, not a stretched one.
- **Relatives:** `mix::kin(id, seed)`. **Crosses:** `mix::cross(a, b, seed)`: task from the first, hand of building from either. The sheet `kin.png` shows five designs, eight relatives and a cross each.
- **Loans by name:** `mix::lend(to, from, what)` with skin, boosters, return, pipes, count, cabin, wings, home.
- **Parts:** engine, wall, tank, skirt, race, feed, fin, grid fin, leg, strut leg, nose, cabin, escape tower, jets, ladder, coolers in shadow, magnets, spine, pods, wheels, saddle.
- **What the seeds give:** `seeds.png`, seeds 1 to 48, none removed; the measured test turned away 2.
- **Still one of a kind:** the five step-7 forms share only size, count and clothes; the winged body has one plan; a lander has one cabin plan for our people.
- **Limits:** a fusion ship asked for 25 % more speed at the same burn time grows into a needle kilometres long, so its range is held to 10 %.

## 12. Rounds

Small copies are in `rounds/` of the picture branch.

1. Outlines. Others looked like ours.
2. First scenes. Smoke by the flame far too bright, great hulls bare, entry invisible.
3. Light and framing. A judge who had seen nothing: noise disc, flat entry glow, wavy pillars, blank table for a pad, camouflage on the cabin's store, thin wreck.
4. Straight pillars, banks and trench, ribs in the wreck, heat across the shield. Found the cause of a cut wake: air against the ground was laid before gas that is nearer.
5. World behind the far craft; three fuels told apart by their gas alone.
6. Line-ups in grey and in true stuff; sail that mirrors clouds.
7. Thick smoke by the two-stream law; young puffs smaller than the net no longer vanish; traffic in view.
8. Full size: foil crumpled finer, moon and coast framed again; the five-hands lander lost its face and its porch; plates of grown hulls close at their corners; the ship in the yard is really unfinished; entry seen from ahead. A key shared by two programs had let craft go 2.2 s too early; it has its own name now and a test.

9. A second fresh judge on ten finished pictures took none of them for a photograph at second glance (one passed for a second, two were called close). Weakest: the ice world under the grown ship, the entry, the grown shell. Then: another world, a glow that hugs the shield and spills over its rim, plates a third of the size, duller shell without square lights, softer flame, side rails on the rungs. Left as they are: black shadows with too little light from the world below, the stiff suited figure and flat clouds (shared parts), plain spheres in the yard, a flame brighter than the hull above it seems to say.

Rounds 3 and 9 were judged by someone else; the rest by the maker.

## 13. Tests

`cargo test --release` in the tool's folder: 24 tests, all passing. Rocket equation, round speeds, first seconds of flight, our own functions against the library, choice by year, nearness to four real craft (within 40 % for mass and 25 % for size at worst), every ride closing, heat shed equal to heat made, sail push, same record same bits, plume by pressure, flame between two black bodies, smoke depth, puffs born once, shield heat, traffic by formula, no bad faces in any record.

## 14. Weak points

- Research at the depth of search extracts only.
- The moon rocket is a third lighter than the real one of its kind, and the lander about 30 %: the mass relations are kind.
- 21 engines where real makers chose 9 or 7; the landing rule is too simple.
- The heavy world's rocket keeps 2.3 km/s unused: the first guess of losses there is too high and nothing trims it back.
- Drives beyond nuclear stand on guessed engine weights.
- One jet for each group; no jet touches another or the ground. No sound, no water in the trench.
- Clouds and seas are the shared globe's and look repeated near by.
- Hull levels of detail and all WGSL are missing.

## 15. Sources (search extracts, 24 December 2026)

1 nasa.gov SP-4012 vol. 3, table 1.24. 2 Wikipedia, Saturn V. 3 esa.int, Shuttle technical facts. 4 designation-systems.net and Wikipedia, V-2. 5 University of Maryland, ENAE 483 lecture 8 on mass relations. 6 ssdl.gatech.edu, Rohrschneider 2002. 7 Wikipedia, Falcon 9 Full Thrust and Grid fin; rs-online.com. 8 nasa.gov KSC fact sheet on thermal protection. 9 Wikipedia, LI-900. 10 NTRS 20070003491 and 20110013645, Orion shape. 11 Wikipedia, Reentry capsule. 12 headedforspace.com, ice on rockets; NTRS 20110014400; DTIC ADA129568, frost density. 13 Karl and others 2025, elib.dlr.de/222977. 14 pure.psu.edu, soot in jet plumes. 15 Fiala, TUM thesis 2015, and EUCASS2017-437, hydrogen flames. 16 arXiv 2107.06522 and 2505.08470. 17 apod.nasa.gov 19 March 2026; Wikipedia, Space jellyfish. 18 Wikipedia, Flame deflector and Sound suppression system; nasa.gov LC-39B fact sheet. 19 Wikipedia, Apollo Lunar Module; SP-4012 vol. 3 p. 76; nasa.gov news reference LM04. 20 NTRS 20130012063, Immer and others; arXiv 2102.12312. 21 NTRS 20190000847; Wikipedia, TransHab. 22 NTRS 20120003776 and 20120012928, Borowski and others. 23 Wikipedia, Project Orion. 24 NTRS 20050160960, Williams and others. 25 Wikipedia, Project Daedalus; arXiv 1005.3833. 26 arXiv 1205.2281, Keane and Zhang. 27 centauri-dreams.org, 14 March 2018, on Frisbee 2003. 28 NTRS 20200004945, 20070037462, 20100039163. 29 arXiv 1604.01356, Lubin; arXiv 1805.01306, Parkin. 30 arXiv 1707.02801; Wikipedia, Magnetic sail. 31 arXiv 1806.03856, Marin and Beluffi. 32 universetoday.com on ship size; Wikipedia, Generation ship. 33 NTRS 19980236936 and 20020082957, Juhasz. 34 arXiv 1804.04727, Hippke, and the answer to it on nbcnews.com. 35 arXiv 2102.06824, Bobrick and Martire; arXiv 2602.16495, which disputes it. 36 mathworks.com docking example; NTRS 20220011643. 37 NTRS 20100000019; Wikipedia, Lunar Roving Vehicle. 38 aviationweek.com, planet4589.org, keeptrack.space, brycetech.com. 39 wedesoft.github.io, 19 November 2025.

**Pages to ask for**, if hosts are opened: ntrs.nasa.gov, arxiv.org, elib.dlr.de, spacecraft.ssl.umd.edu.
