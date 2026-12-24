# Rock look: light, materials and reflections for ground

Owner of the section "Ground light and materials" in `docs/briefs/PLANETS.md`. Code: `photoreal/tools/objects/rock-look/`. Pictures: branch `cloud/rock-look-images`.

**Labels.** MEASURED (here, by the tests or tools named) · COUNTED · DERIVED (arithmetic) · SEARCH (a search result's summary of the source; the text itself was not read) · PRIOR (from memory) · OURS (a choice).

**What could not be done.** The machine this ran on could search the web but could not open any page: every fetch was refused by its network rules (first seen on arxiv.org). So no source below was read in full, and **no photograph was opened**. Comparisons with "the real thing" are against written facts and memory, never a picture on screen. Every source is marked SEARCH for that reason. To close this gap, allow the hosts in the environment's network settings and repeat the comparison.

**State: draft.** Pictures and clips are still being made; what is missing is marked *Pending*.

## 1. What was wrong, and what caused it

Checked in the code of `land-kinds` as it stood, and each now has a test.

| Seen | Cause | Now |
|---|---|---|
| Vertical streaks down columns and walls | Patterns asked by plan position; `along()` picked one of two axes; the column sides were a height map one cell wide | Every pattern on a face is asked in space (`matter.ts`, `ground-history/ground.ts`). Test: a rock changes as fast up a wall as along it, for walls facing any way |
| Flat, dark or painted shade | One constant "surroundings" colour times one openness number | A cache of light by direction, filled by rays, with bounces |
| Rock reflects only a smooth sky | `gloss()` read the sky dome alone | One call: ground, water, cached light, sky |
| Cracked paint on smooth sheets | Joints were drawn as lines on a height map | Rock is a body cut into blocks; joints are gaps between them |
| Two reflection laws | Plain matte here, Hapke and a slope mean elsewhere | One law, `law.ts` |
| Spikes where columns meet water | The same height map | Bodies with sides |
| **Not in the brief: grain, and light of the wrong strength** | `rand()` stepped by a constant, so each pair of draws, and so every direction, lay on one curve on the sphere; and seeds had only 1024 values. It skewed the many-ray truth as well | A real hash. Test: pairs of draws fill the square |

## 2. The parts

| File | What it is | Exact or not |
|---|---|---|
| `law.ts` | The reflection law. Matte: energy-preserving Oren-Nayar (EON). Gloss: GGX with the light of later bounces put back by a reciprocal lobe. The two share the light | Reciprocal exactly. Furnace within 3 % (MEASURED, tests) |
| `cells.ts`, `fill.ts` | The light cache | Approximate; see section 4 |
| `bricks.ts` | Stored distances, so that rays leap through air | Safe to 5 cm (MEASURED: deepest point reached 0.041 m) |
| `blocks.ts` | Rock cut by beds and two joint sets; blocks there or gone | OURS, from the rules in section 3 |
| `columns.ts` | Cooling columns: many-sided, uneven, cross joints at uneven heights | OURS |
| `boulders.ts` | Fallen pieces: flat-faced, lying on their broad side, part buried | OURS |
| `sides.ts` | Gives the steep parts of **any** height map such a body. Used by every `ground-history` cliff, Mars included | OURS |
| `skins.ts` | The shared rock routine, asked with the piece that was hit | |
| `gpu/light.wgsl` | The same light as portable compute passes | Approximate; section 5 |

**The material record** is `Out` in `land-kinds/tiles.ts`: matte colour, gloss roughness, reflectance facing the light, wetness, `soft` (light that spreads inside), `open` (share of soft light that reaches pores too small to draw), `lost` (slope variance of relief too small to draw), `metal`, and `day` (metres of ice or leaf to daylight behind). Dust, wet rock, polished granite, obsidian, ice, iron, a mirror and chalk are values of it; the picture `balls` shows nine.

**Interfaces for other jobs.**
- *planet-geology, landforms:* give `sides({ high, stone, block, seed })` a height map and a stone, and get `base`, `roof`, `solid` for a cliff with ledges. Or make a `Cut` yourself: bed thickness, joint spacing over it, dip, set-back, raggedness and an `outline(x, y, z)`.
- *planet-effects (rain, frost, dust):* set `wet`, `open`, `lost`, or lay a second `Out` with `lay()`. A film of water is drawn from `wet` alone. Do not darken a colour for a crack: set `open`.
- *many-suns:* `Sky.suns` is a list; nothing asks which sun is first except the exposure meter. Two suns give the sum of one and one, in any order (test). When `light_at()` lands it replaces `sunny()`.

## 3. How cliffs are built

1. An **outline** says how far the rock reaches. It may come from any map.
2. **Beds** have uneven thickness, and some partings are missing, so thin beds lie beside massive ones. Granite has no beds: there the upright joints come first and the flat ones stop at them (`stand`).
3. **Joints** stop at beds. Their spacing goes with bed thickness (SEARCH: a joint-spacing paper at Penn State finds joint growth "commonly confined" to the bed, with spacing following its thickness; USGS reports agree). In most beds they carry on from the bed below; in the rest they shift.
4. A block stands if its middle is inside the outline, less a set-back for soft beds, less a slow random field, so that **neighbours go together**. With one random number a block, the first try looked like masonry. It must also be **held**: by a standing block under its middle, asked in turn all the way down, or in some cases by the rock behind. MEASURED: loose rock is 2 of 228,785 cubes on the sandstone top and 5 of 309,147 on the chalk stack, crumbs only; it was blocks of 18 cubic metres. Most of those came from one mistake: the slant of the second joint set was left out when a block's middle was worked out, an error that grows with distance from the origin.
5. Six joints in ten are hairlines. The others open by different amounts.
6. Where the cliff's face cuts a block, it parts along flat facets. A smooth cut looked melted.
7. At the foot: pieces at their angle of rest, larger ones further down (SEARCH: Bithell et al. 2014 and a French Alps study: about 35 degrees, coarser downslope).
8. By the sea: a notch about a metre deep (SEARCH: critical depth 0.56 to 1.22 m at one coast), then weed, a black lichen belt, then grey and gold crusts above (SEARCH: MarLIN and EUNIS habitat pages).

Columns: 160 looked at: 48 with five sides, 101 with six, 7 with seven, 4 others (MEASURED). Published shares were not found; most sources say only that six is commonest.

## 4. Light: what covers which size

| Size of the shape | Method | Kept or per pixel |
|---|---|---|
| Large, down to half a cell | Rays from each cell through stored distances, one for each of 64 directions | Kept |
| Half a cell (12 pixels at 1600 wide) down to a pixel | One short ray a pixel. It only *corrects* the cell's sum, so it is quiet where nothing is near | Per pixel |
| Below a pixel | Closed forms: `open` for pores, with the light a pale pore throws on itself; `lost` widens the gloss and roughens the matte part | Per pixel |
| Each sun | Rays over their whole way to two opposite points of its disc, and to six more only where those two disagree | Per pixel |

Each light is counted once: a cell's rays start where the short ray ends.

**A cell** is a cube of the world 24 pixels wide (in a 1600 picture), for one of six facings. It has a fixed size in the eye, so the same ground is lit the same at any resolution. Once filled it stays: nothing depends on the screen, so nothing pops when it leaves the picture. Neighbouring levels are mixed by a random offset of half a level.

**Mistakes made on the way, kept here because each is easy to make again:**
1. *Nine numbers for light by direction are too few.* A small sunlit strip lying edge-on leaked into rock that faced away: twice the true light in the depth of a slot. An 8 x 8 map of the half sphere has no such leak.
2. *A wide cell's mean sunlight is that of its sunny side.* A ray that lands on it must find the sun for itself, and take only bounced light from the cell.
3. *A rough matte face returns less than its reflectance* (0.455 for 0.5), since part of the light meets it twice. Using 0.5 for each bounce gave 30 % too much light in a slot.
4. *A ray counts by its own height over the ground, not its texel's.* The sky is brightest at the horizon, where the difference is greatest.
5. *A second copy of the law drifts.* The shader first had a quick formula of its own: gloss twice too strong on rough rock, soft light up to 14 % too strong. It now reads the CPU's table, and a test compares the two.
6. *The outer face of a block is not a crack*, though it is a joint plane. Asking only for the nearest joint cut the soft light on every plain face to a third.
7. *A bounced ray that looks as sharply as the eye* took nearly all the time. It stands for an eighth of a radian and is now that wide.

**Against the many-ray truth** (every bounce traced, up to six meetings; MEASURED, linear light, after a 4-pixel blur that takes out the grain of both):

| Place | Mean light | Median difference | Nine in ten below | Worst 1 % above |
|---|---|---|---|---|
| Nine materials in a row, cached (CPU) | -0.2 % | 0.3 % | 2.0 % | 9.7 % |
| The same, compute passes | +0.9 % | 0.5 % | 6.4 % | 40 % (edges of the mirror and iron) |
| Sandstone wall at 20 m, cached (CPU) | +2.6 % | 2.8 % | 10.5 % | 24 % |
| The same, compute passes | +7.7 % | 6.9 % | 34.5 % | 85 % |
| Deep slot, no bumps, by eighths of the picture | 1 % to 7 % high | | | |
| Ledge over sunlit ground, by eighths | 5 % to 9 % high | | | |

**The deepest shade is too bright**: in the darkest tenth of the sandstone the truth is 0.0028, the CPU cache gives 0.0044 and the compute passes 0.0052 (MEASURED with 16 rays a cell). In sunlight all three agree within 4 %. The ledge's even 5 to 9 % is not explained. Open ground alone reads 3 % low.

## 5. The compute passes

`gpu/light.wgsl`: five steps, one bind group, seven storage buffers, default limits, no optional feature, no ray-tracing hardware. It runs here in software WebGPU, and `tests/gpu.test.ts` keeps it running. No timing from this machine means anything for a laptop's graphics card, so there is none.

| Step | Work, at most | At 3024 x 1890 (5.72 M pixels), default |
|---|---|---|
| `first` | 1 pixel in 64 names 2 cells | 89 k looks |
| `trace` | 4096 cells x 64 rays, 48 steps each, and a sun ray where one lands | 262 k rays: **0.05 a pixel** |
| `shade` | 64 texels, 6 short steps on the picture; where the gloss is sharp also 20 steps on the picture and 64 in the grids | Reflection rays only for faces with roughness under 0.55 |
| `smooth` | 4 x 9 reads | 36 reads a pixel |
| `finish` | 1 | |

**Cost against difference from the truth** (COUNTED and MEASURED at 320 x 180, cells of fixed size in the eye). Rays, steps and reads are per pixel *of that small picture*. The cell work is a fixed number a picture, so at 3024 x 1890, 99 times the pixels, its share per pixel is 99 times smaller; reads on the picture stay the same per pixel.

| Setting | Rays | Grid steps | Reads on the picture | Materials: median, nine in ten | Sandstone: median, nine in ten |
|---|---|---|---|---|---|
| reference (16,384 cells x 64 rays, 96 steps) | 18 to 27 | 276 to 418 | 10 | 0.5 %, 6.5 % | 7.2 %, 35 % |
| **default** (4096 x 64, 48 steps) | 4.7 to 6.8 | 66 to 103 | 5 | 0.5 %, 6.4 % | 6.9 %, 35 % |
| few-rays (4096 x 16) | 1.2 to 1.7 | 16 to 26 | 5 | 1.0 %, 6.6 % | 5.2 %, 28 % |
| cheap (2048 x 16, 32 steps) | 0.7 to 0.9 | 9 to 13 | 3.4 | 1.5 %, 6.8 % | 4.1 %, 22 % |
| wide-cells (48 pixels) | 2.3 to 3.6 | 30 to 50 | 5 | 0.5 %, 6.5 % | 6.9 %, 33 % |
| no short ray | 4.8 to 6.8 | 67 to 103 | 0 to 0.5 | 0.5 %, 6.3 % | 6.6 %, 37 % |

How to read it:
- **More work does not help past `default`.** What is left is not noise, so more rays cannot remove it.
- **`cheap` scoring best on the sandstone is not a win.** Fewer rays and steps lose some light, and that hides part of the excess. Two errors cancel.
- **The short ray earns little here**, in the shader and in the CPU version alike. Keep it only if closer views need it.
- **Coarse stored distances are part of the excess.** At the wall the grids step 0.4 to 0.8 m and the ledges are about 0.5 m deep. With steps 2.5 to 5 times finer, soft light in 11 shaded points fell from 2.0 to 1.35 times the truth on average. The live renderer's bricks should be no coarser than about half a cell. Why the rest remains is **not known**.

**Memory** (DERIVED). Cells: 65,536 places at 312 bytes (names 8, place and light 48, map 256) = 20 MB. COUNTED: 13,000 to 20,000 are in use for one view, whatever the resolution. Per pixel the test uses 64 bytes of plain floats, which would be 366 MB at 3024 x 1890 and is only for testing; packed as shared-exponent colour the same data is 20 bytes, 114 MB. The nested distance grids are 12.6 MB here; in the live renderer they are the bricks of the one octree.

**Reflections: the chain.** Picture, stored distances, cached light, sky. The first answer carries a *sureness* that falls to nothing near the picture's edge, behind thin things and on faces seen from behind; the next answer fills what is missing, so the change is gradual. Checked on the row of balls by drawing it with and without the picture step and comparing neighbouring pixels where the answer changes hands (`edges.py`, mean of 4 seeds, 256 pixels wide, MEASURED):

| Neighbouring pixels | Jump in brightness, whole chain | Stored answers alone |
|---|---|---|
| Soft handover | 2.16 | 2.61 |
| Hard handover (outline of a reflected thing) | 3.80 | 3.84 |

(in units of the mean reflection). So the picture step adds no edge of its own. At first it did, 5.76 against 3.44: the picture holds the sun's light as sent *to the eye*, and rough ground sends more back towards the sun, so sand in a mirror ball was 1.55 times too bright. Both answers now turn that light toward the ray by the same formula and agree to 2 to 9 % (medians). A test holds them together. Per pixel they still differ a good deal (0.5 of the mean), because the stored grid has steps of 5 cm there. Not checked: a large flat mirror, and water, which the compute passes do not draw; the CPU version draws water with true rays and has no handover.

**One sun in the passes so far.** The CPU version takes any number. The passes carry one, in `P.sun`; more need a short list there, and a sun ray for each at every place that asks `sunny`.

**What a graphics card may do differently.** Which pixel first names a cell depends on timing there, so two runs can differ by the noise of a cell. The CPU version settles that by the lowest number and gives the same picture every time.

## 6. Patents and licences: one needs a decision

No code was copied. All methods were written from their published ideas, and none of the papers' code was opened. Patents were looked for by search only; **claims were not read**, and this is not legal advice.

| Patent | Touches | State here |
|---|---|---|
| **US 12067667, Nvidia, "Using directional radiance for interactions in path tracing"** (SEARCH) | Keeping light by direction in **cells of space found by hashing** | **Close to how `cells.ts` finds its cells. Not cleared.** A way out that the architecture prefers anyway: address the cells by the ground's own pages and the octree's bricks, not by a hash. Only `nameOf`, `find` and `claim` would change. Decide before this goes into the live renderer |
| US 11810241, inventor D. Hulm; a sister patent belongs to Electronic Arts (SEARCH) | Rays only at the edges of a shadow map | Not used: there is no shadow map, and each sun ray runs its whole way |
| US 9684975 (SEARCH, title only) | Filtering visual objects | Came up beside slope-variance filtering. Not read. Only the plain rule "slope variances add" is used |

NVIDIA's SHaRC, AMD's Capsaicin and Intel's XeGTAO were seen as names in search results; their code was not opened.

## 7. Rounds

No photograph could be opened, so each round was judged against the written facts in section 8 and memory. That is weaker than the brief asked for.

| Round | Worst faults | What was done |
|---|---|---|
| 1 | Grain over everything; light leaking into the slot; streaks down the columns | Random draws that are independent; 64 directions a cell; patterns asked in space |
| 2 | Blocks like masonry; cut faces that looked melted; every joint open by the same amount | Neighbours go together; faces part along flat planes; six joints in ten are hairlines |
| 3 | Mars wall still a smooth sheet; sand on its steep faces; the coast still a height map | `sides()` for any map; sand slides off in tongues; coast as a body with notch, arch and stacks |
| 4 | Distant 40 m cliff like brickwork; carved grooves on columns; layers like stripes | Thick benches with big flat faces; softer facets; layers fainter and patchy |
| 5 | Shade on blocks far too dark and patchy; shader too bright; two laws again | An outer face is no crack; the shader reads the one table |
| 6 | Chips in the sky; soil smeared before the granite; a net of ridges on granite | Slivers removed; gentler bank; lower steps between facets |
| 7 | Slot canyon speckled, blotched and brown; a hazy wall in its gap of sky; cloud-like patches in the ice roof | Half shadow from two to eight points of the sun; soft light from four cells; more red pigment; the floor's parabola ended; the scallops shape the ice |
| 8 | Slabs still hanging on both cliffs | A block's middle found exactly, and support asked for block by block |
| 9 | Granite like cracked plaster at full size; Mars dunes a plain slate grey; grain on damp columns under cloud | Old granite breaks weather smooth (`fresh`); metre-wide ripples and settled dust in thin air; more samples for that one picture (the grain itself is not solved, see section 9) |

## 8. Sources, and what each gave

All SEARCH: read as search summaries, not in full. Formulas used from memory are marked PRIOR in the code or here.

**Light in games and film**
1. [Lumen, SIGGRAPH 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Lumen-Wright%20et%20al.pdf): solve the first bounce with its own method, take later ones from a surface cache with feedback. Taken: exactly that split.
2. [Lumen technical details, Epic](https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine?lang=en-US): the surface cache holds material and light for nearby surfaces. Taken: rays read cached light, not materials.
3. [GI-1.0, AMD, 2022](https://arxiv.org/pdf/2310.19855): 8 x 8 texels of light per probe on real surfaces; a hashed world cache behind it. Taken: the 8 x 8 map and one ray a texel. It also says why probe grids look flat near things that block light.
4. [Glossy reflections with two-level caching, SIGGRAPH Asia 2023](https://gpuopen.com/download/SA2023_RealTimeReflection.pdf) and [GI-1.1](https://gpuopen.com/learn/gi-1-1-glossy-reflection-rendering/): rough gloss reads the probes, sharp gloss sends rays. Taken: the switch at roughness 0.55.
5. [Surfel light, EA SEED 2021](https://www.ea.com/seed/news/siggraph21-global-illumination-surfels): keep light on surfaces, not in a grid of air. Taken: cells have a facing and sit on the ground.
6. [id Tech 8 light, SIGGRAPH 2025](https://www.advances.realtimerendering.com/s2025/content/SOUSA_SIGGRAPH_2025_Final.pdf): light worked out live at 60 pictures a second replaced 44 to 110 GB of baked data. Taken: that it can be done; its method was not in reach.
7. [Radiance cascades](https://arxiv.org/abs/2408.14425) and the [2D holographic form](https://arxiv.org/abs/2505.02041): near light needs fine places and few directions, far light the reverse. Taken: cells met from afar are wide. Not used whole: in three dimensions its memory is large, and only 2D results at full speed were found.
8. [Probe volumes with visibility (DDGI)](https://research.nvidia.com/publication/2019-05_dynamic-diffuse-global-illumination-ray-traced-irradiance-fields) and [its limits](https://arxiv.org/pdf/2007.14394): thin walls leak. Reason not to use a grid of probes here.
9. [SHaRC](https://github.com/NVIDIAGameWorks/Spatial-Hash-Radiance-Cache/blob/main/docs/Integration.md): fill first, then read at each hit; fixed memory. Same two steps here. See section 6.

**Small occlusion and shadow**
10. [Ground-truth ambient occlusion, Activision 2016](https://www.activision.com/cdn/research/Practical_Real_Time_Strategies_for_Accurate_Indirect_Occlusion_NEW%20VERSION_COLOR.pdf): match a traced truth; give gloss its own occlusion; light bounces inside a pale crack. Taken: `open / (1 - rho (1 - open))` for that (derived here).
11. [Horizon light with a visibility bitmask, 2023](https://arxiv.org/abs/2301.11376): two horizon angles darken thin things too much. Reason the short step here is a ray with a thickness.
12. [Bent normals and cones](https://arxiv.org/pdf/2301.11376.pdf) (as told there): one direction loses what several openings give. Reason for keeping 64.
13. [Uncharted 4 talk](https://www.advances.realtimerendering.com/other/2016/naughty_dog/NaughtyDog_TechArt_Final.pdf): micro-shadowing dims the sun by small occlusion. **Not used:** the brief forbids small occlusion on direct sun; relief is drawn or becomes roughness.
14. [Screen-space shadows, Bend Studio](https://bendstudio.com/blog/inside-bend-screen-space-shadows): short traces find detail shadow maps miss. Here the sun ray meets the real shape.

**Reflections**
15. [Stochastic screen-space reflections, 2015](https://www.slideshare.net/slideshow/stochastic-screenspace-reflections/51840375): few rays, shared by neighbours.
16. [FidelityFX SSSR](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/stochastic-screen-space-reflections/): falls back to an environment map past a roughness limit or on a miss. Taken: the chain, with two more answers between.

**The law**
17. [EON, JCGT 2025](https://arxiv.org/abs/2410.18026v3): Oren-Nayar loses energy; the lost part can be put back in closed form. The four fit numbers were confirmed by search; the rest is PRIOR and passes the furnace.
18. [Kulla and Conty 2017](https://blog.selfshadow.com/publications/s2017-shading-course/imageworks/s2017_pbs_imageworks_slides.pdf): the reciprocal lobe for lost gloss. Taken, with a table made here.
19. [Turquin 2019](https://blog.selfshadow.com/publications/turquin/ms_comp_final.pdf): simple scaling; GGX loses about 60 % at full roughness. Not used for the law: scaling by the eye's side alone is not reciprocal.
20. [Fdez-Aguera, JCGT 2019](https://www.jcgt.org/published/0008/01/03/paper.pdf): the same for tables split in two. The table is split so any reflectance fits.
21. [LEADR mapping, 2013](https://perso.liris.cnrs.fr/victor.ostromoukhov/publications/pdf/SAsia2013-LEADR.pdf) and [LEAN](https://www.csee.umbc.edu/~olano/papers/lean): keep the mean and spread of slopes. Taken: spread becomes roughness.
22. [Why wet things are darker, Lekner and Dorf 1988](https://www.wgtn.ac.nz/scps/staff/pdf/darkerwhenwet.pdf) and [Rendering of wet materials, 1999](https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf): light is caught under the film. Kept: the simple law already in `land-kinds`.

**Texturing cliffs**
23. [Triplanar displacement for terrain, Eurographics 2020](https://diglib.eg.org/items/58a7aef3-a058-4c44-9f35-813ec9a3333e/full): why plan coordinates stretch on cliffs.
24. [Biplanar mapping, Inigo Quilez](https://iquilezles.org/articles/biplanar): two reads for three. Neither is needed where a pattern is asked in space.
25. [Call of Duty terrain, 2023](https://advances.realtimerendering.com/s2023/Etienne%28ATVI%29-Large%20Scale%20Terrain%20Rendering%20with%20notes%20%28Advances%202023%29.pdf): seen, nothing on cliffs in the summary.

**Rock**
26. [Scaling of columnar joints, Goehring and Morris 2008](https://www.physics.utoronto.ca/~nonlin/preprints/GM_JGR08.pdf): band height goes with column width; slow cooling makes both larger. Taken for the level bands.
27. [Giant's Causeway, BGS](https://www.bgs.ac.uk/discovering-geology/maps-and-resources/office-geology/the-giants-causeway-and-causeway-coast/), [Smithsonian](https://www.smithsonianmag.com/smart-news/researchers-reveal-how-giants-causeway-was-formed-180968806/) and an [AGU field blog](https://blogs.agu.org/mountainbeltway/?p=17242): stacked pieces with domed and hollow ends; mostly six sides, five and seven common.
28. [Joint spacing statistics](https://personal.ems.psu.edu/~jte2/references/link120.pdf): spacing follows bed thickness.
29. [Exfoliation joints](https://www.wikipedia.org/wiki/Exfoliation_joint) and [USGS Bulletin 1109](https://pubs.usgs.gov/bul/1109/report.pdf): sheets in granite thicken with depth.
30. [Cliff and bench country, Columbia](https://www.columbia.edu/~vjd1/structure_landforms_basic.htm): strong beds make cliffs, weak ones benches.
31. [Scree, Bithell et al. 2014](https://www.repository.cam.ac.uk/bitstream/1810/247016/1/Bithell_et_al-2014-Earth_Surface_Processes_and_Landforms.pdf): coarser downslope.
32. [Cape St. Vincent, Victoria crater, NASA](https://science.nasa.gov/photojournal/details-of-layers-in-victoria-craters-cape-st-vincent/) and [USGS on its layers](https://www.usgs.gov/publications/stratigraphic-architecture-bedrock-reference-section-victoria-crater-meridiani-planum): a 12 m cliff with metre-scale sloping layers.
33. [Layers in Gale crater, HiRISE](https://www.uahirise.org/PSP_008437_1750): wind leaves sharp edges and scalloped faces.
34. [Notch depth and toppling, 2025](https://mdpi.com/2673-1924/6/3/45): how deep the sea can cut before the roof falls.
35. [Shore belts, MarLIN](https://www.marlin.ac.uk/habitats/detail/120/verrucaria_maura_on_littoral_fringe_rock) and [EUNIS](https://eunis.eea.europa.eu/habitats/2295): black lichen below, yellow and grey above, wider where waves are strong.
36. [Why glacier ice is blue, USGS](https://www.usgs.gov/faqs/why-glacier-ice-blue): red is taken over the way through. The numbers per metre are PRIOR.

## 9. What still gives the pictures away

Plainly, worst first.
1. **Cliffs look stacked.** Blocks are cut by nearly straight planes, so chalk and sandstone still have a hint of masonry. Real chalk faces are smoother and fall in large scoops.
2. **Boulders are smooth lumps.** Large ones by the granite look like putty beside the crisp wall.
3. **Broken edges are sometimes ragged or finned**: thin blades stand where the broken face steps, most easily seen on granite skylines and in small parallel grooves on the sandstone.
4. **No spans.** A block is held from below or from behind. Rock held from both ends is not known, so the sea arch lost its roof and stands as a stack.
5. **Grain in gloss.** Soft light is smoothed, reflections are not. Damp rock under a bright cloudy sky needs about ten samples a pixel, or a smoother of its own in the live renderer.
6. **The deepest shade is too bright** (section 4), about 1.6 times the truth in the darkest tenth of the sandstone wall.
7. **Plants are bumps.** Turf at the foot of the granite is a height pattern. Plants belong to another job.
8. **Mars dunes are still plain** from a distance, and look bluish because everything round them is tan.
9. **The ice cave is even in tone.** Real ones show dirt bands, meltwater channels and brighter thin places.
10. **No weather on the faces**: few water stains below ledges, no soil on them.

**Open, for whoever goes on:** the patent decision in section 6; comparison with real photographs; more than one sun and water in the compute passes; stored distances finer than half a ledge; every band (the light runs on three visible channels here, and the law takes any numbers, but infrared and heat are not shown).
