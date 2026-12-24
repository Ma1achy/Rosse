# The little system

A star, seven worlds and nine moons at real-life size, and the Tupple, a small green shore people who have reached all of them without being able to say how. A tribute to a well known rocket game. The layout follows what its players publish about the worlds; every name, face, flag, ship, coast, picture and joke is ours.

Under `imaginedPeople`, off by default. Code and records: `photoreal/tools/objects/little-system/` (its `README.md` says how to run it). Pictures and the clip: branch `cloud/little-system-images`. Everything follows from a seed and the clock.

How numbers are marked: READ (a source was read), LISTED (seen in a search result, not read in full), PRIOR (from memory), DERIVED (worked out here), OURS (chosen).

## 1. The system

Sizes are the layout's times 10.4, distances round the star times 11.0: then a star of 5750 K, the layout's colour, gives the home world Earth's light at one astronomical unit, and low orbit needs 7.8 km/s. Surface pulls are the layout's own. Density, escape, warmth, tides and rounds are all DERIVED by `record/physics.ts`.

<!-- worlds -->
| World | Radius km | Pull m/s2 | Density | Distance, million km | Long | Tilt | Round, days | Day, h | Light W/m2 | Mean K | Air Pa | Round it, km/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Big Lamp | 695 700 | 271.46 | 1 396 |  | 0 | 0 |  | 624.0 |  | 5 750 | 0 | 434.57 |
| Crisp | 2 600 | 2.70 | 3 714 | 57.9 | 0.2 | 7 | 88.4 | 1 405.4 | 9 135 | 439 | 0 | 2.65 |
| Regret | 7 280 | 16.70 | 8 205 | 108.2 | 0.01 | 2.1 | 225.7 | 22.4 | 2 565 | 438 | 505 900 | 11.03 |
| Crumb | 135 | 0.05 | 1 296 | 0.180 | 0.55 | 12 | 5.9 | 7.8 | 2 565 | 321 | 0 | 0.08 |
| Here | 6 240 | 9.81 | 5 623 | 149.6 | 0 | 0 | 367.1 | 6.0 | 1 341 | 287 | 101 845 | 7.82 |
| Nearly | 2 080 | 1.63 | 2 803 | 0.270 | 0.01 | 0 | 16.4 | 392.6 | 1 341 | 269 | 0 | 1.84 |
| Second Go | 624 | 0.49 | 2 815 | 0.610 | 0.02 | 174 | 56.0 | 11.2 | 1 341 | 246 | 0 | 0.55 |
| Further | 3 328 | 2.94 | 3 160 | 228.0 | 0.051 | 0.06 | 690.7 | 57.0 | 578 | 216 | 6 750 | 3.13 |
| Elbow | 1 352 | 1.10 | 2 910 | 0.033 | 0.03 | 0.2 | 2.4 | 57.0 | 578 | 219 | 0 | 1.22 |
| Also | 1 435 | 1.13 | 2 816 | 449.2 | 0.145 | 5 | 1 910.3 | 9.7 | 150 | 156 | 0 | 1.27 |
| Goodness | 62 400 | 16.00 | 917 | 756.5 | 0.05 | 1.304 | 4 173.6 | 10.0 | 52 | 108 | 154 200 | 31.60 |
| Bath | 5 200 | 7.85 | 5 400 | 0.283 | 0 | 0 | 1.4 | 33.2 | 52 | 279 | 59 406 | 6.39 |
| Slip | 3 120 | 2.31 | 2 648 | 0.449 | 0 | 0 | 2.8 | 66.5 | 52 | 133 | 0 | 2.68 |
| Ouch | 6 240 | 7.85 | 4 500 | 1.140 | 0 | 0.025 | 11.2 | 268.4 | 52 | 116 | 205 | 7.00 |
| Lump | 676 | 0.59 | 3 117 | 2.940 | 0.235 | 15 | 46.4 | 1 114.7 | 52 | 121 | 0 | 0.63 |
| Pip | 458 | 0.37 | 2 916 | 5.613 | 0.171 | 4.25 | 122.5 | 34.7 | 52 | 105 | 0 | 0.41 |
| Enough | 2 184 | 1.69 | 2 768 | 991.3 | 0.26 | 6.15 | 6 261.9 | 5.4 | 32 | 79 | 0 | 1.92 |
<!-- /worlds -->

