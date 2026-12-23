# Planet lava: molten ground and volcanoes

23 Dec 2026. Code: `photoreal/tools/objects/planet-lava/`. Sources: `lava-rendering-review.md` (numbers in brackets refer to its rows). Pictures: branch `cloud/planet-lava-images`.

**Labels.** READ, ABSTRACT, SECONDHAND, PRIOR, DERIVED, OURS, CODE as in `planet-surfaces.md`; MEASURED: timed here. The network allowed searches but no pages, so **nothing is READ**, and no real photograph could be laid beside ours: comparison was with captions and memory.

## 1. What decides the look

1. **Age gives temperature, temperature gives light.** `thermal.ts` solves heat flow into fresh melt with melting heat, radiation (emissivity 0.80 melt to 0.95 crust) and air (50 W/m2/K). Skin: 1356 K at 1 s, 1222 K at 10 s, 969 K at 100 s, 577 K at one hour (DERIVED). Hon's field law gives 576 K at one hour [9]; nothing was tuned to it.
2. **Visible light is a switch.** From 1 s to 100 s the light falls about 800 times (2660 to 3.4 in red, cd/m2 scale). So a seam is a thin burnt-out line with a red skirt, and its width measures how fast it opens. Cells of one crack width can never show this.
3. **A lake is plate motion.** Crust is born on both sides of a seam, carried rigidly, lost at the sinking shore [1, 4].
4. **Half the picture is not lava**: walls, ground and gas lit by it.
5. **By day melt is dark rock.** See section 4.

## 2. Methods

**Lake** (`lake.ts`). About 15 rigid plates on a 512 to 640 square grid. Each plate owns a raster of *birth times* in its own frame and a pose. Each step: the plate follows the mean drive under it (source, sink, slow eddies: OURS; speed 0.35 m/s, reports 0.03 to 1 [1, 5]); a lake cell takes the highest-ranked plate that has crust there; a cell with none is new crust, given to a neighbour with birth time now; crust that is covered or leaves the shore expires. Large plates tear along kinked lines. Spatter sites and an overturn front simply expose cells. Because poses move and rasters do not, there is no blur and no swim. Output per cell: age, plate, plate coordinates. Exact: births, losses, rigid motion. Ours: drive, tearing rule, rank.

**Crust detail** (`crust.ts`). In plate coordinates: folds parallel to the birth seam, sag, glassy sheen, two sizes of cracks opened by chance, uneven thickness as a factor on age.

**Flows** (`land.ts`). Each eruption feeds cells; a cell keeps a thickness set by yield stress over slope [16] and passes the rest downhill. Cells that carry much stay hot and keep less, so channels drain and leave levees. Later flows go round older ones. Stored: height, flow, thickness, distance from vent, direction, flux. The view adds ropes bent downstream, toes with their own ages, or rubble with hot gaps.

**Fountains** (`fountain.ts`). Up to 330,000 clots thrown at v2 = 2 g h [21], slowed by air, cooling by age and size. In the engine they belong to the point-source pass.

**Gas and ash.** Boxes of density, marched. Gas: bent plumes times rising noise. Ash (`scene-ash.ts`): 1150 rising puffs in closed form, radius growing 0.16 per metre risen, eaten into billows by four sizes of cell noise that ride with the column. Light in the gas: lava patches, sun and sky through the density, stored on a grid two or three times coarser. Light scattered more than once is a formula of ours: the larger of exp(-t) and 0.6 exp(-t/4).

**Lava as a lamp** (`trace.ts`). A lake or flow becomes 70 to 130 patches with centre, area and mean light. Ground sums all of them and tests two or three for shadow. One bounce only.

**Whole worlds** (`scene-globe.ts`). Io: plains, frost, 420 vents, 115 mountains, two kinds of plume and ring [27]; hot walls round some floors [25]. Magma world: local balance under a star 48 degrees wide, sub-star point 2850 K. Young planet: melt at 1400 to 2400 K, drifting crust, one hot face, a glowing disc; theoretical. Swirls on both molten worlds are warped noise, **not** a flow solve.

**Camera** (`develop.ts`). Linear BT.2020 light in cd/m2; 6 % of it spread by a wide lens profile; one exposure per picture; film curve in which each layer sees 3.5 % of the others, which takes strong orange through yellow to white. Only `io-infrared` uses a log-like stretch, and it is a data view.

## 3. What we must build

