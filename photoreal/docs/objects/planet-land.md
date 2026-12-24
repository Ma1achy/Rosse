# Planet land: carved ground, stones, craters, coasts

23 Dec 2026. Code: `photoreal/tools/objects/planet-land/`, built into `photoreal/tools/objects/planet-surfaces/`. Pictures: branch `cloud/planet-land-images`. Read `planet-surfaces.md` first: the choice of a marched height field, the pages and the light law stand as written there.

**Labels.** READ: full text opened. ABSTRACT: search text attributed to the paper or its record. SECONDHAND: another source quotes it. DERIVED: our arithmetic or a measurement of our own code. PRIOR: from memory. OURS: a choice of our own. **Every outside site refused this session, so nothing is READ.** PRIOR and SECONDHAND numbers need one look at the paper before they are frozen.

## 1. In short

- Land is now made by a model, not by noise: uplift from plates, rivers that cut, sediment that settles, soil that creeps, slopes that fail, ice that carves, sea that drowned the valleys. It runs on the CPU, once, into maps.
- Maps are nested: a globe (26 km cells), then squares of 512 x 512 cells at about 3.1 km, 390 m, 49 m and 6 m. Each starts from the coarser ground, receives its rivers, and runs the same law. So a river seen from orbit is the river you stand beside.
- Below 6 m the detail is closed functions that follow the maps: gullies down the mapped slope, ledges of the same beds, dunes along the mapped wind, stones by measured counts.
- A river leaves where the coarser map says it does, and the broad height is held to the coarser map. Without those two rules neighbouring maps disagreed by most of a kilometre (section 6).

## 2. How others draw ground

| Source | What makes it look good | Method and cost | What is wrong or missing | What we take |
|---|---|---|---|---|
| Braun and Willett 2013, FastScape (ABSTRACT) | true river trees and slopes | stream power, implicit, O(n) per step | accuracy of the passing state depends on the step | the solver order |
| Yuan et al. 2019 (ABSTRACT) | plains and fans in front of ranges | adds deposition, still O(n), stable at large steps | iterates for the sediment flux | the term; we use its balance value, no iteration |
| Guerit et al. 2019 (ABSTRACT) | same | G about 0 cuts rock, above 0.4 behaves as transport limited | - | G = 0.4 globe, 0.6 maps |
| Cordonnier et al. 2016 (ABSTRACT) | ranges from an uplift map | stream graph, then landform kernels | kernels repeat; no beds | uplift as the control |
| Cordonnier et al. 2018 (ABSTRACT) | folded layers | layers bent with the uplift | interactive tool, not a planet | beds as a column |
| Schott et al. 2023 (ABSTRACT) | interactive carving | stream power on the GPU with approximate drainage area | area lags while it converges | a GPU route if maps are ever wanted there |
| Tzathas et al. 2024 (ABSTRACT) | no time stepping | closed solutions along rivers, multigrid | still iterates the tree | coarse-to-fine inside a map |
| Cordonnier et al. 2023, glaciers (ABSTRACT) | U-shaped and hanging valleys, lakes | learned high-order ice flow, own time scale for ice | says the shallow-ice law cannot make U shapes | the aim; our ice is a far cheaper envelope |
| Paris et al. 2023, meanders (ABSTRACT) | bends, cut-off lakes | vector channels moved by curvature, interactive | network given by the user | the same law on our rivers |
| Peytavie et al. 2019, riverscapes (ABSTRACT) | beds fitted to river type | carves channels, blends flow pieces for water | water is animation, not transport | channel depth by width |
| Paris et al. 2019, deserts (ABSTRACT) | barchans, long dunes, dunes held by plants | sand transport under a changing wind | patch sized | dune types by wind; ours are closed forms |
| Grenier et al. 2024 (ABSTRACT) | erosion patterns that follow the ground, real time | phasor noise turned to the slope, cascaded on the GPU | patterns do not join into rivers | gullies below the maps |
| Johansen 2026, erosion filter (ABSTRACT) | branching gullies at almost no cost | stripes along the slope, then again on the new slope | folds at crests; neighbours do not join | the second octave uses the slope of the first |
| Cortial et al. 2019, 2020 (ABSTRACT) | whole planets from plates, amplified on the GPU | rules for plates, controlled subdivision | rivers are templates | plates drive uplift |
| Galin et al. 2019, review (ABSTRACT) | - | compares procedural, simulated and example-based ground by variety, realism, scale and speed | - | choice in section 3 |
| Benyoub and Dupuy 2024 (ABSTRACT; time SECONDHAND) | planet-wide triangles | bisector tree updated in under 0.2 ms on console-class hardware | second hierarchy | ray start only, if marching is too slow |
| Karis 2021, Nanite (ABSTRACT) | film-density stones | clusters picked by pixel error | baked meshes; displacement cannot change topology | stones as solids near, statistics far |
| Losasso and Hoppe 2004 (SECONDHAND) | no pops | nested grids round the viewer | height only | blend between two levels |

**What gives procedural land away** (PRIOR, and what the old pictures here showed): one size of bump everywhere; valleys that do not join or run uphill; no valley floors; ridges that ignore the rivers; snow by height alone; beaches of one width; rocks that are domes standing on the ground; craters with drawn outlines, smooth walls and bare floors; a sea of lava with a cut edge.

