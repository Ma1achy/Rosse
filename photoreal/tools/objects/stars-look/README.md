# Stars look: kernels and views

Design, sources and costs: `photoreal/docs/objects/stars-look.md`. Needs `g++`, NumPy, Pillow; `ffmpeg` for clips. The kernels compile themselves on first import.

| File | What |
|---|---|
| `base.h` | vectors, hashing, noise, convection cells |
| `solar.h` | field, field lines, spots, granules, combed threads |
| `corona.h` | loops, rain, prominences, spicules, flares, connectivity boxes |
| `others.h` | giants, hot winds, dust shells, feeding pair, eclipse corona, ejection |
| `look.cpp`, `others_api.h` | per-pixel entry points |
| `look.py` | star records from `stars-close`, cameras, total-light balance |
| `develop.py` | glare, metering, film curve |
| `scenes.py` | every view and clip |
| `count.py` | operations per pixel |

    python scenes.py OUT 1 sun_eye giant      # full size; 0.3 for a quick look; no names draws all
    LOOK_Q=0.4 python scenes.py OUT 1 giant   # the cheap setting
    python scenes.py OUT 0.4 clip-flare       # also clip-granules, clip-prominence
    python -m unittest test_look
