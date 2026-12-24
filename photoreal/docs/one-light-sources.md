# One light: what others do

24 December 2026, for `one-light.md`. Told in our own words. Papers were reached through a search service, so labels are: **ABSTRACT** the search text quotes or describes the source itself; **SECONDHAND** another source describes it; **PRIOR** from memory, one look needed before a number is relied on; **DERIVED** our own test here. Nothing is READ in full. No code was taken or run.

## 1. Light kept in space

| # | Source | Method | Stated cost | Faults | What we take |
|---|---|---|---|---|---|
| 1 | Greger, Shirley, Hubbard, Greenberg 1998, irradiance volume | light arriving at points of a grid in space, read by things that move through it | - | leaks through thin walls; soft light only (PRIOR) | the call `volume_light(place)` itself |
| 2 | Oat 2006; Kontkanen & Laine 2006 | the same with harmonics, nine numbers a point enough for matt surfaces (ABSTRACT) | - | precomputed | nine against four numbers, tested in section 5 |
| 3 | Christensen & Batali 2004, irradiance atlas | bricks in a sparse octree, coarser bricks read for wider footprints (ABSTRACT) | offline film | baked | bricks on an octree: our `boxes` |
| 4 | Crassin and others 2011, voxel cone tracing | scene in a sparse octree of voxels, light averaged upward, cones read it | 25 to 70 frames a second on a GTX 480 (ABSTRACT) | leaks where a voxel is thicker than a wall; pointer walks are slow (SECONDHAND, 5) | wider steps with distance, `scene.rs coarse` |
| 5 | McLaren & Yang 2015, The Tomorrow Children | cone tracing in nested blocks; the far part of each cone kept in a cache | aimed at 30 frames a second on PS4; plain cones took tens of ms (ABSTRACT) | plain cones too slow even with nested blocks | near part each time, far part kept: the same split as ours for lamps |
| 6 | "HVIC", the owner's name; kin: 3, 4, Krivanek's radiance caching 2005 and Kronander's multi-resolution visibility 2012 (SECONDHAND) | boxes fine where there is detail, a few harmonics each, neighbours exchange | our v3: 28 ms more for finer steps near the eye (job text) | blurred lanes; 40 frames to settle | rival (b) |
| 7 | Kaplanyan & Dachsbacher 2010, light propagation volumes | light hops from cell to cell in low harmonics, nested blocks round the eye | about 3.3 ms was the share set aside in CryEngine 3 (ABSTRACT) | bleeding, light on itself, one cell a hop (ABSTRACT) | swept planes instead of hops |
| 8 | Majercik, Guertin, Nowrouzezahrai, McGuire 2019, DDGI; scaling paper 2021 | even field of probes; each keeps light and distance to what it sees; readers weigh probes by Chebyshev's bound | "about 1 ms a frame" in the authors' talk (ABSTRACT) | lags by its blend with old frames; heuristics to hurry it (ABSTRACT) | rival (d) |
| 9 | Epic, Lumen | screen probes plus a world radiance cache; lamps chosen for each tile of a surface cache | no trustworthy figure found | most of the lag is in the radiance cache, says its author; users show probes blurring light across a wall (ABSTRACT) | warning against filtering across probes |
| 10 | Boisse and others 2022, GI-1.0 | screen probes, second cache in a spatial hash | 3.5 and 4.2 ms at 1080p on RX 6900 XT for two scenes (ABSTRACT) | builds up over frames | hash addresses instead of pointers, an option for the boxes |
| 11 | Binder, Fricke, Keller 2019; NVIDIA SHaRC | light stored in a hash of place and normal; paths end at the first hit cell | none found | one colour a cell, filled by chance, blended with old frames (ABSTRACT) | as 10 |
| 12 | Halen and others 2021, surfels (GIBS); Frostbite 2024 | discs laid on what is seen, light gathered on them over frames | 6 to 7 ms before work to cut it (ABSTRACT) | surfaces only; keeps building up as it is watched | nothing: it depends on what was seen |
| 13 | Wald and others 2009 and light octrees | octree split by a threshold on light | - | - | split by what a finer box could show |

## 2. Light by rays that share work

