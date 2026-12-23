# Moving observer: CPU reference

Design: `photoreal/docs/objects/moving-observer.md`. Needs Python 3.10+, NumPy and Numba; Pillow for pictures, ffmpeg for clips. Uses `../compact-objects/rays.py` and `units.py`, and the renderer's own data files.

| File | What | Exact or approximate |
|---|---|---|
| `observer.py` | the frequency rule, boosts, switches, delay, cameras beside a spinning hole | exact |
| `warp.py` | light through a warp bubble at any speed history | exact equations, fourth-order steps |
| `spectra.py` | sliding blackbodies, bands and lines; the renderer's spectra | first and last exact, bands measured |
| `bands.py`, `shift_first.py`, `cost.py` | how many bands, how fine a table, 32-bit error, operation counts | measured, in `results/` |
| `galaxy.py`, `sky.py` | one marched spiral, from outside and as the sky; stars as points through any map | real spectra and bright stars, invented shapes |
| `planet.py` | ocean world, 0.1 um to 1 mm | approximate band strengths, single scattering |
| `deep.py` | whole views beside holes and in bubbles | maps exact |
| `camera.py`, `scenes.py`, `sheets.py`, `clips.py` | projection, glare, film, pictures | glare amounts approximate |

    python -m unittest discover -s tests
    SMALL=1 python sheets.py OUT              # quick looks; without SMALL full size, about half an hour on 4 cores
    python clips.py OUT speed_up              # one clip

The first run bakes the sky and disc maps into `cache/` (1.8 GB, up to 7 minutes).