Names are the Tupple's, in the observer's translation. Star: Big Lamp. Home: Here.

**What had to change.** The layout was tried first with true gravity (`nbody.rs`, fourth-order leapfrog, every body pulling every other). Taken as published and scaled up, the icy moon of the giant is thrown out within its first year, the far ice world is lost in 7 600 years, and the small moon of the violet world in 320. The least changes that hold:

<!-- changes -->
| World | What | Layout | Ours | Why |
| --- | --- | --- | --- | --- |
| Big Lamp | mass and size | a star of a hundredth the Sun's mass, as bright as day | .99 of the Sun's mass, its radius, 5750 K | no star of that mass shines yellow; the colour is kept, the rest follows |
| Crisp | day | 14 days of ours, no tie to its year | 58.6 days, two thirds of its year | so near the star on so long an orbit, tides catch the turning at 3 to 2, as Mercury's |
| Crumb | distance | 45 radii of its world | 25 radii | at 45 radii on so long an orbit the star pulls it away within 400 years (n-body run) |
| Nearly | distance | 20 radii of Here | 43 radii | at 20 radii on a world that turns in six hours the tides would drive it off by 3 m a year; it could be only 5 million years old |
| Second Go | way round | with the others, leaning 6 degrees | against them, leaning 6 degrees | with Nearly moved out, no orbit the right way round is safe from both Nearly and the star; backwards it is, and says that it was caught |
| Second Go | distance | 78 radii of Here | 98 radii | the same: room from Nearly, and a hold on Here |
| Further | day | 18 hours, the same as its moon's round | 58.7 hours, the same as its moon's round | the lock is kept; at real size the round takes longer |
| Goodness | pull at the cloud tops | 7.85 m/s2 | 16 m/s2 | at 7.85 the giant is thinner than any cold giant can stay, and its great moons throw each other out within a year |
| Ouch | distance | 11 radii of the giant | 18 radii | three such heavy moons need more room between them |
| Ouch | air | none | a breath of argon, 2 thousandths of Here's | a world this heavy cannot lose the argon its own rock gives off |
| Lump | distance | 21 radii of the giant | 47 radii | moved out with Ouch |
| Pip | day | one face to the giant | 35 hours | too small and too far for tides to have held it |
| Pip | distance | 30 radii of the giant | 90 radii | moved out so that it no longer crosses Lump's way |
| Enough | place on its orbit | opposite its near point | 48 degrees earlier | it crosses the giant's way and lives only while the two keep step, 3 rounds to 2, meeting far apart; the game's start would lose it in 8000 years |
<!-- /changes -->

With them: the planets hold for 1.5 million years, Here's moons and the star for 60 000, Crumb for 200 000, the giant's five moons for 60 000 (longest runs made; not proof for the age of the system). `stable.py` holds the first trials.

A consequence worth having: Here turns in six hours, so its middle bulges by 5 parts in 100 and its ground moves at 1.8 km/s at the launch site. That is a quarter of the speed of orbit, given free. It is the only honest reason found for the Tupple's success.

## 2. Chemistry and cause

A colour is never typed in. Each stuff has a reflectance at 13 wavelengths from .35 to 10.6 um (curves rounded from known laboratory shapes, PRIOR), and the eye's own curves and the star's light turn it into a colour.

