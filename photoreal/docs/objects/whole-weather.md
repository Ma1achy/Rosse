# Whole weather

24 Dec 2026. Every kind of cloud and the weather under it, from one state at a place and a time. Code: `photoreal/tools/objects/whole-weather/` (scenes, finder, clips), and in the shared cloud code `planet-clouds/src/state.rs` (the air), `kinds.rs` (clouds read out of it), `shapes.rs` (their shapes), `ground.rs` (weather where one stands). Light: `sky-light`, unchanged but for flat ice crystals. Pictures: branch `cloud/whole-weather-images`.

**Labels.** SEARCH: read only as a search summary. PRIOR: from memory. DERIVED: computed or tested here. OURS: our choice. THEORY: nobody has seen it.

**What to know first**

- **Nothing is placed.** A place, a tick of the clock and a world's record give one column of air: warmth, water, wind, lift. Clouds, rain, fog and storms are read out of the column. The atlas name comes last, by measuring what came out. The one exception: in the picture sheet and two clips the *bearing and distance* of the storm that the state has made is chosen, as a photographer chooses where to stand.
- **It is asked for directly.** No run, no stored history. Any moment gives the same bits, in any order (tested). What lies on the ground remembers 110 days on a fixed three-hour grid, worked out afresh when asked.
- **No photograph could be opened.** Every picture host, the Nubis slides, journals and Wikipedia refused this session's network. The judges therefore compared with what they know of real skies, **not** with photographs beside ours. That part of the job is not done.
- **Nothing ran on a graphics card.** All costs are counts, not timings.

## 1. The table

"Have": yes = the picture shows it; part = it is there and does not convince; no. The picture of each is in `kinds/NAME.png`.

| Kind | What makes it here | Have | Picture | What is missing |
|---|---|---|---|---|
| **Cirrus** fibratus | damp layer below about -33 C, crystals falling through a wind that changes with height | yes | `ci-fib` | finest single hairs |
| Cirrus uncinus | the same with a long fall and little cover | part | `ci-unc` | clear hooks at the heads |
| Cirrus spissatus | the same, thick (depth over 2.2) | yes | `ci-spi` | - |
| Cirrus floccus | crystals over loose air: tufts | yes | `ci-flo` | ragged tails under the tufts |
| Cirrus castellanus | as above, looser | in the census | - | no picture |
| **Cirrocumulus** | thin young high layer that turns over in cells under 1 degree | yes | `cc` | - |
| **Cirrostratus**, halo, dogs | lifted air ahead of a warm front | yes | `cs` | tangent arcs, pillars |
| **Altocumulus** stratiformis perlucidus | damp middle layer cooled from its top: cells three times as wide as deep | yes | `ac-per` | - |
| Altocumulus undulatus | the same in a shear: rolls | yes | `ac-und` | - |
| Altocumulus lacunosus | the same, sinking: holes instead of cells | part | `ac-lac` | the net of holes is faint |
| Altocumulus castellanus | loose air above: turrets | part | `ac-cas` | rows of clear turrets on one base |
| Altocumulus floccus, virga | the same, cold enough to snow out | yes; virga part | `ac-flo`, `virga` | the falling streaks are faint |
| Altocumulus lenticularis | a ridge's wave lifts a damp layer past condensation | yes | `lens` | the pile of plates |
| Cap and banner | the same over the crest itself | part | `cap` | banner in the lee eddy; fine summit |
| **Altostratus** | front's mass, half ice | yes | `as` | - |
| **Nimbostratus**, rags, rain | the same, deep | yes | `ns` | - |
| **Stratocumulus** perlucidus, opacus, undulatus | stirred low air under a lid | yes | `sc-per`, `sc-opa`, `sc-und` | - |
| **Stratus**, fractus | the same near the ground, plain | yes | `st` | - |
| **Cumulus** humilis, mediocris, congestus, fractus | ground heat lifts air past condensation; width from the stirred depth, height from lid and buoyancy | yes | `cu-hum`, `cu-med`, `cu-con`, `cu-fra` | - |
| **Cumulonimbus** calvus, capillatus incus | buoyancy to the lid of the weather | yes | `cb-cal`, `cb-inc` | overshooting top's detail |
| Mammatus | ice roof over dry air | yes | `mamma` | very regular fields of pouches |
| Shelf (arcus) | cold outflow over 12 m/s into damp air | part | `arcus` | tiers read only faintly |
| Roll (volutus) | the same over a stable skin | part | `roll` | a free, turning tube |
| Wall cloud, funnel | storm that turns: shear over 14 m/s and strong lift | wall yes, funnel part | `murus` | the funnel hides in rain |
| Pileus | damp air over a fast tower | part | `pileus` | thin silky cap |
| Fallstreak hole | drops colder than -11 C in a thin sheet, one freezing spot; grows for 1.5 h | yes | `hole` | ring of denser cloud |
| Kelvin-Helmholtz waves | wind changes faster than the air is stiff: Ri under 0.55 aloft, 0.30 on low sheets | part | `kh` | a row of even curls |
| Trails | exhaust freezes under -39 C and lasts where ice is overfull | yes | `trail` | - |
| Night, sea, steam, hill, ice fog | cold clear night; warm air on cold water; cold air on warm water; air pushed up a slope; under -14 C | yes; steam part | `fog-night`, `fog-sea`, `fog-steam` | standing columns of sea smoke |
| Mother-of-pearl | mountain waves at 22 km in polar winter | yes | `pearl` | strong rainbow colours |
| Night-shining | polar summer, star 6 to 16 degrees down | yes | `shining` | electric blue |
| Fire cloud | plume of a fire past its condensation height | yes | `pyro` | dark rolling smoke |
| Asperitas, horseshoe vortex, cataract cloud | - | **no** | - | not begun |

