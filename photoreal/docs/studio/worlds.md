# Studio worlds: places

Work of the job studio-worlds, 24 December 2026, one of three (places here; `studio-life`; `studio-peoples`). Records and tools: `photoreal/tools/objects/studio-worlds/`. Pictures: branch `cloud/studio-worlds-images`. Running board: [studio-worlds.md](studio-worlds.md). All 120 raw ideas with their verdicts: [worlds-ideas.md](worlds-ideas.md).

**In short.** 120 raw ideas, 82 of them new after a strict search for twins and for things already to be seen on Earth or in known works. 30 places are records that pass the atlas's physics checker and can be drawn from data alone. Ten were carried to finished pictures, and in three of these the living thing made by studio-life for that place stands in it. Fourteen worlds are whole: place, life and people made for each other by three jobs. Everything imagined is off by default.

Nothing here has run on a graphics card. Every picture is an offline drawing by the project's own path tracer.

## 1. How it was made

| Step | Who | What came of it |
|---|---|---|
| 120 raw ideas | three inventors who did not see each other's lists (matter; sky and light; a walker) | 42 quiet, 48 strange, 30 at the edge |
| Physics | a scientist | 44 sound, 47 to mend, 29 broken; each with the smallest change that mends it |
| Likeness | a twin hunter with the 256 atlas worlds beside him | 39 clear, 32 near something, 23 twins among ourselves, 26 already to be seen on Earth or in a known work |
| Left | | 82 new ideas |
| Drawn | from records, in shape, colour and light | 24, and 6 more that the other two jobs asked for |
| Judged | an art director; a stranger who saw numbered pictures and no words | ten carried on |

What the scientist changed, and what it gave: **Seam** needed no broken rule at all once the gas came out of a fault under the ridge. **Dangle** was a hill of rock on a neck like a tree (30 000 times too strong a pull); as thirty metres of salt it may truly creep. **Dither**'s waves are a hand apart, so the lake became pools seen from above. **Burnel**'s balls cannot be larger than a head. **Rowel** came through whole: star, year of eleven hours and edge of the ring agree.

Three inventors, apart, each brought white shadows, a river on its own wall, one giant snowflake and a rainbow on the ground. That is a sign of what comes easily, not of worth.

## 2. A place is a record

One JSON file: the fields of the world atlas (`../worlds/record.ts`), then `moment`, `smell`, `sound`, `compose`, then `stage`, which draws it. Nothing in the maker names a place.

| Part of `stage` | Holds |
|---|---|
| `air`, `suns`, `covers` | pressure, gases, warmth and hazes, solved in 16 wavelengths by `planet-air`; stars with colour, width and height |
| `land` | steps over named fields: add, max, min, set, beds, floor, roof. Fields (`fields.ts`): rolls, ridges, dunes, waves, line, off, step, cone, heap, bowl, plates, cracks, rills, rings, swirl and others |
| `coats` | colour by slope, height, side, field, shells in the rock, marks, or the eye's own bow |
| `sets` | solids: 18 shapes, each with a few numbers (`shapes.ts`); spacing, size, where; all tops or feet at one height if asked |
| `marks` | what a standing thing does to its ground: shade, tail, figure of eight, burnt fan, ring |
| `tufts`, `water`, `canal`, `glow`, `veils`, `fog`, `ceiling`, `dome` | grass, also on tops of solids; water, also above its land; ground that shines; sheets of flame; mist; cloud floor with holes; a sky that is one lamp |
| `guests`, `towns` | life of studio-life and buildings of studio-peoples that belong here; drawn only with `life=1` and `people=1`, when the branches are joined (two conflicts, see the board) |
| `sky` | ring from the ground, globe with phase and rings, hot disc round a star, aurora, band of stars |
| `cam`, `film` | where one stands, lens, exposure: the art direction, as numbers |

`node draw.ts OUT launder` draws one; `stage=shape` and `stage=colour` give the first two stages of a sketch. The tracer, its air, leaves, rock and water are the shared ones (`living-ground/draw`, `wild-worlds`, `planet-air`, `many-suns`); the film is `cinematic-light/develop.py`.

## 3. What can be remixed

- **Relatives:** `node mix.ts kin rondel 8`. Widths move by up to 1.35 either way, heights 1.4, crowding 1.3, haze 1.8, the sun by 25 degrees with every shade that follows it.
- **Parts lent:** `node mix.ts lend foreday rowel sky`. Parts: sky (stars, what hangs there, air), ground, things (solids, grass and the marks they leave).
- **How many hold:** of all pairs among the thirty, 870 of 870 with a lent sky, 843 with lent ground, 870 with lent things; 239 of 240 relatives. The test is weak: it catches a wall before the eye, a mark without its thing and a place without light, and no more. "Hold" means that the eye is clear of the land and nothing is asked for that is not there. It does not mean beautiful: see `mixes/` on the pictures branch, unpicked.
- **Lent by name:** each record's `lends`.
- **A gift of the generator:** relative 7 of Rondel closed its rings round a hill, which the designed one never did; it is now the designed one.
- **Still one-offs:** cameras of mixes are the host's; `canal` places keep their widths because land and water must agree; words are not rewritten.

