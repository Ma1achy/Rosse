# Neutron stars and feeding binaries, drawn (CPU reference)

Design, sources and build table: `photoreal/docs/objects/compact-look.md`. Needs Python 3.10+, NumPy, SciPy, Numba, Pillow; ffmpeg for clips.

| File | What | Exact or approximate |
|---|---|---|
| `common.py` | noise, spectra by band, sky, glare, film | spectra exact; sky made up |
| `ns.py`, `ns_scenes.py` | star, burst, fireball, funnel, disc, on bent rays | paths and shifts exact; patterns approximate |
| `wind.py` | pulsar out to the light cylinder and beyond | sheet surface exact for a split monopole; light approximate |
| `feed.py`, `feed_scenes.py` | disc, stream, wind, companion | Roche shape and stream exact; gas approximate |
| `clips.py` | three short clips | every frame depends on its time only |

    python ns_scenes.py OUT [names]          # W=800 SPP=1 for drafts
    python feed_scenes.py OUT [names]
    python -m unittest tests.test_look
