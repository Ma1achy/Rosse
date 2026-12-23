# Landforms made by water and ice

23 Dec 2026. Code: `photoreal/tools/objects/landforms-water/` (`README.md` there lists the files). The shared interface is the one `landforms-dry` pushed first; `ground.ts` hands our regions to it. Pictures: branch `cloud/landforms-water-images`.

**Labels.** READ full text; ABSTRACT search text or abstract attributed to the source; SECONDHAND quoted by another; DERIVED our arithmetic or a test here; PRIOR memory; OURS our own choice. **This session's network refused every outside site, so nothing is READ and no photograph could be opened.** Shapes were judged against measured rules and memory of photographs, never beside one. That comparison is still owed for every landform.

## 1. State of the list

| Landform | Cause rule | Where it occurs | Size law and source | State | Map cost, CPU s on one core | Faults |
|---|---|---|---|---|---|---|
| Meandering river, point bars, scroll bars, oxbows, floodplain | loose banks held by plants, slope under the braiding limit | lowland plains with a trunk river; any liquid | bend length 11 widths (ABSTRACT, Leopold and Wolman); radius over width 2 to 3 (ABSTRACT); here median 2.45, sinuosity 3.5 (DERIVED) | good | 17 for 2048^2 | no crevasse splays; ground view has no reeds or drift wood; sinuosity at the high end |
| Braided river | gravel, no bank strength, steep, much load | mountain valleys, ice fronts, fans; worlds without plants | width as share of flow^0.5, depth ^0.4 (PRIOR, hydraulic geometry) | good | 6 for 1024^2 | threads are drawn, not solved for depth; bars lack lobes |
| Great stepped canyon | layered rock, fast uplift, dry | plateaus | bed thickness and slopes PRIOR after the Colorado's walls | good | 15 for 1024^2 | side canyons few; no fallen blocks under cliffs |
| Valley glacier with middle moraines, crevasses, side lakes; horns, sharp ridges, U-shaped valleys | snow line below the peaks | cold mountains; any ice by its softness | crevasses 23 to 28 m deep, 30 to 96 m apart (ABSTRACT); moraines from every junction | good | 22 for 1024^2 | no icefall towers; hummocks a little too sharp |
| Limestone hollows, cones and towers on a river plain | soluble rock, rain, joints; one rule at different ages | wet limestone; perhaps Titan's organic plateaus | about 200 m high (ABSTRACT, Guilin); spacing 235 m OURS; share above 60 m falls 0.96 to 0.03 from 2 to 9 Myr (DERIVED) | good | 2 for 1024^2 | tree columns on steep faces; no caves, pavements or travertine yet |
| Cliffs, stacks, coves, cut platform; sea cave | wave attack against rock of uneven strength along joints | rocky shores of any liquid with wind | joints 40 m, retreat 150 m, OURS | good | 3 for 1024^2 | breakers are drawn bands; streaks at cliff feet; the arch reads as a cave from most sides |
| River delta, bird's foot | silty river into quiet, shallow water | river mouths; lakes; Titan | forks near 72 degrees (PRIOR); flow shared at each fork | first | 1 for 1024^2 | plume edges too even; wave- and tide-shaped types not drawn |
| Alluvial fans | streams leaving a mountain front | dry mountain fronts; Mars | area = 1.1 x basin area^0.9 km2, factor chosen high in the known spread (PRIOR) | first | 5 with its mountains | fan edge lies on the plain like a sheet |
| Atoll; barrier reef with sinking peak | warm clear sea, sinking volcano (Darwin) | tropics of ocean worlds with reef life | flat 330 m wide, lagoon 26 m, OURS | good | 3 (atoll), 8 (barrier) for 1024^2 | coral drawn as patches, no single heads up close |
| Ice-wedge polygons, thaw lakes, pingos | ground frozen all year, cold snaps | tundra; Mars without lakes | polygons at most 25 m (ABSTRACT); here 15 m mean (DERIVED) | good | 5 for 2048^2 | lakes lack drained overlaps |
| Fjord | glacier troughs after the ice, below water | cold coasts | from the glacier run | first | 25 for 1024^2 | reads as a mountain lake: no sea link in frame |
| Barrier islands, inlets, lagoon, marsh creeks | much sand, gentle shelf, small tide | low coasts | inlets 3.3 km apart OURS; creek width as root of area | first | 2 for 1024^2 | marsh creeks too few |
| Waterfall, pool, gorge | strong bed over weak, river | any | pool depth of the order of the drop until gravel shields it (ABSTRACT) | good | 4 for 1024^2 | falling sheet is drawn on a steep surface, no free drops |
| Drumlins, esker, kettle ponds | vanished ice sheet on soft ground | glaciated lowlands | 250 to 1000 m long, 120 to 300 m wide (PRIOR) | first | 1 for 1024^2 | drumlins are closed shapes on a seeded lattice, not a flow run |
| Titan's drowned methane valleys and sea | methane rain, ice rock, low gravity | Titan's poles | valley solver with weak uplift; waves almost none (`planet-surfaces.md`) | first | 9 for 1024^2 | no channels visible on land |
| Carbon dioxide ice pits | sheet of dry ice losing ice from its walls each summer | Mars's south cap | 9 m sheet, OURS; same rule as limestone hollows | first | 3 for 1024^2 | rims lack the moat and steps |
| River terraces | river cutting down in bursts, planing a floor in each quiet spell | uplifted or once-glaciated valleys | 6 steps of 21 m, OURS | good | 13 for 1024^2 | terrace edges not gullied |
| Incised meanders | steady uplift under a meandering river, strong rock | plateaus; Mars's Nirgal-like valleys | 290 m deep, walls near 73 degrees, OURS | good | 16 for 1024^2 | walls evenly banded; no undercut alcoves or natural bridge |
| Travertine pools | limey springs down a slope | limestone, hot springs | steps 1.5 m, OURS | first | under 1 for 1024^2 | pools from noise level sets, not from a growth run |
| Tidewater front with bergs; ice-shelf edge | ice reaching deep water | cold seas | front 52 m, shelf 38 m above water, berg count area^-1.5 (PRIOR) | first | under 1 for 1024^2 | ice shows as curtains, few blue faces; bergs lack notches |
| **Joined:** snowfields, glacier, end-moraine lake, braided plain, sea | snow line, then melt water and rock flour, then slope | cold mountain coasts | as its parts; trough filled with gravel to the river's own slope | good | 32 for 1024^2 | ice front ends in a straight line at the lake |
| Badlands | soft banded clay, dry climate, bare slopes | dry plains with weak rock | valley solver at 1.6 m cells | good | 13 for 1024^2 | few mud cracks and rills at the foot |
| Outburst-flood scabland | failed ice or rubble dam above jointed lava | Earth, Mars's outflow channels | islands three times as long as wide (Baker, PRIOR); flood 58 m deep, OURS | first | 1 for 1024^2 | channels from stretched noise, not a flood run; no great dry fall in frame |
| Mars: layered polar ice, spring jets, spider channels | seasonal dry ice over layered ice and dust | Mars's poles | layers 3 to 22 m, OURS; jets by theory of Kieffer (PRIOR) | first | 1 for 1024^2 | spiders faint |
| Pluto: nitrogen ice cells, pits, water-ice mountains | thick soft nitrogen ice warmed from below | Pluto, Triton | cells about 26 km, set within 10 to 40 km (PRIOR) | first | 6 for 1024^2 | mountains too fine; no floating blocks; no stars in the black sky |

