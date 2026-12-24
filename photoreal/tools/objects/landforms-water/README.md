# Landforms made by water and ice: reference code

Document: `photoreal/docs/objects/landforms-water.md`. Pictures: branch `cloud/landforms-water-images`. Node 22.18 or later, nothing else.

The shared interface is `photoreal/tools/objects/landforms/interface.md` on `cloud/landforms-dry`, which was pushed first and stands. `ground.ts` hands any region here to it: `height(x, y, fp)`, liquid surface, overhanging rock, and the planes `added`, `cut`, `wet`. Not yet done: the `cause` functions that list sites from the maps, `look` by material names, and an edge that returns to the given ground with zero slope.

| File | What |
|---|---|
| `region.ts` | a square of ground as planes: rock, soil, ice, liquid, current, silt, covers |
| `relief.ts` | mountains and valleys with `planet-land`'s solver, coarse to fine |
| `water/` | one file per process, its cause rule at the top; `scenes.ts` lists the pictures |
| `catalogue.py` | plan maps by group with scale bars |
| `view.ts`, `draw.ts` | reference ray march with liquids, ice, spray, beds, haze |

```sh
node --test tests/*.test.ts
node draw.ts glacier:air --scale 0.4 --spp 1     # draft; no options for full size; --fresh rebuilds the ground
```
