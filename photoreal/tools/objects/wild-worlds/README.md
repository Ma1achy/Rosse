# wild-worlds

Nine imagined planets. Each starts from one cause; land, sky, weather and life follow from it, and the reasons are stored with the planet. Document: `photoreal/docs/objects/wild-worlds.md`. Pictures: branch `cloud/wild-worlds-images`.

Life obeys `imaginedLife`, strange land `imaginedLand`; both are off unless asked for.

```
node record.ts [name]                     causes and reasons, each marked KNOWN, GUESS, DERIVED or INVENTED
python3 airs.py out [name]                the air of each world (planet-air), once
python3 giant.py                          the ringed giant that hangs over tethra (rings tools; ROSSE_RINGS)
python3 plate.py out/plates 1920 1080 2 low,garden,close,orbit     the cloudscape of aloft (giant-descent; ROSSE_GIANTS, ROSSE_GIANT_CACHE)
cargo build --release                     in ../living-ground/draw
node run.ts OUT tethra-eye [size=1920x1080] [spp=48]      any view: world-orbit, -wide, -eye, -close, tethra-dark, ebb-flood
node descent.ts OUT frames=240            tethra, from orbit to the ground, one path
node cost.ts ebb-wide,nox-eye             counts at 3024 x 1890
node --test tests/*.test.ts
```

| File | Holds |
|---|---|
| `record.ts`, `laws.ts` | the worlds and the physics they ask |
| `airs.py` | gas, haze and light of each air |
| `land.ts`, `solids.ts`, `stairs.ts` | ground as height, rock as true solids, pools behind their own dams |
| `grow.ts` | plans, planting, kites, gas bags, films; all plants and animals come from `life-core` |
| `places.ts` | one place on each world, with its cameras |
| `globe.ts` | each world as a globe, and its weather |
| `views.ts`, `run.ts`, `descent.ts`, `sheet.py`, `cost.ts` | cameras, drawing, clip, sheets, counts |
| `draw/wild.rs` | what the shared tracer gains when a view names an `airfile`: air by wavelength, several suns, cloud decks, backdrops with depth, ground with detail by size on screen |

Changed outside this folder: hooks in `living-ground/draw/src/main.rs`; two optional numbers (`face`, `lean`) and `folded()` in `life-core`. `many-suns`, `planet-air` and `planet-atmospheres` are unchanged copies from `cloud/many-suns`.
