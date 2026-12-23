# Planet weather: rain, snow and storms from inside, and what they do to the ground

23 Dec 2026. Code: `photoreal/tools/objects/planet-weather/`, joined to `one-world/world`. Pictures and clips: branch `cloud/planet-weather-images`. Read `one-world.md`, `planet-clouds.md` and `planet-air.md` first.

**Labels.** ABSTRACT: search text of a paper or page. PRIOR: from memory. DERIVED: our own test or count. FITTED: one constant set to a known result. OURS: our choice. THEORETICAL: no observation behind it. **Nothing is READ.** Web search worked, but every paper, blog and slide host refused to open (section 12), Lagarde's notes included.

## 1. In short

- **One record** says, for a place and a time, how hard it rains, how large the drops are, whether it falls as snow, and how wet the ground is. It comes from the storms that `planet-clouds` makes. No history is kept.
- **Wetness from the wind.** Weather that drifts has rained on a place exactly what now lies downwind of it. So the past is an integral along the wind, and costs one multiply and one add a map texel.
- **Puddles** are the real hollows of the height map, filled with the water that ran into them. They grow, spill, join, and dry from the edges because their level falls. No mask is painted.
- **The bow is not drawn.** Rain turns light by a table made from ray optics and Airy's waves. Where the star reaches the rain, a bow stands at 42 degrees, bright inside and dark outside. On Titan the same code puts it at 50.6.
- **Drops, flakes and splashes near the eye** follow from cell, hash and time. Each keeps its own path, at any time asked for.

## 2. How others do it

| Source | What makes it look good | Method, cost | What is wrong or missing for us | What we take |
|---|---|---|---|---|
| Lagarde, "Water drop" series, 2012-13, for *Remember Me* (ABSTRACT, through fxguide and others) | wet means darker, more mirror-like, slightly more saturated; dry, damp, wet and flooded are separate states | porosity darkens the diffuse colour; puddles by painted height; ripples as moving normal maps | hand-painted puddle maps, tuned constants | the four states, porosity by material |
| Tatarchuk 2006, ATI "ToyShop" (ABSTRACT) | everything is wet at once: streaks, puddles, drips, lightning | screen layer of rain, reflection impostors, GPU ripple simulation | city only; ripples need history | list of parts |
| Garg and Nayar 2004, 2007 (ABSTRACT) | why rain is hard to see: a drop crosses a pixel in a small part of the exposure | light of a streak from drop size, speed, distance and shutter | - | strength is size over path length; a drop shows the scene behind and above it |
| Rousseau et al. 2006; "GPU Rainfall" 2009 (ABSTRACT) | each drop bends the scene | refraction mask per drop on the GPU | one mask per drop is too dear for us | mean of 40 bent rays, kept by direction |
| Wang et al. 2006 (ABSTRACT) | streaks taken from video | image analysis, then particles | recorded, not computed | nothing |
| *Driveclub* 2014 (ABSTRACT) | puddles grow and dry with the shape of the track and the wind; drops are lit solids, not flat streaks | not published in what we found | - | puddles must follow the ground |
| *Forza Motorsport 6* 2015 (ABSTRACT) | puddles where the real tracks have them; 148 surfaces with wet and dry values | depth by survey | fixed places | wet and dry value by material |
| *Red Dead Redemption 2*, Bauer 2019 (ABSTRACT) | one weather map drives cloud, rain fog and lightning; fog lies under the raining part of a cloud | 2-channel world cloud map, rain map, one volume march | bows are not physical, by an attendee's account | one map for all, rain in the same march |
| *Ghost of Tsushima*, 2020-21 (ABSTRACT) | wind moves everything together; particles read wind, wetness and time of day | global wind and wetness inputs | - | one wind (`planet-wind`) for rain slant, drift and mist |
| *Microsoft Flight Simulator* 2020/24, user reports (ABSTRACT) | volumetric clouds | - | users report rain hard to see from outside, ground that dries in seconds, streaks running the wrong way | the list of faults to avoid |
| Sadeghi et al. 2012 (ABSTRACT) | true bows, also from flat drops: twinned bows | ray tracing with interference; matches Lorenz-Mie for round drops | slow, offline | our table: rays plus Airy, round drops |
| Jensen, Legakis, Dorsey 1999 (ABSTRACT) | wet looks right only with both film and water inside | water layer over Monte Carlo scattering | offline | both effects, each in closed form |
| Angstrom 1925; Lekner and Dorf 1988; Twomey et al. 1986 (ABSTRACT) | why wet is dark | light caught under the film; water in pores sends light deeper | two rival accounts | both, section 5 |
| Barnes, Callaghan, Wickert 2021, Fill-Spill-Merge (ABSTRACT) | exact water in nested hollows: 8.7 s for some 4 million cells against 33 hours by stepping | tree of depressions | - | the same idea, own code |
| Dobashi et al. 2001, 2007 (ABSTRACT) | cloud lit from inside by a stroke, many scatterings | basis light for point sources | static clouds | a decay law in closed form |
| Cordonnier et al. 2018; Reynolds 2015; Fearing 2000 (ABSTRACT) | snow lies by slope, wind and shelter | GPU maps updated over time | history | lying snow by slope, filled hollows |
| Loftus and Wordsworth 2021; Lorenz 1993 (ABSTRACT) | - | drop shape, speed and drying on any world | - | section 3's checks |
| Haboob studies and Met notes (ABSTRACT) | wall over 1 km high with lobes and clefts; gusts of 50-70 km/h | density current | few measured dust densities | section 7 |

