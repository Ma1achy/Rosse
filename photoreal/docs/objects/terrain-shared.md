# Shared ground: one material for every landform

23 Dec 2026. Job `terrain-shared`. Code: `photoreal/tools/objects/terrain/`. Pictures, before and after: branch `cloud/terrain-shared-images`. It cures the faults that `landforms-dry`, `landforms-water` and `landforms-fire` had in common, once, in code all three use. This branch also joins those three branches.

**What to know first**

- Cliffs, ice fronts, hoodoos and trees are now solids asked in space. Nothing on a wall is painted from above any more, so nothing can be drawn out down it.
- The long streaks to the horizon were not a level-of-detail fault. Past its edge a map was read by holding its last row (clamping), and that one row was drawn out for kilometres. Maps now go on past their edge by a bent fold.
- One exposure rule serves all three renderers and every daylight view. The per-view exposure numbers are gone or unused.
- **No photograph and no full paper could be opened.** The network rules let this session search, not fetch. Judgement was against search summaries and memory of photographs. The brief's side-by-side comparison with real pictures is still owed.
- Nothing here has run on a graphics card. All costs are counts, or seconds on a shared 4-core machine.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. OURS: our own choice. DERIVED: computed or tested here.

## 1. The seven faults

| Fault | Cause found | Cure | File |
|---|---|---|---|
| Stripes down cliffs | detail was a function of (x, y); on a wall one pixel step in (x, y) is tens of metres of height | beds, joints and grain are functions of (x, y, z) in bed coordinates; the ray tests the solid where it is | `face.ts` |
| Blotches and fur on flat ground | covers cut out of noise at a threshold; no stones, plants or cracks below a metre | stones in ten fixed size classes, washes, mud plates, shrubs and tufts; plants thin out as a density | `floor.ts` |
| Parallel streaks to the horizon | clamped map edge (folds, slides, ice front, travertine) | map folded back inside an allowed band, the fold wandering | `edge.ts` |
| One size, one spacing | steps, blocks and clearings drawn on an even grid | see section 3 | `forest.ts`, `terraces.ts`, `icefront.ts` |
| Lollipop trees, stubble, pixel-step edges | one dome per cell in a height map; far cover a yes or no | three crown forms as solids; stands lose trees one by one; far canopy with its own patches | `forest.ts` |
| Whites blown out, views exposed by hand | three cameras, one of them metering the picture's own brightest part | one light-meter rule and one film curve | `exposure.ts` |
| Hoodoo feet in the air; hard box edges | pillar foot set at the height of its centre; map edge | foot spreads over the slope that is really there and goes into it; edges as above | `towers.ts`, `edge.ts` |

## 2. How each piece works

**Faces** (`Rock`, `faceOut`, `solidGap`, `faceNormal`, `faceTone`).
1. Height in the pile of beds is taken along the dip with a gentle waviness.
2. Beds come in four sizes, each about 0.3 of the last, with thicknesses that vary three to one. A bed's hardness decides whether it stands out.
3. Each hard bed is cut by two sets of upright joints. Spacing goes with bed thickness (SEARCH: joint spacing is about proportional to bed thickness, and levels off in beds over about a metre). About half the joints are shut and packets of beds share theirs, so blocks have many widths. An even net looked like brickwork (round 0).
4. Blocks stand in and out, some are missing. That makes ledges.
5. The clearance of a ray is the plain clearance less the face's offset times the slope. So ledges and small overhangs are true shapes with true shadows, for one extra read close to a wall.
6. The normal is the solid's own gradient in space.
7. Run-off streaks start at lips, only where the ground above gathers water. 14 % of a wall is streaked at the desert setting (DERIVED, test).

Ice uses the same function with thick beds, few partings, no streaks.

**Open ground** (`Floor`, `floorAt`). Stones lie in ten size classes from 3.2 m to 4 mm on fixed lattices, so a change of stone size never moves a stone. Washes carry sand and clean gravel; shrubs stand at their margins. Whatever is finer than a pixel is returned as its mean share and mean shade, so the far colour is the near average: stones 0.44 near against 0.45 far, shrubs 0.09 against 0.10, grass 0.05 against 0.06 (DERIVED, test).

