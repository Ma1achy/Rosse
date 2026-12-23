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

**Open ground** (`Floor`, `floorAt`). Stones lie in ten size classes from 3.2 m to 4 mm on fixed lattices, so a change of stone size never moves a stone. Washes carry sand and clean gravel; shrubs stand at their margins. Whatever is finer than a pixel is returned as its mean share and mean shade, so the far colour is the near average: stones 0.45 near against 0.49 far, shrubs 0.10 against 0.11, grass 0.05 against 0.06 (DERIVED, test).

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
