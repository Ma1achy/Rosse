# star-life

Imagined life on stars. Design, sources, cost, faults: `photoreal/docs/objects/star-life.md`. Off unless `imaginedLife` is on. Needs Node 22, `g++`, NumPy, Pillow; `ffmpeg` for clips. Kernels compile on first import. Pictures go to `$LIFE_OUT` or `out/`.

| File | What |
|---|---|
| `index.ts` | what the engine calls: `region(...)` gives the record of any star at any year |
| `rules.ts`, `cell.ts`, `num.ts`, `stars.ts` | rules of spread, stages, hunters, seeding; physics of a cell; sums that are the same everywhere; a stand-in star field |
| `chem-row.ts` | the one row for other-life's table |
| `seeded.ts` | shared chemistry and hand put on life-core's plants |
| `ladder.ts` | how a cell is drawn at each size |
| `records/` | shells, hunters, blooms as data |
| `mat.h`, `near.h`, `life.cpp`, `infected.py` | the infected star, far and near, on top of `stars-look` |
| `arc.py`, `scene_arc.py` | the migration arc |
| `quarry.cpp`, `quarry.py` | the quarry world from orbit and from inside |
| `tracer.cpp`, `trace.py`, `shell.py`, `hunter.py`, `scenes_cell.py` | path tracer, shells, predator, close-ups |
| `climate/` | dimmed light for `planet-climate`: `light.ts` and a patch to apply on `cloud/planet-climate` |
| `scene_near.py`, `sheet_star.py`, `sheet_kin.py`, `region.ts`, `region_map.py`, `scene_seeded.py`, `clips.py` | the other pictures |

    node --test tests/life.test.ts          # rules, a few seconds
    python3 tests/test_scenes.py            # tracer, shells, arc, quarry, about 15 s
    python3 scenes_cell.py portrait 1600 110