## 4. The places

Numbers are worked out by the atlas's laws. "Broken or doubtful" is what a record owns up to; the checker finds no other fault in the thirty.

<!-- places -->

### Quiet

**Blanch: The shadows are white** (plausible). The sun strips the night frost in minutes wherever it touches, so frost stays only where light has not come, and every shadow lies white on black ground.
- *Numbers:* pull 0.45, 0.3 bar of CO2 and N2, -48 C and 22 either way, day 40 h, year 742 d, white star 0.4 degrees wide.
- *First:* A black plain full of stones, each with a sharp white shadow pointing away from the sun. *Later:* The white is about six times as bright as the sunlit ground beside it. Walk round a stone at noon and the frost has a bare edge exactly one stone wide.
- *Best:* forty minutes after sunrise, when the shadows are longest and complete. *Smell:* cold iron, struck flint. *Sound:* a faint tick as the stones warm.
- *Stand:* a low rise, the sun behind your left shoulder; the first two hours after sunrise. From above and behind, so all shadows run into the picture and give it its lines; no sun in frame.
- *Still missing in the makers:* frost that knows the sun's path, as a map kept for the day.

**Clerel: A pillar of day for each lake** (plausible). Over each cold lake the air sinks and dries and keeps one hole open in the low cloud, so daylight comes down only there and slides off its lake as the sun moves.
- *Numbers:* pull 1.00, 1.2 bar of N2 and O2, 9 C and 7 either way, day 30 h, year 511 d, tide 0.1 m, white star 0.5 degrees wide.
- *First:* A dark flat moor under grey cloud, with separate shafts of sunlight standing on it into the distance. *Later:* Each lake has a green crescent on one shore, where its light spends the afternoon.
- *Best:* when the light first touches the far shore. *Smell:* peat, cold water. *Sound:* birds, but only from the lit places.
- *Stand:* a hill at the moor's edge; mid morning. Low horizon, the shafts as columns of a hall, each paler than the one before.
- *Still missing in the makers:* holes in a cloud floor tied to what lies beneath; here a made ceiling stands in for planet-clouds.

**Foreday: The mountain has its own morning** (ordinary). Weak weight and one patient volcano made a cone so high that the sun strikes its head almost two hours before the land below has day.
- *Numbers:* pull 0.25, 0.12 bar of N2 and O2, -14 C and 12 either way, day 90 h, year 184 d, orange dwarf 0.8 degrees wide.
- *First:* Over dark flat land one small rose triangle of rock stands lit in the dusk, high above anything that has day. *Later:* The light comes down the mountain at walking pace. There is a path that keeps up with it.
- *Best:* the first minute, when only the tip has light. *Smell:* frost, wormwood. *Sound:* nothing.
- *Stand:* the steppe, seventy km from the summit; an hour before sunrise. Almost all sky; one lit thing, small, off the middle.
- *Still missing in the makers:* far mountains lit by a sun under the horizon, in the engine's air. *Broken or doubtful:* a small world this warm loses such air in some hundred million years; the volcano must keep giving it back.

**Hassock: The ground used to be up there** (plausible). Tussock roots and their lime kept a column of earth standing under each clump while wind took the rest, so every tuft still marks the level of the lost plain.
- *Numbers:* pull 0.60, 0.8 bar of N2 and O2, 12 C and 8 either way, day 27 h, year 218 d, orange dwarf 0.7 degrees wide.
- *First:* Thin earth pillars twice as high as a house, each with a shaggy cap of grass, and every cap at one height. *Later:* The pillars are banded, and the bands run on from one to the next: they are one plain. When a cap dies its pillar is gone in thirty years.
- *Best:* the last quarter hour of day, when only the caps are still lit. *Smell:* hay, dry clay. *Sound:* wind combing grass far overhead.
- *Stand:* on the floor, looking up between them; just before sunset, sun behind the caps. Stand low: the caps draw a second horizon, and the eye completes the ground that is gone.
- *Still missing in the makers:* tufts on the tops of solids, offered here as `top`.