<!-- stuff -->
| Stuff | Formula | Seen as | .45 | .55 | .65 | 1.0 | 2.2 um | Melts K | Boils K (1 atm) | Cause of its colour |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| basalt soil | (Mg,Fe,Ca)SiO3 with plagioclase | #5a534a | 0.07 | 0.09 | 0.10 | 0.12 | 0.17 | 1430 |  | ferrous iron and grains of metal made by the solar wind darken and redden it |
| anorthite highland soil | CaAl2Si2O8 | #7f776b | 0.15 | 0.18 | 0.21 | 0.26 | 0.35 | 1820 |  | almost no iron to take up light |
| green volcanic glass | MgSiO3-Fe2SiO4 glass | #aeba99 | 0.33 | 0.50 | 0.39 | 0.20 | 0.36 | 1650 |  | ferrous iron in glass takes up near infrared round 1 um and, by charge transfer, violet; green is what is left |
| graphite and sulphide crust | C with MgS, FeS and enstatite | #5b5145 | 0.06 | 0.08 | 0.11 | 0.15 | 0.22 | 1700 |  | graphite floats on a melt poor in oxygen and stays as the skin |
| rust dust | nano-crystalline Fe2O3 | #916339 | 0.05 | 0.13 | 0.28 | 0.32 | 0.34 |  |  | ferric iron takes up everything short of .53 um; light that splits water vapour frees the oxygen that makes it |
| water ice, fine | H2O | #f3f6f7 | 0.93 | 0.92 | 0.90 | 0.75 | 0.12 | 273.15 | 373.15 | scatters all it gets until 1 um, where its bonds begin to take it up |
| water ice, coarse and old | H2O | #b3c9cd | 0.61 | 0.58 | 0.44 | 0.14 | 0.01 | 273.15 | 373.15 | metres of clear path: red is lost first |
| carbon dioxide ice | CO2 | #e1e2e0 | 0.75 | 0.76 | 0.75 | 0.70 | 0.40 |  |  | clear grains |
| tholin | C, H, N and O in no fixed order | #9b6d38 | 0.05 | 0.16 | 0.33 | 0.54 | 0.40 |  |  | radiation joins methane and nitrogen into large molecules, which take up blue |
| salt burnt by radiation | NaCl with colour centres | #cba984 | 0.24 | 0.42 | 0.55 | 0.66 | 0.68 | 1074 |  | electrons caught in gaps of the crystal take up .46 um: white salt goes ochre |
| carbon-bearing rock | clays with C, FeS and Fe3O4 | #413e38 | 0.04 | 0.05 | 0.05 | 0.06 | 0.07 |  |  | magnetite and tar take up everything alike: grey |
| grey clay with bright salts | Mg silicate hydrate with Na2CO3 | #5a5752 | 0.09 | 0.10 | 0.10 | 0.10 | 0.10 |  |  | brine came up the cracks and left its salts |
| sulphur frost | S8 | #ede292 | 0.30 | 0.76 | 0.82 | 0.85 | 0.84 | 388 | 717.8 | rings of eight take up violet; at 105 K the edge moves to .42 um and it is nearly white, so only the thick old beds are yellow |
| ferric sulphate and iodine ash | Fe2(SO4)3 with I2 | #61545b | 0.11 | 0.09 | 0.15 | 0.26 | 0.25 |  |  | acid turns the rock to sulphate; iodine taken from the air stains it |
| sulphuric acid, 95 of 100, with dissolved iron and iodine | H2SO4 | #150e18 | 0.01 | 0.00 | 0.01 | 0.01 | 0.00 | 270 | 610 | a few metres of iron sulphate and iodine in solution let nothing back but the glint of the sky |
| sea water | H2O with NaCl, MgSO4 | #002940 | 0.05 | 0.02 | 0.00 | 0.00 | 0.00 | 271 | 373.9 | water takes up red; what comes back from below is blue |
| dark sea plants | cells | #24251c | 0.01 | 0.02 | 0.01 | 0.36 | 0.05 |  |  | light a twenty-sixth of Here's: pigments take nearly all of it |
| green plants of Here | cells | #434e33 | 0.03 | 0.09 | 0.04 | 0.46 | 0.10 |  |  | the common leaf pigment of a yellow star |
| black sand and new lava | basaltic glass | #47433f | 0.05 | 0.06 | 0.06 | 0.07 | 0.09 | 1430 |  | quenched before crystals could grow |
<!-- /stuff -->

<!-- faces -->
| World | Bright ground | Dark ground | Colours |
| --- | --- | --- | --- |
| Crisp | sulphide, highland | sulphide | #685e53 #5b5145 |
| Regret | fumarole, highland | fumarole; sea: acid | #685d5e #61545b |
| Crumb | coal, greenglass | coal | #646757 #413e38 |
| Here | rust, highland | leaf; sea: water | #896e56 #434e33 |
| Nearly | highland | basalt | #7f776b #5a534a |
| Second Go | greenglass, highland | greenglass, highland | #a8b293 #9ea389 |
| Further | rust | rust, basalt | #916339 #775b43 |
| Elbow | basalt, highland | basalt | #6b6359 #5a534a |
| Also | clay | coal, clay | #5a5752 #494641 |
| Bath | ash, sulphur, highland | ash; sea: water | #807a5d #47433f |
| Slip | frost, blueice | blueice | #e8eeef #b3c9cd |
| Ouch | highland, frost | basalt, highland | #a09c96 #6e675c |
| Lump | coal, tholin | coal, tholin | #705438 #564738 |
| Pip | sulphur, frost | sulphur, tholin, coal | #efe7b3 #c1b071 |
| Enough | frost, tholin | burntsalt, tholin, frost | #f0f1f2 #c6ad96 |
| Goodness | cloud under methane and haze |  | #9ddfb3 |
<!-- /faces -->

