# Planet land

Land made by a model: uplift, rivers, soil, ice, sea level. Design, sources, costs, results and faults: `photoreal/docs/objects/planet-land.md`. Pictures: branch `cloud/planet-land-images`. Drawn through `../planet-surfaces/draw.ts`. Needs Node 22.18 or later, nothing else.

| File | What |
|---|---|
| `det.ts` | powers and exponentials from + - * / only, so every machine gets the same rivers |
| `solve.ts` | flood order, water and silt down the tree, implicit erosion, soil creep |
| `land.ts` | globe map, nested maps, the continuous field over each level |
| `shape.ts` | glaciers, bends and cut-off lakes, dams sawn through, deltas, shelf, lakes |
| `beds.ts` | rock column, folds |
| `sources.ts` | what a planet tells the worker (plates, rain, temperature) |
| `sample.ts`, `detail.ts`, `rocks.ts` | reading maps at any texel; gullies; stones as solids |
| `store.ts`, `ahead.ts` | disk cache (`.cache/`, up to a few GB); maps made before a picture on all cores |
| `look.ts`, `measure.ts`, `carry.ts`, `stages.ts`, `descent.ts` | map pictures; river statistics; are coarse rivers kept; seconds by stage; levels of detail |

`node --test tests/*.test.ts` (12 tests, about a minute). `node ../planet-surfaces/draw.ts land-river --scale 0.4 --spp 1` draws a small view; the first time it also makes the maps, several minutes. Change `VERSION` in `store.ts` when the law changes, or old maps are used.
