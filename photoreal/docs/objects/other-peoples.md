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

ROUNDS

## 8. Other bands

| People | Band | What shows |
|---|---|---|
| Latch, Umbrel, Pend, Thrum | 10 um | own warmth, Planck's law, temperatures in `bands.ts` (OURS, from use and climate): nest 8 K above the plain, sunlit fronts against frost, warm bells, a city 50 K above the cloud tops. APPROXIMATE: the air between is left out, and Simmer's thick air would dim all of it from far |
| Toll | sound | one knock, brightness by hardness and angle, colour by the time of return. Froth and rope give almost nothing back |
| Weft | blue against green light from orbit | bloom |

A change of band redoes only light: shapes and hiding stay.

## 9. Cost

COST

## 10. What can be remixed

- **Records:** `between(a, b, t)` mixes any two; all 36 mixes at 0.3 pass as records (test). Not every mix is a good town: words, lists and forms come from the nearer one.
- **Ranges that hold:** plots 12 to 120; `gap` 0 to 5 m; cone slope 0.1 to 0.3; share 0.15 to 0.6.
- **Parts by name** (`design(people, form)`): any of the 31. `shape.ts` lends lofts, shells, stones, courses, cords and clean openings (`pierce`) to anybody.
- **Bodies:** the six are points in the space of `life-core`; `stray` walks away from them.
- **Still one-offs:** the six lands of `lands.ts` are written by hand; the scenes choose their lots by number.

## 11. What must still be built, and what gives each away

GIVES
