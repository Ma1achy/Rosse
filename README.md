# Planet clouds, second pass: pictures

Drawn by `photoreal/tools/objects/planet-clouds/` on the branch `cloud/planet-clouds-2`. Design, costs and measurements: `photoreal/docs/objects/planet-clouds.md`. All Earth-like views show one simulated moment of one planet: the same weather from orbit to the ground.

| File | What it shows |
|---|---|
| `low-orbit.png` | low sun from 380 km: storm anvils, towers with shadows, a cumulus field, a broken far deck |
| `cells-orbit.png` | a deck of closed cells from 400 km, thinning to scattered cells, with a front behind |
| `globe-full.png`, `globe-half.png`, `globe-crescent.png` | the planet from 25,000 km |
| `hurricane.png` | from 900 km: eye with low cloud, bands, thin outflow |
| `plane.png` | a cumulus field from 9 km |
| `ground-noon.png`, `ground-sunset.png` | cumulus under high thin cloud; another place at sunset |
| `night.png` | storms by moonlight with lightning, airglow and stars |
| `descent.png` | sixteen frames from 25,000 km to 0.3 km, under the cloud base; read left to right, top to bottom |
| `cheap-orbit.png`, `cheap-plane.png` | full setting left, cheap setting right |
| `mars.png` | ice belt, cloud on the volcanoes, polar hoods, craters, a weak dust storm |
| `venus.png`, `venus-violet.png` | as the eye sees it; and in **false colour** (red, green, violet) with **contrast doubled** |
| `titan.png`, `titan-ir.png` | a crescent with its detached haze; and the ground through the window at 0.94 um, **contrast raised eleven times** |
| `hot-giant.png`, `hot-giant-heat.png` | **theoretical**: silicate cloud by day; and its own heat in **false colour** (4.5, 2.2, 1.25 um), where the night side shows |
| `linear/` | linear light, cd/m2, gzipped Radiance RGBE. `night` there holds lightning and airglow only; the moonlight is not in it |
| `rounds/` | small copies from the rounds, faults included |

**Development.** Linear light, 3.5 % lens glare, white balance on the planet's star, exposure, a film-like curve. No survey stretch except where the table says so.

## Remaining faults

1. **No photographs could be opened.** Photo sites are blocked in this environment. The one real picture studied was NASA's cloud mosaic from a public package (not included here). Everything else was judged against captions and memory.
2. From orbit the cumulus looks a little like popcorn, and lone towers look like pegs without ragged sides.
3. From the ground, the nearest clouds have smooth walls with faint curtains, and the high layer looks slightly woven. At sunset, shaded edges show golden grain: the march to a low star has too few steps.
4. A ring of small lumps stands round the hurricane's shield.
5. The weather has too little fine texture at 40 to 200 km, and too little cloud at 35 to 60 N, against the mosaic.
6. Venus and Titan have no simulated weather; their patterns follow published descriptions. The dust storm on Mars is hard to see.
7. No fog, no rain curtains, and no clear lee waves. The land map is plain, and the sea has no waves.
8. The descent used one set of pages. Loading finer pages in flight was not tested.
9. The cheap setting is 8 to 13 % too bright and grainier. By estimate it fits a real-time budget from orbit, but not yet from inside the cloud layer.
10. GPU times are estimates from counts, not measurements.
