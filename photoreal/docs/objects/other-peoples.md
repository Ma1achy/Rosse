# Other peoples

Six peoples that are not human, on six worlds, from the first shaped nest to a sea that is farmed whole. Code: `photoreal/tools/objects/other-peoples/`. Pictures: branch `cloud/other-peoples-images`. Sources: `other-peoples-sources.md` (36, all SEARCH: no page could be opened from this machine).

All of it stands under `imaginedPeople`, **off by default**, with `rarity` and `level`. Off, nobody is asked and nothing of a world is read or changed (test).

Labels: SEARCH seen in a search summary; PRIOR from memory; DERIVED worked out here; OURS invented; COUNTED, MEASURED by our programs.

## 1. What is shared, and what we added to it

| From | Used as it is | Added here, for others to take |
|---|---|---|
| `cloud/settlements`: `people.ts`, `plot.ts` | the record of a people, version 1; plot files pass its `check` | a field `other` beside the shared ones (world, level, growth, waste heat, lamps, band); ten ways of getting about (`MORE`): hop, five, stilt, float, cordsail, cordrotor, paddle, sinker, scull, hull |
| | | plots that hang, float or stand in water carry `need: { hang, high, size }` |
| `cloud/buildings`: `plot.ts` | read, not called: its houses are of beams, roofs and storeys | our makers answer the same question (a lot, its size, age, ruin) in `forms.ts`. Joining the two is work left (section 11) |
| `life-core/anatomy.ts`, `cover.ts`, `stance.ts` | the six makers are records of it, no new code | six records in `makers.ts` |
| `alien-lands`: Sel, Vesper, Lyre | ground, plants, light | two options in `worlds.ts` (`lap`, `cords`), read only when given |
| `living-ground/draw`, `cinematic-light` | tracer and developing step | none |

We used the body builder of `aliens-2` (axes, rings, sheets), not that of `animals-2`: five of the six have rings or rows of limbs, which the first has and the second had not when we began.

## 2. The six

One change to the rules for each, stated openly; everything else follows.

| | World | Level | The one fact | What follows |
|---|---|---|---|---|
| **LATCH** | Sel, cold steppe | 0.05, nests | the brow is a round plate: the maker is the door | cells as wide as their owner, one door each, no street, no lock |
| **TOLL** | rock world | 0.25, worked stone | no light at all: they hear with their feet | walls against noise, ways that are tunes, no window anywhere |
| **UMBREL** | Vesper, sun never moves | 0.45, antique city | a shadow lasts for ever, so light is property | rooms are slots aimed at one point of the sky; frost as old as the walls |
| **PEND** | Lyre, wind never turns | 0.65, sails and trade | they live hanging by one foot | towns on cords, doors below, sail cars down the wind, rotor cars back up |
| **THRUM** | Simmer, air 12 times ours | 1.4, beyond us, machines | their waste heat is what holds the city up | no ground, no front, no floor; petals that let heat go |
| **WEFT** | sea world | 1.7, beyond us, grown | still water has no oxygen | a city built like a gill; tools are bred |

### LATCH (Sel)
1.2 m, about 90 kg, kin of the threestep: two hind legs grown into one, here a stool. Lives in a heap of up to some thousands because the winter is -18 C and heat is shared. Eats turf seed; fears what digs. Works clay with hands and tail, nothing else. Finds its way by smell: each family wets its lip of clay.
**Bold idea:** the brow plate is the door. (Turtle ants do it with their heads, SEARCH 9.) A cell is widened as its owner grows; when the owner dies the door stays shut and the family builds beside it. So a nest carries its dead in its face, and its age can be read in closed doors.
Wears a straw belt and a seed bag. Ruin: rain rounds the pipes to a ribbed bank.

### TOLL (rock world)
0.95 m high, 2.3 m across, about 2.3 t, five limbs: any three carry, two work. Plates of grown basalt over silicone muscle, no eyes. Lives 900 years, few at a time. Eats what vents bring up. Fears nothing alive; hates noise.
**Bold idea:** architecture for the ear. A house is a *quiet*: one room inside a wall that winds round it nearly twice, so that no sound finds a straight way in. A *chord* is a ring of stones each cut to its note. A street is a *melody way*: a stranger is told a tune, not a road.
Moves stone under rafts of glass froth: in a basin the air weighs 410 kg/m3 (ROCK-WORLD.md), so a closed bubble of glass rises, DERIVED: 10 m3 of froth at 150 kg/m3 lifts 2.6 t. Wears rings of glass that chink, so that kin know who comes. Ruins: walls that grew together. The brief of that world says never to mark which boulders live; neither do we.

