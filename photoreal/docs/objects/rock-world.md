# Rock world

A dark, hot, high-pressure world of living rock, and the sound view that shows it. The world is imagined (`imaginedLife`, off by default); its physics is not. Code: `photoreal/tools/objects/rock-world/`. Pictures and clips: branch `cloud/rock-world-images`.

**Labels.** SEARCH: read as an excerpt in a search result, not in full (paper sites could not be opened from where this was made). PRIOR: from memory. DERIVED: worked out here. COUNTED: by our own code. OURS: a choice.

## 1. In short

- **The place.** 5.8 Earth masses, 1.7 radii, 2 g, 6 h day, 483 K, 103 atm of dry carbon dioxide on the plain and three times that in the basins.
- **The dark has a cause.** Dust as fine as smoke, 0.05 kg over each square metre, optical depth 26. It leaves 6e-7 W/m2 of daylight. It sinks a third of a millimetre a second and stays up for about four months, so the volcanoes must give 0.16 kg/m2 a year to keep the night. They give 6 kg of melt.
- **Three views of one scene.** Light, heat at 2.3 um and sound ask the same surfaces different questions, through one tracer. No view marks what is alive.
- **The people** are the same solid as a plain boulder. A living one is that solid sawn along its seams into a roof and 6 to 9 limbs. Closed, it is a boulder. Nothing slides: every movement is a turn of a rigid piece about a hinge.
- **Hills are the dead**, and the size of a hill follows from the number of lives.

## 2. The air (`air.ts`)

State law of Peng and Robinson with the molecule's four vibrations; DERIVED.

| Depth, m | Pressure, atm | Density, kg/m3 | Sound, m/s | Room for life, 0..1 |
|---|---|---|---|---|
| 0 (plain) | 103 | 124 | 333 | 0.05 |
| 2,500 | 187 | 234 | 347 | 0.34 |
| 4,500 (basin) | 305 | 378 | 382 | 0.65 |
| 9,000 (deep) | 806 | 756 | 567 | 0.76 |

- **Light.** Scattering by the gas alone takes 1/e of red in 660 m on the plain and 210 m in a basin; blue goes three times less far. So lava has a wide soft halo, red-weighted, and this is what lights the basins.
- **Shimmer.** 50 K over 10 cm of air turns a level ray by 2.5 degrees a metre on the plain and 9 degrees in a basin. The tracer bends the eye's ray step by step over the melt (d' = gradient of n), with eddies whose warmth follows from the heat that rises. It is not a filter.
- **Sound.** A 100 Hz note loses 20 dB to the air in 1,600 km on the plain, 400 Hz in 100 km, 3 kHz in 1.8 km and 20 kHz in 40 m (beyond spreading). Basins carry about three times further.
- **A finding that corrects the brief.** With air equally warm at all depths, sound runs faster lower down, so it bends **up**. In a basin the radius is 15 km, and a listener 1.6 m tall falls into a sound shadow beyond about 440 m. "Heard for miles" therefore needs one of three things: low notes that bend round (they do), a call sent across a basin from rim to rim, or a hot layer above. The people build walls partly for this reason (section 5).
- **Light bends down** in the same air, with a radius of 56 km against the planet's 10,800 km. The ground would look like the inside of a bowl if the air were clear enough to see that far. It is not, except in radio.

## 3. Who may arise here (`world.ts`)