| # | Source | Method | Stated cost | Faults | What we take |
|---|---|---|---|---|---|
| 14 | Sannikov 2023, radiance cascades | many near points with few directions, few far points with many | cost does not grow with lamps or shapes (SECONDHAND) | rings; 3D memory | rival (c) |
| 15 | Osborne & Sannikov 2024 | the same for starlight and gas in two dimensions | - | "minor ringing", mostly cured by eight rays instead of one (ABSTRACT) | the cure costs eight times the rays in 3D |
| 16 | Freeman, Sannikov, Margel 2025, holographic cascades | cascades by whole planes, in two dimensions | 1.85 ms at 512^2, 7.67 at 1024^2, RTX 3080 laptop (ABSTRACT) | memory is mostly light and clearness along rays (ABSTRACT) | - |
| 17 | Chalmers thesis on cascades | 3D points on surfaces and in space | not verified | a full 3D grid of probes meets the memory wall (ABSTRACT) | confirmed here: a tenth of the points for the same bytes (DERIVED) |
| 18 | Evans 1998, SHDOM | rays to carry, harmonics to store, extra points where the source changes fast, multigrid (ABSTRACT) | processor | - | the pattern of our solver, with a mixing that needs few rounds |
| 19 | Max 2022 | sparse octree, 24 directions a node for many turns (SECONDHAND) | - | - | nearest to boxes with swept light |

## 3. Many lamps

| # | Source | Method | Stated cost | Faults | What we take |
|---|---|---|---|---|---|
| 20 | Walter and others 2005, lightcuts | tree of lamps; at each point a cut through it, refined until a bound is under 2 % | hundreds of thousands of lamps for a few hundred shadow rays (ABSTRACT) | a cut for each pixel is dear | the fixed cut, taken once a stored point |
| 21 | Walter and others 2006, multidimensional | the cut over pixel, time, matter together | cuts of 174 to 936 pairs of millions (ABSTRACT) | even scattering only (ABSTRACT) | lamps in matter |
| 22 | Yuksel 2019; Lin & Yuksel 2020, stochastic lightcuts | a random lamp from each node of the cut; neighbours share cuts | 10 samples offline (ABSTRACT) | noise | no: the owner's lead (i) |
| 23 | Conty Estevez & Kulla 2018 (film, Arnold at Sony) | one random walk down a tree by power, place and facing; splits wide nodes | - | knows nothing of what is hidden (SECONDHAND) | our tracer's choice of lamps |
| 24 | Li, Burley and others 2024, cache points | places in the scene learn which lamps reach them, matter included (ABSTRACT) | film | learns while it renders | visibility belongs to places, not pixels |
| 25 | Bitterli and others 2020, ReSTIR | pixels swap good samples in space and time | 1.9 to 5.1 ms on RTX 3090, two rays a pixel (SECONDHAND) | noise needs a filter, reuse makes noise move together | rival (e), as a stand-in |
| 26 | Lin, Wyman, Yuksel 2021, ReSTIR in volumes | the same for paths in matter, one full path a pixel | 55 ms for one turn, 142 for three (from `light-rendering-review.md`) | three turns, clouds need hundreds | why (e) loses in cloud |
| 27 | Boksansky, Jukarainen, Wyman 2021, ReGIR | pools of likely lamps in cells of space | none found | random picks | lists for each cell |
| 28 | Epic, MegaLights 2025 | fixed number of rays a pixel toward chosen lamps, one filter | constant, aim of 100 and more shadowed lamps (ABSTRACT) | quality falls with lamps, ghosts, needs ray hardware (ABSTRACT) | cost bound by design is right, chance is not |
| 29 | Olsson, Billeter, Assarsson 2012, clustered shading; light linked lists | lists of lamps for each cell of the view | up to a million lamps; an example of 26 ms was the older tiled way (ABSTRACT) | no shadows; cells tied to the view | near lamps found through cells of space |
| 30 | Neural visibility cache 2025 | a small network learns what lamps see | - | learns over frames | no |

## 4. Matter: beams, shadows, clouds, echoes