**Lampstone: Hills you can see the sun through** (plausible). An old salt lake left beds of clear gypsum, and wind that comes only from north and south has cut them to standing leaves so thin that low sun shines through the stone.
- *Numbers:* pull 0.60, 0.8 bar of N2 and O2, 21 C and 9 either way, day 25 h, year 199 d, orange dwarf 0.7 degrees wide.
- *First:* Rows of tall thin stone leaves glow honey and rose from inside. *Later:* Each layer is one summer of the lake. With your ear on a leaf you hear the wind on all the others.
- *Best:* the half hour when the sun stands behind the rows. *Smell:* nothing, then dust. *Sound:* a low hum, one note for each leaf.
- *Stand:* on the shaded side, sun beyond the stones; the first and last half hour of day. Straight into the light; the stone is the lamp and the ground stays dark.
- *Still missing in the makers:* stone that lets light through, offered here as `sheet`.

**Launder: The river on top of a wall** (plausible). The water is so full of lime that it sets stone wherever it splashes, so bed and banks rise together until the river runs along the top of its own wall.
- *Numbers:* pull 0.87, 1.6 bar of N2 and CO2, 19 C and 6 either way, day 27 h, year 391 d, tide 0.7 m, sun 0.5 degrees wide.
- *First:* A pale wall as high as a church winds over a green plain, with a river brimming along its top. *Later:* Every leaf that ever fell in is there in the wall, as a cast. Old breaks show as cones of stone where the river once fell out.
- *Best:* the hour when low sun lights the wall and the water carries the sky. *Smell:* wet chalk, mint. *Sound:* water overhead, drips all along the wall.
- *Stand:* a mound beside the wall, eye level with the water; evening, with the sun along the wall. The wall as one line from near corner to horizon; the water only a thin bright edge.
- *Still missing in the makers:* a river held above its land, for the water system; stone that grows by splash.

**Loudfall: The river that can be heard for a day** (plausible). A great river goes over one edge nine hundred metres high at the closed end of a gorge, and the sound has nowhere to go but down the gorge.
- *Numbers:* pull 0.82, 1.2 bar of N2 and O2, 14 C and 6 either way, day 29 h, year 383 d, tide 0.2 m, sun 0.5 degrees wide.
- *First:* At the end of a dark gorge one white column stands from rim to floor. *Later:* The walls are polished at the height where the sound is strongest. A day's walk away the first birds sing.
- *Best:* the flood, once a year, when the sound can be seen in the pools. *Smell:* cold stone, moss. *Sound:* one note felt in the chest.
- *Stand:* the gorge floor, two km from the foot; late sun on the falls, floor in shade. Two dark walls and one white line; nothing else is needed.
- *Still missing in the makers:* sound as a field that wears and feeds.

**Rondel: Hills cut like agate** (plausible). Iron crept into wet sandstone from many points and dropped out in rings, and wind has since cut round hills straight through the rings.
- *Numbers:* pull 0.70, 0.9 bar of N2 and CO2, 24 C and 9 either way, day 31 h, year 186 d, orange dwarf 0.8 degrees wide.
- *First:* Round bare hills banded in rust, cream and plum, with rings inside rings. *Later:* Each set of rings closes round one cracked pebble, the point it all started from.
- *Best:* the ten minutes after a shower, when wet stone doubles its colour. *Smell:* rain on dust. *Sound:* wind, sand hissing.
- *Stand:* a saddle between two hills; side light, an hour before sunset. A long lens, hill behind hill, so the bands answer each other; little sky.
- *Still missing in the makers:* colour by distance in three dimensions, offered here as `shells`.

**Roundel: Rings that grew into lakes** (plausible). One creeping turf grows outward and dies behind, its live rim catches dust and becomes a bank, the bare middle holds rain, and rings that meet stop each other.
- *Numbers:* pull 0.92, 1 bar of N2 and O2, 14 C and 7 either way, day 29 h, year 367 d, tide 1.1 m, sun 0.5 degrees wide.
- *First:* A plain covered in round lakes of every size, each with a raised green bank, touching but never crossing. *Later:* Every lake is one plant. The largest are older than the hills round them.
- *Best:* sundown after rain, every lake brim full and gold. *Smell:* cut grass, mud. *Sound:* frogs of a sort, lake answering lake.
- *Stand:* the only hill; evening, facing the light. From high enough that the lakes close up to scales of light.
- *Still missing in the makers:* ground shaped by the age and meeting of plants.

**Slake: The floor that sets at dusk** (plausible). The salt here holds its own water and melts in it at thirty-two degrees, so the plain is a warm rose pool at noon and a stone floor by midnight, and at dusk it sets, plate by plate.
- *Numbers:* pull 0.75, 0.9 bar of N2 and O2, 30 C and 13 either way, day 34 h, year 269 d, tide 0.5 m, sun 0.6 degrees wide.
- *First:* A white plain in plates, and between them the last rose water holding the evening. *Later:* Setting gives back the heat of the day: the floor stays warm under your feet half the night. Anything heavy left out at noon is gone.
- *Best:* the ten minutes when the plates meet and the last water closes. *Smell:* sea, violets. *Sound:* a creak that runs for kilometres.
- *Stand:* the shore first, the plates an hour later; sundown. Nearly nothing: one level line, plates getting smaller, all the colour in the water.
- *Still missing in the makers:* ground that is solid or liquid by its warmth.

