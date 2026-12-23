# planet-ocean: a sea driven by the wind

Read `PLANETS.md`. Branch from `origin/cloud/planet-surfaces` (`tools/objects/planet-surfaces/sea.ts` has the first sea). That job may still be running: do not push to its branch. `planet-land` owns coasts and the sea bed; you own everything wet above it.

**Fault to fix.** The owner says the water repeats and there is no sign of a wind field. Find out from the code why it repeats, show it (long strip from a plane, and its autocorrelation), and prove it gone the same way.

**1. Research first:** at least 25 sources in `photoreal/docs/objects/ocean-rendering-review.md`: Tessendorf, Horvath on directional spectra, Bruneton on seas from ground to orbit, Dupuy on slope statistics, wave particles, wave packets and water surface wavelets, tiling-free synthesis, games and film (Sea of Thieves, Crest, Unreal, Assassin's Creed, Moana), wave physics (JONSWAP, TMA, Elfouhaily, WAVEWATCH and SWAN), sunglint and foam from satellites (Cox and Munk, Monahan). Looks, method, cost, faults, what we take; then a ranked choice.
**2. The wind field.** One shared field for the whole planet, read by waves, clouds, dust, sand, snow, spray, grass and trees. Large scale from the climate maps and moving weather; below that, gusts, fronts, lee shadow behind land, funnelling, sea breeze. A function of place, height and time, seeded, with no divergence where it must have none. Publish its interface first, `photoreal/tools/objects/planet-wind/`, within the first hour: other jobs depend on it. Check mean speed, gust spectrum and height profile against measurements.
**3. Waves from that wind.** The spectrum changes from place to place with local wind, fetch, how long it has blown, depth and gravity, plus swell from distant storms crossing it. Cat's paws and gust streaks, wind lanes, calm slicks, long crests against short choppy ones. Blend without cross-fade ghosts or visible seams.
**4. Shores and breaking.** Waves slow, bend, steepen, break and run up; surf lines, spray, foam that is born, drifts and dies; wakes and shelter behind islands; tides; currents.
**5. Light.** Fresnel, sunglint, sky, light through thin crests, colour from depth, plankton and sediment, white foam with real reflectance, bubbles, under water too.
**6. Every distance.** Geometry near, slopes in the middle, roughness and glint statistics far, conserving light, from a boat to orbit with no pop, shimmer or tile. Aliasing checked in motion.
**7. Any liquid and gravity.** Methane on Titan, lava, brine, deep global ocean, tidally locked world with a permanent storm, ice floes and pack ice.

**Pictures:** calm, breeze, gale and hurricane from a boat, a cliff, a plane and orbit; a gust front crossing; a surf beach; swell crossing wind sea; sunset glitter; Titan. One moving clip of each of the first four. Always include the long plane view where repeats would show.