### UMBREL (Vesper)
2.9 m to the head, 98 kg, four stilts and two long arms, kin of the lampfisher. One tall fan of skin along the back: side on to the sun it is a hearth.
**Bold idea:** the law of light. The sun stands 14 degrees up at this city and never moves. Whoever builds in front of another takes their day away for ever. So nobody may be shaded by more than a quarter (tested), streets climb the one hill that faces the sun, and land in shadow is cheap, frozen and used for ice, meat and the dead. Openings are narrow below, where four close-set feet stand, and wide above, where neck, arms and fan sweep when they turn. Mirror masts sell light to those behind.
Common place: *noon*, rows of leaning warm slabs. No stage: they have all come to look at the same thing.
Wears tool cloths over the back, a bronze girth, a neck ring for each stage of a craft.

### PEND (Lyre)
1.7 m from clasp to chin, 17 kg, kin of the moorling. The wing is a coat, three fingers and a thumb are free at the wrist.
**Bold idea:** the hanging town. Hunters dive from the walls, so the middle of the wind is the safe place. Houses are *bells*, blunt to windward, open below, steadied by a stone. Their field is a net. The harbour is a knot of cords in the still air behind a rib of rock.
Trade: a sail car runs down the wind on two cords. It could not come back, so there is a second car, whose rotor turns its wheels and winds it upwind (real carts have done both, SEARCH in the source list). Goods go out under a tall sail and come home under a propeller.
Wears a sash in the colour of its cord; carries shuttles and a long needle.