**Trees** (`Wood`, `stand`, `treeGap`, `canopy`). Spired conifers with drooping tiers, broad crowns of six rounded masses on a stem, low scrub in gaps. Seen from straight above they cover 0.35 for a wanted 0.30 and 0.70 for 0.80 (DERIVED, test). `stand` thins by slope and by patches of many sizes. When a tree cell is under two pixels, the canopy takes over: a share of pixels, patches of other kinds, no single trees. This is a stand-in until `planet-plants` exists; that branch was not on origin.

**Past the edge** (`Band`, `past`). Each owner says how much of the map may be repeated past each side. For the ice front only ice repeats inland and only sea to seaward.

**Exposure** (`whiteCard`, `curve`, `print`). The light that falls is metered, never the picture. A low sun is metered on a card tilted half-way to it. The curve is straight through the middle with a soft shoulder. Level ground under a mid-height sun prints at: basalt 0.29, grass 0.46, sand 0.74, snow 0.93 of full white (DERIVED, test). Night, eruption and under-water views keep their own setting.

## 3. Variety by process

| Thing | Rule | Source |
|---|---|---|
| Travertine steps | step heights spread on a log scale 0.3 to 3.2 m; pool length is step over slope; rims bulge downhill in lobes; tall faces carry small basins; one pool in six is dry | OURS. Pond areas at Mammoth are close to a power law (SEARCH, Goldenfeld, Chan, Veysey), which our spread does not match exactly |
| Ice blocks | crevasses 11 m apart at the front, 27 m inland; 42 % stop short, so blocks merge | OURS; measured spacing 30 to 96 m on slower ice (`landforms-water`) |
| Clearings | six sizes from 640 m down, none favoured | gap sizes follow power laws (SEARCH, Kellner and Asner; boreal and Amazon lidar studies) |
| Yardangs | separate streamlined bodies, blunt head, long tail, 2.4 to 4.6 times as long as wide | SEARCH in `landforms-dry` |

## 4. Albedo check

Reflectance at 0.55 micron as now used. Published numbers came only from search summaries.

| Surface | Used | Known range | Label |
|---|---|---|---|
| Fresh snow | 0.86 | about 0.9 for fresh dry snow | SEARCH |
| Bare glacier ice | 0.45 to 0.55 | 0.1 to 0.6; about 0.5 for old wet snow | SEARCH |
| Salt crust | 0.65 (was drawn as snow, 0.97) | about 0.7 dry | PRIOR; the Uyuni papers were found but not opened |
| Travertine | 0.61 (was 0.72 to 0.74) | 0.5 to 0.7 | PRIOR |
| Desert sand | 0.27 | 0.25 to 0.45 | PRIOR |
| Basalt | 0.06 | 0.05 to 0.10 | PRIOR |

## 5. How others do it, and what we take

All SEARCH. The brief asks for full reading; that was **not possible**.

| Source | Method | Cost reported | We take |
|---|---|---|---|
| Weiss, Bayer, Westermann 2020, triplanar displacement | three projections blended, with real displacement on steep parts | not in summary | displace walls sideways; we skip the three projections by using solid patterns |
| Paris and others 2020, rocky scenery with implicit blocks | fractures cut the bed rock into blocks, repeated over the steep parts of a terrain | not in summary | the same idea in closed form, with no stored blocks |
| Paris and others 2019, implicit 3D features | strata and overhangs as implicit shapes on a height field | not in summary | clearance from height, less a solid offset |
| Peytavie and others 2009, Arches | layers of material, rock piles | - | stones as separate classes |
| Heitz and Neyret 2018; Burley 2019; Mikkelsen 2022, hex-tiling | random patches of one texture, blended without losing contrast | three texture reads | not needed for seeded patterns; **the right choice if the live renderer bakes them into tiles** |
| Quilez, band-limiting | drop waves finer than the pixel | - | same, but we return the mean of what is dropped |
| Johansen, erosion filter | stripes along the slope add gullies and a ridge map to any height | - | not taken yet: best next step for bare mountain slopes |
| World Machine, Gaea, Houdini | flow, wear and deposit masks choose the material | - | washes and slope choose; the river solver's own flow map is still unused here |
| Andersson 2007, Frostbite | material by slope and height in the shader | - | the older way; it is what gave the stripes |