## 2. How each is made

**Meandering river** (`meander.ts`). The centreline moves by the law of Howard and Knutson 1984 (PRIOR): speed = k (2.5 x upstream mean of W/R - local W/R), the mean fading over D / 2Cf. It reproduces the measured radius without being tuned to it. Every step marks the cells the river covers with the time; the plain is then read from *time since the river left*: ridge and swale from episodes, sand, reed, forest in turn. A neck closer than 1.15 widths cuts through, and the loop becomes a lake that fills. Points are never resampled, only added or dropped: resampling each step smoothed every bend away. *Other worlds:* width goes with discharge^0.5; lower gravity makes the same flow wider and slower; without plants or cohesive mud banks fail and the river braids.

**Braided river** (`braid.ts`). Threads carry shares of the flow and run whole from head to foot, bend a little by the same law, cross, join and part. Ten generations are laid, oldest first, each partly filled; stones, sand and grass follow age and height. The cellular rule of Murray and Paola was built first and dropped: over 400 x 130 cells it either smeared the flow or dug single trenches, whatever the transport exponent (1.5 or 2.5).

**Stepped canyon** (`canyon.ts`, `relief.ts`). `planet-land`'s solver runs coarse to fine on a flat pile of beds with the river held at its level. Each bed has a wear rate and a slope it can hold, so cliffs, slopes and the wide bench on the soft shale come out by themselves, and both walls cut the same beds. The renderer adds thinner beds inside the mapped ones by redrawing the slope as risers and treads, and joints as an uneven block pattern.

