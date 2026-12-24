# Space stations and great works, from ideas truly studied

Twenty-five kinds from one maker, six of them as places one can walk through, a yard, and one left empty and still turning. Code: `photoreal/tools/objects/space-builders/` (a branch of `cloud/space-builders`: its records, tracer and parts, with new files beside them). Pictures: branch `cloud/space-stations-images`. Sources: `space-stations-sources.md` (S1 to S73) and `space-builders-sources.md` (B1 to B66).

**How far to trust it.** The network refused every site, so **no study was opened**: 24 sources are known from their abstracts, 46 from search extracts, 3 are our own sums. DERIVED: worked out in `src/holds.rs` or `src/budget.rs`, with tests. PRIOR: from memory. OURS: a choice.

Everything here stands under `people` and `imaginedPeople`, off by default. The engine has no hook for them yet, so an untouched sky is unchanged.

## 1. What was taken, and what was found wrong since

| Idea, who | Taken for form | Fault found later, and what we did |
|---|---|---|
| Wheels for weight: Noordung 1929, von Braun 1952, Langley 1962 (S1 to S4) | `first-wheel`, `hexagon` | 3 turns and more a minute at under 40 m: a runner changes weight by 100 % and more. Kept small and old |
| Globe: Bernal 1929, O'Neill (S6, S7) | `globe-with-farms` | A turning globe is not steady by itself (S10, S12). A bare ball has 1.00 in our measure, neither steady nor not; the row in the table treats it as a drum with its weight at the waist, which is what would save it |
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

| Thing | Radius, m | Turns a minute | Pull, g | Stuff | Hull, m | Largest radius for the stuff | Steady (>1) | Head lighter | Runner 5 m/s with, against | Sideways at 5 m/s | Shield, t/m2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hexagon | 2.3000e1 | 2.52 | 0.16 | aluminium alloy (known) | 0.011 | 3.5e4 m | 1.99 | 7.4 % | 3.33, 0.03 | 165 % | 0.1 |
| first wheel | 3.8000e1 | 2.81 | 0.34 | aluminium alloy (known) | 0.018 | 1.7e4 m | 1.99 | 4.5 % | 2.09, 0.31 | 89 % | 0.1 |
| long way | 1.0400e2 | 2.41 | 0.67 | aluminium alloy (known) | 0.045 | 8.4e3 m | 1.99 | 1.6 % | 1.42, 0.65 | 38 % | 0.7 |
| pair on a line | 1.8600e2 | 1.35 | 0.38 | carbon cable in resin (known) | 0.016 | 2.0e5 m | 1.99 | 0.9 % | 1.42, 0.66 | 38 % | 0.2 |
| short drum | 2.5000e2 | 1.89 | 1.00 | good steel (known) | 0.089 | 7.8e3 m | 1.20 | 0.7 % | 1.21, 0.81 | 20 % | 10.0 |
| folding baton | 4.9000e2 | 1.35 | 1.00 | carbon cable in resin (known) | 0.030 | 7.7e4 m | 2.00 | 0.3 % | 1.15, 0.86 | 14 % | 0.2 |
| globe (as a drum) | 2.3000e2 | 1.97 | 1.00 | good steel (known) | 0.031 | 7.8e3 m | 1.38 | 0.7 % | 1.22, 0.80 | 21 % | 4.5 |
| wheel valley | 8.6200e2 | 1.00 | 0.97 | aluminium alloy (known) | 0.419 | 5.8e3 m | 1.99 | 0.2 % | 1.11, 0.89 | 11 % | 4.5 |
| rubble bag | 9.0000e2 | 0.51 | 0.27 | carbon cable in resin (known) | 0.133 | 2.9e5 m | 1.24 | 0.2 % | 1.22, 0.80 | 21 % | 45.0 |
| paired valleys | 1.6000e3 | 0.68 | 0.82 | good steel (known) | 0.291 | 9.6e3 m | 0.24, paired | 0.1 % | 1.09, 0.91 | 9 % | 5.0 |
| nanotube drum | 4.6000e5 | 0.04 | 1.00 | carbon tube bundle, long (none) | 4.997 | 1.7e6 m | 0.09, paired | 0.0 % | 1.00, 1.00 | 0 % | 10.0 |
| open ring | 1.0000e6 | 0.03 | 1.00 | carbon tube bundle, long (none) | 19.248 | 1.7e6 m | 1.94 | 0.0 % | 1.00, 1.00 | 0 % | 100.0 |
| great ring | 5.0000e6 | 0.01 | 1.00 | invented hoopstuff (none) | 45.962 | 6.4e6 m | 2.00 | 0.0 % | 1.00, 1.00 | 0 % | 100.0 |

