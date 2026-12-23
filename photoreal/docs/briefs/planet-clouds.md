# planet-clouds: clouds and air that look real, above all from space

Read `PLANETS.md`. Branch from `origin/cloud/planet-atmospheres`; merge `origin/cloud/planet-surfaces`. The earlier atmosphere job may still be running: do not push to its branch.

**Fault to fix.** In the first Earth-like globe the clouds look like marbled paint: hard edged, one height, one brightness, no shadow, swirls without weather. The air is a thin even blue line.

**1. Research first, wide:** at least 30 sources in `photoreal/docs/objects/cloud-rendering-review.md`. Film and games (Horizon and Nubis talks, Frostbite, Red Dead Redemption 2, Unreal, Flight Simulator, Far Cry), papers (Hillaire, Schneider, Wrenninge, Bouthors, Kallweit deep scattering, Bitterli and Novák on unbiased transmittance, Bruneton cloud work, null-collision tracking, multiple-scattering shortcuts), clouds from orbit (satellite and astronaut photography, GOES, Himawari, DSCOVR), cloud physics (size and height statistics, fractal edges, liquid water, open and closed cells, streets, anvils, rolls, lee waves), simulated planets. For each: looks, method, cost, what is wrong, what we take. Then a ranked choice.
**2. Clouds by cause.** Type, height, thickness and water come from the weather field: stratocumulus sheets with open and closed cells, trade cumulus, towers and anvils in the tropics, frontal bands, comma-shaped storms, hurricanes with eye and spiral bands, cirrus streaks, polar cloud, fog, waves behind mountains, clouds held by coasts and ranges. From space the pattern must read as weather, with true sizes and coverage by latitude.
**3. Real volumes at every distance.** Bright tops, dark bases, silver edges, self-shadow, shadows on land and sea and on lower cloud, light through thin parts, long shadows and red light at the day-night line, lightning at night. One field seen from orbit, from inside, and from the ground, conserving light between levels.
**4. Air from space.** Blue that thickens towards the edge, layered thin limb, soft twilight arc, ozone colour, haze and dust, sunglint through air, airglow and aurora on the night side. Check limb brightness, colour and planet albedo with measurements (the first globe gave 0.18 against 0.43).
**5. Any air.** The same code draws water, ice, dust, sulphuric acid, ammonia, methane, silicate, iron and salt clouds, at any pressure, gravity and star colour: Earth, Mars, Venus, Titan, a hot Jupiter.
**6. Motion.** Clouds move, grow and fade with the winds without shearing apart, looping or boiling.

**Pictures:** Earth-like full globe, half lit and crescent; a hurricane from orbit; low sun over cloud towers from orbit height; from a plane; from the ground at noon and sunset; the night side; the other airs. One approach clip.