`unfit(record)` reads the planet record only and returns the reason when the answer is no. Limits: gravity over 1.5 g (air must thicken within a basin's depth), carbon dioxide over 100 atm, 423 to 573 K, hardly any water, fresh melt, no oxygen. `livesHere` also needs the `imaginedLife` switch. Venus fails twice (gravity and heat); tested.

- **Silicones and the heat.** Clean dry chains hold far above 483 K; residues of catalyst, alkali and acid lower that by hundreds of kelvin [3, 4]. The end is by unzipping into small rings. Those rings are volatile and dissolve in the air, so the living mend is to take rings back in and open them into chain again: loss and repair are the same reaction run both ways (OURS).
- **Food.** Vent gas carries carbon monoxide, hydrogen and sulphur out of balance with iron(III) in weathered rock. The people eat rust-rich stone and breathe vent gas; the waste is silica and iron oxide, which is their next layer (OURS). Their row is `living-stone` in `other-life/chem.ts`.
- **A fair doubt.** Reviewers of silicon chemistry find life led by silicon unlikely everywhere they looked [5].
- **Mind.** Signals run as pressure in the veins at the speed of sound in the gas (382 m/s) and as charge along iron-rich seams. A metre-wide body crosses itself in 3 ms. Chemistry is slow, though: `quick` is 0.012 of a warm animal, so a quick reply takes some ten seconds and a considered one a day (OURS).
- **Astrophage.** 520 t of carbon dioxide lies over each square metre. There is no nitrogen, so the predator could live here.

## 4. Ancestors

A people of N on each km2 that live L years leaves N/L bodies a year. They go to die where others lie, one hill to 4 km2. With 26 on each km2 of basin floor and 1,100 years a life, 60,000 years make 5,600 bodies and a hill 12 m high and 41 m wide. The hill in picture 07 is 11 m by 38 m. On the plain the same time makes 390 bodies and a mound of 5 m. (`ancestors`, tested.)

## 5. The people

- **Growth** (`life-core/lith.ts`). Layers of 1.7 mm a year when young and 0.15 mm when old. A new limb is added when the largest gap allows, so limbs tell age: 4 at birth, 9 at most. Seams wander and bite into one another. Old breaks are filled with pale mineral.
- **Rest.** Limbs fold under the roof; the seams are 3 mm wide; dust lies over them.
- **Movement** (`people.rs`). A law of time, no stored state. Limbs come out one after the other. The body lifts only when most of them bear. Then one limb moves at a time, and the body leans away from it. Walking speed is about 8 cm/s for some 1.2 t at 2 g. Tests: planted feet do not move, hinges reach every foot within 2 cm on flat ground, claws touch it within 12 mm. On the rough ground of the clip the worst miss is 26 mm.
- **What they build, and why.** Curved walls of dry stone, hollow side to the hills. Air bends calls upward, so a wall that gathers what still comes along the ground lengthens the reach of a voice. Rules as in good dry walls: courses, crossed joints, two faces with small stones between, a batter of one in seven [13, 14].
- **Voice.** Chords from gas pumped through long veins (98, 147, 245 Hz and their relations), knocks from plates.

## 6. The sound view

One mode of the one renderer. For each point of the picture it asks every source: how far, over what, how hard, how rough.

1. **Time.** An answer is shown when it arrives: source to point to listener, over the speed of sound in that air. Up to two later bounces are followed, so late echoes appear.
2. **Strength.** Mismatch of density times speed; the inverse square; loss in the air by pitch.
3. **Roughness.** The share that leaves as from a mirror is exp(-(2 k h cos)^2) for bumps of height h. The rest spreads.
4. **Sharpness.** Each pitch is blurred to 1.22 waves over a listener 24 m wide. This is the least honest number here: no body is 24 m wide. It stands for a listener that puts many echoes together as it moves (synthetic aperture). With a 1 m body, 400 Hz would show nothing smaller than 65 degrees.
5. **Memory.** An answer fades to a third in 2.6 s in stills and 0.9 s in clips.
6. **Key.** Colour is a label, written on the picture: rust for 400 Hz, green-white for 3 kHz, blue for 20 kHz.

It needs only density, speed and loss for the medium, and density, speed and roughness for surfaces, so it would work under water or in rock. **Tested** against a floor 4 m below and a wall 60 m off: nothing is heard before 21 ms, the wall answers at 314 ms within 7 ms, echoes at half the distance are four times as strong, and 20 kHz is all but gone after 110 m.

Not in it: true wave bending round edges (a fixed share for each pitch stands in), shear in rock, bending of sound rays by layers, pitch shift by moving bodies (the law is in `sound.ts`, not yet in the picture).

## 7. Sound itself (`film/ears.py`)

Each source is a push whose length follows from two stones meeting, then the body's own tones. That dry sound is sent along every way the tracer found to the listener, in three bands. Picture and ear therefore share one set of echoes. Nothing is recorded.

## 8. How the pictures are made

Our own path tracer in Rust: ground as a height law in rings of cells, bodies as skins of solids, lamps from the melt's own heat by Planck's law. Air lit by the melt is found on a coarse grid of the view (100 columns, 48 slices of distance) and read by every pixel [18]. Exposure is a camera's: linear light, wide glare, a film curve with a toe and a shoulder. The only light is melt. There is no moon.

**Approximate:** light scattered once in the air, not many times; the melt's flow is a drifting pattern; winds from orbit are a law of latitude.

## 9. Sources

| # | What | Taken | Label |
|---|---|---|---|
| 1 | Andre and others 2004, silicone in liquid and supercritical CO2, light scattering | dissolving power turns on density | SEARCH |
| 2 | Sizov and others 2022, silicon compounds in supercritical CO2, review | silicones dissolve unusually well | SEARCH |
| 3 | Allan and others 2016, breakdown of siloxane copolymers | rings D3 to D6 as the main loss | SEARCH |
| 4 | Patent US 6353075, siloxanes with little catalyst | onset over 720 K when clean | SEARCH |
| 5 | Petkowski, Bains, Seager 2020, silicon as a building block for life | the doubt in section 3 | SEARCH |
| 6 | Acoustics Today, January 2007, sound on Venus, Mars, Titan, Earth | loss peaks from CO2 vibration near 1 and 320 kHz on Venus | SEARCH |
| 7 | SINTEF and Panametrics, relaxation in dense CO2 | relaxation time from the vibration modes | SEARCH |
| 8 | Maurice and others 2022, sound on Mars | CO2 vibration rules loss in the field | SEARCH |
| 9 | Rayleigh-Brillouin scattering in CO2, arXiv 1903.09633 | relaxation quickens with heat | SEARCH |
| 10 | Biosonar resolving power, Frontiers 2014 | bats feel texture under 0.1 mm by interference | SEARCH |
| 11 | Willi and others 2006, golden mole middle ear | hearing by the mass of bone, 71 to 200 Hz | SEARCH |
| 12 | Elephant bone conduction, Frontiers 2026 | big ears of stone help at 10 to 20 Hz | SEARCH |
| 13 | Fine Homebuilding, stone walls | batter 1:6 to 1:10, hearting not gravel | SEARCH |
| 14 | Dry stone retaining walls on a rigid base, HAL 00941189 | shape rules strength | SEARCH |
| 15 | Savioja and Svensson 2015, geometrical room acoustics | rays with energy by moment; bending as the gap | SEARCH |
| 16 | van den Doel, Kry, Pai 2001, FoleyAutomatic | tones driven by contact force | SEARCH |
| 17 | Chadwick and others 2012, acceleration noise | push of a collision by Hertz | SEARCH |
| 18 | Wronski 2014 and Hillaire 2015, as cited by HPG 2023 | grid of lit air in the view | SEARCH |
| 19 | Lyons, Olson, Hansen 2022, sonar pictures of rough sea floor | slope scales strength; speckle | SEARCH |
| 20 | Johnson and Lyons, simulated sonar of ripples | mirror part and rough part joined | SEARCH |
| 21 | Stam and Languenou 1996; Ihrke and others 2007; Zhao and others 2007 | bent rays from the slope of the index; shimmer from heat | SEARCH |
| 22 | Snyder 1971; Venera 4, 9 and 10 refraction | a ray can circle Venus; bowl-shaped horizon | SEARCH |
| 23 | Parker Solar Probe, night side of Venus | hot ground glows in red light | SEARCH |
| 24 | USGS, Kilauea lava lake in heat | thin plates, bright cracks, 0.5 m/s | SEARCH |
| 25 | Shell growth: Cambridge short course 1985; Colvin 2023 | layers, scars of healed breaks | SEARCH |
| 26 | Einstein and Smoluchowski; Schiller and Naumann; Priestley; Peng and Robinson | forms of the laws in `air.ts` | PRIOR |

## 10. What it would cost at 3024x1890

5.72 million pixels. Counts, not timings; nothing here has run on a graphics card.

| Piece | Reference (COUNTED) | Engine (DERIVED) |
|---|---|---|
| Boulders and people | 5,000 to 12,000 pieces from 16 to 40 shapes, 0.1 to 0.5 M faces each | the same shapes at 5 levels, about one face to 6 pixels: under 1 M faces drawn, 40 MB |
| A person | 1 roof, 4 pieces a limb, 2 rolls of muscle a limb: 55 pieces at 9 limbs | 55 instances; pose on the CPU, some 2,000 operations a frame |
| Ground | 3 to 10 M faces in 7 rings | pages of the shared ground; nothing new |
| Skin of stone | some 60 octaves of noise and 2 cell searches a pixel | baked as state in pages: 2 reads, and 3 octaves for the nearest |
| Light of the melt | 400 to 2,100 lamps, 14 tries and 1 kept, a ray to it | 8 tries kept from the last frame, 1 ray or 1 shadow read |
| Lit air | 100 x 62 x 48 cells, 64 to 128 rays each | 160 x 100 x 64 cells, 4 rays a frame kept over time, 8 MB; 1 read a pixel |
| Shimmer | up to 100 steps of 4 noise reads, near the melt only | 8 steps in the 5 % of the view over melt |
| Sound view | 2 to 3 rays a pixel for each source | 8 sources: a 256 x 256 cube of distances each (1.5 MB), 1 read and some 40 operations a source a pixel; 2 blurs at half size; memory of echoes at half size, 11 MB |

## 11. Rounds

1. **Basin.** The first light was a flat brown fog and nothing glowed, because the melt lay hidden in its trench. Now a stream comes down a hillside. The hill behind, lost to the eye, shows in heat and in sound.
2. **Air.** Lit air was blotched by chance. It is now found on a grid. The heat view was speckled; lamps are now used there too.
3. **Bodies.** The boulder opens and stands. Muscle stood out as red balls at the knees; made slimmer. Limbs stretched further than they reach; the stance was lowered until every foot is met.
4. **Contact and dark.** Claws hung over the ground, and the scene looked like a day on Mars. Soles are now found from the claws themselves, and the film has a toe, so the scene is dark again. The near one was turned, since a crack over a knee read as a mouth.
5. **Ground and growth.** Gravel looked like small pyramids; now flat chips. Crystals looked like cut paper; now clearer inside. Chimneys looked like standing animals; now narrower and fluted. The living cliff got ledges.
6. **No faces.** At full size a builder's knee showed its muscle in the gap and read as a grinning mouth. The muscle now lies inside the hinge. Pushing it deeper had made it worse, since the limb turns its inner side outward as it opens. The clip was made before this change.

The clips: a knock crosses the basin at 382 m/s, in real time and slowed 8 times. The first arrival is heard at 0.533 s where 0.534 s is due. A boulder stirs, stands, and takes 11 steps. The still part of its picture does not change by more than 0.01 grey levels a frame.

## 12. What works, what does not

**Works.** The three views of one scene. Boulders and sleepers cannot be told apart. The body closes to a boulder and opens with nothing sliding. Hills, builders and cliff read at first look. Echoes in the clip and in its sound are the same echoes.

**Does not, or is weak.**
- Everything the eye sees has nearly one hue, because one lamp at one heat lights it. That is honest, and tiring.
- Lit air is often brighter than the rock, so the "pitch black" world is dark only away from melt.
- Dust near the eye is soft and lacks true grains.
- Crystals are still too milky, and light does not gather inside them.
- The cliff repeats 16 shapes, and nothing on it moves.
- In the sound view, shapes near a loud source are washed out.
- The walk is slow and right in its contacts, but the body is stiff: no settling of plates, no falling dust. Movement is our own small module; the shared one is made for two rows of legs.
- From orbit the deck is a painted law, not weather.
- One builder's grip falls 10 cm short of the stone it holds.
- In the clip the melt and the lit air hardly move, and a foot can creep up to 26 mm at full stretch.
- The pebble grazers in the vent picture sit in shade and are hard to find.
- Sources were read as excerpts only; no paper could be opened in full.

## 13. What the engine must build, in this order

| Piece | Exists | Missing |
|---|---|---|
| Lamps from melt | Planck glow, lava solvers | list of lit patches for each page, picked by strength, with shadow |
| Lit air near lamps | sun-lit air and fog | the grid of section 10, fed by the same lamps |
| Dense-air constants | `air.ts` | in the planet record: density, index, scatter, sound speed and loss by depth |
| Sound view | nothing | list of sources with moments, cubes of distances, echo pass, blur by pitch, memory; key drawn on screen |
| Stone bodies | plans and solids here | solids baked to meshes at 5 levels in a worker; instances in the shared octree |
| Waking and walking | `people.rs` | the same law in the shared motion system, for limbs in a ring |
| Growth on walls | shapes here | placing by slope, density and food in ground pages |
| Sound out | `ears.py` | the same tones and ways in an audio worklet |
| `imaginedLife` | rule here | the switch, and an inspector that stays silent about which boulders live |
