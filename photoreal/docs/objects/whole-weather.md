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

**A fault worth knowing.** A share of a window taken with `fract()` is negative for negative places; its root was not a number, and one such sample blackened a whole evening through the stored light. Shares now use `rem_euclid`, and a test asks every layer of half a year for a number.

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

## 6. Cost

COUNTED by our own code on the processor, or DERIVED from those counts. **No graphics card has run this; nothing here is a timing.** A frame of 3024 x 1890 has 5.7 M pixels.

Per ray of the picture sheet at 960 x 600, sky and ground alike, one sample a pixel:

| Sky | Steps in clear air | Cloud samples | Depths toward the star |
|---|---|---|---|
| Fair heaps | 63 | 2 to 4 | 8 to 17 |
| Congestus filling the sky | 55 | 29 | 109 |
| Storm at 45 km | 60 | 6 to 12 | 25 to 50 |
| Altocumulus, stratocumulus | 57 | 8 to 21 | 27 to 72 |
| Cirrus | 65 | 23 to 83 | 45 to 146 |
| Cirrostratus | 70 | 67 | 186 |
| Nimbostratus with rain | 14 | 163 | 318 |
| Under a storm's ice | 45 | 53 to 70 | 210 to 275 |

A cloud sample of a layer is 1 read of its plan and 1 to 6 of the 128^3 noise block; of a grown heap 1 voxel read and 1 to 7; of cirrus 3 broad noises and up to 6 block reads. A depth toward the star is one of these plus, once, a read of the stored light.

**What was cut in this run** (picture unchanged to the eye)

| Cut | Before | After | Difference |
|---|---|---|---|
| Plan of each layer kept as pages (three rings to 175 km, 1152 squared, 16 bytes a texel) | three block reads, one cell search, one broad noise in every sample | one read | light and picture both took half as long on the processor; seen side by side, no difference |
| No short steps toward the star where all is thin | cirrus: 92 star depths a ray | 46 | mean .003 of 255, greatest 1 |
| Longer steps in rain, dust, smoke and well inside layers | 197 samples a ray under rain | 153 to 163 | not measured apart |

**Memory** as the reference holds it: plans 64 MB a layer (half that in 16-bit numbers; four rings of 512 squared would do for a screen, 8 MB), grown heaps 900 x 900 x 60 to 120 voxels in 8 bytes, 400 to 800 MB. **That is far too much for the engine**: 256 x 256 x 64 in two bytes about the eye (8 MB), with the finer lobes added on reading, is what `planet-clouds.md` counts on.

**By distance:** to 11 km the fine plan and voxels; to 46 and 175 km coarser plans; detail finer than two pixels is dropped and handed over as softness; past the voxel block heaps end. **In this reference the heaps stop some 6 to 26 km out**, and only layers and storms go on.

**What it means for 60 pictures a second.** With one ray marched for 16 pixels and the last frame reused, as `planet-clouds.md` plans, fair skies come to about 5 reads a pixel, layers 10 to 20, a rain sky 40, a storm overhead 60 or more. The first three are in the range others report for a laptop. The last is not, and is the item to cut next: a stored light depth instead of three short steps would halve it. Reuse between frames is **not built or tested here**, so nothing is known about ghosts or settling.

The state itself: one column takes about 25 microseconds on one core, a sky with its showers about 0.1 ms, what lies on the ground 25 ms. A worker can do it once a second for a grid of places.

## 7. What the engine must build

| Piece | Exists here | Missing | Memory, cost | Needed | Depends on | Cheapest; better |
|---|---|---|---|---|---|---|
| Weather record by place | `state.rs`, `kinds.rs` | real coast, height and current maps for `Site` | 200 bytes a column, a grid of 32 squared about the eye | everywhere | clock, land map | one column; grid with blending (`vary=`) |
| Layer plans | `Plan2` | the same in WGSL, redone as they drift | 8 to 32 MB | under 175 km | noise block | two rings; three |
| Heap and storm voxels | `grow.rs` | splat in a worker, block that follows the eye | 8 to 32 MB | under 30 km | record | near only; two rings |
| Storm parts | `Roof` | port; far storms from orbit | none | under 150 km | record | roof only; all |
| Light | `sky-light` | its own list | as there | all | - | - |
| Near drops and flakes | `near.rs`, `planet-weather/streak.rs` | instanced quads | about 5000 | under 14 m | wind | strongest 1000; all |
| Ground state | `ground.rs` | a texture of snow, film, pools by height and slope | 4 bytes a texel | under 20 km | land pages | one value a place; by slope |
| One wind | `ground::Wind` | plants, water, smoke read it | none | all | - | - |
| Flashes and thunder | `flashes`, `thunder` | lamps in the light grid; a sound | 8 lamps | under 75 km | record | glow only; channel |

Order: record, plans, voxels, light, ground state, near drops, storm parts, flashes.

## 8. What can be remixed

- **A world** is one line of numbers (`World`): gravity, gas, pressure, day, year, vapour, warmth. Seven are listed; any number may vary, and the vapour's numbers hang together.
- **A place** is a `Site`: latitude, sea or land, dampness, current, coast, ridge, fire. Eighteen are listed.
- **A layer** (`Sheet`), a storm (`Storm`), a heap field (`Heaps`), a plume and a fog are plain records. Their parts can be lent: `breaking`, `pits`, `pouches`, `threads` work on any layer.
- **One-offs still:** the three trails of craft in a view, and the land of the pictures, which is only there to give a horizon.

**Tests.** 34 pass in `planet-clouds` (nine new, all in `ground.rs`), the 10 of `sky-light` pass on the final code, and one new passes in `planet-weather`.

## 9. Rounds

