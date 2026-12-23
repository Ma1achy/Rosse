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

**Drying on the way down.** Drops shrink as the square of their size (`Fluid::left`). Of 0.3 mm/h falling 2.5 km through air of 40 % humidity, 1 % lands; of 30 mm/h through 1 km of 80 %, 82 %. That is virga. Venus's acid never lands from 48 km at any rate up to 30 mm/h (test). **Not joined yet:** the curtains in the pictures thin out by `planet-clouds`' simpler rule, not by this one.

## 4. How wet, now (`wet.rs`)

    wet(place) = integral over age a of  R(place + wind a) exp(-a / memory) da

Three memories: film (4 to 7 min), pores (40 min to 4 h), pools (15 min to 2.5 h), by rock, soil and sand (OURS). Walked downwind over the map, each texel is `R x gain + upwind x keep`. **Exact** for weather that drifts unchanged; it equals the sum over time within 3 % in four wind directions (test). Storms that grow or die on the way are not known to it.

For a single place there is a closed form for rain that began and ended at known times (`after`).

## 5. Wet surfaces

Two physical effects, per wavelength:

1. **Water in the pores** bends light forward from grain to grain. It travels deeper before it turns back, and more is absorbed. Kubelka and Munk's law with scattering cut by up to `0.35 x porosity`. FITTED to wet sand at half of dry.
2. **A film** throws part of the light that leaves the surface back down onto it (48 % for water).

Pale things keep more of their light than dark ones, so colour deepens unasked. Wet over dry reflectance: soil 0.38, sand 0.47, leaf 0.50, rock 0.52, snow 0.80 (DERIVED; soil and leaf look too dark beside the usual 0.5 to 0.8, PRIOR).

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

## 8. Exact and approximate

| Part | State |
|---|---|
| Fall speed, sizes, extinction | standard laws, tested; other worlds' size spectra scaled by the largest drop (OURS) |
| Bow and second bow | exact ray optics for round drops, Airy's waves joined on between 4 and 9 degrees; flat drops, polarised light and twinned bows left out |
| Past of the rain | exact for weather that drifts unchanged |
| Hollows, spilling, joining | exact for even run-off; water does not flow over time, it arrives at once |
| Wet darkening | closed forms of two real effects, one constant FITTED |
| Rings | exact small waves; one depth for all pools; no echo from the banks |
| Rain in the march | one turn of light plus an even share for the rest |
| Mist, lifted snow | even light from all sides; amounts OURS |
| Dust wall | shape by rule, light by the cloud law with absorbing grains |
| Splash | ballistic drops from a crown, numbers OURS |
| Streams, mud, dew, ice glaze, hail, drips from trees | **not built** (section 11) |

## 9. What we must build

Paths under `photoreal/src/`. S is `shaders/photometric/`. Nothing was timed on a graphics card. A 3024 x 1890 frame has 5.7 M pixels.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Weather map | cloud pages with rain (`planet-clouds`) | one more target: rain, snow line, film, pores, run-off | cloud page, wind | 512^2 x 8 B = 2 MB, two nested: 4 MB | 0.26 M texels x 3 filters x about 6 operations, one row after another; once per weather minute | under 100 km | cloud pages | one filter / three |
| Rain in the air | light froxels `S/dust-volume-march.wgsl:71-117` | rain, mist and dust added to the same grid | weather map | none new | 0.66 M cells x 1 read and about 25 operations | everywhere below cloud | map | - |
| Bow | none | one row table, read once a pixel in rain | liquid | 1024 x 1 x 8 B = 8 kB | 1 read, 4 operations | rain in star light | froxels | same |
| Wet ground | hard surface of `planet-surfaces.md` | wet reflectance, film mirror, glint | map, material | none | 1 map read, 1 blurred sky read, about 90 operations a pixel | under 50 km | sky dome | no film beyond 200 m / all |
| Pool levels | none | worker builds the tree of hollows for the four finest pages; upload of levels | height pages | 4 x 1024^2 x 2 B = 8 MB | sort and one pass a page on the CPU; then only when run-off changes by a millimetre | under 100 m; beyond, share of area | pages | two pages / four |
| Rings | none | compute pass on one tile | time, rate | 256^2 x 4 B with mips = 0.35 MB, plus ring table 160 x 64 x 6 x 2 B = 0.12 MB | about 400 drops x 1500 texels = 0.6 M writes a frame at 10 mm/h; the loudest 200 in a cloudburst | under 15 m | - | 32 stored frames, 2.8 MB, no pass / live |
| Pool mirror | none | march of the mirror ray over height pages | pages | none | pools cover some 5 % of a wet view: 0.3 M pixels x 12 steps x 1 read | under 60 m | pages | sky only / march |
| Streaks | sprite pass of the stars | cells round the camera, drawn as instanced quads | time, wind, rate | none (hash in the vertex stage) | counted by `cargo run` from drop sizes, below | under 20 m | sky table by direction, 48 x 24 | three scrolling layers at half rate, 3 reads a pixel |
| Splashes | same | the same pass with other paths | time | none | up to 8000 points | under 8 m | pools | none |
| Snow cover | none | thickness and share in the page bake | map | 1 byte a texel | page bake: two blurs | under 5 km | pages | colour only / height |
| Dust wall | cloud primitive | density rule of `Dust::at` | seed, bearing | the 128^3 billow block of `planet-clouds` instead of cell noise | 4 to 5 block reads a sample, in froxels near and march far | storms | froxels | - |
| Point and phase curve | - | nothing: weather is under a pixel | - | - | - | - | - | - |

