# Ocean world 4546B

A planet that is all sea. Its only land is polar ice and the islands that living floats, the *porters*, hold up. Code: `photoreal/tools/objects/planet-ocean/src/porter/` (CPU reference, Rust, no outside crates) and `records/beasts.txt`. Pictures: branch `cloud/ocean-world-images`.

**Labels.** SUMMARY (only a search summary of the source was seen) · READ (in this repository) · COUNTED, TESTED (by the program) · DERIVED (arithmetic) · PRIOR (memory) · OURS (chosen). No paper was read in full in this job.

## 1. In short

1. **One change to the rules of the world:** an animal that fills shut chambers with hydrogen. All else follows by sums.
2. **The gas comes from rock.** Water rusts the iron in mantle rock and sets hydrogen free. So a stone is a porter's food as well as its burden, and when the rock is spent the island goes down.
3. **Pressure decides where.** Fresh rock can lift itself only above about 120 m. Deeper, the gas must come from hot springs. That is why land begins at the springs, why it can live on alone near the top, and why no island reaches deeper than 120 m.
4. **An island is an address.** Belt, four-year window, number. Its state at any year is a formula: loading, climbing, breaking, greening, middle age, listing, falling, drowned. Nothing is simulated.
5. **Ten zones** answer to place and depth, each with its own light, ground, danger and residents.
6. Sea, air, ice and orbits stand as physics. Porters, their land and all life are under `imagined_life` and `imagined_land`, off by default.

## 2. The porter

### 2.1 Sums (`porter sums`, `law.rs`, TESTED)

| depth m | bar | mol H2 in 1 m3 | lift of 1 m3, kg | mol to hold 1 kg of rock | times over that fresh rock can give it | pressing the gas, share of burning it | note of a 1 m chamber, Hz |
|---|---|---|---|---|---|---|---|
| 10 | 2.5 | 104 | 1021 | .070 | 5.3 | .010 | 5.2 |
| 60 | 7.3 | 298 | 1020 | .200 | 1.9 | .020 | 8.7 |
| 120 | 13 | 534 | 1020 | .359 | 1.0 | .026 | 11.6 |
| 300 | 30 | 1251 | 1019 | .842 | .44 | .034 | 17.7 |
| 2400 | 230 | 8633 | 1004 | 5.90 | .06 | .054 | 48.9 |
| 5600 | 533 | 16994 | 987 | 11.8 | .03 | .064 | 74.5 |

- *Why hydrogen.* Oxygen is as dense as sea water near 7200 m and lifts nothing there [12]; hydrogen still lifts 987 kg a cubic metre at 5600 m. Molecules take room: `V = RT/P + 1.58e-5 m3/mol`, Z = 1.19 at 300 bar and 1.45 at 700 bar as tabled [20].
- *What rock gives.* 8 % FeO by weight, two thirds of it to magnetite: .37 mol a kg at most (PRIOR for the make-up, DERIVED for the yield). Real rock at sea temperature is far slower than any living thing here must be; that the porter speeds it up is OURS.
- *What springs give.* Ultramafic springs carry 10 to 26 mmol H2 a kg [9]. A spring of 10 kg/s at 16 mmol fills 5 million mol a year: enough to lift 850 t of rock from 2400 m (DERIVED).
- *What pressing costs.* Under 7 % of what burning the same gas gives, at any depth. Pressure is no bar; supply is.
- *Keeping it in.* Fish slow the leak with stacked plates of guanine; without them the wall leaks some hundred times faster [13]. The same plates make the chamber a mirror. That is the look: a silver bubble in clear jelly.
- *Holding on.* Suckers and limpets hold 2e4 to 2e5 Pa [14, 15]. With 5e4 Pa kept for good, a cup half as wide as the chamber can hold a chamber of 1 m radius and no more: grip grows with area, lift with volume. **So a large porter cannot pull. It must sit below and press, or be many.** The family's shapes come from this line.

### 2.2 Its life

