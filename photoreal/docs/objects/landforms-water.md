# Landforms made by water and ice

23 Dec 2026. Code: `photoreal/tools/objects/landforms/` (shared: `interface.md`, `region.ts`, `relief.ts`, `view.ts`, `draw.ts`; this job: `water/`). Pictures: branch `cloud/landforms-water-images`.

**Labels.** READ full text; ABSTRACT search text or abstract attributed to the source; SECONDHAND quoted by another; DERIVED our arithmetic or a test here; PRIOR memory; OURS our own choice. **This session's network refused every outside site, so nothing is READ and no photograph could be opened.** Shapes were judged against measured rules and memory of photographs, never beside one. That comparison is still owed for every landform.

## 1. State of the list

| Landform | Cause rule | Where it occurs | Size law and source | State | Map cost, CPU s on one core | Faults |
|---|---|---|---|---|---|---|
| Meandering river, point bars, scroll bars, oxbows, floodplain | loose banks held by plants, slope under the braiding limit | lowland plains with a trunk river; any liquid | bend length 11 widths (ABSTRACT, Leopold and Wolman); radius over width 2 to 3 (ABSTRACT); here median 2.45, sinuosity 3.5 (DERIVED) | good | 17 for 2048^2 | no crevasse splays; ground view has no reeds or drift wood; sinuosity at the high end |
| Braided river | gravel, no bank strength, steep, much load | mountain valleys, ice fronts, fans; worlds without plants | width as share of flow^0.5, depth ^0.4 (PRIOR, hydraulic geometry) | good | 6 for 1024^2 | threads are drawn, not solved for depth; bars lack lobes |
| Great stepped canyon | layered rock, fast uplift, dry | plateaus | bed thickness and slopes PRIOR after the Colorado's walls | good | 15 for 1024^2 | side canyons few; no fallen blocks under cliffs |
| Valley glacier with middle moraines, crevasses, side lakes; horns, sharp ridges, U-shaped valleys | snow line below the peaks | cold mountains; any ice by its softness | crevasses 23 to 28 m deep, 30 to 96 m apart (ABSTRACT); moraines from every junction | first | 22 for 1024^2 | crevasses thin at the near view; no icefall seracs |

## 2. How each is made

**Meandering river** (`meander.ts`). The centreline moves by the law of Howard and Knutson 1984 (PRIOR): speed = k (2.5 x upstream mean of W/R - local W/R), the mean fading over D / 2Cf. It reproduces the measured radius without being tuned to it. Every step marks the cells the river covers with the time; the plain is then read from *time since the river left*: ridge and swale from episodes, sand, reed, forest in turn. A neck closer than 1.15 widths cuts through, and the loop becomes a lake that fills. Points are never resampled, only added or dropped: resampling each step smoothed every bend away. *Other worlds:* width goes with discharge^0.5; lower gravity makes the same flow wider and slower; without plants or cohesive mud banks fail and the river braids.

**Braided river** (`braid.ts`). Threads carry shares of the flow and run whole from head to foot, bend a little by the same law, cross, join and part. Ten generations are laid, oldest first, each partly filled; stones, sand and grass follow age and height. The cellular rule of Murray and Paola was built first and dropped: over 400 x 130 cells it either smeared the flow or dug single trenches, whatever the transport exponent (1.5 or 2.5).

**Stepped canyon** (`canyon.ts`, `relief.ts`). `planet-land`'s solver runs coarse to fine on a flat pile of beds with the river held at its level. Each bed has a wear rate and a slope it can hold, so cliffs, slopes and the wide bench on the soft shale come out by themselves, and both walls cut the same beds. The renderer adds thinner beds inside the mapped ones by redrawing the slope as risers and treads, and joints as an uneven block pattern.

**Valley glacier** (`glacier.ts`). Shallow-ice flow to balance on 96 m, then 48 m cells, implicit in the surface so steps are 1.5 years rather than under a day; the smooth ice surface is carried to the fine rock. Bed wear follows sliding speed and thickness in four rounds, so troughs, hanging side valleys and lakes in hollows follow. Rock from steep walls is let go at the ice edge and carried down the flow: every junction sends a band down the middle. Crevasses open across the flow where speed grows along it. *Other worlds:* thickness goes as 1/g; nitrogen and carbon dioxide ice differ in softness.