**One frame in heavy rain at 3024 x 1890**, half of it ground, by count:

| Item | Texture reads | Operations |
|---|---|---|
| Froxels, rain and mist | 0.7 M | 17 M |
| Bow, one read a pixel | 5.7 M | 23 M |
| Wet ground, 2.9 M pixels | 5.7 M | 260 M |
| Pools: level, rings (3 reads), mirror | 0.3 M x 17 = 5 M | 60 M |
| Ring tile | - | 0.6 M blended texels |
| Streaks in 50 mm/h: 300 stronger than 4 % at 1/125 s, 39,000 stronger than 6 % at 1/500 s | 0.04 M | 0.04 to 1.0 M blended pixels |
| Splashes | - | 0.1 M blended pixels |
| **Sum** | **about 17 M** | **about 360 M** |

That is 3 reads and 63 operations a pixel. We believe it can fit 1.5 ms on an M3, but **this is a count, not a timing**; blending and bandwidth decide it. **Cheap version:** no pool mirror ray, stored rings, three rain layers at half rate, film only within 200 m: about 11 M reads. New memory about 15 MB, cheap version 8 MB. All within WebGPU's default limits: 8- and 16-bit formats, no atomics, no subgroup features.

The CPU reference draws far more: every drop within 22 m, several hundred thousand. Most are under a tenth of a pixel wide; the march already holds their light.

**Build order.** 1 weather map and its filters. 2 wet reflectance and film. 3 rain and bow in the froxels. 4 pool levels and rings. 5 streaks and splashes. 6 snow cover. 7 dust wall. 8 what section 11 lists.

## 10. Rounds

Small pictures of every round are in `rounds/` on the images branch, numbered by round.

| Round | Worst faults seen | Cause, and what was done |
|---|---|---|
| 1, made-up ground | wet ground shines like foil; dust white and smooth; no storm where one was asked for | rough films now hide low mirror rays behind their neighbours; dust absorbs, and its billows are sharper; a finder prints where shafts stand |
| 2, real land | storm lit from the wrong side with a cut edge; stones and grass drawn as spikes; film full of grain | star behind the viewer; near ground made from a smooth base with loose stones; eight facets a sample |
| 3 | rain cannot be seen; white glints like paint; black shrubs | true: drops are 2 to 4 % strong at 1/125 s. Heavier rain and shorter exposure where rain is the subject; wider glints |
| 4 | pale shards beside pools; hard shadows under thick cloud; hill seen through a blizzard; a seam across the snow | water was spread over the brim; cloud light now loses its direction with depth; more lifted snow; fine snow pages take their shape from wide ones |
| 5 | snow like corduroy; dotted rings on the ground; blizzard darker than its snow, and endless to compute | cubic instead of straight reading between pages; **a fault in one-world's ground**: a page share under 0.001 was dropped from the height, worth over a metre at 2300 m; even light in white air; a negative step below coarse ground |
| 6, full size | gravel's grit seen through the snow; grit runs down stones like hair; a stroke 100 times too bright, then drawn over the cloud that should hide it; water painted on a stone where two pages meet | grit ends under snow and is asked for in space; a stroke's light set from megajoules, dimmed by the cloud in front; the greater share decides between stone and pool |

