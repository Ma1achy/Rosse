# Stars look: kernels and views

Design, sources and costs: `photoreal/docs/objects/stars-look.md`. Needs `g++`, NumPy, Pillow; `ffmpeg` for clips. The kernels compile themselves on first import.

| File | What |
|---|---|
| `base.h` | vectors, hashing, noise, convection cells |
| `solar.h` | field, field lines, spots, granules, combed threads |
| `corona.h` | loops, rain, prominences, spicules, flares, connectivity boxes |
| `threads.h`, `threads.py` | curves that carry gas: loop bundles, arcades, spicules, ropes, accretion streams |
| `chromo.py` | prominences, filaments and H-alpha fibrils as threads |
| `more.h`, `more_api.h` | convection cells, brown dwarf, rubble ring, Wolf-Rayet nebula |
| `spots.h`, `spots.py` | star spots for any star or stretched companion (see section 4a of the document) |
| `others.h` | giants, hot winds, dust shells, feeding pair, eclipse corona, ejection |
| `look.cpp`, `others_api.h` | per-pixel entry points |
| `look.py` | star records from `stars-close`, cameras, total-light balance |
| `develop.py` | glare, metering, film curve |
| `scenes.py` | every view and clip |
| `count.py`, `count_threads.py` | operations per pixel; threads at the full frame size |

    python scenes.py OUT 1 sun_eye giant      # full size; 0.3 for a quick look; no names draws all
    LOOK_Q=fast python scenes.py OUT 1 giant  # tiles, baked maps, coarse gas
    LOOK_COUNT=1 OMP_NUM_THREADS=1 python count.py -f giant   # operations a pixel; without -f the reference
    python scenes.py OUT 0.4 clip-flare       # also clip-loops, clip-granules, clip-prominence
    python -m unittest test_look
