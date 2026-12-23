# Landforms: the shared interface

For `landforms-water`, `landforms-fire` and `landforms-dry`. Written by `landforms-water` (first to push), 23 Dec 2026. Follow it, or change it here and say so in your commit.

## A landform is a process on a region

`region.ts` holds a **Region**: a square of ground, n x n cells of dx metres (n a power of two), x east and y north, cell (i, j) centred at ((i+.5)dx, (j+.5)dx). Its planes are the ones `planet-land` keeps in `Map2`, plus what drawing needs:

| Plane | Meaning | `Map2` |
|---|---|---|
| `rock` | height of firm rock, m | `h` minus the two below |
| `soil` | loose cover, m | `soil` |
| `ice` | ice, m | `ice` |
| `water` | height of the liquid's surface, `DRY` where none | `water` |
| `A`, `vx`, `vy`, `silt` | upstream area, current in m/s, suspended load 0..1 | `A` |
| `cover[name]` | share 0..1 of each ground cover, drawn in the order of `COVERS` | new |
| `beds`, `dip` | rock column with hardness and colour, so cuts meet the same beds | `beds.ts` |
| `vol` | signed distance grid for arches, caves and overhangs, positive in rock | new |

A process is `f(region, inputs)`. It reads the planes, changes them, and leaves the rest alone, so processes run in order of age and a younger one cuts an older one. Its inputs come from the body's record and the maps; its **cause rule** (where, how big, how many) stands at the top of its file. Nothing is stamped: no process may place a finished shape.

1. Same record and seed give the same region: seeded `Rand` and `n2`, fixed step counts, no thread-order effects.
2. Gravity `g`, radius `R` and the liquid belong to the region, not to the process. Say what changes on other worlds.
3. Water surfaces: call `spread(region)` last, so a shore is the crossing of two smooth surfaces, not a cell edge.
4. Time each stage with `timed(region, name, f)`: one-core CPU seconds go in the report.

## Drawing

`draw.ts scene[:view]` draws any scene listed in `scenes.ts`; add `...FIRE` or `...DRY` there. `view.ts` is a reference ray march over the region: height pyramid, liquid with reflection, silt and foam, sun, sky, bounce, haze from `planet-surfaces/air.ts`, spectra from its `materials.ts`, and seeded detail (stones, crowns, small relief) that agrees with the covers. Trees are a stand-in until `planet-plants`. New covers: add a name to `COVERS` and a line in `earthLook`. The live renderer will not use this file; it reads the planes as pages.

`outside`: what lies past the region. `mirror` repeats it mirrored, `edge` holds the last cell. Keep cameras inside.

To join a planet: sample `planet-land`'s `ground()` into a region, run the processes, blend the changed planes back over the outer 10 % of the square.