**Wheeltide: The tide goes round like a hand** (plausible). In a wide round shallow sea the tide has no shore to climb and goes round instead, so everything moored swings once a tide and scours its own ring in the sand.
- *Numbers:* pull 0.92, 1 bar of N2 and O2, 23 C and 3 either way, day 27 h, year 335 d, tide 2.5 m, sun 0.6 degrees wide.
- *First:* Clear shallow water to the horizon, and under it pale rings in the sand, all of a size. *Later:* The rings are not quite round: the long side points the way the biggest storm came.
- *Best:* slack water, which here never comes: only the hour when the hand points at you. *Smell:* warm weed. *Sound:* small water.
- *Stand:* one of the few sand hills; morning, the moon still up. Look down enough that the rings carry the eye out.
- *Still missing in the makers:* a turning tide in the water system.

### Strange

**Aerfrost: The air lies down** (plausible). On its long thin orbit each winter lasts a hundred and twenty years, and the air itself falls as snow and lies in cliffs until the sun comes back.
- *Numbers:* pull 0.74, 0.002 bar of N2, -232 C and 6 either way, day 30 h, year 234 of ours, sun as a point.
- *First:* Broken sheets of clear blue frozen air stand on white ground under a black sky, lit by one spark. *Later:* Under the cliff is a door. It opens outward, which was a mistake.
- *Best:* the first day the cliff smokes. *Smell:* none. *Sound:* none until spring, then all at once.
- *Stand:* the foot of a cliff of air; the last year of winter. Low light through standing sheets, everything else in black shade.
- *Still missing in the makers:* air that freezes out and comes back over an orbit.

**Burgeon: A forest grown from salt** (plausible). Springs of metal brine rise through a lake thick with silica, grow a skin at once, burst it and set again as a tube, higher and higher.
- *Numbers:* pull 0.39, 1 bar of N2 and CO2, 34 C and 6 either way, day 38 h, year 425 d, tide 0.2 m, white star 0.5 degrees wide.
- *First:* Thin crooked trunks of blue, green, rust and white stand by the thousand out of a glassy lake. *Later:* They are hollow and still wet inside. When the lake sinks they stop, and the tallest ring like pipes.
- *Best:* the hour a new spring opens and a trunk climbs a hand a minute. *Smell:* swimming bath, copper. *Sound:* small cracks, then trickling.
- *Stand:* the shore, wading depth; morning, haze and side light. Verticals against haze, each colour kept to its own stand.
- *Still missing in the makers:* growth of tubes from a spring, over time. *Broken or doubtful:* a small warm world like this keeps nitrogen for some hundred million years only; it is young.

**Burnel: The sun writes its diary** (plausible). An old impact splashed out balls of clear glass that came to rest on peat, and each gathers the sun to a point behind it and scorches a curve through the day, broken wherever a cloud went over.
- *Numbers:* pull 0.96, 1 bar of N2 and O2, 16 C and 7 either way, day 23 h, year 407 d, white star 0.5 degrees wide.
- *First:* Clear glass balls lie on a brown moor, each holding the land upside down, and behind each a fan of black curved lines. *Later:* The lines are a record: every clear noon for a century, and one summer without any.
- *Best:* the second a cloud clears the sun and every ball begins to smoke. *Smell:* peat smoke. *Sound:* larks of a sort, a hiss.
- *Stand:* kneeling; noon of a clear day after cloud. Close and low; one ball holds the whole landscape, the rest repeat it.
- *Still missing in the makers:* light gathered by glass onto the ground (caustics) and what it burns.

**Dangle: The drop of salt** (plausible). Salt flows if you wait, and under a great arch thirty metres of it have been sagging for forty thousand years into one clear drop on a neck, which will fall this century or the next.
- *Numbers:* pull 0.24, 0.9 bar of N2, 41 C and 6 either way, day 52 h, year 77 d, orange dwarf 1.3 degrees wide.
- *First:* From a dark arch hangs a smooth drop as big as a church, on a narrow neck, over a flat plain, with the sun behind it. *Later:* Older drops lie sunk in the plain below, each the shape of a coin. There are nine.
- *Best:* one second in forty thousand years. *Smell:* salt. *Sound:* a groan, some evenings.
- *Stand:* the plain, where the sun stands behind the drop; an hour before sunset. One dark frame, one lit thing in it, and a great deal of empty floor for it to fall on.
- *Still missing in the makers:* slow flow of salt over a long clock. *Broken or doubtful:* nitrogen leaves so small and warm a world in a hundred million years; seepage keeps it up.