- **Steady** is the moment about the axis over that about a diameter. Under 1, a body that loses any energy tips end over end. A drum shorter than 1.3 radii passes (S10); the net world was first drawn 1 500 m long, came out at 1.00 and was cut to 1 100 m.
- **A long ring made of known stuff** ends near 8 km radius for steel at 1 g, near 80 km for carbon cable, loaded with nothing but itself.
- **Heat.** All power and all sunlight let in must leave. Areas are in `cargo run --release -- budget`, and the makers read them from there.

| Record | Power, W (K) | Collector, m2 | Radiator, m2 at K | Spin | Stress, MPa | Margin | Mass, t | Brought a year, t |
|---|---|---|---|---|---|---|---|---|
| bag-roost | 6.140e8 (0.28) | 6.169e5 | 7.622e5 at 300 | 116.9 s | 2400.0 | 1.00 | 5.106e8 | 1.200e3 |
| cloud-raft | 2.800e7 (0.14) | 1.065e5 | 7.055e4 at 320 | none | 125.0 | 7.20 | 1.548e4 | 3.600e2 |
| long-way | 1.120e6 (0.00) | 4.972e3 | 1.390e3 at 300 | 24.5 s | 250.0 | 1.00 | 5.885e4 | 8.400e1 |
| pair-valleys | 4.020e10 (0.46) | 1.240e7 | 4.512e7 at 310 | 88.9 s | 1200.0 | 1.00 | 6.773e8 | 2.400e4 |
| vault-town | 2.350e7 (0.14) | 1.424e5 | 2.591e4 at 320 | none | 70.3 | 2.13 | 5.465e3 | 2.800e2 |
| wheel-valley | 2.600e8 (0.24) | 1.113e5 | 3.355e5 at 300 | 58.7 s | 200.0 | 1.00 | 1.059e7 | 1.200e3 |

How the makers meet it: the wheel's fins and cells are within 30 % of their areas (tested). The ship and the net world read theirs. The paired valleys have no fins: each drum must shed 4.0e10 W, and its whole outside (45 km2 of hull, 45 of glass, 16 of ends) at 290 K sheds 3.8e10. So it **only just fails to close**: it would run a few degrees warm, or need fins or less sun. The raft's cap of cells covers its need and its heat goes into the wind. The cave town's cells (14 ha) are **not drawn** at size: a dozen stand for them. The raft can lift about 96 000 t with .36 kg a cubic metre; its bag, town and stores come to a sixth of that. What is left is about 200 kg for each square metre of land: light soil in thin beds and a shallow lake, no more. **Real houses of stone would sink it**; ours must be foam and cloth under their limewash.

## 3. How things move there

The laws are tested in `src/holds.rs` and worked out a second time in `motion_sheet.py` (picture `motion-sheet.png`).

| Place | Ball up at 10 m/s comes down | Ball thrown 15 m/s, 45 degrees: with the spin, against | Rain from half way up drifts | Rain leans at the floor | Warmth lost to the axis | Cloud from (5 K spread) |
|---|---|---|---|---|---|---|
| long way | +6.8 m along the spin | 20.7 m, 40.5 m | -32 m in 14 s | 22 degrees | 0.3 K | never |
| pair on a line | +11.9 m along the spin | 35.7 m, 70.6 m | -44 m in 31 s | 17 degrees | 0.3 K | never |
| short drum | +2.6 m along the spin | 18.4 m, 30.3 m | -52 m in 25 s | 15 degrees | 1.2 K | never |
| folding baton | +1.9 m along the spin | 19.9 m, 28.9 m | -74 m in 47 s | 11 degrees | 2.4 K | never |
| globe (as a drum) | +2.7 m along the spin | 18.2 m, 30.4 m | -50 m in 23 s | 15 degrees | 1.1 K | never |
| wheel valley | +1.5 m along the spin | 21.5 m, 28.8 m | -100 m in 81 s | 8 degrees | 4.1 K | never |
| rubble bag | +10.1 m along the spin | 64.7 m, 109.2 m | -102 m in 162 s | 8 degrees | 1.2 K | never |
| paired valleys | +1.4 m along the spin | 26.1 m, 33.1 m | -137 m in 162 s | 6 degrees | 6.4 K | 858 m |

