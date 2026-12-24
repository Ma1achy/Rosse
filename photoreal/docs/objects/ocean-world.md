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
