# Fire landforms: volcanoes, calderas, hot water, magma bodies, ice volcanoes

23 Dec 2026. Job `landforms-fire`. Code: `photoreal/tools/objects/landforms-fire/`, shared page and interface in `photoreal/tools/objects/landforms/`. Pictures: branch `cloud/landforms-fire-images`.

**Labels.** ABSTRACT: a search summary of the paper or its own page. SECONDHAND: quoted by another source. PRIOR: from memory. OURS: our choice. **This session could search but not open any outside page** (every host refused by the network rules), so nothing here is READ, and the numbers should be checked against the papers. Real photographs could not be opened either: comparisons below are against memory, not side by side.

## 1. How it works

A landform is a recipe on one page of ground (`Patch`, see `interface.md`): eruptions, falls, collapses and running water in time order. Nothing is stamped; cones are grown.

| Process | Where | Law | Exact or approximate |
|---|---|---|---|
| Lava | `planet-lava/land.ts` (not ours, used as is) through `grow.ts: lava` | each cell keeps what its yield stress holds on its slope and passes on the rest (Hulme 1974) | approximate |
| Ash fall | `grow.ts: ashfall` | thickness falls off exponentially with distance, stretched downwind (Pyle 1989) | approximate; real falls need two or more slopes (ABSTRACT, Bonadonna and Houghton 2005) |
| Rivers, gullies, failing slopes | `grow.ts: rivers` on `planet-land/solve.ts` | stream power, m = 0.45, with deposition; slope limited to repose (tan 33 deg) or rock strength | approximate; volcanic ash 3.5 times, lava 0.45 times as soft as ordinary rock (OURS) |
| Caldera | `forms.ts: collapse` | piston inside a ring, walls slump back to a scalloped margin wider than the ring | shape law, approximate |
| Ash-flow sheet | `forms.ts: ignimbrite` | fills hollows toward a smooth top, thins outward | shape law |
| Flank collapse | `forms.ts: helens` | removed volume is counted, 55 % of it laid on the page as hummocks that shrink outward (the rest is taken to leave the page or bulk differently; OURS) | approximate |
| Dome | `forms.ts: lavaDome` | short stiff lobes over a talus skirt at repose | shape law |
| Gas and particles | `gas.ts: jets` | thrown matter in closed ballistic paths, with drag or a wind layer, summed on a grid | exact paths; grid and 3 x 3 x 3 blur approximate |
| Columns | `scene.ts: comb` | honeycomb with pushed centres; each top broken flat at its own height | statistical |

Relief and colour finer than the page come from the material, slope, age and flow direction in `scene.ts`, drawn by the march, gas and camera of `planet-lava`.

**Changed in `planet-lava/trace.ts`** (two small additions, to be merged by its owner): an optional cheap upper bound on height, so open ground is stepped over; and gas boxes that bend with the globe as the ground does.

## 2. Sizes used, and sources

| Form | Numbers | Source |
|---|---|---|
| Stratovolcanoes | 759 measured edifices wider than 2 km; many cones reach about 1200 m and 10 km3, then widen | Grosse et al. 2014, 2009, ABSTRACT |
| Shields | height over width 0.01 to 0.1; mean slope 1 to 15 deg; about 12 deg and 0.10 divide them from cones | Grosse and Kervyn 2018, ABSTRACT |
| Hawaiian calderas | Kilauea 4 x 3.2 km; Mauna Loa 4.8 x 2.4 km | USGS pages, ABSTRACT |
| Scoria cones | fresh height 0.18 and crater 0.40 of base width | Wood 1980, PRIOR |
| ... with age | 0.090 and 20.5 deg at 0.16 to 0.73 Myr; 0.061 and 12.2 deg at 2.5 to 5 Myr | EGU 2008 abstract 05631, ABSTRACT |
| Maars | interior slope under 47 deg; depth under 0.26 of width; ring dips outward under 25 deg | Frontiers 2022 (910107), ABSTRACT |
| Calderas | 1.6 to 80 km; ring fault 3 to 4 km inside the wall at Long Valley; half of 20 depressions under 10 km3 | USGS and EGU 2011, ABSTRACT |
| Domes | Mount St Helens 1980s: 1100 m wide, 250 m high; width grew as t^0.22 | USGS; Swanson and Holcomb, ABSTRACT |
| Flank collapse | Mount St Helens 1980: 2.5 to 2.8 km3 over 60 km2, 20 to 23 km run, mean 45 m, up to 180 m thick | USGS, ABSTRACT |
| Columns | width goes inversely with cooling rate | Goehring and Morris 2008, ABSTRACT |
| Hot-spring colour | blue from water's absorption; living mats below about 70 to 73 C, colour by temperature | NPS and others, ABSTRACT; colour table OURS |
| Geysers | Old Faithful 55 to 120 min apart, 2 to 5 min long; long eruptions are followed by long waits | GSA Today 2013, ABSTRACT |
| Olympus Mons | 600 km wide, about 22 km high, flanks 2 to 4 deg, cliff up to 8 km, caldera 87 x 65 km of six pits, 3 km deep | USGS SIM 3470 and ESA, ABSTRACT |
| Venus domes | about 25 km wide, 750 m high | Magellan captions, ABSTRACT |
| Io paterae | 417 measured, mean 41 km, 2.5 to 203 km; 42 % with straight or irregular edges; red deposits from sulphur gas | Radebaugh et al. 2001; Williams et al. 2011, ABSTRACT |
| Wright Mons, Pluto | 150 km wide, 4 to 5 km high; hollow 40 to 50 km wide, about 4 km deep; hummocks 6 to 12 km wide, up to 1 km high | Singer et al. 2022, ABSTRACT |
| Enceladus stripes | four, about 130 km long, 35 km apart, 2 km wide, 500 m deep | PRIOR |
| Triton geysers | rise about 8 km, then drift over 100 km downwind | PRIOR |