- **Weather.** Air that rises toward the axis cools by g(h - h2/2R)/cp. In the paired valleys that is 6.4 K at most, so cloud can form from about 860 m up when the dew point is 5 K down, from about 620 m at 4 K. In the wheel and the net world it cannot: only mist and sprinklers. So only the paired valleys have cloud in our pictures. No study of weather in a turning habitat was found (S66); wind is left out.
- **Rain** falls behind the turn and leans 6 degrees at the ground in the valleys, 22 in the small ship.
- **A brook** along the axis runs as at home. One round the drum needs a bed that falls outward; its water weighs more with the spin and less against it.
- **Birds** weigh less flying against the spin and nothing at the floor's own speed: 90 m/s in the wheel, 48 m/s in the net world.

## 4. One maker

- `records/kinds.json`: a kind is a list of parts with values. `src/kinds.rs` knows 23 parts: line, truss, cabin, tank, tanks, torus, poly, spokes, ball, drum, cone, stack, lobes, cells, field, fins, docks, sheet, stays, dish, rock, track, halls. A part reads only its own values, so it can be lent to any kind.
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

Shown in `mixes.png`: the short drum with the globe's farm rings and the depot's shade; the same mix moved to a red star with a third of the light (cells three times as wide, farms lit by lamps at our colour); and the short drum as winged people would order it (grown shell, long soft ends, dishes to land on, frills for heat). Areas in a mix are set by hand in the record, not yet worked out from its budget.

Still one-off: the plan of rooms in the ship, the keel of the raft, the end terraces of the net world.

## 5. The six places

| Place | Whole | At the dock | By day | At night, where someone lives |
|---|---|---|---|---|
| **Wheel valley**, 10 000 people | ring under a mirror; still shield of slag brick with one stretch open where work goes on; cranes and stores on the rim | hub from below, valley behind it through the glass | brook, two ways, steps of houses by age, green walls; the land climbs until the roof hides it | supper on a roof, the valley's lamps going up behind |
| **Paired valleys**, 400 000 | three valleys, three windows, open mirrors, a pair that turns against it | still collar on the sunny hub, tugs | a village, two valleys overhead with rivers, hills climbing the round end, thin cloud | a festival: paper lamps, friends at the rail |
| **Net world**, 60 000 winged people | rubble in a net, cabins outside on it, a dish on its own joints | spindle with lit windows, frills, pods | towers of dishes, lines between, fliers, land curling up | the lit towers from a ledge |
| **Cloud raft**, 6 000 | clear bag over a sea of cloud, mills on a long line below | keel, gangways, airships | a bowl of terraces round a lake, sails on it | supper, the lights of the bowl, the net against the sky |
| **Vault town**, 3 500 | pit with mirrors on its lip and a second mirror hung above | pad, lander, rover, crew | four shafts of sun, towers a low pull allows, lamps in the far reaches | one alone at the rail |
| **The long way**, 120 | ring, tanks, a world going by | taxi at the still hub, two outside | a hall whose floor climbs, sun through the roof bars, long table | the same table by lamplight |

Seen from one side one can tell age: roofs and shutters and thick walls in the old parts, flat garden roofs in the new; the shield's open stretch; added sheds. A part shut off is **not** shown as such, only the empty ship.

## 6. The making and the leaving

- **Yard** (`yard2`): the ship's ring at 58 %. Work goes round the ring: frame, then skin, then panes, then blankets, each trade a fifth of the way behind the last. Arms hold plates, people bolt them, tugs bring stacks, tanks and beams.
- **Traffic by the clock**: every tug and dock is placed from seed and number; positions as a function of time are done for the turn of each world and for the approach clip only. **Tugs stand still in the yard.**
- **Left** (`left=300`): the same ship 300 years after its people went. From that one number: blankets lost in strips (half life 83 years), panes (180), side lights (347), half of the wings, taxis gone, chairs knocked over, cups still on the table, plants dry, soil in the corners. It still turns, for nothing slows it. The lives are OURS.

## 7. Light

Hard sun; shade filled only by the world, the hull and what mirrors throw. True levels: sunlit white 133 klx; under the wheel's roof about 60 klx at noon; street lamps 2 600 lm, so 20 to 60 lx on a path; night pictures are exposed 9 to 10 stops more than day ones, as a camera on a stand would. Stars are drawn at true brightness and so are lost in every day picture. Nothing is lifted.