What players ask, with a cause, the sum behind it, and how well it holds:

<!-- causes -->
- **Regret: What makes the air violet?** Iodine vapour, thirty parts in a thousand million. Hot acid seas take the iodine out of salts, as in any school laboratory. It takes up green light and passes violet and red. Sunlight splits it, and in five atmospheres it is joined again within a blink. *Holds well.* (column 1.3e+22, depthGreen 5.58, depthBlue 0.0792)
- **Regret: What are the dark seas?** Sulphuric acid. Water cannot stay on a world with twice Here's light and this much air: it went up, was split and was lost. Acid stays liquid from below freezing to over 300 C, and iron and iodine dissolved in it swallow the light. Such seas need sulphur to be given off without end; on a world without rain of water it is. *Holds fairly.* (ground 438, freezes 270, boilsHere 702, vapour 318)
- **Regret: Why so heavy for its size?** Seven tenths of it must be iron, the share Mercury has. A great blow early on could have taken the rest of its rock away. *Holds fairly.* (density 8210, earths 2.22)
- **Second Go: What is green, flat and still solid so near a star?** Glass. Ice there would go up into space at metres a day. When Here caught this moon, tides melted it, and lava thin as oil filled the low ground, lay level and froze to green glass, coloured by iron that has met no oxygen. Beads of the same glass were brought from the Moon. *Holds well.* (ground 246, glassSoftens 950, iceLostMetresADay 5.72)
- **Bath: What keeps the sea liquid so far out?** Tides. The three great moons pull each other's orbits long, and the giant kneads Bath seventy times as hard as Jupiter kneads Io. It is enough, but the crust under the sea can only be a few kilometres thick, its islands are all young volcanoes, and the moons drift outward and end it after some hundred million years. One has arrived in its good season. *Holds badly.* (tide 191, sun 9.97, ground 279, io 2.5)
- **Bath: Why is there oxygen?** Dark plants in the sea, living on a twenty-sixth of Here's light, which is still a hundred times what they need. Without `imaginedLife` the oxygen falls to what sunlight frees from water, a thousandth of this. One could nearly breathe it: there is enough oxygen for a mountaineer, but sixteen times the carbon dioxide that leaves a head clear, and sulphur. *Holds fairly.* (oxygen 9500, onEverest 7100, carbonDioxide 15800)
- **Goodness: Why is the giant green?** Methane takes the red, a sulphur haze takes the blue. The clouds lie deep, so that light passes through kilometres of methane twice. *Holds fairly.* (red 0.338, green 0.736, blue 0.452)
- **Further: Which iron makes Further red?** Ferric oxide in grains of a few millionths of a millimetre, a coat on every other grain. *Holds well.* (boilsWater 312, noon 281)
- **Further: What are the caps?** Water ice, with a skin of frozen air in winter. The air is thick enough for salt water to run in the deep valleys on a summer noon. *Holds well.* (airFreezes 167, ground 216)
- **Enough: What is in the cracks of Enough?** Salt from a sea that froze, turned ochre by radiation, and tar. Water swells as it freezes: a sea closing over from above splits its lid. *Holds fairly.* (ground 79, swells 1.09)
- **Crisp: Has Crisp any air?** None that lasts: at noon the ground melts lead. *Holds well.* (noon 620, leadMelts 601)
- **Ouch: Why has Ouch any air at all?** Potassium in rock turns to argon, and nothing so heavy leaves a world of this pull. It is far too thin for a parachute, which has been established. *Holds well.* (pressure 205, here 102000)
- **Goodness: Can a giant have moons this heavy?** Not by the usual way: a giant's own disc makes moons of a ten thousandth of its mass, and these are nearly a hundredth. The nearest honest story is that Goodness took them from the path of another giant that is no longer here. Nobody has seen it done. *Holds badly.* (share 0.00867)
- **Slip: Why is Slip blue in places?** Old coarse ice, swept clean and pressed clear: light goes metres into it and loses its red. *Holds well.* (ground 133, tide 12.5)
- **Pip: What makes Pip yellow?** Sulphur left behind when its ice went, standing in spires where larger grains shaded the ice beneath. *Holds fairly.* (ground 105, sulphurMelts 388)
<!-- /causes -->