It hatches the size of a thumbnail, drifts with a pea of gas, and settles where it hears others. Chambers ring: a chamber 1 m in radius sounds at 49 Hz at 2400 m and falls to 5 Hz near the top (Minnaert). A stone in full lift hums, and the hum drops as it climbs. Larvae steer toward it, and so does the *sounder*, which eats what lives on the stone. It feeds on hydrogen with oxygen from the water, on crumbs its veils catch, and near the light on guests in its skin. It breeds by buds, which stay, and by larvae, which leave. Gas it cannot use it burns or lets go. With age the plates thin and yellow, the jelly clouds, and one day the cup opens: a single dead porter goes *up*, a dead island goes down.

### 2.3 The family

One record of 26 numbers (`body.rs`), one maker. Four kinds are taken through the passes; twelve more stand on the sheet and stay in the list.

| Kind | Chamber | Holds by | Where |
|---|---|---|---|
| hand porter | 4.5 cm, one | pulling | first on any bare stone; young of all look like it |
| sheaf porter | eight slim ones on stalks, 26 cm | pulling | shoulders and tops, where there is room above |
| apron porter | 1 m, flat, sixteen ribs, four veils | pressing from below | the underside; carries most of every island |
| stair porter | six storeys, each younger and smaller | both | ends of the hanging reef, bench of the shore |

### 2.4 What can be remixed

| Number | From | To | Hangs together with |
|---|---|---|---|
| `r` chamber | .02 m | 1.0 m | `press` must be on above `largest(cup)` |
| `long`, `shift`, `blunt` | .7, .55, .35 | 7, 1.9, .9 | long ones want `blunt` over .5 |
| `ribs`, `quilt`, `groove` | 3, 0, .05 | 16, 5, .2 | many ribs with little groove |
| `neck` length | .05 | 4.4 | with `spread` |
| `many`, `spread` / `tiers`, `taper` | 1, 0 / 1 | 14, 1.35 / 13, .93 | one or the other; both at once is not made |
| `veils`, `veil`, `threads`, `thread` | 0 | 5, 5.5, 40, 7 | - |

`blend(a, b, t)` slides between two kinds. Parts that can be lent by name of the number: cup and arms, veils, horn, buds. Limit: `many` with `tiers` is ignored in favour of `many`. Islands are `isle` records, animals are lines of `records/beasts.txt`, plants are makers with hides.

## 3. How land is made (`history.rs`, TESTED)

| Stage | Rule | Takes |
|---|---|---|
| Loading | a block breaks from the ridge flank at 2.3 to 3.8 km; porters settle and fill from springs | 3 to 15 years |
| Climbing | gas grows as pressure falls, so what lifts at 2400 m is sixty times too much near the top. The colony burns the surplus: `gas = gas0 exp(-burn t)`, and depth is where that much is just enough | 6 to 13 years; metres a day, slower toward the top |
| Breaking | the back stands out of the sea, bare and wet | 1.5 years |
| Greening | film, cushions, grass, then trees | 25 years |
| Middle age | rock is eaten from the skin inward; large islands last longer | 100 to 600 years |
| Listing | rock spent, porters die on one side first | 6 to 15 years |
| Falling | once the deck is under, pressure shuts the chambers and there is no way back | **minutes**: 10 to 20 m/s |
| Drowned | stands on the plain at 5.6 km with its dead trees | for ever |

- *A climb is unstable*: rise a little and the gas swells and lifts more. Real climbs go in hops, a rise of tens of metres and then a burst of bubbles. The formula gives the mean path.
- *Paths.* A world without continents has no closed gyres. Trades and westerlies press surface water together near 28 degrees [24]; long ridges hold eight slow eddies in each belt (OURS), and islands spiral into them at .1 to .2 m/s, the pace of pumice rafts [16].
- *How many* (COUNTED, year 1000): 533 afloat (447 in middle age, 56 greening, 30 listing, 2 breaking), 27 climbing, 15 loading, 773 drowned in the last 300 years.
- *Books.* Under every island drawn, porters are hung until their gas equals what the sums of `isle/float.rs` ask. An old island is mostly shut dead chambers in lime and rust, which is why its bulk weighs only 800 kg/m3 (OURS).

## 4. The system (`system.rs`, TESTED)