*Approximate:* air scatters once; light by bounces is capped; the light of mirrors is given a direction and a softness (.3 to 1.3 degrees) and not traced through each pane; cloud inside is marched with three steps to the light; the thick air of the raft's world is one haze of three colours with a height field of cloud; people are simple bodies without hands.

## 8. Cost as counts

`cargo run --release -- counts`: things and triangles in sight at 3024 x 1890, all and with levels: whole above 700 px, then about three pixels a triangle, a box of 12 below 14 px, a point below 1.5 px; large meshes cut in tiles by the same rule. Counts, not times.

| View | Meshes held, triangles | Placed | In sight | Triangles in sight | With levels | Near, middle, boxes, points | Lamps |
|---|---|---|---|---|---|---|---|
| wheel-1-whole | 11.1 M | 29966 | 29783 | 114.4 M | 1.93 M | 8, 15219, 12773, 1783 | 20 |
| wheel-2-dock | 11.1 M | 29966 | 11305 | 34.5 M | 1.36 M | 8, 5205, 6092, 0 | 20 |
| wheel-3-day | 9.9 M | 18423 | 2950 | 17.7 M | 2.54 M | 15, 2599, 336, 0 | 0 |
| wheel-4-night | 9.4 M | 18004 | 2224 | 12.2 M | 2.36 M | 12, 2073, 139, 0 | 1601 |
| pair-1-whole | 11.5 M | 35411 | 35205 | 798.7 M | 1.52 M | 12, 5141, 30052, 0 | 0 |
| pair-2-dock | 11.5 M | 35411 | 3609 | 72.8 M | 0.92 M | 9, 3080, 520, 0 | 0 |
| pair-3-day | 11.2 M | 43456 | 12635 | 338.6 M | 4.11 M | 11, 10062, 2562, 0 | 0 |
| pair-4-night | 10.9 M | 46160 | 13018 | 314.2 M | 4.01 M | 13, 8663, 4342, 0 | 96 |
| bag-1-whole | 0.5 M | 20204 | 20204 | 153.3 M | 3.44 M | 4, 14205, 5995, 0 | 0 |
| bag-2-dock | 0.5 M | 20204 | 8674 | 65.9 M | 3.88 M | 4, 8666, 4, 0 | 0 |
| bag-3-day | 4.0 M | 15871 | 1469 | 26.6 M | 2.78 M | 8, 1432, 29, 0 | 0 |
| bag-4-night | 4.0 M | 15872 | 1600 | 23.5 M | 2.76 M | 9, 1566, 25, 0 | 3859 |
| raft-1-whole | 6.0 M | 2613 | 2613 | 58.5 M | 0.26 M | 1, 1414, 1198, 0 | 0 |
| raft-2-dock | 6.0 M | 8145 | 735 | 17.4 M | 0.38 M | 1, 650, 84, 0 | 0 |
| raft-3-day | 6.0 M | 6291 | 2152 | 42.7 M | 2.59 M | 10, 2043, 99, 0 | 0 |
| raft-4-night | 6.0 M | 6342 | 2091 | 42.4 M | 2.24 M | 9, 1987, 95, 0 | 244 |
| vault-1-whole | 1.9 M | 10615 | 2752 | 19.9 M | 0.59 M | 4, 1323, 640, 785 | 35 |
| vault-2-dock | 1.9 M | 8737 | 1416 | 10.5 M | 0.39 M | 4, 228, 402, 782 | 35 |
| vault-3-day | 3.4 M | 14694 | 5429 | 62.2 M | 1.42 M | 8, 3684, 1737, 0 | 35 |
| vault-4-night | 3.3 M | 14312 | 4718 | 51.3 M | 1.97 M | 14, 3721, 983, 0 | 409 |
| cycler-1-whole | 3.6 M | 51 | 51 | 4.1 M | 0.45 M | 3, 48, 0, 0 | 0 |
| cycler-2-dock | 3.6 M | 51 | 18 | 1.4 M | 0.22 M | 3, 15, 0, 0 | 0 |
| cycler-3-day | 3.3 M | 50 | 11 | 0.7 M | 0.29 M | 4, 7, 0, 0 | 144 |
| cycler-4-night | 3.3 M | 50 | 11 | 0.7 M | 0.30 M | 3, 8, 0, 0 | 144 |
| yard | 0.9 M | 2 | 2 | 0.8 M | 0.29 M | 2, 0, 0, 0 | 20 |
| left-1-whole | 1.9 M | 51 | 51 | 2.0 M | 0.44 M | 3, 48, 0, 0 | 0 |
| left-2-hall | 1.8 M | 50 | 10 | 0.3 M | 0.17 M | 2, 8, 0, 0 | 0 |

