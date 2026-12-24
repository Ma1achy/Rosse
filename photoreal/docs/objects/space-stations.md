# Space stations and great works, from ideas truly studied

Twenty-one kinds from one maker, six of them as places one can walk through, a yard, and one left empty and still turning. Code: `photoreal/tools/objects/space-builders/` (a branch of `cloud/space-builders`: its records, tracer and parts, with new files beside them). Pictures: branch `cloud/space-stations-images`. Sources: `space-stations-sources.md` (S1 to S73) and `space-builders-sources.md` (B1 to B66).

**How far to trust it.** The network refused every site, so **no study was opened**: 24 sources are known from their abstracts, 46 from search extracts, 3 are our own sums. DERIVED: worked out in `src/holds.rs` or `src/budget.rs`, with tests. PRIOR: from memory. OURS: a choice.

Everything here stands under `people` and `imaginedPeople`, off by default. The engine has no hook for them yet, so an untouched sky is unchanged.

## 1. What was taken, and what was found wrong since

| Idea, who | Taken for form | Fault found later, and what we did |
|---|---|---|
| Wheels for weight: Noordung 1929, von Braun 1952, Langley 1962 (S1 to S4) | `first-wheel`, `hexagon` | 3 turns and more a minute at under 40 m: a runner changes weight by 100 % and more. Kept small and old |
| Globe: Bernal 1929, O'Neill (S6, S7) | `globe-with-farms` | A turning globe is not steady by itself (S10, S12). Ours is marked as such |
| Paired long drums with windows and mirrors: O'Neill (S8) | `pair-valleys` | Later writers drop the windows and swinging mirrors, since one failure darkens all (S8, S10, S11). Kept because day from a mirror is a true and strange light; pairing cures the spin |
| Wheel with a still shield: NASA SP-413 (S9) | `wheel-valley` | 4.5 t/m2 of shield is now thought thin; 7.6 to 11 is asked for far from a world (S13, S14, S25). In a low orbit over the equator hardly any is needed |
| Short drum: Globus and others (S10) | `short-drum` | None found; dull outside, best inside |
| Folded and growing: Lipton and Manchester, Skelton (S18, S19) | `folding-baton`, `blown-lobes` | Joints by the ten thousand; no test at size |
| Stone hollowed: Cole and Cox (S22) | `hollow-stone` | Most such bodies are loose heaps and would fly apart (S23). Ours keeps the stone still and turns a drum inside |
| Heap in a net: Miklavcic, Frank and others 2022 (S24) | `bag-roost` | Needs a carbon net of a size never made; the floor is thick rubble, so shield is free |
| Pair on a line: Gemini 11, NASA/JSC (S20, S21) | `pair-on-a-line` | Swings that need damping; one line is one fault away from loss |
| Lines and hooks: Pearson, Edwards, Moravec, HASTOL, Penoyre and Sandford (S31 to S38) | the turning line, the moon's line | From our ground no stuff is strong enough (100 GPa assumed, 43 measured on short bundles). From a moon known fibre will do |
| Rings carried by a running core: Birch; loops: Lofstrom (S39, S40) | `hung ring` | All stands on machines that may never stop |
| Mass drivers (S41) | `thrower` | Catching is harder than throwing |
| Towns in Venus' air: Landis, HAVOC, Howe (S42 to S44) | `cloud-raft` | 50 km is 75 C; 52 to 56 km is right. Acid: film and glass outside, no bare metal |
| Lava caves (S45 to S48) | `vault-town` | Roof strength is still argued: metres or hundreds of metres. We took 48 m |
| Ice and sea homes (S49 to S51, B39 to B45) | none new | `sea-base` of the base branch stands for them. **Homes in polar ice were not built** |
| Cyclers: Aldrin, Byrnes, Longuski, McConaghy (S52) | `long-way` | The taxi must match its full speed; if it misses, there is no second try |
| Depots and yards (S53, S54) | `depot`, the yard | No size found for a real yard; ours is OURS |
| Mirrors, sails, shades: Znamya, Ehricke, Forward, Early, Angel (S55 to S59) | `second-sun`, `held-by-light` | A sheet that hovers needs a heavy rim or steering (S60). 1.5 g/m2 is the most that sunlight can hold (DERIVED) |
| Open rings: McKendree, Bishop (S61, S62) | open ring 1 000 km, great ring | Nobody has the stuff |
| Shells for thinking, star engines: Bradbury, Shkadov, Caplan (S63 to S65) | swarm, nested shells, pushed star | A mirror over half the sky adds some metres a second in a million years (DERIVED) |

