# Space builders

Stations, ships, bases on moons and under seas, turning cities, belts, a ring, swarms, and one idea of our own. Code: `photoreal/tools/objects/space-builders/`. Pictures: branch `cloud/space-builders-images`. Sources: `space-builders-sources.md`.

**Labels.** ABSTRACT, SECONDHAND: from the sources file. **None of the 66 sources could be opened in this session** (the network refused every host that was tried; only search extracts could be read), so nothing is READ. DERIVED: worked out in `src/budget.rs` or beside it. PRIOR: from memory. OURS: a choice.

## 1. What was taken

| From | Taken | What it made |
|---|---|---|
| Station facts, radiators, docking and hatch standards, Hubble hand rail (1 to 14) | 4.4 m hulls, shield panels standing off the shell, rails of .6 m, yellow for eyes like ours, folded white radiators held edge-on, wings that turn about the beam | `parts.rs`: `module`, `port`, `rail`, `radiator`, `wing`, `truss` |
| Turning habitats (16 to 22) | near one turn a minute at 900 m; soil weighs more than hull; still parts apart from turning ones | `drum-city`: 63 s a turn, .25 m of steel under 9 t/m2 of ground |
| Lunar poles (23 to 32) | sun 1.5 degrees up, shadows 38 times the height, masts on rims, homes under soil, a pad well away with nothing in the line of its dust | `pole` |
| Fibres and tethers (33 to 38) | even stress gives a taper exp(density x potential / stress); a line between two worlds that face each other needs only good fibre | `span` |
| Undersea homes (39 to 45) | inside pressure equals the sea's, so the door is an open pool; red dies in metres; growth on everything | `sea` |
| Swarms and rings (46 to 60) | no solid shells; orbits in order, none at random; 331 K for a plate at 1 au that shines from both faces; a rigid ring round a lone star drifts into it | `swarm`, `far_view.py` |
| Film and photographs (61 to 66) | one small hard sun and one large soft world; no blur by depth on large things; no stars beside a sunlit hull; earthlight 13 stops down | every picture |

Contradictions met: comfort in spin is put at 1 to 2 turns a minute by older and some new studies, 4 to 6 by others (we use .95); beta cloth is reported both as stable and as browning, by batch (we vary it panel by panel).

## 2. Physics first

`cargo run --release -- budget` prints this from the records. Every maker reads its areas from here and tests measure the finished shape against it.

BUDGETTABLE

- **Heat.** Power used, and sunlight led indoors, all leave as heat: radiator plate = heat / (2 faces x .9 sigma (T^4 - Tsink^4)). In water the law is 400 W/m2 K instead (PRIOR for slow natural flow).
- **Hull.** (pressure + ground weight) x R / t + density x (spin x R)^2 = the stress the stuff is loaded to. A margin of 1.00 means that the hull was made just thick enough at that working stress, which already holds the safety factor.
- **Drum city.** Mirror 3.7 km2 as seen from the sun: the inner 63 % leads 3.0 GW of sunlight down the axis, which is about 21 klx over the whole ground (DERIVED, 105 lm/W); the outer panes are cells for .55 GW. Fins hold the axis and the sun in their plane. Four fins stand side by side and see each other, so they are built a quarter larger. No gap for cosmic rays: 9 t/m2 lies between the 7 of water and 11 of soil that source 20 asks for.
- **Great ring.** 5 000 km radius, 300 km wide, wall 115 km, one turn in 74.8 min for 1 g. Steel would bear 3.9e11 Pa, about a hundred times too much. We load an invented fibre, *hoopstuff*, to 1.0e11 Pa at 1 600 kg/m3. Bundles measured in a laboratory reach 43 GPa over their whole area at centimetre length (source 37), so **this material does not exist**. The ring circles its star as a free body with the star outside it. Its day is as long as its turn.
- **Swarm.** Each orbit is a circle with its own height. Heights differ by .03 au / number of orbits, some thousands of km, while collectors are a few km thick, so orbits of any tilt pass over each other. Real paths drift, and holding them needs steering for ever; left alone a swarm grinds itself down (source 57). A solid shell feels no net pull from its star and falls in or buckles. So its owner would keep a swarm. If one wanted land, they would hang thin plates on light or build many small drums.
- **Heat of a swarm.** 331 K at 1 au (DERIVED). At 35 % cover the star is .47 mag fainter and 206 times brighter at 12 um.
- **The strand.** See section 4.