**Valley glacier** (`glacier.ts`). Shallow-ice flow to balance on 96 m, then 48 m cells, implicit in the surface so steps are 1.5 years rather than under a day; the smooth ice surface is carried to the fine rock. Bed wear follows sliding speed and thickness in four rounds, so troughs, hanging side valleys and lakes in hollows follow. Rock from steep walls is let go at the ice edge and carried down the flow: every junction sends a band down the middle. Crevasses open across the flow where speed grows along it. *Other worlds:* thickness goes as 1/g; nitrogen and carbon dioxide ice differ in softness.

**Limestone country** (`karst.ts`). Hollows deepen at joint crossings until they meet the water table, then only widen, undercut at the foot. Plateau, cones and lone towers are one rule read at growing age, and all three appear in one picture. The same code with other numbers makes the dry-ice pits of Mars's south cap: *another substance, one process*.

**Rocky coast** (`coast.ts`, `arch.ts`). The sea's arrival time at every cell is the shortest path through rock of uneven strength (joint blocks, belts, weak gaps). Cells reached before today are cut platform; strong knots passed on both sides stay as stacks. A cave through the narrowest neck that keeps two legs goes into a small distance grid, the only place where rock hangs over.

**Delta** (`delta.ts`), **fans** (`fan.ts`). Channels grow, fork and share their flow; older generations sink and drown. Fans take their size and slope from the basin that the solver found above them.

**Reefs** (`reef.ts`). One number, how far the volcano has sunk, leads from fringing reef to barrier to atoll. Windward side broad and grooved, islands of thrown-up rubble, passes to leeward.

**Frozen ground** (`frozen.ts`). Cracks split cells until they are as small as the ground allows, each ending on an older one. Thaw turns low centres into high ones and trenches into ponds.

**Low coast** (`lowcoast.ts`), **falls** (`falls.ts`), **ice-sheet lowland** (`till.ts`). Dunes, inlets with sand shoals, marsh cut by creeks sized by the area they drain; a lip that bends upstream where most water goes, spray as closed-form normal clouds; blunt-nosed hills along the old flow.

**Tests** (`tests/`, 14). The ice solver follows the exact spreading dome of Halfar (centre 538 m against 539) and keeps its volume to 0.01 %; weaker gravity gives thicker ice; bends match the measured radius; older limestone keeps less high ground; the lagoon is as deep as asked; same seed, same ground. The first run found two faults, both mended: a lagoon twice too deep, and trees that popped by 5 m as the view came nearer (now 5 cm).

**Rivers that cut down** (`terraces.ts`). One rule, two histories: the meandering river planes a floor wherever it goes; let it sink in bursts and it leaves terraces, let it sink steadily in strong rock and the bends become gorges. **Joined landscape** (`joined` in `scenes.ts`): nothing in it is placed except the first valley line; the ice, its lake, the moraine and the river follow from heights and climate. The ice solver hung on 14 m cells while this was made; mended and tested.

**Left to do, in this order:** caves and natural bridges, limestone pavement, tidal flats and estuaries, wave- and tide-shaped deltas, spits as a growth run, ice caps and piedmont lobes, icefalls with towers, cirque close-ups, snow drifts and avalanche tracks, springs and brooks, marsh and lake shores, slot canyons, flood routing for scabland; motion (tides, breakers, calving, thaw).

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