## 6. Rounds

| Round | Three worst faults then | What was done |
|---|---|---|
| 0, drafts | blocks like brickwork; walls too slow; shrubs on bare limestone | joints shut and shared between beds; the solid is tested at the ray, not searched per column |
| 1 | a line where stones begin; near forest thinner than far; black shrubs | smoother fade, near and far shares made equal and tested; larger crowns |
| 2 | washes like car ruts; rock floating over a crest; torn water on the pools (my own change, taken back) | shallower washes; blocks break back more than they stand out; new pool shores |
| 3 | flakes on the scree and walls of shrubs; dark line on sharp crests; spots on plateaus | one cause for the first: the bend that hides the cells was so strong that it folded them. Gentler bend, with a test. Slopes by central difference |
| 4, final | tufts in rows; shrubs growing on Mars (found by drawing 77 pictures small) | clumps of every size; `barren` worlds, with a test |

## 7. Cost

Old and new code run one after the other on the same otherwise idle machine, all 23 views at 480 px wide, one sample a pixel, 4 threads.

| | Old | New | Ratio |
|---|---|---|---|
| All 23 views, s | 185 | 304 | 1.6 |
| Median view | | | 1.2 |
| `cliffs-canyon`, `terraces-low`, `badlands-low`, `joined-desert` | 31 | 32 | 1.0 |
| `cliffs-buttes` | 5.4 | 8.7 | 1.6 |
| `folds-air` | 6.2 | 11.9 | 1.9 |
| `calving-low` | 3.6 | 11.0 | 3.1 |
| `hoodoos` | 10.1 | 30.8 | 3.0 |
| `travertine-low` | 4.4 | 16.5 | 3.7 |

`yardangs-ground` rose 2.6 times, but its camera moved, so that one is not a fair pair. Ice and travertine cost most because past the map's edge the height pyramid is read in nine places, not one, and steps there are short. A 1600 px picture at 4 samples took 2 to 30 minutes.

Work of one call, counted (noise reads / hashes), for a pixel of 2 cm, 30 cm and 3 m on the ground:

| Call | When | 2 cm | 30 cm | 3 m |
|---|---|---|---|---|
| `faceOut` | each ray step within a few metres of a wall | 9 / 66 | 5 / 38 | 2 / 0 |
| `faceNormal` | once a wall hit | 38 / 265 | 22 / 154 | 8 / 0 |
| `faceTone` | once a wall hit | 7 / 17 | 7 / 8 | 7 / 4 |
| `floorAt` | each step within 2 m of open ground, and at the hit | 26 / 24 | 12 / 4 | 8 / 0 |
| `treeGap` | each step below the tree tops | 1 / 13 | - | canopy: 3 / 1 |

Biggest item: `faceNormal`, four full reads of the solid. An analytic gradient would bring it near one. For 60 frames a second none of this should run per pixel: faces and floors belong in baked surface pages, read once, with the solid test kept for walls within some tens of metres.

**Memory:** none. Every pattern is seeded; nothing is stored.

**Settings:** only the reference setting exists. Default and cheap are not built, so the brief's side-by-side of full and cheap is **not done**.

## 8. What still gives it away