**Dither: Pools that change their minds** (plausible). Springs feed the pools iodine salts, peroxide and a weak acid, a mixture that swings between amber and blue black, and the change spreads in rings and turning spirals.
- *Numbers:* pull 0.75, 1.1 bar of N2 and O2, 22 C and 5 either way, day 24 h, year 490 d, tide 0.1 m, white star 0.5 degrees wide.
- *First:* Shallow pools covered with slow spirals of amber and blue black, sharp as ink. *Later:* Two waves that meet put each other out. Drag a finger through and you leave two new spirals that turn against each other.
- *Best:* the first minute after the wind drops, when the first ring starts from one grain. *Smell:* iodine, wet stone. *Sound:* fizz.
- *Stand:* the rim of a pool, looking down; a windless morning. Look down; the pools are the picture and the sky is only in the water.
- *Still missing in the makers:* a two-state wave pattern run from seed and clock, offered here as a still field `swirl`.

**Druse: A hillside of broken geodes** (plausible). Gas in thick lava under weak weight left bubbles as large as halls, hot water lined them with violet quartz, and the hill has worn back and cut hundreds of them open.
- *Numbers:* pull 0.15, 0.3 bar of N2 and CO2, -5 C and 20 either way, day 21 h, year 526 d, white star 0.5 degrees wide.
- *First:* A dull black hillside pitted with great round hollows, and every hollow blazing violet inside. *Later:* In the sealed ones there is still the water of that time. You can hear it if you roll a small one.
- *Best:* sunrise, for the hollows that face it. *Smell:* cold stone. *Sound:* your own voice, back from each hollow in turn.
- *Stand:* the foot of the slope, sun behind you; the half hour when low sun goes straight in. Dark ground nearly without detail, so that the only colour is inside.
- *Still missing in the makers:* hollows lined with crystals as a kind of rock in the terrain system. *Broken or doubtful:* a world this light holds air for a short age only; the lava gave it.

**Foil: Metal out of thin air** (plausible). Air of carbon monoxide picks nickel out of warm rock as an unseen vapour and lets it go wherever the ground is really hot, so every vent has plated itself with bright metal.
- *Numbers:* pull 0.91, 3 bar of CO and N2, 55 C and 8 either way, day 28 h, year 333 d, sun 0.6 degrees wide.
- *First:* Mirror bright domes stand on a dull brown plain, holding bent pictures of the sky and of each other. *Later:* A dome is in thousands of thin coats like an onion. The dull ones have gone cold.
- *Best:* sunset, when each dome holds the whole evening once more. *Smell:* none, which is the danger. *Sound:* metal ticking as it cools.
- *Stand:* between two domes, where you see yourself in both; sunset. One dome near, cut by the frame, the rest as beads of light to the hills.
- *Still missing in the makers:* mirrors on the ground in the live engine.

**Lapbow: The rainbow lies on the ground** (plausible). An impact threw up melted rock that rained back as clear glass beads, and each bead bends sunlight as a drop does, so the bow lies on the floor and goes where you go.
- *Numbers:* pull 0.50, 0.3 bar of CO2 and N2, 5 C and 14 either way, day 31 h, year 421 d, white star 0.5 degrees wide.
- *First:* A bright curve of colours lies flat on dark ground, bending away on both sides of your own shadow to the horizon. *Later:* Two people standing side by side each have their own bow. It is narrower than ours: glass bends light more than water.
- *Best:* the quarter hour when the bow just reaches the horizon and stands open. *Smell:* dust. *Sound:* beads creaking underfoot, like snow.
- *Stand:* any low rise, back to the sun; sun at ten to fifteen degrees. Symmetry on purpose: the bow is built round the eye.
- *Still missing in the makers:* a coat whose colour depends on the eye and the sun, offered here as `bow`.

**Nettle: Ground that holds its charge** (plausible). No rain has come for a million years to carry charge away, so wind and sand keep the whole land charged and everything light and thin stands on end.
- *Numbers:* pull 0.82, 0.7 bar of N2 and O2, 18 C and 12 either way, day 26 h, year 328 d, sun 0.6 degrees wide.
- *First:* A gravel plain where each blade stands dead straight, all alike, as if listening. *Later:* Touch the ground first with a chain. Paths are lines where the grass lies flat.
- *Best:* when a gust passes and a whole slope lies down and gets up again. *Smell:* ozone, hot flint. *Sound:* fine crackling at your sleeves.
- *Stand:* a gravel crest, grounded; low sun through the dust. Backlight, every blade an upright stroke.
- *Still missing in the makers:* a charge field that bends blades and hair.