| Body | What | Far | Round | Radius km |
|---|---|---|---|---|
| 4546 | star, 5100 K, .65 degrees wide in the sky | | | 529 000 |
| 4546A | bare hot rock, a morning and evening star | .290 AU | 63 d | 4 900 |
| **4546B** | all sea | .624 AU | 199 d | 6 900 |
| 4546C | ice giant with a thin bright ring | 1.95 AU | 1098 d | 27 000 |
| moon 1 | 1.07 degrees wide | 210 000 km | 10.4 d | 1 900 |
| moon 2 | 1.30 degrees wide | 95 000 km | 3.2 d | 1 000 |

Day 30 h, 9.3 m/s2, 1.6 bar, 22 C at the surface, 30 g/kg salt, mean depth 5.6 km. The moons stay well inside the limit for moons that go round forward [23] and 4 mutual Hill radii apart. Equilibrium spring tide 12.1 m (DERIVED). A free wave on 5.6 km of water runs 228 m/s, about half as fast as the moons cross the sky, so the true tide differs in size and lag: not solved. No high-pressure ice below: that needs oceans some hundred kilometres deep [1].

## 5. Ten zones (`system.rs: zone`)

| Zone | Depth, latitude | Light | Colour | Ground | Sound | Danger | Residents |
|---|---|---|---|---|---|---|---|
| the Eaves | 5 to 90 m under islands | beams at the rim, black heart, own lamps | silver and gold on blue | none; the reef hangs | hum of thousands, 5 to 9 Hz, felt | falling stone, prybar | porters, rinser, undertow |
| the Long Blue | 0 to 190 m, open | beams, nothing to hold the eye | one blue | none | far hums, bubbles | nowhere to hide | glim, ferry, stairling on stones |
| the Bench | 25 to 60 m, two drowned mountains | green-gold through leaves | gold, rust | rock, sand | crackle of the bed | losing the way | goldstalk, rinser, glim |
| the Rains | 0 to 60 m, 38 to 62 degrees | grey, torn, brown leaves lit through | slate and amber | none | lines humming in the wind | sea of 9 m and more | stormkite |
| the White Roof | 0 to 30 m under ice | pale glow through thin ice, dark ridges | milk green | the ice, upside down | creak, crack | no way up | combrower, roof garden |
| the White Edge | the front, 70 to 78 degrees | curtains in the sky at night | black, white, green | floes | calving | falling ice | skimwing |
| the Dusk | 190 to 1000 m | last blue from above | indigo | none | beat of the bells | being seen from below | hourbell, passing stones |
| the Still | 1 to 5 km | only what lives | black | none | a stone's note, falling | sounder | sounder, drape, stairling |
| the Quarry | 2.3 to 4 km, ridge flank | lit loads of porters | rust, teal | broken mantle rock, chimneys | roar of springs | stones that leave | all young porters, picklock, spring reed |
| the Drowned | 5.6 km under the belts | field of small lamps | bone and blue | pale mud, dead islands | nothing | what comes down | fall-lamp, mourner, drape |

A layer that a table of depths cannot show: two of the ten move. The hourbell's layer climbs from the Dusk to the Long Blue each night, and every climbing stone carries a piece of the Quarry up through the Still.

## 6. Life

### 6.1 Animals: thirteen records, one builder (`records/beasts.txt`, `kit.rs`)

All bodies are grown by the shared builder of `alien-seas-2` (`alien/body.rs`); no animal has a function of its own. Kin share low forward side fins, a banded back, a pale belly and lamps in a row.

| Animal | Length | Where | What it does | Eats |
|---|---|---|---|---|
| rinser | 26 cm | keel | grazes the film off chambers and keeps the mirrors clean | film |
| glim | 10 cm | long blue | silver schools | drift |
| prybar | 2.3 m | keel, stones | levers porters off with two hard arms, eats the gland, lets the rest go up | porter |
| undertow | 23 m | below islands | sifts what an island sheds, follows the same one for years | crumbs |
| stairling | 1.7 m | rising stones | lays eggs in the cracks of a stone at the bottom; they hatch in the light | rinser |
| skimwing | 60 cm | over islands | nests high, flies under water | glim |
| hourbell | 55 cm | dusk | climbs at night; its beat keeps time for the layer | drift |
| sounder | 7.5 m | still | eyeless; hears the note of a climbing stone and waits above it | stairling, porter |
| combrower | 38 cm | under ice | walks the roof on eleven pairs of paddles | ice garden |
| mourner | 1.25 m | drowned | feels through dead gardens | what falls |
| drape | 1.5 m bell | still, drowned | its veils are its net | drift |
| ferry | 40 barrels | long blue | takes the young of others aboard and sheds them under the next island | drift |
| picklock | 70 cm | quarry | steps from porter to porter and carries young ones to bare rock | film |

