# Fire landforms: volcanoes, calderas, hot water, magma bodies, ice volcanoes

23 Dec 2026. Job `landforms-fire`. Code: `photoreal/tools/objects/landforms-fire/`, tests in its `tests/` (21, all passing). Pictures: branch `cloud/landforms-fire-images`.

**Labels.** ABSTRACT: a search summary of the paper or its own page. SECONDHAND: quoted by another source. PRIOR: from memory. OURS: our choice. **This session could search but not open any outside page** (every host refused by the network rules), so nothing here is READ, and the numbers should be checked against the papers. Real photographs could not be opened either: comparisons below are against memory, not side by side.

## 1. How it works

The shared interface is the one in `photoreal/tools/objects/landforms/interface.md`, written by `landforms-dry`. Its four steps are here: *cause* `cause.ts`, *solve* the recipes, *height* and *look* `ground.ts: pageGround`. Not wired yet: placing sites in the planet's own land maps, and our forms in the shared site list. Our pictures use our own scene on the march, gas and camera of `planet-lava`, with plain colours rather than named spectra; `pageGround` maps them to the named materials.

A landform is a recipe on one page of ground (`Patch` in `page.ts`): eruptions, falls, collapses and running water in time order. Nothing is stamped; cones are grown.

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
| Pyroclastic flow | `erupt.ts` | follows the steepest way down with some memory of its direction; puffs of `planet-lava/scene-ash.ts` low at the front, lofting behind | shape law |
| Terraces | `forms-hot.ts: terraces` | water leaves more where it runs faster (Hammer, Dysthe and Jamtveit 2006); lips dam pools; 480 steps on 320 x 320 | hydraulics approximate; as in their paper, spacing leans on the grid |
| Coral | `forms-more.ts: reef` | grows at the sinking shore line, lagoon behind | shape law |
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

All ABSTRACT. The brief asks for 15 sources on drawing read in full; pages could not be opened, so this is **not met**. `lava-rendering-review.md` covers lava and gas with 30 more.

| Source | What works | We take |
|---|---|---|
| Cordonnier et al. 2016 (cgf 12820), terrain from uplift and river erosion | drainage from the stream-power law, not from noise | the same law cuts our cones |
| Tzathas et al. 2024 (cgf 15033), analytical erosion | closed form in place of steps | possible speed-up of `rivers` |
| MrLavaLoba and Flowy (arXiv 2405.20144) | lobes laid one by one, each changing the ground for the next | same order in time |
| Infinigen (arXiv 2306.09310) | liquid solver for lava | too dear here |
| Stanford student lava, 1995 | cooled particles thicken a height field | same idea |
| Volcanic Skies, Cape Town | coarse plume model, noise added in upsampling | same split: puffs, then cell noise |
| Ljubljana WebGPU explosions | stored volumes plus noise in a browser | shows the gas is affordable in WebGPU |
| Fuller et al. 2007, real-time fire | noise bent along a curve | not needed |
| Nugent, Shaw and Vollmer 2015, pool colours | shallow colour comes from the mats, deep colour from the water | exactly our split: `bio` for the bed, absorption with depth above it |
| Shaw et al., SPIE 9793 | mats brown, red or green near 43 C, yellow near 75 C | our table agrees |
| Hammer 2006; Goldenfeld et al. 2006; Veysey and Goldenfeld 2008 | terraces grow by themselves | first one solved here |
| Pieters et al. 1986, colour of Venus's surface | dark and nearly grey; the orange is the air | grey rock under orange light |
| NASA NSSDC, Magellan views | heights drawn 22.5 times too tall | ours are true to scale |

## 4. State of each landform

State: none, first (drawn once), good (named at a glance by us), finished (a geologist would name it without a caption; no outsider has judged any yet, so none is called finished).

