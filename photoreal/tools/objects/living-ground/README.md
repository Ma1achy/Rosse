# living-ground: plants near and far

Design and results: `photoreal/docs/objects/living-ground.md` and `plant-kinds.md`. Node 22.18 or later, no packages; Rust for the reference pictures; Python with NumPy and Pillow for the film step.

```
cd draw && cargo build --release && cd ..
node run.ts OUT meadow,wood size=1600x1000 spp=48     # any view of views.ts and scenes.ts; "all" for every one
./drafts.sh OUT "tree-oak bark-oak leaf-oak" size=640x480 spp=16
node clip.ts OUT wind 48                              # or gust, flyin
python3 measure.py OUT oak spruce birch               # after drawing the level-* views
node budget.ts wood spruces redwoods                  # triangles in a frame
node sizes.ts                                         # memory and making time
node --test tests/*.test.ts
```

Draw at most two large scenes at once: each can take 5 GB.

| File | Holds |
|---|---|
| `kit.ts` | meshes, placements, the scene file |
| `light.ts` | leaf colour from pigments, seasons, stars |
| `leaf.ts`, `bark.ts` | leaves and shoots; skins of trunks |
| `grow.ts`, `species.ts`, `tree.ts` | skeletons, records, whole trees at each level |
| `plants.ts` | ground plants, stones, litter |
| `place.ts`, `sites.ts`, `scenes.ts` | who grows where; made-up ground and the planet's own land; whole scenes |
| `levels.ts` | far cells |
| `flora.ts`, `herbs.ts`, `bloom.ts` | more trees and shrubs; small plants by trait, fungi, moss, corals; petals |
| `invent.ts` | a species from its climate, gravity, air and star |
| `places.ts` | the finished places |
| `calibrate.py`, `gains.json` | far cells matched to whole trees |
| `jumps.py`, `check-shapes.ts` | jumps in clips; every small plant made once |
| `sway.ts` | motion by the wind of `../planet-wind` |
| `draw/` | the path tracer |