Clouds and rain: Here, water. Bath, water. Regret, acid that rains and dries up again before the ground, and iodine snow on the high pole. Further, dust, thin water frost at dawn. Goodness, ammonia below and a sulphur haze above. The rest have none. Tides: strong in Bath (`warmsea`), felt in Slip, and in Here's sea about four times as high as our Moon raises, since Nearly is half again as heavy and nearer, with high water every three hours. That Nearly has not drifted off sooner needs a sea with few narrow places to rub in (softness over springiness .001, OURS).

`elements(world)` gives shares by weight for the element view and the visitor's instruments.

## 3. Sights

Where each serves the purpose that players know, in our own shapes and places (no height map, picture or coast of the game was opened; places come from our seed or from what the sight needs).

<!-- sights -->
| World | Sight | Across, km | High or deep, m | What made it |
| --- | --- | --- | --- | --- |
| Crisp | the Cool Cupboard | 41 | -3 200 | a crater at the pole whose floor never sees the star; frost lies in it at 90 K, two walks from rock at 600 K |
| Crisp | the Colander | 96 | -40 | sulphides boil off in the noon heat and leave flat bright hollows |
| Regret | the Ink | 3 900 | -2 100 | the lowest third of Regret, filled with acid |
| Regret | the Stair | 740 | 7 000 | iron-rich crust pushed up; under 1.7 g rock flows if piled higher |
| Regret | the Black Snow | 1 100 | 30 | iodine falls out of the air where the polar plateau is coldest |
| Crumb | the Dent | 71 | -14 000 | one blow, more than half as wide as the moon, taken up by its pores |
| Nearly | the Three Handles | 1.1 | 470 | the roof of a lava tube left standing. The tube ran along a rim; both flanks slid into the canyon and the thickest hoops stayed |
| Nearly | the Great Saucer | 930 | -5 200 | one of three blows that let dark lava in |
| Nearly | the Other Saucer | 610 | -4 300 | the second |
| Nearly | the Far Dish | 480 | -3 900 | the third, on the side that never sees Here |
| Nearly | the Seam | 640 | -3 600 | the lid of a cooling moon pulled apart along the Great Saucer's outer ring |
| Second Go | the Level | 212 | 0 | a lake of lava that lay as level as water and froze to glass |
| Second Go | the Loaves | 160 | 4 800 | hills of the first crust, too light to sink |
| Further | the Way Through | 2 300 | -7 100 | the crust split when the plain beside it rose; salt water ran in it on summer noons and still does |
| Further | the Lid | 780 | 1 900 | water ice with dust between, one sheet for each lean of the world |
| Further | the Other Lid | 520 | 1 400 | the same, colder, with frozen air on it |
| Elbow | the Frown | 310 | 5 200 | the side that faces Further bulges where it was drawn out when it froze |
| Also | the Reason to Go | 890 | -11 000 | the sea under the crust froze, swelled by a tenth, and split its lid a fifth of the way round |
| Goodness | the Thumbprint | 14 000 | 60 000 | a storm between two winds that blow opposite ways, fed by the giant's own heat |
| Bath | the Dry Bits | 410 | 3 100 | volcanoes over the hottest rock; each lasts some hundred thousand years, then goes under |
| Bath | the Kettle | 58 | 2 700 | tides squeeze the rock below twice in each round |
| Slip | the Shelves | 540 | 2 600 | ice over a deep sea, broken and tilted by tides |
| Ouch | the Long Way Down | 720 | 9 800 | half of a crater that broke in two; nothing here wears rock away |
| Lump | the Heap | 190 | 16 000 | two moons that touched slowly and stayed |
| Pip | the Bristles | 60 | 900 | ice left between large grains, the grains stayed as caps |
| Enough | the Glaze | 2 900 | -600 | the sea below froze and swelled |
| Here | the Site | 9.0 | 0 | chosen because the sea is to the east and nobody objected in time |
| Here | the Old Whitehorn | 120 | 6 300 | two plates meeting |
<!-- /sights -->