## 2. The laws

**The air** (`state.rs`). Season and day are closed forms of the star's height. Lows live in eight slots round the globe, one new each three days in each slot, six days of life, with a warm front that runs east and a cold front that trails and catches up. Damp layers aloft are patches with windows of their own. The day's heat fills the wedge under a stable profile, which gives the depth of stirred air; at night a chilled skin grows as the root of the hours. A sea breeze runs inland 3 to 9 hours after sunrise. Waves behind a ridge follow its height, the wind across it and the air's stiffness.

**Vapour decides what shows.** The water a cloud can hold follows Clausius and Clapeyron by volume, not by share. That one factor is what keeps the dust world free of thunderstorms and lets Titan rain.

**Laws added in this run**

| Law | Form | Label |
|---|---|---|
| Width of heaps | 0.30 of the base + 0.26 of the height | thermals as wide as the stirred air is deep: PRIOR; numbers OURS |
| Fallstreak hole | half width 0.3 + 3.6 sqrt(age) km over 1.6 h, one place in each 34 km | OURS, set to reports of holes tens of km across |
| Fire plume | Briggs' final rise in a wind, then a heap's own lift past condensation | PRIOR |
| Sun dogs | angle by Snell through a plate at the star's height; gone above 60.7 degrees | exact in place (DERIVED); strength OURS |
| Upside-down bow above the star | `sin e = sqrt(n2 - cos2 h)`, star below 32.2 degrees | the same |
| Pouches | 1.25 km apart, up to 0.95 km deep | SEARCH: 1 to 3 km wide, half a km deep |
| Nimbostratus | drops below, crystals above, 80 optical depths in all | PRIOR |
| Dust | lifts at 0.8 to 1.8 of a threshold that falls with the root of pressure, at most three times ours | after Kok 2010, PRIOR |

## 3. Weather on the ground (`ground.rs`)