Each judge was new, saw one numbered sheet and nothing else, and was asked: which kind, photograph or not (0 to 100), what gives it away first, one change. They judged from what they know, small, with no real photograph beside ours. All of them called every picture computed; the number is what they gave it as a chance of being a photograph.

| Round | Sheet | Best | Mean, about | The one change asked for | What was done |
|---|---|---|---|---|---|
| 0, own eye | first drafts | - | - | dark, no horizon, dense cirrus as cells, a storm like a wall | metered film; ground with woods; ice drawn as threads; the storm's ice edge from its own shear (it had been 99 km) |
| 1 | 12 kinds | trails 45 | 24 | light and shape at the cloud's edge | the heaps now use the newest law of `planet-clouds` (more water, more lobes); the light code had an old one |
| 2 | 12, high and middle | altocumulus lacunosus, cirrus uncinus 45 | 27 | expose so that sunlit cloud is nearly white | meter by the brightest cloud |
| 3 | 12, low and storms | stratocumulus opacus 45 | 24 | heaps with level bases | wider, younger foot; sea with waves; rounder trees |
| 4 | 12 | altostratus 35 | 19 | real light and depth | light cells twice as fine under middle cloud; single grains taken out |
| 5 | 6, low | undulatus 22 | 13 | lobes that shade one another | twice as many star steps: no gain, dropped |
| 6 | 9 | cirrus 38 | 25 | the same, and crisp fibres | cirrus with hair lines |
| 7 | 16 special kinds | trails 62, night fog 60, sea fog 58, night-shining 50 | 32 | detail inside bodies | rougher shelf, roll and waves; smoke without stripes; darker exposure for storms |
| 8 | 9, from the ground and the air | dusk 50, front from above 45 | 27 | crisp cauliflower at every size | two more sizes of lobe tried: edges only, small clouds eaten; dropped |
| 9 | 9 | sea fog 35; skies alone 55 | 20 | **replace the ground** | finer waves near the eye; the land is not this job's |
| 10 | 9 frames of the day and the front, sky and land scored apart | skies: 60, 55, 45, 45 | sky 38, land under 15 | **replace the land** | a fault found: ground under thick cloud got too little sky light, and over snow almost none (the difference of two clear skies went below nothing). Mended in `sky-light/src/look.rs`; all land pictures drawn again. **No judge has seen them since** |

**Names:** the judges named the genus we meant in about three of four pictures. They took altocumulus for stratocumulus most often (nothing in a picture tells its height), the breaking waves for fog, and the shelf for a bank.

## 10. What still gives it away

1. **The land.** Smeared grass, ridges like cut paper, no trees one could count. Nine of ten judges named it. It should come from `living-ground` and `ground-close`.
2. **Smooth bodies.** Lobes of 100 to 300 m on a tower do not shade one another. Neither more star steps nor more lobes helped, so the cause is the stored light: its cells are 200 to 500 m wide. The next pass should try cells of 60 to 100 m in a shell near the surface.
3. **One softness everywhere.** Growing tops should be hard, dying ones torn. The state knows which is which (`vigour`, `life`); the shape uses it too little.
4. Altocumulus and stratocumulus cells are too alike in size, like pebbles.
5. Rolls (`undulatus`) seen end on fan out like fingers.
6. Virga, shelf tiers, funnel, pileus, banner cloud and breaking waves are weak, as the table says. Asperitas is missing.
7. The horizon of far layers from above ends in a ruled line where the plan's pages stop at 175 km.
8. Heaps end 6 to 26 km away; from above one sees the edge of their field.
9. Close to a storm its block shows: straight upright edges in the sky in the last third of the storm clip. Single flakes and drops near the eye hardly show.
10. Too much rain and snow on the plains; too many storms on the prairie.
11. **Only four visible bands.** No near or thermal infrared, no radar sheet, though the state holds water, ice, size and warmth. That order of the owner is **not met** here. `planet-weather` has such a sheet for its own storm.
12. Titan's red falls in a methane line of our band; its colour in the picture is a guess and is marked so.
13. Clips are 800 x 450, not the 1920 asked for, with 30 to 48 drawn pictures each, blended to 24 a second; in the day and the front each is some twenty minutes after the last, so clouds jump rather than drift. They are slow to make, and between frames everything is worked out afresh. Reuse between frames is untested.
14. Plants, water and animals do not read this wind yet, and most close scenes of `planet-weather` still use the stand-in climate.

## 11. Sources

Read or found in this run (all SEARCH; no page could be opened in full): [Nubis Cubed, Guerrilla 2023](https://www.guerrilla-games.com/read/nubis-cubed) and its [slides](https://advances.realtimerendering.com/s2023/Nubis%20Cubed%20(Advances%202023).pdf): dense voxels, compressed distance fields for the steps, detail added on reading, cheaper light samples, dark edges and inner glow. No numbers could be read. What we share with it: voxels with detail added while marching, steps by distance, stored light. [Mammatus, summary](https://en.wikipedia.org/wiki/Mammatus_cloud) and [Schultz and others 2006](https://ui.adsabs.harvard.edu/abs/2006JAtS...63.2409S/abstract): lobes 1 to 3 km wide, half a km long, ten minutes each. [Cloud atlas of Hahn and Warren](https://atmos.uw.edu/~ignatius/CloudMap/introduction.html): the counts to test our census against; its tables could not be opened. Sources of the parts we stand on: `cloud-rendering-review.md`, `air-rendering-review.md` (Hillaire 2020, Bruneton and Neyret 2008), `light-rendering-review.md`, `planet-weather-2.md`.

**Downloads to ask for:** the Nubis Cubed slides; the tables of Hahn and Warren; thirty photographs of named clouds with the sun's height, for a true side-by-side.