## 2. What truly stands

`cargo run --release -- holds` prints both tables from `src/holds.rs`. Hull is what bears ground and air at the working stress. "known" can be bought today, "near" exists small, "none" nobody has.

HOLDSTABLE

- **Steady** is the moment about the axis over that about a diameter. Under 1, a body that loses any energy tips end over end. A drum shorter than 1.3 radii passes (S10); the net world was first drawn 1 500 m long, came out at 1.00 and was cut to 1 100 m.
- **A long ring made of known stuff** ends near 8 km radius for steel at 1 g, near 80 km for carbon cable, loaded with nothing but itself.
- **Heat.** All power and all sunlight let in must leave. Areas are in `cargo run --release -- budget`, and the makers read them from there.

BUDGETTABLE

## 3. How things move there

The laws are tested in `src/holds.rs` and worked out a second time in `motion_sheet.py` (picture `motion-sheet.png`).

MOVESTABLE

- **Weather.** Air that rises toward the axis cools by g(h - h2/2R)/cp. In the paired valleys that is 6.4 K at most, so cloud can form from about 860 m up when the dew point is 5 K down, from about 620 m at 4 K. In the wheel and the net world it cannot: only mist and sprinklers. So only the paired valleys have cloud in our pictures. No study of weather in a turning habitat was found (S66); wind is left out.
- **Rain** falls behind the turn and leans 6 degrees at the ground in the valleys, 22 in the small ship.
- **A brook** along the axis runs as at home. One round the drum needs a bed that falls outward; its water weighs more with the spin and less against it.
- **Birds** weigh less flying against the spin and nothing at the floor's own speed: 90 m/s in the wheel, 48 m/s in the net world.

## 4. One maker

- `records/kinds.json`: a kind is a list of parts with values. `src/kinds.rs` knows 25 parts: line, truss, cabin, tank, tanks, torus, poly, spokes, ball, drum, cone, stack, lobes, cells, field, fins, docks, sheet, stays, dish, rock, track, halls. A part reads only its own values, so it can be lent to any kind.
- `src/hollow.rs` `Floor`: one description of ground for a wheel, a drum, a strip of a drum, a deck. All that grows or is built asks it where a place is and which way is up. `Valley` furnishes a narrow valley, `src/country.rs` `Country` a wide land.
- `src/homes.rs`: trees by habit (5), houses that step back with roof gardens, by age and by the body that lives there, people, tables, lamps, bridges.
- Places: `wheel.rs`, `pair.rs`, `bag.rs`, `raft.rs`, `vault.rs`, `cycler.rs`, each from its own record of the shared form.
- Light by mirrors (`Via` in `src/globe.rs`): sunlight thrown toward the axis by a ring of mirrors, by one mirror a window, or down a shaft. It is asked for directly like the sun, and shadows, haze and cloud answer to it.

### Another people, the same laws

`bag-roost` is built by winged people 1.1 m tall and 11 kg. From the body follow: a quarter of our weight, no streets, no stairs, homes as open dishes on masts with a bar for feet round each, lines across the sky, gardens hung where nothing weighs, and doors to space that are wider than high. From the same laws follow the net, the spin and the fins.

### What can be remixed