### 6.2 Plants and what stands like plants

| Plant | Where | Maker |
|---|---|---|
| stormkite | the Rains | `plants.rs`: a sailing leaf, floats, a line and a drag net far below |
| tilefloor | calms of the belts | `plants.rs`: leaves that close to a floor in a calm. `calm` |
| goldstalk, bed tuft | the Bench | `alien/grow.rs`: stalk, tuft |
| roof garden | under ice | curtain, tuft, hanging |
| spring reed | the Quarry | tubes |
| fall-lamp | the Drowned | lampstalk; lives on gas from dead wood |
| wind tree, lee shrub, cushion, grass, creeper | islands | `isle/grow.rs` |

### 6.3 Does the web add up?

For one square metre under a middle-aged island (OURS where marked, else DERIVED). Hydrogen: 1100 kg of rock gives 400 mol over 300 years; burnt at 237 kJ/mol that is 10 mW/m2, against some 13 mW/m2 that sinks past as food in clear ocean (PRIOR, 0.03 gC a day). So **rock alone does not feed the reef.** The rest must come from the light at the rim, through guests in the skin of the outer porters: 200 W/m2 by day on a tenth of the reef at one part in a hundred gives 200 mW/m2. The reef is therefore a rim animal with a dark heart, and the heart lives on what the rim sends in. Grazers may take a tenth (rinser .02/m2), hunters a hundredth (prybar 2e-4/m2), one undertow to an island. Numbers in the records follow this ladder.

## 7. Ideas of our own

1. **Food and burden are one.** The stone feeds what lifts it; land dies when it has been eaten.
2. **The lift.** The stairling uses a climbing stone as a lift for its eggs: laid in the dark where nothing hunts, hatched in the light where food is.
3. **The note.** Chambers ring, and the note falls as a stone climbs. Young steer by it, the sounder hunts by it, and an island in its last years goes flat.
4. **Stormkites.** Plants that live on the difference between a wind that never stops and water that never moves.
5. **The burning shore** (written, not drawn). A listing island leaks hydrogen; lightning lights it, and salt turns the pale flame yellow. On a storm night the oldest islands show from orbit.
6. **Dead porters go up, dead islands go down.** The sea below an old island rains stone and the sky of the deep fills with empty silver.
7. **Tilefloor**: a sea one can walk on, as long as the calm holds.

## 8. Sources

All SUMMARY unless marked.