1. **Shrubs up close** are height-map domes with ribbed sides (`cinder-ground`, `strato-ground`). They should be solids like the trees.
2. **Tufts** are small cones, not blades.
3. **Mountain slopes at middle distance** are smooth and bare (`joined-valley`, `terraces-low`): no gullies or scree tongues.
4. **Large flutes in the caldera and fjord walls** are in the solved maps, so this material cannot remove them.
5. **Travertine:** some small basins still have straight, stepped edges where a dry pool meets a full one. The terraces come from level sets, not a growth run.
6. **Hoodoos** share one bottle-like outline.
7. **Ice front:** towers still read as upright columns from low down; no fresh blue scars.
8. **Far walls of the canyon** show pale upright bands, from the slow bends of the cliff line.
9. **The mirrored country past a map's edge** can be recognised from high up if one looks for it.
10. **Trees** are shaped but have no leaves or branches, and no wind.
11. **The canyon plateau** (`incised-rim`) lost its spots but is now rather plain; its shrubs are below a pixel from there. Solved maps are cached by name, so a changed recipe needs `--fresh`: that hid this fault for three rounds.
12. Scree begins at a visible line on the near canyon slope.
13. **The fire renderer still mixes colours by hand** in red, green and blue; the other two start from spectra.

Checked at small size only, not judged at 1600 px: the other 54 landform views. A few there want attention: `canyon-rim` has a large smooth boulder-like knob, and airless ice worlds print very contrasty.

## 9. What we must build

| Piece | Exists | Missing | Cost | Needed at | Cheapest; better |
|---|---|---|---|---|---|
| Faces in the page baker | `face.ts` | WGSL; analytic gradient | table above, once a texel | under 5 km | baked colour and normal; solid test near |
| Solid test in the march | `solidGap` | hook in the live march next to stones | one `faceOut` a step, near walls only | under about 100 m | none; ledges with shadows |
| Open ground | `floor.ts` | WGSL; tie washes to the river solver's flow map | table above, once a texel | under 200 m | baked page; stones as solids near |
| Trees | `forest.ts` | hand over to `planet-plants` | 13 hashes a step under the tree tops | under 2 km | canopy page; crowns as solids |
| Map edge | `edge.ts` | not needed where maps tile the planet | 2 noise reads | past an edge | - |
| Exposure | `exposure.ts` | join with `cloud/glow` | closed form | all | - |

Build order: exposure, faces in the baker, open ground in the baker, solid test, trees.

**Next pass:** shrubs as solids; an erosion filter along the slope for bare mountains; analytic gradient; travertine from the grown solver in `landforms-fire`; default and cheap settings; photographs beside each view.

**Downloads to ask for:** network access to en.wikipedia.org, upload.wikimedia.org, iquilezles.org, blog.runevision.com, jcgt.org, hal.science and images-assets.nasa.gov.

## Sources read as search summaries

[Triplanar displacement, Weiss and others 2020](https://diglib.eg.org/handle/10.2312/egs20201016), [Rocky scenery with implicit blocks, Paris and others 2020](https://hal.archives-ouvertes.fr/hal-02926218), [Implicit 3D features, Paris and others 2019](https://hal.archives-ouvertes.fr/hal-02273097), [Arches, Peytavie and others 2009](https://diglib.eg.org/handle/10.2312/CGF.v28i2pp457-467), [Practical real-time hex-tiling, Mikkelsen 2022](https://jcgt.org/published/0011/03/05/paper.pdf), [Histogram-preserving blending, Burley 2019](https://www.jcgt.org/published/0008/04/02/paper.pdf), [Band-limiting, Quilez](https://iquilezles.org/articles/bandlimiting/), [Erosion filter, Johansen](https://blog.runevision.com/2026/03/), [World Machine erosion](https://help.world-machine.com/topic/device-erosion/), [Frostbite terrain, Andersson 2007](https://www.advances.realtimerendering.com/s2007/Andersson-TerrainRendering(Siggraph07)-CourseNotes.pdf), [Joint spacing and bed thickness](https://pure.psu.edu/en/publications/factors-controlling-joint-spacing-in-interbedded-sedimentary-rock/), [Terrace landscapes at hot springs](https://www.nature.com/articles/nphys911.pdf), [Canopy gaps](https://www.nature.com/articles/s41598-020-62878-z.pdf), [Glacier albedo](https://tc.copernicus.org/articles/14/3249/2020/tc-14-3249-2020.pdf), [Salar de Uyuni](https://misr.jpl.nasa.gov/media/documents/bills2007.pdf).
