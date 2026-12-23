# Neutron stars and feeding binaries, drawn (CPU reference)

Design and sources: `photoreal/docs/objects/compact-look-2.md` (second pass) and `compact-look.md` (first). Needs Python 3.10+, NumPy, SciPy, Numba, Pillow and g++; ffmpeg for clips. Kernels are compiled on first use.

| File | What | Exact or approximate |
|---|---|---|
| `flow.cpp`, `flow.py` | the disc's own flow, run once, kept as looping maps | 2D gas; stirring stands in for magnetic turbulence |
| `gas.h` | **the shared density function**: disc, stream, splash, wind, magnetic curtain | see its header |
| `feed2.cpp`, `feed2.py`, `scenes2.py` | binaries and the view near a hole; film curve | light paths, lobe, stream path exact |
| `star2.cpp`, `star2.py` | neutron star heat maps, glitch, fed poles | paths and shifts exact |
| `nebula.cpp`, `nebula.py` | pulsar nebula, nova shell, the path from light years to the light cylinder | shapes made up, light totals tied |
| `brightness.py` | where every strength comes from | closed formulas |
| `clips2.py`, `compare.py`, `redevelop.py`, `old2.py` | clips, cost settings, developing again, first-pass bursts | |
| `common.py`, `ns.py`, `wind.py`, `feed.py`, `*_scenes.py`, `clips.py` | first pass; `common.py`, `ns.py` and `wind.py` are still used | |

    python scenes2.py OUT [names]        # W=960 for drafts, SPP = rays per pixel side; same for star2.py and nebula.py
    python clips2.py OUT hole|disc|dive && python clips2.py OUT hole join
    python -m unittest tests.test_look2.FlowT      # classes FlowT DiscT HoleT FilmT DonorT StarT NebulaT can run side by side
