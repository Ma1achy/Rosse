# Planet clouds: pictures

Everything here is drawn by `photoreal/tools/objects/planet-clouds/` on the branch `cloud/planet-clouds`. Design and faults: `photoreal/docs/objects/planet-clouds.md`. One simulated moment of one planet serves all Earth-like views: the same weather, the same clouds, from orbit to the ground.

| File | What it shows |
|---|---|
| `globe-full.png`, `globe-half.png`, `globe-crescent.png` | the Earth-like planet from 25,000 km. Comma storms in the south, tropical clusters, a hurricane, sheets of low cloud, red light along the day-night line |
| `hurricane.png` | eye, rain bands and outflow from 900 km |
| `towers-orbit.png` | low sun over a storm cluster from 380 km: overshooting tops, ice fibres, blue limb |
| `night.png` | the same cluster under a full moon, with lightning, and stars at true brightness |
| `plane.png` | towers under their anvil from 5 km up |
| `ground-noon.png`, `ground-sunset.png` | one place, two hours |
| `ground-storm.png`, `ground-overcast.png` | under a storm, and under a sheet |
| `mars.png` | ice cloud over a simulated Martian circulation. The ground is a plain map: no craters |
| `venus.png`, `titan.png` | decks from published structure, not simulated. Nearly blank in visible light, as in reality |
| `hot-giant.png` | **theoretical**: silicate cloud where a simulated, locked planet is cold enough; blue because sodium eats the yellow |
| `approach.mp4` | from 25,000 km down to 5-6 km, one field, no cuts |
| `weather-12h.mp4` | twelve hours of weather over the southern storms |
| `climate-earth.png` | the simulated climate beside Earth's (Earth values from memory) |
| `linear/` | linear light, cd/m2, gzipped Radiance RGBE, to develop again. `night-moon` holds the moonlit part before scaling by 2e-6 |
| `rounds/` | small copies from every round, faults included |

**How they are developed.** Linear light, 3.5 % spread as lens and eye glare, white balance on the planet's star, exposure, a film-like curve. No survey stretch. Beside a sunlit planet the stars are there at true brightness and too faint for the exposure, as in real photographs, so those skies are black.
No photograph is used or copied. The cloud patterns come from simulation and seeded noise.
