# planet-discs-2: CPU reference for planet-forming discs

Sources, design, results: `photoreal/docs/objects/planet-disc-rendering-review.md`. Python 3 with numpy, scipy, numba, pillow, matplotlib. Uses `../discs-systems` for grain optics, constants and the packet solver.

| File | What it does |
|---|---|
| `flow.py` | 2D gas and sand: `python flow.py 320 trio chain ...` writes `cache/flow-<name>.npz`, 10 to 25 minutes each. Solved maps are in `flow/` on the pictures branch: copy them to `cache/` |
| `volume.py` | the 3D dust on one star-centred grid, and its columns to the star |
| `light.py` | starlight once, many scatterings, dust glow, planets, jet, cameras |
| `sand.py` | the millimetre view |
| `develop.py` | glare, exposure, film curve |
| `scenes.py` | the drawn systems, and `seeded(key)` for any system |
| `rounds.py`, `kinds.py`, `final.py`, `clip.py`, `mm.py` | sheets and the clip |
| `measure.py`, `speed.py` | numbers against published ones; cost and error of three settings |

Tests: `python -m pytest`, about 20 seconds. A full grid takes 2.1 GB of memory and about 90 s; a 1600 x 1000 view 1 to 2 minutes on four cores.