## 3. Ways to carry rivers down to fine detail

| Way | Rivers join | Cost | Verdict |
|---|---|---|---|
| Noise turned to the slope | no | about 1 k operations a sample | only below the maps |
| Links between random points (the old way here) | in plan, not in height | lists per page | rivers could climb; hills did not know them. Dropped |
| One simulation of the whole planet at 6 m | yes | 1.4e13 cells | impossible |
| **Nested simulation, coarse rivers handed to fine maps** | yes | about 5 s of one core per map (section 7) | **chosen** |

## 4. The model

| Piece | Rule | Basis |
|---|---|---|
| Rivers | dh/dt = U + G Um - K A^0.45 S, implicit up the tree; Um is the mean uplift upstream, the sediment load at balance | Braun and Willett 2013; Yuan et al. 2019 (ABSTRACT); 0.45 usual, median of many ranges 0.425 (Gailleton et al. 2021, ABSTRACT) |
| Units | K = 1 for ordinary rock, so U *is* the steepness index the rivers reach. 9-23 m^0.9 on platforms, up to about 230 in belts | OURS; real belts run to a few hundred (PRIOR) |
| Order, basins, lakes | one flood from the outlets gives order, receivers and filled level | priority flood, Barnes et al. 2014 (PRIOR) |
| Channel heads | below 0.25 L^2 water does not cut, L = (kappa/K)^(1/1.9) is where creep wins | DERIVED from the equation |
| Creep | kappa/K = 15000 in warm wet ground (slopes about 150 m long), 2400 dry, 600 frozen | OURS |
| Failing slopes | 0.72 soil to 1.05 bare rock, easing a little where water gathers | 30-40 degrees SECONDHAND; the easing OURS |
| Crust | uplift dies toward 8.2 km x 9.81/g | relief ceilings, `planet-surfaces.md` |
| Beds | a column of 3 km per region, layers 14-170 m, four rock types; folded with the belt, 22 km thrust sheets | OURS. Softness goes as hardness^-2, so hard beds stand as ledges on both sides of a cut |
| Ice age | snow line at -5.5 C yearly mean, 7 K colder in the past; ice gathered down the tree, melting over its own width; ground cut to the lower envelope of parabolas about each ice stream; present ice laid on top as the matching upper envelope | width 1.25 Q^0.4 and thickness 4 Q^0.25 (Q in m3 a year) OURS, set by one Alpine glacier (PRIOR). Not an ice-flow solution |
| Rivers in plan | width 4 sqrt(Q in m3/s) (PRIOR; exponent 0.5 over 13 decades ABSTRACT); bends grow by curvature felt downstream (Howard and Knutson 1984, form PRIOR); bends touch and cut off | wavelength near 10 widths ABSTRACT |
| Floodplain | everything the channel has crossed is laid level just above the water; ground beside it is cut back | OURS |
| Deltas | 0.6 % of the drainage area, spread over the shallowest sea first, channels along cheapest paths from the apex | real deltas 0.4-0.9 % (PRIOR, four rivers); best predictors are discharge, load and room offshore (Syvitski and Saito 2007, ABSTRACT) |
| Coast | rivers cut to a sea 35 m lower, then the sea rises: bays and islands follow the valleys | 120 m on Earth, mostly silted since (PRIOR) |
| Shelf | 2 % for 500 m, then 0.35 % | OURS |
| Stones | area covered by stones wider than D: k exp(-(1.79 + 0.152/k) D) | Golombek and Rapp 1997 (ABSTRACT) |
| Stone shape | 11-14 facets joined softly, worn, pitted; long : wide : tall about 1 : 0.62-0.92 : 0.4-0.9; about a third buried; soil banked against them | OURS; no measured height ratio could be opened |
| Craters | wall in 4 broken terraces, bites in the rim, peak cluster that opens into a ring above 130-230 km (lunar), hummocks on part of the floor, ridged blanket, outer ring above 300-500 km | ring half the rim width near 300 km: D_ring = 0.14 D^1.21 (Baker et al. 2011, ABSTRACT) |
| Ejecta | rim height x r^-3 | mean exponent 2.8 +- 0.1 over 73 craters (2024 study, ABSTRACT) |
| Secondaries | chains and clusters 2 to 6 radii out, up to 4 % of the parent, 0.6 of normal depth | PRIOR |
| Lunar plains | lava stands at one level: fills what is lower, buries older craters, younger ones land on top | OURS |
| Ice moon | nine families of long double ridges, each cutting the earlier; plates in rubble | ridges to 300 m high with 1.5 km between crests; rafts over 2 km, 100 m proud, peaks to 250 m (NASA captions and Open University text, ABSTRACT) |

**Same planet, same maps, everywhere.** The solver uses only + - x / and square root, which IEEE arithmetic fixes, with our own powers (`det.ts`); step counts are fixed; ties in the flood break by cell number; no result depends on which worker ran first. What remains: the plate and climate inputs still call the engine's `exp`, `acos` and `sin`. They must move to `det.ts` before two machines can be promised equal rivers.