## 3. Drawing: what others do

One search found no published method for building whole volcanoes for pictures; the nearest were a particle lava flow that thickens a height field (Stanford student work, 1995), a lobe model for hazard maps (MrLavaLoba / Flowy, arXiv 2405.20144), and liquid solvers used for lava in Infinigen (arXiv 2306.09310), all ABSTRACT. The brief asks for at least 15 sources on drawing: **not yet met here**; `lava-rendering-review.md` covers lava and gas.

## 4. State of each landform

State: none, first (drawn once), good (named at a glance by us), finished (a geologist would name it without a caption; no outsider has judged any yet, so none is called finished).

| Landform | Cause rule (inputs) | State | Faults seen |
|---|---|---|---|
| Stratovolcano | stiff magma, ash and lava in turns, rain | good | trees near the camera are plain lumps (plants belong to planet-plants) |
| Shield with rift zones, caldera, pits | runny magma, fixed source | good | flow edges too soft from far away |
| Scoria cone with breach and flow | gas-rich runny magma, small supply | good | flow too short and round |
| Caldera with lake and island | large shallow chamber emptied | good | wall bands too regular |
| Flank collapse, hummocks, dome | steep, weak or pushed flank | good | stones too round close up |
| Maar with lake | magma meeting ground water | good | wall bands |
| Basalt columns, shore | thick lava cooled slowly | good | cliff behind lacks its own columns' joints at distance |
| Neck and dikes | old volcano, soft country worn away | good | |
| Granite domes | deep pluton unroofed | good | needs cracks with trees |
| Flood lavas in a canyon | huge fissure output, then a river | good | |
| Hot spring with colour rings | heat, water, silica | good | |
| Silica terraces | hot water over a slope | first | steps too parallel |
| Olympus Mons | runny magma, low gravity, no plate motion | first | little relief seen from high up |
| Venus pancake domes | stiff lava, hot thick air | good | light is a stand-in for Venus's cloud light |
| Io patera, plume, ring | tidal heat, sulphur | good | |
| Ice mountain (Pluto) | slush, many mouths | first | hollow hard to read |
| Ice cracks and curtains (Enceladus) | tidal heat, ocean | first | |
| Nitrogen geysers (Triton) | sunlit clear ice over dark | first | |

Still to do: fissure rows, tuff rings, spines, lava tubes, pillows, sea-floor chains, atolls, hot-spot tracks, ash eruption with fall-out, pyroclastic flows, lahars, geyser, mud pots, fumaroles, black smokers, sills, layered intrusions, coronae, tesserae, long channels, ammonia flows, joined landscapes.

## 5. Occurrence

Not wired yet: each recipe takes its numbers by hand. The rule each needs is in the table; the inputs exist in `Site` and, for plates and hot spots, in the land maps.

## 6. Cost (measured here: 4 shared cores, software only, not a target machine)

| Item | Cost |
|---|---|
| Page of 2048 x 2048 cells, 14 planes | 235 MB as floats on disk; for the renderer h, material, age, cover and openness are enough: about 7 bytes a cell, 29 MB, OURS |
| Solving a stratovolcano page, one core | about 40 s (12 eruption epochs at 512, finishing at 1024 and 2048) |
| Picture 3200 x 1800 rays | 1.5 to 5 min on 3 to 4 threads |

## 7. What we must build for the live renderer

Pages solved in the background worker from the record; `h`, `mat`, `age`, `ash`, `open` as tiles beside the land maps; the detail functions of `scene.ts` in WGSL (2 to 8 noise octaves and one or two cell lookups per hit); gas as boxes in the existing march; columns and stones as displaced ground near the camera only. Build order: page tiles, material table, detail functions, water, gas, then recipes one by one.