| Landform | Cause rule (inputs) | State | Faults seen |
|---|---|---|---|
| Stratovolcano | stiff magma, ash and lava in turns, rain | good | trees near the camera are plain lumps (plants belong to planet-plants) |
| Shield with rift zones, caldera, pits | runny magma, fixed source | good | flow edges too soft from far away |
| Scoria cone with breach and flow | gas-rich runny magma, small supply | good | flow short |
| Caldera with lake and island | large shallow chamber emptied | good | wall bands too regular |
| Flank collapse, hummocks, dome | steep, weak or pushed flank | good | stones too round close up |
| Maar with lake | magma meeting ground water | good | wall bands |
| Basalt columns, shore | thick lava cooled slowly | good | cliff behind lacks its own columns' joints at distance |
| Neck and dikes | old volcano, soft country worn away | good | |
| Granite domes | deep pluton unroofed | good | needs cracks with trees |
| Flood lavas in a canyon | huge fissure output, then a river | good | |
| Hot spring with colour rings | heat, water, silica | good | |
| Terraces | hot water over a slope | good | grown, not drawn; mouth of the spring too square |
| Olympus Mons | runny magma, low gravity, no plate motion | first | little relief seen from high up |
| Venus pancake domes | stiff lava, hot thick air | good | light is a stand-in for Venus's cloud light |
| Io patera, plume, ring | tidal heat, sulphur | good | |
| Ice mountain (Pluto) | slush, many mouths | first | hollow hard to read |
| Ice cracks and curtains (Enceladus) | tidal heat, ocean | first | cracks too dark |
| Nitrogen geysers (Triton) | sunlit clear ice over dark | first | fans faint |
| Explosive eruption, pyroclastic flow | gas-rich stiff magma | good | |
| Dome with spine | stiffest magma, slow supply | good | sides too straight |
| Fissure row | crack fed along its length | good | |
| Geyser on its cone | ground water, heat, narrow pipe | good | plays by a seeded clock (`clock.ts`), clip made; trees behind are lumps |
| Mud pots, sulphur ground | acid gas, little water | good | |
| Lava tube with fallen roof | long steady runny flow | first | pits only, no way in |
| Tuff cone at a shore | sea water meets magma | good | furrows a little even |
| Sill with columns | magma between beds, tilted, uncovered | good | |
| Layered intrusion | slow settling in a big chamber | good | layers too few |
| Hot-spot island chain | fixed source, moving plate | first | relief faint from high up |
| Atoll | sunk volcano, warm sea, life | good | |
| Sea-floor pillows and smokers | runny lava under water, ridge | first | smoke starts above the mouths |
| Venus corona | rising blob, no plate motion | good | |
| Venus tessera | crust folded, then pulled apart | good | |
| **Joined:** volcanic island with reef and lava shore | | good | |
| **Joined:** hot-spring caldera with lake and domes | | good | |

Still to do: sea-mount chains, lahars, plugs, long channels, ammonia flows, Mars's other giants, more clips, near views of the off-Earth forms.

**Weakest now, next pass in this order:** black smokers (chimney tips break up, smoke starts above them); shield from high up (flows do not stand apart); island chain (relief faint); Enceladus (cracks black, should be blue-green); Olympus Mons (needs a near view of the cliff: `olympus-scarp` is set up but not drawn).

**Asked by the brief and not done:** catalogue pages with scale bars; both an air and a ground view of every form; the same process beside Earth's on one sheet; linear float copies of the pictures; comparison beside real photographs; land maps wired in.

## 5. Occurrence

`cause.ts`: from gravity, air, temperature, heat flow, ground water, sea, plate setting, lid thickness and the melt's own numbers to kinds, counts per area and sizes. What decides: gas leaves the melt by the root law, and rock bursts only when bubbles pass three quarters of the volume, so thick air (Venus) gives pancakes instead of cinder cones; edifice height is the lesser of what the magma column can lift and what rock carries (1/g); flow thickness and tube width go as 1/g; springs and geysers need ground water below its boiling point; atolls need a warm sea, sinking and life. Tested on Earth, Venus, Mars, Io and an ice moon. Many counts are OURS and marked so in the code.

## 6. Cost (measured here: 4 shared cores, software only, not a target machine)

| Item | Cost |
|---|---|
| Page of 2048 x 2048 cells, 14 planes | 235 MB as floats on disk; for the renderer h, material, age, cover and openness are enough: about 7 bytes a cell, 29 MB, OURS |
| Solving a stratovolcano page, one core | about 40 s (12 eruption epochs at 512, finishing at 1024 and 2048) |
| Picture 3200 x 1800 rays | 1.5 to 5 min on 3 to 4 threads |

## 7. What we must build for the live renderer

Pages solved in the background worker from the record; `h`, `mat`, `age`, `ash`, `open` as tiles beside the land maps; the detail functions of `scene.ts` in WGSL (2 to 8 noise octaves and one or two cell lookups per hit); gas as boxes in the existing march; columns and stones as displaced ground near the camera only. Build order: page tiles, material table, detail functions, water, gas, then recipes one by one.