**What usually gives rain away** (PRIOR): streaks that are too bright and all alike; rain that does not hide the distance; wet ground that is dark but not mirror-like, or the reverse; puddles on slopes; ripples as a repeating stamp; a bow in the wrong place or with sky of equal brightness on both sides.

## 3. What falls (`drops.rs`)

Fall speed: weight against drag of a sphere, times the growth of a flattened drop. Largest drop: weight against surface tension. Sizes: Marshall and Palmer.

| Liquid | Largest, mm | Its speed, m/s | 1 mm drop, m/s | First bow | Second | Extinction at 10 mm/h, 1/km |
|---|---|---|---|---|---|---|
| Water, Earth | 6.5 | 9.4 | 3.8 | 41.9 | 51.3 | 1.6 |
| Methane, Titan | 12.2 | 1.5 | 0.5 | 50.6 | 35.6 | 3.7 |
| Sulphuric acid, Venus at 48 km | 4.8 | 7.7 | 3.9 | 29.8 | 73.5 | 2.3 |
| Ammonia mush, Jupiter at 1.5 bar | 3.7 | 23 | 13 | 41.1 | 52.7 | 1.1 |
| Iron, hot giant (THEORETICAL) | 12.7 | 207 | 37 | none: a metal | - | 0.04 |
| Silicate glass, hot giant (THEORETICAL) | 5.9 | 71 | 25 | 17.1 | 98.4 | 0.24 |

All DERIVED from liquid constants that are PRIOR. Degrees are measured from the point opposite the star.

**Checks** (tests): Earth's speeds within 8 % of Atlas, Srivastava and Sekhon's fit from 0.6 to 5 mm; Titan's 9.5 mm drop at 1.6 m/s within 15 % (Lorenz); largest methane drop about twice Earth's (Loftus and Wordsworth); the sum over drops returns its own rate within 15 % and `0.365 R^0.63` within 12 %.

**A surprise:** on Titan the second bow lies *inside* the first, so the dark band between them is inside too.

**Drying on the way down.** Drops shrink as the square of their size (`Fluid::left`). At 0.3 mm/h, 2.5 km of air at 40 % humidity takes nearly half or more; 30 mm/h through damp air arrives almost whole. That is virga. Venus's acid never lands in any case we tried by hand; this is not tested.

## 4. How wet, now (`wet.rs`)

    wet(place) = integral over age a of  R(place + wind a) exp(-a / memory) da

Three memories: film (4 to 7 min), pores (40 min to 4 h), pools (15 min to 2.5 h), by rock, soil and sand (OURS). Walked downwind over the map, each texel is `R x gain + upwind x keep`. **Exact** for weather that drifts unchanged; it equals the sum over time within 3 % in four wind directions (test). Storms that grow or die on the way are not known to it.

For a single place there is a closed form for rain that began and ended at known times (`after`).

## 5. Wet surfaces

Two physical effects, per wavelength:

1. **Water in the pores** bends light forward from grain to grain. It travels deeper before it turns back, and more is absorbed. Kubelka and Munk's law with scattering cut by up to `0.35 x porosity`. FITTED to wet sand at half of dry.
2. **A film** throws part of the light that leaves the surface back down onto it (47 % for water).

Pale things keep more of their light than dark ones, so colour deepens unasked. Wet over dry reflectance: sand about 0.49, rock 0.45 to 0.8, snow over 0.75 (test ranges, PRIOR).

The film also mirrors: Fresnel's law at the liquid's own index, blurred by the roughness left under the film, with facets that look along the ground seeing their neighbours, not the sky. The star's glint follows Cox and Munk's geometry.

**Order of drying:** film, then pores, then pools. Edges and high spots first.

## 6. Puddles, rings, snow

**Hollows** (`Hollows`). Texels are visited from low to high. Where two hollows meet, a parent is made that knows the volume of both. Then, for any run-off, water is handed down the tree: what does not fit goes over the brim to the neighbour; when both are full, they are one pool. Never more water than fell (test). A page of 2048 x 2048 takes a few seconds once, on one core; a new level needs only one pass.

**Rings** (`Rings`). Each drop starts a ring of true gravity and surface-tension waves on water 12 mm deep, damped by viscosity (exact for small waves). A tile sums the drops of the last 0.7 s. 2 % of a drop's motion goes into waves (OURS). What a pixel cannot show becomes roughness.

**A flooded pixel** traces its mirror ray against the ground, so stones stand in the pool upside down; beyond 3 km or upward it reads the drawn sky. Muddy water hides its bed with depth.

**Snow** falls above the freezing height, melts through 120 m, lies less where it is steep, fills hollows, and is smoother than the ground under it. **Lifted snow** starts near 7 m/s and thins upward as height to the power -0.9 (PRIOR).

## 7. In the air (`falling.rs`, `march.rs`)

- **Curtains** hang from `planet-clouds`' storms, in the one march with air and cloud. Measured extinction counts light that each drop only bends by hundredths of a degree. In a picture that light stays in the same pixel. So rain dims by half the measured value, and turns the other half by the bow table.
- **Dust wall.** A density current: lobes and clefts at the foot, a raised nose, a head that rolls back, billows down to metres. Colour by deep scattering in absorbing grains, so it is ochre, not white. Shape OURS, after descriptions.
- **Mist** off warm wet ground, in torn sheets under 100 m. Amount set by hand.
- **Lightning.** Forked channel, and light led through the cloud by a decay law (APPROXIMATE, not checked).
- **Near drops.** A lattice of cells falls with each size of drop. A drop's strength is its width over the path it draws while the shutter is open, so at 1/125 s rain is faint, as in real photographs. Lens blur included. Flakes swing.