**Nilmoor: Hills with no surface** (speculative). A moss of upright hairs so fine that light goes in between them and does not come out covers the whole land, so the hills have no shading and only streams and edges show where they are.
- *Numbers:* pull 0.71, 0.4 bar of CO2 and N2, -3 C and 6 either way, day 26 h, year 476 d, tide 0.1 m, white star 0.5 degrees wide.
- *First:* Under a pale sky there is flat black shaped like hills, with one bright stream that seems to hang in it. *Later:* Hold out a hand to find the slope. The moss is warm: it keeps all the light it gets.
- *Best:* mist between the hills, when they part into sheets of cut paper. *Smell:* damp wool. *Sound:* the stream, and nothing else comes back.
- *Stand:* the stream; low sun, mist behind the hills. Cut paper: shapes, no modelling, and one line of light.
- *Still missing in the makers:* surfaces of almost no reflectance beside a very bright sky: exposure must hold both.

**Octomoss: A green figure of eight** (plausible). One face is held to a red sun but the axis leans, so in each year the sun draws a figure of eight, and every needle's shadow draws it on the ground, where alone it stays damp.
- *Numbers:* pull 0.91, 0.7 bar of N2 and CO2, 24 C and 5 either way, one face held to its sun, year 42 d, red dwarf 1.5 degrees wide.
- *First:* A tan plain with stone needles, and round the foot of each a thin green figure of eight. *Later:* The eights grow larger and lie further over as you walk away from the middle of the day side; the moss is a map of where you are.
- *Best:* twice in twenty-six days, when the shadow crosses its own path. *Smell:* hot stone, a little green. *Sound:* steady wind on the needles.
- *Stand:* a cliff over the plain; any time: there is only one. From above; near eights large and whole, far ones as marks in a script.
- *Still missing in the makers:* ground marked by the year's path of shade, offered here as mark `eight`.

**Rimesun: A sun that gives cold** (invented). An old even glow of hot gas fills the sky and warms the land from all sides, and the one dark thing in it is a black hole, so ground that faces the disc freezes and ground behind a stone stays thawed.
- *Numbers:* pull 0.91, 0.9 bar of N2 and O2, 3 C and 4 either way, day 40 h, no year, no sun.
- *First:* A black sun hangs in a bright sky over white frost, and behind each rock lies a dark thawed shadow. *Later:* At its rising it freezes and at its setting it thaws. Beasts, if there were any, would sleep by day.
- *Best:* an hour after black sunrise, when the frost has just reached the stones. *Smell:* snow. *Sound:* ground cracking softly on one side of you.
- *Stand:* the moor, facing the disc; the disc fifteen to twenty-five degrees up. Every habit of landscape light turned over: bright sky, black sun, shadows darker for being warm.
- *Still missing in the makers:* light and warmth from a whole sky with one hole in it; here a lit shell stands in. *Broken or doubtful:* no known gas glows this evenly and mildly for long enough to make land; its warmth comes from the sky all round, which the record cannot hold.

**Rowel: The sun with rings** (plausible). The sun is a cinder no bigger than a planet that tore up an asteroid, and the dust still circles it, red hot at the inside, wider across the sky than two spread hands.
- *Numbers:* pull 1.11, 0.8 bar of N2 and CO2, 5 C and 3 either way, one face held to its sun, year 8 h, white dwarf 0.3 degrees wide.
- *First:* A small white sun hangs over black hills inside a vast tilted ring, bright red at the inner edge and brown at the outer. *Later:* The ring turns: a clump passes in front of the sun every five hours, and all shadows go soft and red for a minute.
- *Best:* the red minute when a clump crosses the sun. *Smell:* cold water. *Sound:* wind that never changes its note.
- *Stand:* a lake shore near the edge of day, where the sun stands low for ever; always; the sun never moves. The ring is tilted and the hills are level; the lake sets the one under the other.
- *Still missing in the makers:* a hot disc round a star as sky and as lamp, offered here as `hoop`.

**Seam: The curtain on the ridge** (plausible). Marsh gas seeps from a fault along the whole crest of a ridge, lightning lit it once, and the thin flame has stood there for thirty thousand years.
- *Numbers:* pull 0.87, 1.1 bar of N2 and O2, 6 C and 7 either way, day 30 h, year 314 d, tide 2.5 m, sun 0.6 degrees wide.
- *First:* Along the crest of a mountain ridge stands a thin curtain of fire, blue above and gold at the hem, to both horizons. *Later:* The gaps move. Sheep-track paths cross at each, all of different ages.
- *Best:* the still hour before dawn, when the flame stands straight up. *Smell:* hot stone, a little gas. *Sound:* a long soft tearing.
- *Stand:* the lake shore below; a night without wind. One line of light to say where the mountain is; the lake says it again.
- *Still missing in the makers:* a sheet of flame that follows a line of the land, offered here as `veil`.