| | Source | Taken |
|---|---|---|
| 1 | Noack and others 2016; Journaux 2022 on high-pressure ice | no such ice below 5.6 km: springs reach the sea |
| 2 | Blackburn and others 2013, aquaplanet comparison (APE); Schemm and Roethlisberger 2024 | one jet and one storm track in each hemisphere |
| 3 | Chavas and Reed 2019; review of cyclones on sea planets | storms born near 10 to 20 degrees drift west and poleward, no land to end them |
| 4 | Lu and Chavas 2022 | beta limits their size |
| 5 | Babanin and others 2019, Southern Ocean | a grown sea stops growing: 15 m/s gives 5.5 m |
| 6 | Young, Babanin, Zieger 2013; Snodgrass 1966 | swell crosses oceans |
| 7 | Wittenberg 1960; Clark and Lane, man o' war | an animal can make its own gas (carbon monoxide from serine) and keep it from the air |
| 8 | Liggan and Martone 2020, bull kelp | bladders of 5 to 725 ml, mixed gas, the same at every size |
| 9 | Cannat and others 2010; Lang and others 2025; Miller and others 2017, ultramafic springs | 10 to 26 mmol H2 a kg of water; low-temperature experiments are slow |
| 10 | McCollom, by the same search | less hydrogen above 315 C |
| 11 | Petersen and others 2011, Nature | animals do live on hydrogen, through guests |
| 12 | Marshall 1960 and later work on swim bladders | oxygen lifts nothing at 7200 m |
| 13 | Taylor; Lapennas and Schmidt-Nielsen 1977; Ross 1979 | guanine plates cut the leak a hundredfold |
| 14 | Wainwright and others 2013; Ditsche and Summers 2019, clingfish | 20 to 50 kPa on rough stone, 80 to 230 times its weight |
| 15 | limpet review, Open Biology 2020; Grenon and Walker 1981 | 100 to 200 kPa, by glue and not by suction |
| 16 | Jutzeler and others 2014, Havre raft; Bryan and others 2012 | drift .02 to .19 m/s; 80 kinds of rider in months |
| 17 | Johnson and Richardson 1977, sargassum | bladders pushed too deep never come back: the point of no return |
| 18 | Smith and Baco 2003 and reviews | what falls feeds in stages, for fifty years and more |
| 19 | Minnaert 1933 | the note |
| 20 | hydrogen property tables | Z at 300 and 700 bar |
| 21 | Haddock, Moline, Case 2010; Nealson and others 2005 | light is mostly blue-green; its uses |
| 22 | Kaartvedt and others 2019; Warrant and Locket 2004 | the Dusk ends near 1000 m |
| 23 | Domingos, Winter, Yokoyama 2006 | how far a moon can stay |
| 24 | Physics Today on garbage patches; Beron-Vera and others 2016 | why floating things gather, and that it is faster than wind-driven water alone explains |
| 25 | Martin 1974; Teston-Martinez and others 2024, brinicles | tubes of ice that grow as the root of time |
| 26 | Deep scattering layer, reviews | the daily climb; gas floats are what sound sees |
| 27 | Interviews with the makers of Subnautica; talk by M. Nava on Abzu; notes on Avatar: The Way of Water | each place its own light and colour; fear is what is not seen; schools as clouds; living light needs a cause in the water's motion. Nothing of their designs |
| 28 | READ: `sea-islands`, `alien-seas-2`, `planet-clouds-4` in this repository | islands and their books, water and light, animals; the weather of the picture from space |

## 9. Judged rounds

Fresh judges (language models shown only the pictures, never the notes) answered: where am I, what holds it up, does it live, what looks wrong first, would you dive here, a mark of ten as a film still. Pictures of every round are in `rounds/`.