So 0.2 to 4 million triangles a view and 1 500 to 14 000 things in sight for interiors, up to 35 000 for a whole drum. The heaviest are the wide lands: beyond 1.5 km the ground should carry its woods and fields as a map (section 9), which would take away most of the middle column. Lamps: up to some 4 000 placed, but only those within 32 to 64 m of a pixel matter (3 to 20), the rest are glow.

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

Twelve rounds were drawn; small pictures of each are in `rounds/` of the picture branch. Judges were fresh each time (a model that saw only nameless pictures, never these notes). P is their mean mark for "photograph" out of 10 over the pictures shown, which were not the same ones each time, so P compares rounds only roughly.

| Round | Judged | P | What it said gives us away | What was changed |
|---|---|---|---|---|
| 1 | by the maker | - | sun behind the wheel; night corners empty or blocked | sun and views moved; a terrace to live on in every place |
| 2 | 14 pictures (some of round 1) | 3.5 | thin things break into dots; blind white panes; faceless people; copied houses | fewer blind panes, green walls, twice as many houses, faces |
| 3 | 10 | 3.5 | gravel look on shaded floors; pit wall like card; mannequins | broken rock at the pit, thicker net of ribs |
| 4 | with round 5 | - | - | people in cloth with weight on one leg |
| 5 | 12 | 3.8 | dolls; hard black shade; no wear on the pad | noise filter that knows a floor seen aslant (the largest single gain); dust and tracks on the pad; arms joined to the raft's hull |
| 6 | 7 | 4.6 | net world's dock has no scale; plates float off the empty ship | lit windows, ribs, more pods |
| 7 | 7 | 3.3 | towers float in black; dolls | lamps on the cave's roof, heads and necks |
| 8 | 7 | 3.6 | planters like confetti; flat patches on the hill | rock only where it is steep |
| 9 | 6 | 3.2 | end of the drum has no build to it; net of the raft too thin | - |
| 10 | 6 | 3.2 | discs of dust on the floor; people; the pit's rim | dust gathers at the walls |
| 11, full size | 15 | 4.5 | dolls; confetti of panels on the drum; portholes pasted on; leaning towers | calmer panels, framed portholes, straight towers that taper, ragged edge to the open shield |
| 12, full size | 11 | 4.2 | dolls; towers alike; white plates askew on the empty ship; black round windows | none: stopped here |

Would they live there (0 to 10): raft by day 7 to 8 every time, wheel by day 6, 7, 8, paired valleys by day 5 to 8, ship's hall 3 to 6, net world 2 to 5. Judges mostly read the size of the interiors within a factor of about two; the outsides were read too small, the wheel by about four times, the net world by seven to twenty.

**Said plainly:** the mark for "photograph" stayed near 3.5 through ten rounds and reached 4.5 and 4.2 in the last two, mostly because those were drawn at full size with more rays. The best are the ship from outside and the yard (6 to 7), the wheel and the raft's town (5 to 6). Pictures with people near the eye never passed 3. The last pass brought nothing that a judge could see, so the next gain must come from new makers (people, thin things, ground texture), not from more passes.

## 11. What still gives each away

- **People.** From nearer than about 8 m they are dolls: no hands, simple faces, stiff necks. The body builder of `cloud/animals-2` should take over.
- **Thin things at a distance** (net of the raft, lattice, planters, glazing bars) sparkle and break up. More rays help; a proper answer is to blend a thing thinner than a pixel by its share of the pixel.
- **Size from outside.** The wheel is read four times too small, the net world up to twenty times. They want more things of our size near the eye, and traffic.
- **Net world:** towers are too alike, the hills have a game-map look, and judges could not tell what its dock is for.
- **Paired valleys:** the village stands on bare paving; the round end needs roads and terraces that lead somewhere.
- **Cave town:** the pit's rim seen from above looks set on the ground, not broken out of it; the hung mirror looks too light for its legs.
- **Ship's hall:** walls too smooth; no doors; windows look out on plain black.
- **The planet behind** (from the base branch): small clouds as even white specks, smeared land, much the same view in every outside picture.
- **Night:** lights are alike, all of one colour; there is no moon- or planet-light in most of them.
- **Not done:** homes in polar ice; wind; tugs in motion; a quarter shut off inside a living city; cells of the cave town at size; stations at other stars than the red one in the mixes; ultraviolet, radio and X-ray.