**Setfog: The fog that set** (invented). Silica drifts from hot springs as fog, thickens to jelly and dries in air so dense that drying cannot crush it, and what is left is stone foam in the very shape of the fog.
- *Numbers:* pull 0.61, 78 bar of CO2, 38 C and 2 either way, day 44 h, year 835 d, orange dwarf 0.3 degrees wide.
- *First:* A bank of pale fog fills a valley and does not move, and there are holes and doorways broken through it. *Later:* It weighs almost nothing; a wall as thick as a house can be pushed over by one person, who should not.
- *Best:* low sun from the side, when the foam is amber on one face and blue on the other. *Smell:* none; the air is not for breathing. *Sound:* none; it swallows every sound.
- *Stand:* the valley floor, at a doorway; low sun from the side. Let it pass for weather at first look. The doorway gives it away.
- *Still missing in the makers:* light deep inside foam: blue when seen against the dark, amber against the sun. *Broken or doubtful:* fog falls as drops and never joins into one gel; water does not mix with dense CO2, so drying should still crush it.

**Sift: The road of snow under the ring** (plausible). Charged dust slides from the inner edge of the ring down the planet's magnetic lines, which all come to ground at one latitude, and there it seeds a fine snow that never stops.
- *Numbers:* pull 0.96, 1 bar of N2 and O2, -4 C and 5 either way, day 15 h, year 446 d, sun 0.5 degrees wide.
- *First:* A dead straight band of snow runs over the hills to the horizon, and a great thin arch of ring stands above it. *Later:* The band moves a hand's width in a century, with the magnetic pole, and leaves a paler stripe behind.
- *Best:* sunset, when band and ring go the same rose together. *Smell:* snow. *Sound:* a very fine hiss, only over the band.
- *Stand:* a hill beside the band; late sun along the hills. Two long lines, one straight on the land and one bent in the sky, that meet at the horizon.
- *Still missing in the makers:* ground marked by the magnetic field; a ring picture in the live sky.

**Sizzle: Dunes that light like shop signs** (plausible). It is so cold that every gas but neon has frozen, and the wind rubs the ice sand until the thin neon breaks down along each crest and glows as in a lamp.
- *Numbers:* pull 0.69, 0.02 bar of Ne, -235 C and 1 either way, day 70 h, year 465 of ours, sun as a point.
- *First:* Orange red light runs along the crest of every dune, line behind line, under a sky full of stars. *Later:* Each grain that leaps carries charge up. The light runs downwind at the speed of the gusts, and goes out all at once.
- *Best:* the few minutes of a long gust, when the lines join up. *Smell:* none; there is no air to carry it. *Sound:* a crackle in the suit's radio.
- *Stand:* a crest that is not lit, for your own sake; any gust. Lines of light only: the land is read from its crests.
- *Still missing in the makers:* light given off by blowing sand, tied to the wind field.

**Staylight: The shadows stay after sunset** (plausible). The plain drinks sunlight and gives it back slowly as a green glow, so ground lit to the last minute shines and ground that was in shade does not, and the evening's shadows stay.
- *Numbers:* pull 0.70, 0.6 bar of N2 and O2, 13 C and 18 either way, day 150 h, year 649 d, white star 0.5 degrees wide.
- *First:* A softly shining green plain under stars, and on it, long and black, the shadows of stones that no light is throwing. *Later:* Lie down for a while before sunset and get up after it.
- *Best:* the first ten minutes of a night that lasts seventy hours. *Smell:* dust, ozone. *Sound:* none.
- *Stand:* a low rise; the first ten minutes of night. The picture is its own negative: ground light, sky dark, shadows with no sun.
- *Still missing in the makers:* ground that remembers the light of the last hour.

### Made for a life

**Thickair: Dead wood falls up** (plausible). Air of forty bars is heavier than dry foam wood, so what dies here falls up, and the dead of a forest gather in a raft that shades the living.
- *Numbers:* pull 0.91, 40 bar of CO2, 17 C and 1 either way, day 31 h, year 3 of ours, tide 0.0 m, sun 0.3 degrees wide.
- *First:* A black ragged ceiling hangs over dim land, with a few columns of white light coming down through its holes. *Later:* Where a hole opens the young crowd in below. The raft has its own weather and its own soil on top.
- *Best:* when a piece of the raft tears off and rises, and noon arrives below. *Smell:* wet wood, vinegar. *Sound:* everything near and loud: sound carries.
- *Stand:* the river bank, under a hole; noon. The weight is overhead; the light has to be found.
- *Still missing in the makers:* a raft of wood as land hung in air.

<!-- /places -->

## 5. The finished pictures, and what still gives them away