## 3. How others draw it, and what we take

| Source | Method | Cost reported | Wrong or missing | We take |
|---|---|---|---|---|
| Paris, Guerin, Collon, Galin 2023, meandering rivers (ABSTRACT) | vector channel paths moved by a curvature law, cutoffs, avulsions; checked by sinuosity and wavelength | "interactive rates" | plan view only | the same law; we add the ground it leaves: bars, swales, lakes, plants by age |
| Peytavie et al. 2019, Procedural Riverscapes (ABSTRACT) | river type by slope and flow, blended surface primitives | not found | placed, not grown | river type from slope and flow |
| Argudo et al. 2020, glaciers (ABSTRACT) | shallow ice flow on the GPU, then crevasses, moraines, seracs, ogives by rule from the flow | interactive | rules, not stress history | exactly that split |
| Cordonnier et al. 2023, glacial erosion (ABSTRACT) | notes shallow ice needs steps of days | - | - | steady ice flux instead of time steps |
| Paris et al. 2019, implicit 3D features (ABSTRACT) | implicit trees for arches, slot canyons, karst, over a height field | not found | - | a small distance grid only where rock overhangs |
| Tevs, Ihrke, Seidel 2008, maximum mipmaps (ABSTRACT) | quad-tree of maxima for rays | near logarithmic | slow near silhouettes | our ray march |
| Dick, Krueger, Westermann 2009 (ABSTRACT, in `planet-surfaces.md`) | the same with tiles | 30 fps at 1920 x 1080, 2009 | - | live renderer |
| Jung, Schrempp, Son 2020, soft shadows on curved ground (ABSTRACT) | maxima pyramid toward the sun | over 3 times uniform stepping | - | shadow rays through the same pyramid |
| Far Cry 5 terrain, Moore 2018 (ABSTRACT of the talk) | GPU culling and levels; cliffs by displacement | no ms found | - | cliffs need sideways detail, not height |
| Far Cry 5 world tools, Carrier 2018 (ABSTRACT) | fresh water, cliffs, biomes generated in order | - | - | order of processes |
| Ghost Recon Wildlands (ABSTRACT, interview) | materials by slope, height, flow, deposition, curvature | - | - | covers from the process that laid them |
| Uncharted 4 rivers, SIGGRAPH 2016 course (SECONDHAND) | flow maps, wave particles | - | repeats and pulses | current stored as a plane |
| Chentanez and Mueller 2010 (ABSTRACT) | shallow water with particles for foam and falls | real time | - | foam from drop and speed |
| Hillaire 2020 (PRIOR, in `air.ts`) | air tables | - | - | haze table, once per view |
| Murray and Paola 1994, 1997 (ABSTRACT); test of 2005 (ABSTRACT) | cellular braids; "little resemblance" to a real small river | - | - | tried and dropped, see 2 |
| Liang et al. 2015, DeltaRCM (ABSTRACT) | weighted random walk of water parcels | - | - | delta |

What gives procedural versions away (PRIOR): rivers of one width; no bars; bends that never cut off; valley floors that do not lie flat; cliffs without beds; ice painted white and smooth; trees and sand with no reason to be where they are.

## 4. Drawing

`view.ts` is a reference ray march, not the live renderer. One hit is found on the greater of ground and liquid; the ground is a cubic spline through the map plus detail that stops at 1.6 pixels. Light: sun disc with soft shadows, sky by direction, open-sky share from 16 horizon directions, one bounce, haze from a 40 x 24 x 22 table of `air.ts`. Liquid: exact Fresnel, one reflected ray, bed seen through water with absorption by band, light scattered back by clear water and by silt, foam. Exposure is a grey-card meter reading; glare is 4.6 % of the light in three wide wings; then a film curve. Exact: Fresnel, layer order, conservation of water along a thread. Approximate: single bounce, trees as height bumps (a stand-in for `planet-plants`), RGB instead of ten bands at the surface.