**The arches.** A parabola of basalt 1 150 m wide and 470 high under 1.63 m/s2 presses with 1.7 MPa at its crown and 4.3 at its feet; sound basalt bears more than 100 (DERIVED). Finite element work finds lunar lava tubes a kilometre wide stable with a roof of metres, and up to five kilometres when deep (Blair and others 2017, abstract). So size is no obstacle. That the flanks slid away on both sides and left the hoops is a story that could happen; nobody has seen one.

## 4. The people

`record/people.ts` holds the Tupple in the shape that the settlements read, and what they alone have as a value: `HABIT.recklessness`. Any people that builds rockets can be given it. With .1 most of their rockets arrive; with 1 few do (tested).

The body is a record for the shared body builder, `people/tupple.body`: .92 m tall, a wide low head on a pear of a body, amber eyes set apart on mounds with a level bar for a pupil, three soft lobes from brow to nape, three fingers and a thumb with pads. Suits are sailcloth with red bands under a bell jar. At the first jolt the suit fills to a ball of 1.7 m, which falls at 23 m/s and bounces. Everyone is always found, whole, waving. **Broken rule, named:** no body could stand the pushes and landings that these take. That is the joke, and it is kept.

## 5. The program

**A rocket** (`play/rocket.ts`) is first worked out soundly from its task: kicks needed, stages from the top down by the rocket equation, engines by weight. That one always exists, and reaches orbit (tested). Then sixteen slips are drawn, each likelier with recklessness: a fin missing, the up-finder hammered in the wrong way round, stages listed by size, a clamp that sticks, a damp booster, a booster that lets go early, too much engine, a soft joint, a hose from a tank to itself, a sofa. After each failure they add boosters and rods.

**A flight** (`play/flight.ts`) is a stiff rod in the plane of its climb, stepped at 1/50 s from the moment of launch: thrust by height, a nozzle that swings 6 degrees, drag, side force at nose and fins, one bending wave that the rods stiffen and the steering can feed, tanks that empty, stages that part when told. It turns over, bends in two, meets the air sideways, falls back or goes round because the sums say so. Nothing chooses an ending. Not in it: wind, sloshing, roll.

**When.** Launch slots come every second sunrise at the site, a little after dawn. Whether a slot is used, for what, and with which slips are chances by the slot's number. So everyone sees the same disaster at the same second, and any flight can be asked for alone. Only the 61 years before the clock's zero remember anything; they are worked out once (`play/bake.ts`, about 30 s) and kept as `programme.json`.

<!-- story -->
| Goal | Year first reached | Flight | Tries before | Tries in 61 years | Reached |
| --- | --- | --- | --- | --- | --- |
| up and down | 1 | 1 | 0 | 226 | 17 |
| orbit | 3 | 24 | 2 | 1705 | 254 |
| Nearly | 8 | 107 | 6 | 917 | 352 |
| Second Go | 11 | 161 | 3 | 427 | 92 |
| Regret | 15 | 261 | 4 | 281 | 8 |
| Further | 17 | 315 | 0 | 397 | 105 |
| Elbow | 22 | 485 | 2 | 115 | 33 |
| Crumb | 23 | 565 | 8 | 213 | 32 |
| Crisp | 23 | 567 | 0 | 219 | 80 |
| Also | 25 | 707 | 3 | 183 | 54 |
| Goodness | 33 | 1240 | 27 | 108 | 4 |
| Pip | 33 | 1241 | 0 | 42 | 16 |
| Lump | 34 | 1321 | 0 | 59 | 18 |
| Bath | 37 | 1524 | 11 | 167 | 6 |
| Slip | 40 | 1833 | 1 | 51 | 23 |
| Ouch | 43 | 2203 | 2 | 36 | 13 |
| Enough | 48 | 2882 | 7 | 104 | 47 |
<!-- /story -->

How flights ended: <!-- ends -->
torn 1737, orbit 1588, far 395, tipped 309, short 268, bent 236, dropped 200, headless 172, spun 142, hopped 125, stood 78. Of 5 250 flights, 1 588 reached orbit (30 in 100). Left out there: 1334 things; flags on 14 worlds; about 3 774 spent stages.
<!-- /ends -->

**What they left** stands where its flight came down, with date, speed and state: upright, on its side, on its roof, in a crater, under the sea, or adrift. A page and a flag for each.