The first shower clip lost its whole sky half way: the axes of the drifting cloud pages went out of square and the error grew each frame. They are squared after each move now (test).

It got worse twice: smoothing the snow first made straight stripes, and the first true whiteout showed nothing at all. The whiteout is kept as `whiteout.rec`; the picture is a ground blizzard.

**Target list, judged in our own pictures**

| Feature | Shown |
|---|---|
| Curtain of rain under a far storm, brighter than the cloud behind it when lit | yes |
| Bow: red outside, sky brighter inside, dark band outside | yes, never asked for by position |
| Second bow | in the table; too faint to see here |
| Hills fading by layers in rain | yes |
| Streaks near the eye | yes in the cloudburst; honest but faint elsewhere |
| Ground darker, colour deeper, stones shining | yes |
| Puddles in true hollows with stones standing in them, mirrored | yes |
| Rings spreading and crossing | yes, still and moving |
| Splash crowns | drawn, hardly seen |
| Mist after rain | yes |
| Snow in hollows, bare on steep rock | yes |
| Snow blowing along the ground | yes |
| Dust wall with lobes, rolls and shadows | yes |
| Streaks drying before they land | in numbers; no picture |
| Lightning in the cloud | one picture |
| Running water, mud, dew, ice | no |

## 11. What still gives it away

1. **No photograph was set beside ours.** The network refused every photograph site. "Looks real" rests on memory.
2. **No plants stand in the wet.** `cloud/living-ground` had not been pushed. The brief's forest path became bare ground; wet leaves and bark exist only as numbers. From the bow's hill, near trees are lumps of a height map.
3. **Ground is one height map.** Stones have no undersides, no gaps between them; steep sides stretch.
4. **Water does not run.** No streams in gullies, no trickles, no drips. Pools fill all at once. Mud has no softness, only a colour.
5. **Dew, ice glaze, hail and dust devils are not built.** Frost has a rule and no picture. Venus, Jupiter and the hot giants have drops, speeds and bow angles, and no pictures.
6. **Rings ignore the shore**, and rain does not calm the sea as real rain does.
7. **Cloud walls** in the storm have smooth, straight parts close up; they belong to `planet-clouds`.
8. **Mist, gust and dust amounts are set by hand.** The brief wants them from the climate. Rain rate, soak map and storm come from the weather; `rained=`, `mist=`, `lifts=`, `snow=` and `dust=` are given in the shot.
9. **Storms drift as fixed patterns**, without growing or dying. In the shower clip the clouds keep their shape.
10. **Wet ground under a grey sky looks like felt**: too little mirror on the stones, and grit of one kind everywhere.
11. Lightning's decay in cloud is unchecked. It should be set against the path tracer of `planet-atmospheres`.
12. In the Titan picture one stone in the right-hand pool is still striped, where two land pages of different fineness meet.
13. The shower clip shows ten minutes of drift: the bow fades, but the storm does not clear the view. Its near ground does not change with the rain.
14. `storm-front`, `rainbow`, `snowfield`, `dust-front`, `before-rain` and the puddle clip were drawn some small fixes before the last commit; a new drawing will differ a little.
15. No GPU version, so no timing. The 1.5 ms is a count.

**Next pass:** photographs; plants when they arrive; flow along the tree of hollows, which already knows every brim; snow, lifted snow and mist from temperature, wind and soil; virga and Venus pictures; hail and dust devils.

## 12. Downloads to ask for

Hosts that refused: seblagarde.wordpress.com, arxiv.org, scielo.org.mx, advances.realtimerendering.com, gdcvault.com, journals.ametsoc.org, en.wikipedia.org, developer.nvidia.com. Wanted most: Lagarde's "Water drop" 1 to 4; Bauer 2019 (slides); Loftus and Wordsworth 2021 (arXiv 2102.09570); Garg and Nayar 2007; Sadeghi et al. 2012; Montero-Martinez and Garcia-Garcia 2024 on extinction in rain; Barnes et al. 2021; photographs of rain shafts, haboobs, wet gravel and ground blizzards.