| Round | Said first | Cause found | Done |
|---|---|---|---|
| own 1 to 4 | murk; purple deep; an edge in the haze; grey aurora | water too green, then too clear; store of living light cut off at 5 m; skies held only smooth spectra | water records, store reaches 30 m, aurora in its own lines |
| 1 | "stacked lampshades", 4 to 6 of ten | shares made by flipping low bits of an address are nearly equal, so all porters had the same traits | `pick`: the address is stirred anew; 23 bodies, three ages, turned and tilted; found again in lamps and strewn stones |
| 2 | "each with the same white hot spot"; sounder "a flat cut-out" | mirror too smooth; no light behind the beast | wider gloss, light of a bell above, stairs no longer even |
| 3 | quarry, still and dawn 7; stars "like snow"; mound "a flat black blob" | stars as bright as moonlight; dark rock on a floor where silt falls | stars down, silt on every ledge |
| 4 | (own sums) the climbing stone carried .31 of its weight | one layer of porters lifts a stone of about a metre and no more | generations stand on each other until the books close; the column of silver is the result |
| 5 | planet 7; hull "a hole"; stone "a see-through cage below" | hull shown end on; skirts hid the stone | hull turned, flanks and most of the underside bare |
| 6 | rise 7, quarry 6, drowned and keel 5: "no scale", hull "a placeholder", floats "from one mesh" | nothing of known size under the keel; bare hull; nine bodies a stone | the great sifter passes in front of the lamps; growth on the hull; seventeen bodies |
| 7 | dawn 7, dusk and keel 6, young island 3: foam "like spilled paint"; lone island 4: "razor-hard" horizon; a cube beside the falling island | white water covered eight in a hundred where the wind law gives .7; the sea ended 9 km off; one debris stone too large | foam threshold set on the sum that is drawn; the sea reaches its horizon; debris small |
| 8 | eaves 7 "could pass as a photograph", planet 6, dawn 5: beaches "grey-green plastic"; calm 3: leaves "in grid-like rows", island "a cut-out" | leaves stood on a lattice with a little jitter; sun behind the island; sand had no marks larger than a hand | leaves of three ages thrown and kept where they fit; sun from the side; tide lines, dark fans and old weed on sand |
| 9 | animals 4: skin "painted clay", family 5: "too much one asset", stack at night 6 | one relief of a hundredth of the body length made every skin lumpy | relief at a third of the size and under half the depth, for this world's animals only |
| own 5 | storm belt "without rain", kites like buds, foam like camouflage | seen from down wind; foam knew no wind | seen across the wind; rain from one number; foam in rows along the gale |
| 10 | climbing stone 7 "show first", keel at night 7 "I want to see what is above and below", quarry, still and Bench 6; keel by day 4 "render noise", porter near 4 "a red lump like a placeholder", White Roof 3 "paper cut-outs" | far bodies are thinner than a pixel and drawn by chance; the gland is one plain lump; ice has no thickness | keel drawn with four times the samples; gland and ice left open |
| 11 | dawn 7 "closest to a photograph", speck "nearly photographic" 6, falling island 6, storm 4 "cardboard sails", young island 3 "baubles", White Edge 3 "grey clay", calm still 3 "plastic dishes" | one thick opaque hide on every leaf and stranded float; no wear, no wet film, no thickness of ice | nothing: left open. Breaking up the rows did not lift the calm; its leaf needs a new body |

The judges stayed strict: every solid picture was called a rendering, once was `eaves` said to pass as a photograph. Marks from first to last: climbing stone 6 to 7, keel at night 4 to 7, quarry 4 to 6, still 4 to 6, dawn 7, 5 and 7, calm 3 and 3, keel by day 4 to 6 and back to 4. Judges differ by about two marks on the same picture, so steps of one mean little.

## 10. Cost, as counts

Triangles of one porter by the error allowed on it (COUNTED):

| Kind | .003 r | .01 r | .03 r | .1 r | .3 r |
|---|---|---|---|---|---|
| hand | 49 k | 43 k | 11 k | 4.0 k | 2.6 k |
| sheaf | 140 k | 112 k | 40 k | 15 k | 7.0 k |
| apron | 103 k | 93 k | 24 k | 8.3 k | 5.5 k |
| stair | 128 k | 96 k | 39 k | 16 k | 5.6 k |

Island of 124 m: about 22 000 m3 of gas asked for, some 5000 to 14 000 porters drawn (those shut in by neighbours are weighed, not drawn), 40 to 100 M triangles standing in 4 to 7 M kept. An island's state costs one formula; all islands of the planet at one moment cost 2 belts x 5 x 250 windows = 2500 formulas (each climb asks 40 halvings).

| Distance | Engine draws | May be left out first |
|---|---|---|
| under 3 m | jelly, mirror, gland, seam lines, suckers, veils; jelly as two layers with a depth of its own | threads |
| 3 to 30 m | mirror as wide as the jelly, seams as emission, veils only on the last of each chain | veils |
| 30 to 300 m | a card per porter from eight views, or one mesh of 60 triangles; not made here | lower chain |
| over 300 m | the reef as a height map under the island with mirror share, light and colour | all but light |
| from orbit | one point with the island's light in each band; under a pixel above some 400 km | - |

**What the engine must build.** (1) Copies of about 70 shapes at up to 14 000 places an island, picked by size on screen. (2) A mirror that reads the stored light of the water: the chamber's look is all reflection. (3) Two thin clear layers without sorting trouble: dithered with history, or the mirror alone beyond 3 m. (4) A store of living light in cells: 260 000 cells for a deep view, one source in sixteen porters. (5) `history` and `system` on the processor in double precision, as here. (6) Fall and climb as one height a frame. No simulation, no second tree.