## 6. For the visitor

- *From the hill:* the next slots from `coming(t)`, the flight from `live(slot)`.
- *Aboard:* `Flight.path` gives height, way east, lean and bend twice a second; the engine's ride camera can follow it.
- *Plan a voyage:* `play/transfers.ts` asks the shared orbit maths (`photoreal/src/journey`, cloud/orbital-travel) for whole paths, with true waits. `calendar` gives the price of leaving on the wrong day.

<!-- ways -->
| To | Next good moment, days from zero | Days on the way | Both kicks km/s (whole path) | Chances every, days |
| --- | --- | --- | --- | --- |
| Nearly | 5.1 | 2.9 | 3.92 | any day |
| Second Go | 0.0 | 10.3 | 3.76 | any day |
| Crisp | 29.9 | 82.1 | 15.71 | 116 |
| Regret | 457.4 | 175.7 | 8.58 | 586 |
| Further | 199.4 | 232.1 | 5.59 | 784 |
| Also | 311.7 | 511.0 | 11.18 | 454 |
| Goodness | 167.6 | 805.3 | 13.68 | 402 |
| Enough | 157.0 | 2 026.1 | 12.59 | 390 |
<!-- /ways -->

## 7. The observer

<!-- bank -->
489 lines: 46 before a flight, 140 on what happened, 92 on what followed, 34 on wrecks, 14 on flags, 77 on worlds, 30 on the people, 20 on the site, 12 on waiting, 24 in the observer's own book.
<!-- /bank -->

A line may be said only where its condition holds, so it is true of that flight. Numbers come from the flight. The choice favours lines that say something particular, and those not heard for a while; it remembers forty flights and nothing more, so any flight can be asked for alone. In 200 flights in a row no line came back within eight (tested). Lines marked `early` stop after year 40, lines marked `late` begin in year 45: the observer is won over. No line holds an exclamation mark, a cruelty or a name from the game (tested). No language model.

Three flights as told:

> Flight 5263. As far as one can tell from here, everything is where it should be. There is some unease at the site.
> The flight went according to the plan. The plan was finished during the flight.

> Flight 5267. One booster was found to be damp. It has been fitted on the side away from the cameras.
> The rocket ended after six seconds. Its parts came down over the next few minutes, in order of interest.

> Year 16. They have come back from it. My sum is still on the door. It is correct.

## 8. Rounds

Pictures were looked at after every drawing and mended at the cause; the sheet `rounds.png` keeps some of the way.

1. **Worlds.** Craters were lumps of noise. Now each lies on the ground as a bowl with a rim and an age. Portraits lit fuller, so that they are not eggs.
2. **Tupple.** Eyes looked up, arms were webbed to the body, faces were pale. Rest pose opened, eyes set forward, skin greener.
3. **Site.** Smoke vanished before the sky, since two things that fill one space cannot be sorted by their nearest point. Air and smoke are now one layer. Hall moved into view.
4. **Moons.** Light came from behind the lander. Sun moved to one side; the engineer faces it.
5. **A fresh judge** (an assistant shown only the pictures and 26 flights of remarks). Said: funny, the voice consistent; best the engineer asking for a lift and the short visit; the people not to be taken for the game's; the crew left behind not readable; too dark in three; faces turned away; cliffs like cardboard; some remarks unclear or too near cruel. Mended: the rocket is now seen leaving without its crew, some of the crowd look round, light and finer ground, twelve lines rewritten, no two counts in one telling.
6. **The same judge's first wish was refused:** to change colours and moons until the layout is no longer known. The owner asked for a layout that players recognise.
7. **A second fresh judge**, on the mended pictures and the guide's pages. Said: the crew left behind reads without a word; nobody is mocked; the change in the observer is believable because deeds show it; faces close up a little eerie, with jagged mouths and torn collars; pages of wrecks reuse lines. Mended: mouths and hems are laid on as lines, each pose has its own mood, bodies differ by seed, six lines rewritten, and every wreck has one small thing that is only there (36 things in 18 ways); private remarks are made at one place only. The last pictures were not judged again by anyone fresh.

That is seven rounds, two of them with a judge who had not seen the work. The brief asked for six judged ones; by its strictest reading there were two.

## 9. What the engine must build