## 3. The ladder, from one generator

A thing is a **record** (`records/*.json`): who (a people), craft (stress borne, density, widest piece, way of joining, cell, radiator), need (bodies, watts each, work, gravity, pressure), place and state. `Rec -> Budget -> maker -> meshes and lamps -> place`.

| Step | Record or place | K | What decides its form |
|---|---|---|---|
| Today | `station-now` | -.11 | what a rocket can lift, 4.4 m wide, bolted along a beam |
| A hundred years on, a moon | `pole-base` | .03 | sun along the ground, dust, rays: masts and buried halls |
| A hundred years on, a sea | `sea-base` | -.04 | held at the sea's own pressure: open pool, legs, growth |
| Yard and turning city | `drum-city` | .35 | spin, soil, sunlight led in, heat led out |
| A world with belts | `belts` | about .95 | each belt at a height with a use, bunched as traffic is |
| Ring | `great-ring` | .93 | strength for its weight |
| Swarm, 2 % and 35 % | `swarm fill=` | 1.89, 2.01 | cover, order of orbits, heat |
| Ours | `span` | .14 for 40 000 bodies at 600 W | two worlds that never turn from each other |

**Four bodies, one need** (`kin who=now|water|wing|cold`): a home in orbit for a small crew under the same sun. A sea people with eight limbs and no front gets globes full of water round a middle, ropes to feel along, frills for heat and no windows. Fliers get one tall room to cross on the wing, perches, glass toward the world, and doors twice as wide as high. Climbers from a cold world who see warmth hang cells in a spun net in the shade of a sheet; they need no lamps we could see, and look alive only in the thermal picture.

## 4. Ours: the strand

Two small worlds, 9.0e21 and 3.5e21 kg, 15 000 km apart, always show each other the same face (a turn takes 4.6 days). A climbing people spun a line from one to the other. Known: such a line keeps its length and needs only strong fibre. Ours: people live along it. At the balance point down changes over, so homes hang mouth toward the first world below it and mouth toward the second above it, and those near it live almost without weight. Seven cords part and join so that one may be cut. With silk of 1.3 GPa at 1 300 kg/m3, loaded to half, the line at the balance point is TAPER times as thick in area as at the ground of the first world (DERIVED, tested). At eclipse the first world hides the sun and the strand shines by its own lamps and by light from the second world.

Ideas noted, not built: a comet farm wrapped in its own ice; a slow cold library in the shade of a giant, seen only in the infrared; collectors that sing their state by their glints.

## 5. How it is drawn

A path tracer of our own in Rust with no packages (`src/`): placed meshes in doubles, triangles in floats, one tree kind for both. The sun is a disc of its true size; planets, the ring and the swarm answer in closed form (`far.rs`, `globe.rs`), with air, cloud and sea. Exposure and film curve are the shared step of `cloud/cinematic-light` (`develop.py`, copied unchanged).

*Exact:* direct sun and lamps with shadows, bounced light to the set depth, Planck's law, Kirchhoff's law, spin and strand mechanics. *Approximate:* air scatters once; cloud is a height field with its own shade; light by bounces is capped at 60 klx/sr for one path; mirrors throw no sun spots; far collectors light nothing; a rod thinner than a pixel is given a wide gloss; lens flare left out.

**Bands** (`band=vis|near|thermal`): materials hold reflectance at 8 wavelengths from .35 to 10.6 um and a temperature, or none, in which case light taken in decides it. Channels: visible .61 .55 .465 um; near 1.65 .85 .64; thermal 12, 10.5, 8.5 um against a black body at 300 K. A change of band redoes all light and no shape. Ultraviolet, radio and X-ray are not done: missing. Reflectances are round values (PRIOR) unless the sources file has them.

**Light:** hard sun, shade filled only by what the world and the hull send back, stars by magnitude at true exposure (so none beside a sunlit hull).

## 6. What we must build

"Have" was checked on this branch and on the branches named.