**What cannot be remixed yet:** islands take their outline from `sea-islands`; the hull is a maker with fixed proportions, a one-off.

### Changes in shared files

`isle/see.rs`: foam in rows above 10 m/s of wind, tide lines, smoke, light of the high air in its own lines, lamp reach, foam lace, silt below 200 m, sea to the horizon. `isle/views.rs`: world, moons, own island records, porters in place of quills, `finish`, foam threshold. `isle/grow.rs`: the coarse ground is kept; dead wood stands in the cold dark. `alien/life.rs`: `join`, reach of stored light. `alien/seas.rs`: `Make::here`. `alien/world.rs`: `4546B`. With none of these asked for, islands seen from the air change (less foam, tide lines on sand, a sea that reaches its horizon, fewer stars): mean change 3 % in `shore` at small size. Measured bit for bit equal: `below` of `sea-islands`; `shallows`, `twilight`, `climb`, `brine` of `alien-seas-2`. The other views were not compared.

**Tests.** 112 of 113 pass. The one that fails, `isle::float::a_shed_side_goes_down`, fails with the same numbers on an untouched `cloud/sea-islands`: the leaning island now leans about its other axis than the test looks at. It was left as it is, for the owner of that code.

## 11. What still gives it away

1. **Copies.** Seventeen to seventy bodies for thousands of places. A judge finds the repeat in seconds. Next: grow each near porter by itself, and let neighbours press each other out of shape.
2. **The keel hangs from nothing.** In the best picture the rock is hidden by what it hangs from. A second view that shows both is missing.
3. **Jelly has a skin but no depth.** Light does not travel inside; rims are bright only by thickness.
4. **Fins are flat sheets**, on the great sifter most of all.
5. **Beaches** have tide lines now, but still a hard edge and no surf (`sea-islands`).
6. **The storm belt** has rain (`porter/rain.rs`: 22 mm an hour, drops by the measured law of sizes) and foam combed along the wind, but the rain is laid over the finished picture: it wets nothing, makes no rings, and no spray blows off the crests.
7. **Ice is a height field**: no thickness, no slabs, no light through an edge.
8. **Springs do not show.** Chimneys and smoke stand in the Quarry, but no light reaches them.
9. **The drowned hull** is smooth under its crust.
10. **From space an island is far under a pixel**, so the picture of the planet has storms but no speck; `alone` shows the speck from 900 m.
11. **Sound** is only a column in a table and a formula for the note.
12. **POLISH.md asks twelve passes a creature.** The four porters had some ten passes as a family. The thirteen animals had two: records and a sheet. They are drafts.
13. **Not solved:** the true tide, the hops of a climb in the long view, what happens where two islands meet.

## 12. How to run

```sh
cd photoreal/tools/objects/planet-ocean && cargo build --release; B=target/release/planet-ocean
$B porter sums; $B porter count; $B porter system out            # tables; with a folder: raw maps, islands and winds of year 1000
$B porter shapes --out out && python3 black-sheet.py out shapes.png   # sixteen black shapes
$B porter one --who "stair porter" --rel 3 --out out && sh isle.sh out one    # a kind, a relative of it, or --mix "parasol" --share .5
$B porter beasts --who prybar --out out                           # animals from records/beasts.txt
$B porter rise --k 1 --ss 3 --err 0.8 --out out && sh isle.sh out rise   # a place; names in src/porter/zones.rs; --life off for the empty sea
$B porter clip takeoff --frames 120 --out out && python3 isle-clip.py out takeoff out/takeoff.mp4
$B porter clip dive --frames 144 --more 96 --out out && python3 isle-clip.py out dive out/dive.mp4 24 -0.6 0.5   # 240 frames, 2 m up to 110 m down; the last number lets it go dark
cargo test --release porter
```
`isle.sh` needs NumPy, SciPy and Pillow; the animal generator Node 22.18. The planet from space needs `planet-clouds` of `cloud/planet-clouds-4` with a map that is sea everywhere: `climate`, `fine`, `draw`, then `alien globe ... --world 4546B` lays in the moons.