### THRUM (Simmer; advanced)
Two metres, about 100 kg, four paddles above, four arms below, no front and no back, four eyes. Tall red frills shed the heat of a quick brain in air of 38 C.
**Bold idea:** a city held up by its own waste heat. DERIVED: in air of 14 kg/m3, a cubic metre 25 K warmer lifts 1.05 kg. An envelope of 100 m radius carrying 4 800 t (3 000 of them, 1.6 t each with rooms and stores) needs to be about 40 K warmer, and leaks some 5 MW; they give off 66 MW. So the city has not to make heat but to lose it: the petals at the crown stand open, and a festival makes a quarter rise. (Fuller's floating spheres are the known ancestor of the idea, SEARCH.)
The city is a froth: each new envelope is pressed on where there was still air. Homes hang below in the cool on strings, open all round. Works sit inside, high, where it is hot. Freight falls by weight and rises again under a hot skirt. Ruin: when the last leave it cools and lies down: ribs in a ring on the ground.
Wears wet sleeves, a ring of tools, a flask of cold.
100 000 of them at 22 kW each is 2 GW; a full world of 1e10 would be 2e14 W, K = 0.83 (we are near 0.73).

### WEFT (sea world; advanced)
2.4 m, 140 kg, a flat swimmer that sculls with its hem. Four pairs of arms grade from two that hold to the finest, which stitch and seed. Its skin is its voice.
**Bold idea:** the city as a gill. DERIVED: sea water holds about 8 g of oxygen in a cubic metre; 100 000 swimmers of 140 kg at 0.07 mg/kg/s use about 1 kg a second, so some 400 m3 of water, a river's worth, must pass through every second even if a third is taken out. No lane may end blind, walls stand along the stream and are pierced, and no house stands in the spent water of another by more than the record allows.
Nothing is made. Walls are bred from things that lay down lime, and grow by a living rim that someone must always tend. Ships are bred from grazers. New kinds are tried in the *nursery* before they may meet the sea. Downstream of each city the fed water blooms, in bands that follow the currents: from orbit it is the only sign, and it is written over a whole ocean. Steering a hundredth of the sunlight of such a sea is some 6e14 W, K = 0.88.
Wears a cuff that drinks from it and gives light, and buds that graze its back clean.

## 3. Loved places: rules we kept

1. One law, felt everywhere: a visitor should be able to guess it. 2. An edge, a middle, a landmark and a way in (Lynch, SEARCH). 3. Something unfinished, something mended, something shut. 4. The makers seen at work, small against what they made. 5. No ornament without a cause; no glowing lines; no two houses alike without a cause for being alike.

## 4. Records and dials

`records/*.json`, listed in `records/index.json`. `wrong(p)` says what does not hold together. `who(world, seed, { imaginedPeople, rarity, level })` answers who lives there: `rarity` is the share of fit worlds that ever had makers (0.02 unless said), `level` the highest allowed; each step up is met about three times less often (OURS).

## 5. How a town grows (`grow.ts`)

One history for all six; it knows no names.
1. The land gives **fields** (`lands.ts`): sun, height, water, warmth, noise, lee, stream. The record weighs them.
2. Plots come one by one along an S-curve of years. Each takes the best of 420 tried places: liking, nearness to what stands, no overlap, and the **cone** rule: a cone in one direction in which a neighbour may be covered only so far. The same rule is shade for the Umbrel, wake for the Pend and spent water for the Weft.
3. Fliers' envelopes instead press against each other like bubbles.
4. **Ways** are the cheapest line for the people's own way of walking, over the real ground and round buildings; use makes them cheaper, so they join.
5. Each lot keeps its year and its reason in words. An earlier year is exactly a part of the later town (test).

`raise.ts` writes the result back into the land: ground levelled under buildings, hollowed and bare along ways, dry there for plants, through the one `Site` everything else reads.

## 6. Buildings (`forms.ts`, 31 designs)

`outlines-1-first.png`: first sheet. `outlines-2-changed.png`: 24 kept, 7 redesigned, none dropped. Every maker takes size, seed, `done` (half built), `ruin` and `fine` (detail).

| Changed | From | To |
|---|---|---|
| seed store | a potter's jar | flasks grown together |
| quiet | an igloo of bricks | a double winding wall under leaning slabs |
| float yard | party balloons | a raft of glass froth in nets |
| envelope | one hot-air balloon | a froth of them |
| sinker | a bomb with fins | freight on a spine under a pleated skirt |
| nursery | street lamps | pods on stems bent by the stream |
| noon | a Greek theatre | rows of slabs, no stage |

## 7. Rounds

Eight rounds. A fresh judge who had seen nothing before looked in rounds 2, 3, 5, 7 and 8; rounds 1, 4 and 6 were judged by the maker. Pictures of rounds 1 to 6 are in `rounds/`; rounds 7 and 8 are the final set.

| Round | Said | Done |
|---|---|---|
| 1 | drainpipes for a nest; no light reached the rock world; water like milk | clay packed over the cells; lava raised to its rim; clear ocean water |
| 2 | "a human in costume"; a Greek theatre; doors with torn edges; fliers all one doll; nobody's hands touch anything | the Umbrel got four stilts and one sail; slabs for a stage; clean openings (`pierce`); more poses |
| 3 | "a concrete car park"; the Toll a lump in the dark; too many ropes | bays of uneven width, height and depth, roofs with growth, cloth, stores; seeps of lava as lamps; a third of the cords |
| 4 | upper floors of a ruin hang in the air; the rock town cannot be read | what has no wall under it falls and lies in front |
| 5 | hands do not touch the work; second figures idle; light in water flat | limbs reach to named points (`touch`); light through a moving surface; camera and sun moved |
| 6 | the Pend shows no face | a new picture: it splices a cord, face and hands to us |
| 7 (towns) | houses hover off the slope; the sea town is empty; the rock town is still dark; ruler-straight cords | plinths into the hill; a school and a ship; the town shown by sound; cords slant and sag |
| 8 (all) | six different peoples: yes. First the hanging town (would hang it on a wall), the Pend, the floating city; last the Toll by light. Nothing copied outright. Still wrong: rims of cells are polygons, the Thrum stands too upright and stiff, the panel is cardboard, the Umbrel's grip is loose, houses from the air are one module, eyes of the Pend are too human | left for the next pass |


## 8. Other bands

| People | Band | What shows |
|---|---|---|
| Latch, Umbrel, Pend, Thrum | 10 um | own warmth, Planck's law, temperatures in `bands.ts` (OURS, from use and climate): nest 8 K above the plain, sunlit fronts against frost, warm bells, a city 50 K above the cloud tops. APPROXIMATE: the air between is left out, and Simmer's thick air would dim all of it from far |
| Toll | sound | one knock, brightness by hardness and angle, colour by the time of return. Froth and rope give almost nothing back |
| Weft | blue against green light from orbit | bloom |

A change of band redoes only light: shapes and hiding stay.

## 9. Cost

| Town | Plots | Grown in, ms | Record of the town, kB | Triangles near (1) | middle (.5) | far (.25) |
|---|---|---|---|---|---|---|
| latch | 74 | 696 | 144 | 3221 k | 1062 k | 520 k |
| toll | 42 | 339 | 109 | 403 k | 266 k | 214 k |
| umbrel | 120 | 1344 | 124 | 2259 k | 1594 k | 404 k |
| pend | 64 | 225 | 20 | 389 k | 180 k | 115 k |
| thrum | 24 | 3 | 8 | 21678 k | 1997 k | 1577 k |
| weft | 84 | 1013 | 123 | 2676 k | 1259 k | 468 k |

COUNTED; the town is all its lots at one level, as if each were near. Real views mix the three: the final pictures hold 0.3 to 3 million triangles of buildings.

- **Growing** a town takes 0.01 to 1 s on one core of this machine (MEASURED) and is done once; its record is 8 to 150 kB and any building can be made from it again.
- **The most dear** is the floating city near by: thousands of rooms on strings. In the engine a string must be a handful of shared rooms placed many times.
- **Levels:** `fine` 1 near, .5 middle, .25 far; from 1 km a town should become a stored pattern of the same plan (not built). From orbit it is the share of each picture cell covered by its lots (`orbit.py` does this).
- **Makers:** one body is 50 000 to 230 000 triangles near, 8 000 to 20 000 at the coarse cells used for crowds.
- Pictures: 1600 x 1000 at 30 samples takes 2 to 8 minutes on four cores. No graphics card was measured.


## 10. What can be remixed

- **Records:** `between(a, b, t)` mixes any two; all 36 mixes at 0.3 pass as records (test). Not every mix is a good town: words, lists and forms come from the nearer one.
- **Ranges that hold:** plots 12 to 120; `gap` 0 to 5 m; cone slope 0.1 to 0.3; share 0.15 to 0.6.
- **Parts by name** (`design(people, form)`): any of the 31. `shape.ts` lends lofts, shells, stones, courses, cords and clean openings (`pierce`) to anybody.
- **Bodies:** the six are points in the space of `life-core`; `stray` walks away from them.
- **Still one-offs:** the six lands of `lands.ts` are written by hand; the scenes choose their lots by number.

## 11. What must still be built, and what gives each away

1. **Join `cloud/buildings`.** Our makers and theirs answer one interface in two ways. Its structural check should judge ours; nothing here has been checked for strength, only for clean geometry.
2. **Real land.** The six grounds are made by hand in the spirit of their worlds. `settle` needs only a height and fields, so solved land can be given to it, but that has not been done.
3. **Motion.** Nothing moves yet: no clip of a maker, a sail car or a turning rotor. The bodies are ready for the shared motion system.
4. **Shade in the heat view** is by the slope of a surface, not by what stands in front of it, so the frost strips of the Umbrel show only from orbit.
5. **Signs of life** are few: no smoke or its like, little washing, no children, no dirt where many feet stand.
6. What gives each away: LATCH, rims are a little too round and alike. TOLL, in light it is hard to read (that is the truth of its world; use the sound view). UMBREL from the air, rows still like a model; the hill is bare of fields. PEND, cloth of the bells has no seams near by. THRUM, metal and enamel lack scratches and writing; from far, balloons. WEFT, the shells are smooth at a hand's width; no small life grows on them.
   The last judge added: belts, bands and cuffs recur on every people, a habit of ours and not of theirs.
7. Latch, Pend and Toll cannot be seen from orbit, and the pictures say so.
8. `bands.ts`: temperatures are ours, not solved from a balance of heat, except the warmth of an envelope, which is (test).