| Piece | Have | Missing | Seed and inputs | Memory | Cost | Distance | Depends | Cheapest that looks right / better |
|---|---|---|---|---|---|---|---|---|
| Builder's record and budget | `src/record.rs`, `src/budget.rs`; people from `cloud/settlements` | port to TypeScript | record, people, star | 1 kB | under 1 000 operations, once | all | people record v1 | as is |
| Parts and meshes | `src/parts.rs`, `src/mesh.rs` | GPU mesh pass with instances | record seed | 72 B a triangle now, 16 B with packed corners | see section 7 | under 50 km | hard-surface pass | levels by part size on screen / clusters |
| Surface skins | `src/skin.rs` | WGSL | (u, v), object seed | none | 8 to 40 noise octaves a covered pixel, cut by footprint | under 5 km | noise shared with ground | 3 octaves and seams / all |
| Far things as points | `Scene.points` | feed into the point-source pass | orbit list | 32 B each | one splat each | beyond 1 px | star pass | as is |
| Ring ground, wall, air | `src/far.rs` `Ring` | tiles for its ground, same as a planet's | centre, axis, radii, seed | tiles | 2 surface tests, 16 air steps x 14 toward the sun; a table would replace the 14 | all | air table, tiles | table / as is |
| Swarm bands | `src/far.rs` `Swarm` | cull orbits by tile of the screen | number, tilt, fill | 64 B an orbit | 1 quadratic an orbit a ray: 900 at 2 %, 15 700 at 35 %. Must be culled | in system | tile list | glow of cover beyond 1 px / bands |
| Heat view | `heat()` | temperature lag, conduction | light taken in | 2 B a face | 1 sun test | all | bands | as is |
| Star with a swarm | `far_view.py`, `budget::swarm` | two numbers in the star record: share, distance | star record | 8 B | none | all | star spectrum | as is |

Hard surfaces need one addition to the engine: a depth-tested instanced mesh pass whose result the march reads as a stop distance. Build order: records and budget; points and star numbers; mesh pass with four levels; ring as a curved planet; swarm bands with culling; interiors.

## 7. Cost as counts

COSTTABLE

Levels, by size of a part on screen (not in this tracer, which always draws all; counts are what each level would leave): over 1 px a bolt, everything; hand rail under 1 px, drop rails, bolts, cables (about a third is left); panel under 2 px, hull as one turned shape with its skin (about 1/40); whole thing under 30 px, a box of six pictures' worth of sums: area by facing and stuff; under 1 px, a point with that light. Sums keep the light the same from step to step.

## 8. Dials

Nothing is drawn unless asked for. `src/dials.rs` holds `people` (reach in light years from home, year) and `imaginedPeople` (share of systems, how high they stand as K, spread). Both are off by default, and then the function gives no builder for any address, so an untouched sky has nothing added and stays the same byte for byte (tested here on the function; the engine has no hook yet). With them on, what stands at a star is a function of (seed, address, dials) alone. A higher share only adds: a star that had builders keeps the same ones. Limits from surveys for the default when on: under 2e-5 of near stars can have nine tenths cover at 300 K (source 51).

## 9. Records and what had to be added

Read from `cloud/settlements` version 1 without change: `body`, `senses`, `stands`, `craft`, `power`, `time`. Three peoples and one of 2130 were added as files of the same version. Added beside it, in the builder's record and not in the people's: stress borne, density, widest piece, way of joining, cell, radiator temperature, gravity and pressure wanted, sunlight led in, what the radiators look at. Wanted from settlements: `stands.pressure`, `stands.gravity` and a light level by day. From buildings: rooms with sealed walls; none existed when we looked, so hulls here are shells with a lit room behind each window. `cloud/other-peoples` had no people record of its own at our last look.

### What can be remixed

Every record in `records/index.json` with what it is good for. Safe ranges: `piece` 2 to 16 m, `crew` 3 to 200 for stations, `trad` 200 to 900 K, `radius` 250 to 4 000 m for a drum (below 250 m the turn passes 2 a minute), ring `radius` up to stress / (density x g). Bound together: stress and density with radius; body size with hatch, rail and step. Parts lent by name from `parts.rs`: hull, port, window, wing, radiator, beam, arm, tank, craft, suit, box. One-offs still: the four kinds of station have a plan each in code; the bells of the strand; the layout of pole and sea base. A mix of `station-now` with another `join` keeps its plan and changes its skin only.

## 10. Judged rounds

ROUNDS

## 11. What still gives each away

GIVEAWAY