| What | How it is asked for | Tested |
|---|---|---|
| Showers and storms | a lattice of 24 km in two overlapping windows of 90 minutes; each cell is born, moves with the wind, dies | same bits in any order |
| Wind | log law; eight sizes of gust from the stirred depth down to 6 m, travelling downwind; a storm's cold air spreading | mean and spread against the state |
| Lightning | two-second slots in each storm; strokes 30 to 90 ms apart | split request equals whole request |
| Thunder | nearest and farthest point of the channel over the speed of sound; none past 25 km | 14.6 s at 5 km; Titan's sound 195 m/s |
| Dust devils, tornadoes | windows of 7 minutes; spin from the heat of the ground; a funnel's from the storm's turning | - |
| Snow, ice, soil, film, pools | 880 steps of 3 h; 4 mm of melt a degree a day; snow settles; soil drinks 13 mm/h dry, 1 full | joins over a step; snow comes and goes with the year |
| Rainbow, halo, dogs | angles from the state and the star's height | 42.1 and 50.9 degrees |
| Drops and flakes near by | `near.rs`: single bodies within 14 m of the eye, from the same rate as the shafts | - |

Snow at a place at 58 north, middle of each month from January (DERIVED): 0.82, 0.88, 1.04, 1.11, 0.34, 0, 0, 0, 0, 0.24, 0.23, 0.63 m. **That is too deep in March and April for most such places**; melting by the star on old snow is too weak.

**Close to the ground** the scenes of `planet-weather` draw wet stones, puddles, streaks and lying snow. They took their numbers from a stand-in climate. `climate::told` now reads them from this state, and two scenes (`told-moor`, `told-pass`) have nothing typed in but the place. The others still use the stand-in. Plants and water do not read `ground::Wind` yet.

**Not done:** drifts and hail lying are numbers, not pictures. Freezing rain, sleet and dew have a state and no new picture. Thunder is a time and a loudness, not a sound.

## 4. A day and a year

Census of 18 places, every 6 hours of a year (DERIVED). Real values are PRIOR.

| Place | Mean, K | January, July | Cloud | Rain, mm a year | Storms, % of moments | Against Earth |
|---|---|---|---|---|---|---|
| Plain, 47 N | 282.7 | 269, 296 | .64 | 1650 | 3.5 | two to three times too wet |
| Prairie, 37 N | 291 | 279, 302 | .51 | 1280 | 12 | a little wet, storms too often |
| Wet tropics | 302 | 301, 302 | .64 | 2880 | 28 | right |
| Trade sea | 299 | 297, 301 | .38 | 1840 | 12 | too wet |
| Cold current | 294 | 292, 296 | .78 | 520 | 0 | cloud right, drizzle too much |
| North sea | 276 | 273, 279 | .82 | 1670 | 2.5 | a little cold and wet |
| Desert | 293 | 281, 304 | .25 | 16 | .3 | right |
| Lake wood, 58 N | 271 | 255, 287 | .80 | 660 | 1.4 | right |

Order of a front on the plain, day 60 (names as they came out): cirrus; cirrostratus with small heaps; nimbostratus with snow; rags; stratocumulus with waves; cumulus congestus in the cold air; clear. That is the order in the books. Fair days begin with altocumulus or stratocumulus, grow heaps from about ten, and are clear after sunset.

Every kind in the table except the last line turns up somewhere in the year without being asked for. The rarest are the funnel and freezing rain, near one moment in 25 000.

## 5. Other worlds

| World | What the same laws give |
|---|---|
| Dust world (6 mbar) | dust in the air 16 % of the time, thin ice cloud, waves behind ridges, ice fog, frost; no heaps, storms or rain; days 30 to 38 K apart from nights (real: more) |
| Titan's record | methane castles and layers, rain that mostly dries on the way, lands 2 % of the time |
| Hot, 1.6 bar | rain a third of the time, storms with shelves over warm seas |
| Thick, 4 bar | slow air, low decks, few storms, much dew |
| Thin, .35 bar | high bases, small heaps, much snow, hail, cap clouds |
| Ammonia, 2 bar | rain 30 % of the time under castles and storms. THEORY |

Names such as "trail that lasts" on a world without craft only say that one would last. Cloud light on Titan uses methane drops; the ammonia world borrows water's.