| Piece | There now | Missing | Cost, as counts | Cheapest that still looks right |
|---|---|---|---|---|
| Star system record | `system()` gives worlds as cloud/orbital-travel takes them | entry under `imaginedPeople` in the catalogue | 17 worlds, 1 conic each a frame | same |
| World looks | `draw/src/orb.rs`: two spectra mixed by craters, basins, cracks, caps, seas | port onto the shared planet pages; basins and canyons as edits of its height | about 70 noise reads a pixel without pages; 0 with them | pages at two levels finer than the pixel |
| Iodine air, methane depth | cross sections in `chemistry.ts` | one more taking-away term per channel in the shared air | 1 exponential more a step | a table by height and sun |
| Flight | `fly()`, 20 000 steps of 1/50 s | worker call when a slot comes near | 13 ms measured in node on one core; path 0.8 kB a second of flight | same |
| Program | `coming`, `live`, `programme.json` (200 kB) | loading only what is near; 60 kB if packed | one flight a slot | same |
| Rocket mesh | `draw/src/stuff.rs` | the shared maker of cloud/spacecraft, when it is there: hand it stages, faults and rods | 40 000 to 150 000 triangles near | one tube a stage under 40 pixels, a point under 1 |
| Fire and smoke | balls of gas, marched | the engine's one volume march with balls as a primitive | 200 to 700 balls, about 70 steps a ray that meets them | 24 steps, light kept in a coarse grid |
| Tupple | body record, six poses | walk, panic and joy by cloud/motion; skin at three levels | 38 000 points near | 2 000 at 10 m |
| Wrecks and flags | 1 334 with place and state | drawing within 50 km of the eye | 1 instance each | a glint from orbit |
| Remarks | `Teller`, `remark` | place in the field guide and a subtitle | up to 40 flights to be heard first, under a second in a worker | the last six |

Order: system record, looks, program and flights as points of light with a trail, remarks, rockets, people, wrecks.

## 10. Weak points

- Three causes hold badly and say so: Bath's warmth (enough, but short-lived), the giant's heavy moons, and how anyone survives.
- The layout numbers were typed from memory; the game's wiki could not be reached from this machine. Five distances were confirmed from search listings and the rest by sums that agree within 2 parts in 1000. Methane outside .727 um, and most reflectances, are PRIOR.
- Stable for as long as was run, which is a ten-thousandth of the system's age.
- The figures do not walk: the shared motion maker was not joined. Poses are still; in the clip the crowd only hops.
- The hall, houses and tower are simple shapes made here. They should come from cloud/buildings and cloud/settlements.
- Landing errors, and the chance of missing a world, are bells with widths typed in.
- No wind, sloshing or roll in flights. Voyages after orbit are sums, not flown.
- Clouds from orbit are a painted height, not volumes.
- Other bands: `bands.png` shows five worlds in visible, near infrared and heat. In the near infrared Regret's ground can be seen through its violet air, since iodine takes up nothing there. The temperatures of cloud tops are typed in, and there is no ultraviolet or radio.
- The clip is 960 px wide. What stands still is clean (each frame's change is laid on one well drawn plate), but the hopping crowd is smeared, and the crew's round suits are hardly seen.
- The shared body builder fails on a `vary` line of two words (it reads a third that is not there). Worked round in `people/tupple.body`; to be mended by its owner.

## 11. Sources

READ or LISTED: Blair and others 2017 on lava tubes (Icarus 282, abstract); Saiz-Lopez and others 2004 and Spietz and others 2006 on iodine vapour (peak 4.24e-18 cm2 at 533 nm, 2.19e-18 at 500 nm); Karkoschka 1994 on methane, by way of a 2003 study of Saturn (3.86 a km-amagat at 726.5 nm); handbook pages on sulphuric acid (boils near 337 C, 1 mm of mercury at 146 C); Lunar Sample Compendium on the Apollo 15 green glass (iron as in mare basalt, little titanium, fire fountains); player listings for Laythe, Pol, Jool, Dres and Duna; a player's report that the giant's moons do not last under true gravity. PRIOR: Yoshida 1990 (integrator), Peale and others 1979 (tides), Gladman and others 1996 (locking), Barrowman (fins and noses), Wyman and others 2013 (the eye's curves), Fortney and others 2007 (giants' sizes), the 5.8 m^(1/3) rule for fireballs.
