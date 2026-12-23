# planet-aurora: reference code

Design and limits: `photoreal/docs/objects/planet-aurora.md`. Needs Python with numpy, scipy, numba, pillow, matplotlib. Uses `../planet-atmospheres/optics.py`.

| File | What | Exact or approximate |
|---|---|---|
| `field.py` | field from a record or preset, line tracing, crust | field exact for its coefficients; strength by scaling law |
| `wind.py` | wind, eruptions, magnetopause, oval, storm clock, moons, loss of air | approximate |
| `light.py` | electrons to light, eye and camera receivers | ionisation from a published fit; chemistry approximate |
| `foot.py` | footprint map: arcs, folds, curls, rays, patches | flow exact, growth and rays approximate |
| `render.py` | march through the map; height tables | exact in the limit of small steps |
| `scene.py`, `scenes.py` | ground, plane and orbit views, clip | stand-in land and sea |
| `globe.py`, `worlds.py` | whole planets | approximate |
| `compare.py`, `diagrams.py`, `allsky.py` | methods compared; field lines, other bands; a storm through a fisheye | |
| `develop.py` | glare, exposure, film, eye | stand-in for `tools/develop` |

`python -m pytest tests` (about 10 s). `python scenes.py breakup 1920 out`, `python worlds.py jupiter_uv 1920 out`, `python compare.py out`, `python diagrams.py out`, `python scenes.py clip framesdir`.
Each view also saves its linear light as `.npz` (seven channels, see `light.py`).
