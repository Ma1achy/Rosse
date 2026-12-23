# relativity-2: CPU reference, pictures and shader

Design: `photoreal/docs/objects/relativity-2.md`. Needs Python 3.10+, NumPy, Numba, Pillow; ffmpeg for clips; Node and Playwright for the shader check. Uses `../moving-observer` (sky, glare, film, the frequency rule) and `../compact-objects`.

| File | What | Exact or approximate |
|---|---|---|
| `hole.py` | light and a carried camera through the horizon, with spin; own-motion effects off | exact equations, fourth-order steps |
| `gas.py` | gas on circles, then plunging, marched along the light | paths, shifts and depth exact; temperature, grey light and structure made up |
| `sky2.py` | far sky through any map, star light kept | exact share-out; resolution limited by the map |
| `fly.py` | one call per frame of a fall; exposure meter | – |
| `flyby.py` | ringed planet, moons, station, star passing fast, drawn two ways | geometry, delay and shift exact; surfaces made up |
| `ring.py`, `settings.py` | where the blue is; cost against error | measured, in `results/` |
| `pictures.py`, `films.py` | stills, sheets, clips | – |
| `gpu/observer.wgsl` | portable shader functions | 32-bit; errors in `results/gpu.json` |
| `gpu/live/` | builds one page that flies the fall live | no gas, no line light |

    export PYTHONPATH=$PWD:$PWD/../moving-observer
    python -m unittest discover -s tests -t .
    python gpu/truth.py DIR && node gpu/check.mjs DIR && python gpu/truth.py DIR read
    python pictures.py OUT still_hole fed            # SMALL=1 for quick looks
    WORK=0/3 python films.py OUT fall                # run with WORK=1/3 and 2/3 beside it
    python gpu/live/bake.py OUT/live.html

The first run bakes the sky (about 4 minutes, 4 GB on disc in `../moving-observer/cache`).