| # | Source | Method | Stated cost | Faults | What we take |
|---|---|---|---|---|---|
| 31 | Wronski 2014, froxels | light worked out in cells of the view | 1.1 ms on consoles (SECONDHAND) | steps in depth, swims with the camera | nothing tied to the view |
| 32 | Hillaire 2015, Frostbite | the same for all matter, with a volume shadow for any lamp (ABSTRACT) | - | single turn; checked against a path tracer (ABSTRACT) | one path for all matter |
| 33 | Lokovic & Veach 2000; Kim & Neumann 2001; Yuksel & Keyser 2008; Jansen & Bavoil 2010; Salvi 2010 | what is let through, kept by direction from the lamp and distance | film; then real time | slices show, curves ring (ABSTRACT) | our `View` |
| 34 | Schneider 2015 to 2023, Nubis | cloud lit from a voxel grid of depth to the sun; flashes as a glow in the cloud | light was the costliest part (ABSTRACT) | taste, not transport | depth kept, not marched |
| 35 | Bauer 2019, Red Dead Redemption 2 | cells near, marched rays far, one model for cloud, haze, smoke | - | - | near and far through one function |
| 36 | Jarosz 2011; Bitterli & Jarosz 2017; Deng 2019: beams, planes, surfaces of photons | samples that are whole sheets of light | planes a third of the beams' variance (ABSTRACT) | singular; offline | our tracer's sampling by angle is the poor cousin |
| 37 | Joseph, Wiscombe, Weinman 1976, delta-Eddington; Wyman 1989 similarity | a share g^2 of the forward peak counts as no turn | - | wrong near a boundary under grazing light | used for all repeated light |
| 38 | P1 diffusion, Stam 1995; flux-limited 2014 | light as heat | 0.6 s against 23 minutes traced (from the review) | thin matter, small clouds: 40 % dark in our own test (`sky-light.md`) | no |
| 39 | Echo models: Couderc 1939 (PRIOR); a Monte Carlo model of an echo of SN 1987A 2021 (ABSTRACT) | places lit at one moment lie on a paraboloid, or an ellipsoid nearby | - | single turn mostly | exact delay for the first turn, mean and spread for the rest |

## 5. Stored answers, bases, networks

| # | Source | Method | Stated cost | Faults | What we take |
|---|---|---|---|---|---|
| 40 | Sloan, Kautz, Snyder 2002, precomputed transfer | light out is linear in light in: store the matrix, change the lamp for free | a dot product (ABSTRACT) | still scenes, soft far light (ABSTRACT) | the key trick: each strong lamp's answer at unit strength |
| 41 | Iwanicki & Sloan 2017, ambient dice; Pettineo's series on spherical Gaussians | other bases on the sphere | like 3rd to 5th order harmonics (ABSTRACT) | heavier to store and read than low harmonics (ABSTRACT, 42) | no |
| 42 | Roughton, Sloan and others 2024, ZH3 | four numbers plus one more along the main direction (ABSTRACT, PRIOR for the count) | - | - | a possible step between four and nine |
| 43 | Sloan 2020, deringing | softens harmonics until none is below nought (ABSTRACT) | - | - | we clamp; this is better |
| 44 | Muller and others 2021, neural radiance caching | a network that learns the light while the picture is made | 2.6 ms at 1080p; about 8 frames to learn (ABSTRACT) | it remembers, so no moment can be asked for twice with the same answer | no |
| 45 | Kallweit 2017; MRPNN 2023 | networks for cloud | from the review | trained on shapes | no |

## 6. What this comes to

1. **Shipped work agrees on the split**: strong lamps by shadow maps or rays, weak ones by lists or samples, soft light in cells. What differs is only where the cells hang (view, place, surface) and how they are filled.
2. **Nearly every fast method today pays by remembering.** Probes, surfels, hash caches, reservoirs, networks and screen probes all blend with earlier frames. That breaks our law that a moment looks the same however it was reached. So their cost figures do not carry over: without the blend they need 8 to 30 times the rays, or show noise.
3. **Linearity is the one free lunch**, known since 40, and few engines use it for lamps.
4. Costs above come from other scenes, resolutions and chips, with memory allowed. They rank nothing here.