Cost of one covered pixel, counted: for the canyon rim 9 pyramid steps, 42 fine steps and 49 ground reads with a shadow ray; from the air 7, 3 and 8. A ground read is 48 spline reads, 4 to 20 noise reads and 8 stone cells. An early exit far above the detail cut ice views by half (mean picture change 1.2 of 255, sampling noise included). The live renderer would read baked pages: one texel for all of it. No GPU timing exists.

## 5. What we must build for the live renderer

| Piece | Exists | Missing | Memory | Cost | Distance | Cheapest; better |
|---|---|---|---|---|---|---|
| Processes on planet maps | `planet-land/land.ts` maps at 3 levels steps, `region.ts` | sampling a region out of the maps and blending it back; a cause pass that lists sites per map page | 13 planes x 1024^2 x 1 to 2 B packed = 16 to 27 MB per region held on disc | CPU, table in 1 | under 200 km | nearest process only; all in age order |
| River as vector | `meander.ts` paths | paths stored beside the page so width under one texel is still drawn | 16 B a point, about 10 kB a region | 1 segment test a pixel near water | all | baked in the page; vector near |
| Liquid with current, silt, foam | sea in `planet-surfaces/sea.ts` | inland surfaces with slope and flow | 4 B a texel | 8 noise reads + 1 reflected ray | under 20 km | sky only in the mirror; ray near |
| Bed ledges and joints | `view.ts` `ground` | same functions in the page baker | none | 4 + 16 noise reads a texel, once | under 2 km | baked height; sideways parallax near |
| Overhangs | `vol` in `region.ts` | small distance bricks in the octree, one kind of `SOLID` | 1 B a voxel, 2 to 8 MB each | 10 to 20 trilinear reads a pixel covered | under 5 km | none far away |

Build order: region sampling and blending; covers and wetness in the page; inland water; ledges and joints; vector rivers; overhang bricks.

## 6. Downloads to ask for

Open access to Wikimedia Commons, USGS EarthExplorer and NASA Earth Observatory for reference photographs; Copernicus and arXiv for full texts.

## Sources

[Meander papers, USGS](https://pubs.usgs.gov/publication/70185557), [size of meanders, USGS](https://www.usgs.gov/publications/river-meanders-and-channel-size), [Leopold and Langbein 1966](https://facultyweb.kennesaw.edu/jdirnber/docs/Leopold%20Riv%20Meand%201966.pdf), [Paris et al. 2023](https://aparis69.github.io/public_html/projects/paris2023_Meanders.html), [Murray and Paola 1994](https://www.nature.com/articles/371054a0), [test of the braid model](https://ir.lib.uwo.ca/geographypub/47), [Argudo et al. 2020](https://hal.archives-ouvertes.fr/hal-02929531), [Cordonnier et al. 2023](https://www.cs.purdue.edu/homes/bbenes/papers/Cordonnier23ToG.pdf), [Paris et al. 2019](https://hal.archives-ouvertes.fr/hal-02273097), [maximum mipmaps](https://pure.mpg.de/pubman/item/item_1325622_5/component/file_3590464/i3d08.pdf), [soft shadows](https://arxiv.org/pdf/2005.06671), [DeltaRCM](https://esurf.copernicus.org/articles/3/67/2015/), [Ashton and Murray 2006](https://waterinstitute.ufl.edu/wp-content/uploads/Ashton-and-Murray-2006-High-angle-wave-instability-and-emergent-shoreline.pdf), [ice-wedge polygons](https://tc.copernicus.org/articles/12/3589/2018/), [Guilin karst](https://www.mdpi.com/2072-4292/11/16/1950), [crevasse spacing](https://cambridge.org/core/journals/journal-of-glaciology/article/primary-transverse-crevasses/A3B53BEAD225C3D7FE991C7ADBC68D2C), [plunge pools](https://lamb.caltech.edu/documents/19661/Scheingross_and_Lamb_2016_with_supp.pdf), [Far Cry 5 terrain](https://gdcvault.com/play/1025480/Terrain-Rendering-in-Far-Cry), [Wildlands](https://80.lv/articles/landscape-and-material-pipeline-of-ghost-recon-wildlands/).