| Piece | In our code (CODE) | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Skin temperature and light by age | `thermal.ts` `cool`, `glowTable`; `planet-surfaces/heat.ts` `crustT` now uses it | WGSL table | melt type, air | 181 + 700 entries, under 10 kB | 2 reads a pixel | all | record | one table / one per composition |
| Lake map | `lake.ts` `solveLake` | run in the worker; hand over key moments | seed, size, speed, vigour | 640 squared x 4 values x 4 B = 6.6 MB a moment; 16-bit: 3.3 MB | CPU 20 to 28 s for 420 s of lake at 640 squared, one core (MEASURED) | under 50 km | heat | one still map / two moments with poses, so motion between them is exact |
| Crust detail | `crust.ts` `heatAt`, `relief` | WGSL | plate frame, seed | none | about 35 noise reads a pixel close, 8 far | under 1 km | lake map | half the octaves / as here |
| Flow map | `land.ts` `erupt` | use the planet-land height as base | record, seed | 640 squared x 7 x 4 B = 11 MB; 16-bit: 5.7 MB | CPU 2 to 10 s an eruption (MEASURED) | under 100 km | planet-land | id and height only / all fields |
| Ropes, rubble, toes | `scene-land.ts` | WGSL; page bake instead of per-step | flow id, direction | in the height pages | 40 to 60 noise reads a texel, once per page | under 300 m | flow map, pages | two scales / four |
| Lava patches as lights | `trace.ts` `irradiance`; `flowLights`, `lakeLights` | shared light list with stars | maps | 40 B x 128 = 5 kB | 128 x 12 operations a lit pixel; 2 short marches | under 20 km | - | 16 patches, no shadow / 128, shadows reused from last frame |
| Lit gas | `volume`, `lightSlab` | attach to the octree as a volume record | vents, wind, supply | 70 x 70 x 55 light grid x 5 x 2 B = 2.7 MB; density from noise | 60 to 120 steps a ray here; half resolution in the engine | to 100 km | planet-wind, march | haze sphere with glow / light grid renewed over 8 frames |
| Ash column | `scene-ash.ts` `puffs`, `fill` | bake to bricks in the background | mass rate, wind | 256 cubed x 1 B = 17 MB | CPU about 2 s x 4 cores for 4.5 M cells (MEASURED) | to orbit | wind | 64 puffs / 1150 with renewal by age |
| Fountains | `fountain.ts` | join the point-source pass with streaks | height, supply | 0; closed form | 1 vertex a clot | under 5 km | star raster | 5000 / 100,000 |
| Lightning | `stroke` in `scene-ash.ts` | same pass; one light | seed, time | none | 250 segments | to orbit | - | - |
| Io, magma world maps | `scene-globe.ts` `bake` | cube faces and pages in place of one flat map | record | 4096 x 2048 x 6 x 2 B = 100 MB as is; as pages, only what is seen | CPU 20 to 40 s on one core (MEASURED 4 to 9 s on four) | globe | record | 1024 wide, 0.1 s / pages |
| Glare and film curve | `develop.ts` | the shared tool of `cloud/glow` | - | - | 1 FFT, or a blur chain | all | glow | chain / FFT |

Nothing here needs a second tree or renderer. Lava is a `SOLID` surface with emission, gas is a volume, clots are points.

**Build order.** 1 heat tables. 2 lava patches in the ground light list. 3 lake map in the worker with crust detail. 4 gas lit by patches in the march. 5 flow maps on planet-land. 6 clots in the point pass. 7 ash bricks. 8 whole-world maps as pages. 9 page renderer for lava in `planet-surfaces` switched from its cell pattern to the lake map.

**Twenty planets near.** Keep one 1024-wide globe map each (about 6 MB); lake and flow maps only within reach, at most four lakes and two flow fields (under 40 MB).

**Same on every machine.** Fixed steps, integer hashes, one thread per map. `Math.sin`, `exp` and `log` may differ in the last bit between engines; plate ownership could then differ in single cells. Before freezing, replace them in `lake.ts` by our own polynomials.

## 4. Results

- **Magma world by eye.** At the shore (about 1440 K) reflected starlight is some 40 times brighter than the melt's own glow (DERIVED: albedo 0.05). Molten and lit, it still looks like dark rock; only the hottest middle glows on a par with what it reflects. This agrees with the note in `planet-surfaces.md`.
- **Overturn.** When a front crosses the lake, wall and gas light rise strongly for about a minute, then fade as skin forms. Seen in the clip; it follows from the cooling law.
- **Lake zigzags** appear without being drawn: accretion that changes side makes them.
- `planet-surfaces` lava: seams now vary in width and have young crust beside them. It is still a cell pattern and still has no lit ground. The lake here replaces it at build step 9.

**Pass by pass** (small sheets in `rounds/`): 1 first lake: ripple from time steps, smooth smoke. 2 first land: fountains like a comb, camera inside the melt. 3 worlds and ash: over-exposed, infrared clamped at 300 K. 4 uneven curtain, lightning, hot disc, stars. 5 plumes on Io's limb, dusk sheen on the crust. 6 ropes and toes, fresh over old flows. 7 first full-size set: jets stood apart, mountain tinted green by haze. 8 continuous curtain of fire, haze lit by the mean sky, warmer and cooler ground on Io in infrared, skylight. 9 rubble front whose gaps run up the face, softer map joins.

**Cost of the pictures** (MEASURED, 1600 px, 4 rays a pixel, 4 threads, often sharing the machine): worlds 20 to 35 s, lake 60 to 130 s, ash 130 s, land 340 to 440 s. Land is slow because every step of a ray evaluates all the fine relief; with baked height pages that cost is paid once per texel.

## 5. Weakest points

1. No source page or photograph could be opened.
2. The lake's drive and tearing are rules of ours; speeds and plate counts are in the observed range, but plate-size statistics were not compared.
3. One bounce of light, and a formula for the rest.
4. Rubble is a height field: no overhangs, so blocks still look drawn out on steep fronts.
5. Heat shimmer is only a fixed ripple near the horizon in the fissure view. The skylight is a shaft; the tube beyond it does not exist.
6. Magma-ocean swirls are noise.
7. The tube, vog layer and fallen ash on the ground need a pass of their own; salts are only a pale stain.
8. Next pass: laid beside real photographs, first check seam brightness against crust, then wall texture on the far side of the pit (stretched), then the fume's softness over the fissure.
9. All times are for this CPU reference. Nothing has run on a GPU.

## Downloads to ask for

Kilauea thermal image sequences (USGS); Fagradalsfjall and Fissure 8 height models; Galileo and Juno maps of Io (USGS, about 1 km); Biren et al. emissivity tables.