| Record | May vary | Bound together | Lends |
|---|---|---|---|
| `wheel-valley` | radius 250 to 2 500, tube 15 to 150, steps 0 to 4, glass .2 to .45, uses, ages | radius and pull; tube and floor depth | valley, galleries, shield, mirror cone |
| `pair-valleys` | radius 800 to 4 000, windows 2 to 4, mirror angle 15 to 45 degrees, hill | length needs the pair | windows, petals, cloud |
| `bag-roost` | radius 500 to 2 500, spill, body | length under 1.25 radii | net, rubble, roosts, frills |
| `cloud-raft` | radius 150 to 900, rings 3 to 9 | deck height and rim | bag, bowl town, mill line, airships |
| `vault-town` | width, height, roof, pit, steps | roof weight over air push | pit light, towers, mirrors, pad |
| `long-way` | radius 60 to 250, tube 6 to 15, `done` 0 to 1, `left` 0 to 500 years | radius and turns a minute | rooms, tugs, yard cage |
| each kind in `kinds.json` | every value of every part | none checked but by eye | every part |

MIXTEXT

Still one-off: the plan of rooms in the ship, the keel of the raft, the end terraces of the net world.

## 5. The six places

PLACETEXT

## 6. The making and the leaving

- **Yard** (`yard2`): the ship's ring at 58 %. Work goes round the ring: frame, then skin, then panes, then blankets, each trade a fifth of the way behind the last. Arms hold plates, people bolt them, tugs bring stacks, tanks and beams.
- **Traffic by the clock**: every tug and dock is placed from seed and number; positions as a function of time are done for the turn of each world and for the approach clip only. **Tugs stand still in the yard.**
- **Left** (`left=300`): the same ship 300 years after its people went. From that one number: blankets lost in strips (half life 83 years), panes (180), side lights (347), half of the wings, taxis gone, chairs knocked over, cups still on the table, plants dry, soil in the corners. It still turns, for nothing slows it. The lives are OURS.

## 7. Light

Hard sun; shade filled only by the world, the hull and what mirrors throw. True levels: sunlit white 133 klx; under the wheel's roof about 60 klx at noon; street lamps 2 600 lm, so 20 to 60 lx on a path; night pictures are exposed 9 to 10 stops more than day ones, as a camera on a stand would. Stars are drawn at true brightness and so are lost in every day picture. Nothing is lifted.

*Approximate:* air scatters once; light by bounces is capped; the light of mirrors is given a direction and a softness (.3 to 1.3 degrees) and not traced through each pane; cloud inside is marched with three steps to the light; the thick air of the raft's world is one haze of three colours with a height field of cloud; people are simple bodies without hands.

## 8. Cost as counts

COSTTABLE

## 9. What the engine must build

| Piece | Have | Missing | Memory | Cost | Distance | Cheapest that looks right, better |
|---|---|---|---|---|---|---|
| Ground on the inside of a turning thing | `hollow.rs` `Floor` | land tiles whose up is toward the axis; frames that turn (`universe-architecture.md`: a frame of its own) | as planet tiles | as planet tiles | under 30 km | far side as one mesh, tiles near |
| Light by mirrors | `Via` | a sun view for each window or one for a ring of glass; shafts in the coarse volume | 1 to 3 views of 1024 | 1 to 3 depth passes | inside | one view, fixed for a quarter of an hour |
| Many like things | instances | instanced mesh pass with levels | 48 B each | see section 8 | all | groves and blocks as pictures of light and shape |
| Ground seen overhead | same net | fields and streets as a map read by the ground skin | 4 MB a drum | 2 map reads a pixel | 200 m to 10 km | map only |
| Net over rubble | `bag.rs` | drawn as a skin with height beyond 2 km | 1 MB | 3 map reads | all | normal map |
| Lamps by the thousand | cells of 32 m | light cells shared with towns | 8 B a lamp | 4 to 8 lamps a pixel | under 500 m | painted glow on the ground beyond |
| Cloud in a drum | `Sky` | the shared cloud march with a round world turned inside out | noise already there | 24 steps x 2 to the light | inside | flat veil |
| Thick air and sea of cloud | `raft.rs` `Thick` | planet air with other gases and the shared cloud march | tables | as planet cloud | raft | as is |
| State by date | `left`, `done` | the shared clock record of buildings | 16 B | none | all | as is |

Order: frames that turn; instances with levels; ground overhead; mirror light; lamps; cloud.

## 10. Judged rounds

ROUNDS

## 11. What still gives each away

GIVEAWAY