| Picture | What works | What does not |
|---|---|---|
| Slake | the most believable: plates to the horizon in low light | the water between the plates is hardly rose; no subject |
| Launder | the river as a gold line on its own wall; reads in a second | wall smooth, its streaks alike |
| Foreday | the lit tip above land without day | the planet's own shadow low in the sky is true and still looks like a mistake; no stars at this exposure |
| Dangle | one drop that holds the evening upside down | the arch has holes that no salt would keep |
| Hassock | the level of the lost plain; mist and one long shade | every cap much like the next |
| Rimesun | black sun, bright sky, a warm dark shade | graphic, a little like a collage |
| Wheeltide | clear water over pale rings; with its life the rings explain themselves | the bright moving lines that sun throws on a sea floor are missing: the tracer cannot make them |
| Rowel | ring and star in the sky and again in the lake | the ring lights nothing: it is a picture, not a lamp |
| Nilmoor | hills that are only their edges, a stream hung in black | mist greys the black on the left |
| Dither | true spirals in ink and amber | no scale at first look; the pattern is a formula and stands still |

Staylight was drawn at full size and taken back: a stranger called it unfinished, and that is right.

Judgement by two fresh readers on the drafts: [stranger](../../tools/objects/studio-worlds/ideas/stranger.md), [art director](../../tools/objects/studio-worlds/ideas/director.md). A second stranger ranked nine finished pictures; one more pass followed, which nobody has judged. Three joined pictures stand in `whole/`: Sift and Wheeltide with their life, Rimesun with life and people.

## 6. What the shared makers lack

In order of how many places ask for it.

1. **Light through and off things onto the ground** (glass, water, metal): Burnel, Wheeltide, Foil, Dangle. Without it a lens burns only because we paint the burn.
2. **Ground that remembers**: frost by the path of the sun (Blanch), light of the last hour (Staylight), damp by the year's shade (Octomoss), snow by the magnetic field (Sift). Here all four are marks drawn from the shapes that stand there; live, one stored map for each body of land would serve all of them.
3. **Coloured gas with depth**: Fumellow (shades that are clear lanes through brown air) and Violair were left undrawn for this, and Fumellow is the most original idea in the list.
4. **Cloud floors tied to what lies beneath**: Clerel, Oculet, Overmap. A made ceiling with holes stands in.
5. **Water above its land**: the water system knows rivers as the lowest line.
6. **Hung skies as lamps**: ring, hoop and globe are pictures; only stars light the ground.
7. **A clock for slow and quick changes**: turning waves (Dither), setting salt (Slake), the falling drop (Dangle).

Faults found in shared code: `alien-lands/net.ts` winds its triangles inward, so clear matter made with it is met inside out (turned round here for glass only; other jobs should know). Mended for all, with old pictures the same bit for bit where nothing hangs in the sky: water, glass and metal now mirror what hangs there, and a view may ask for finer steps through twilight air (`fineair`), without which the planet's own shadow stands in the sky as steps. A material whose `f0` is 0 now has no shine at all, not even at a slant; no older record uses 0.

## 7. Cost

These are counts and times of the offline tracer on four processor cores, not frame times. A finished picture (1600 x 900, 48 paths a pixel, two drawn at once) takes two to ten minutes; a draft of 560 x 315 takes ten to thirty seconds. Land is laid at 1 700 by 2 300 points for a finished view, about eight million triangles, far too many for a frame: the live ground must come from the shared terrain system, which can take the same named fields. Per pixel the land costs one read of 3 to 9 fields (noise of 1 to 12 octaves), the coats 1 to 6 more; marks cost one look into a grid of cells and a few distances. Hung skies are maps of 144 MB here at full size, and should be formulas or 1024 maps live.

## 8. Tests

`node --test tests/*.test.ts`, 12 tests: records match their sources; no fault of physics that is not owned; every place has moment, smell, sound and composition; fields finite and repeatable; land finite and calm between scales; solids closed; length of a shade; the eight; angle of the ground bow; a scene bit for bit the same twice; relatives and mixes the same twice and parents untouched. The tests of `wild-worlds` still pass.

## 9. Weak results

- **Half of the thirty are not good pictures yet.** Aerfrost, Thickair, Loudfall, Seam, Nettle, Setfog, Sizzle, Clerel and Druse were placed at the bottom by one or both judges; seven of them were changed afterwards (`rounds/round-7.png`): Aerfrost and Sift became readable, Loudfall, Sizzle and Seam are still poor, and none was judged again.
- **Ideas lean on Earth.** 26 of 120 are plain Earth sights. Of the ten finished, Foreday is a tall mountain at dawn and Slake a salt flat, both carried further.
- **Science from memory.** The scientist looked nothing up, and neither did the twin hunter. Sums were done where a sum settles it.
- **No photograph was opened** to compare with. The brief asks for it.
- **The strangest ideas were not drawn** (Fumellow, Poolair, Fever, Lagred, Everslide, Hover): the maker cannot do them yet.
- **Most whole worlds are whole on paper.** Of fourteen, three have place and life in one picture, and one, Rimesun, has place, life and people.



