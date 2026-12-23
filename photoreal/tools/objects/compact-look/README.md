# Neutron stars and feeding binaries, drawn (CPU reference)

Newest design and sources: `photoreal/docs/objects/compact-look-4.md` (fourth pass). Earlier: `compact-look-3.md` (third), `photoreal/docs/objects/compact-look-2.md` (second pass) and `compact-look.md` (first). Needs Python 3.10+, NumPy, SciPy, Numba, Pillow and g++; ffmpeg for clips. Kernels are compiled on first use.

| File | What | Exact or approximate |
|---|---|---|
| `flow.cpp`, `flow.py` | the disc's own flow, run once, kept as looping maps | 2D gas; stirring stands in for magnetic turbulence |
| `gas.h` | **the shared density function**: disc, stream, splash, wind, magnetic curtain | see its header |
| `feed2.cpp`, `feed2.py`, `scenes2.py` | binaries and the view near a hole; film curve | light paths, lobe, stream path exact |
| `star2.cpp`, `star2.py` | neutron star heat maps, glitch, fed poles | paths and shifts exact |
| `nebula.cpp`, `nebula.py` | pulsar nebula, nova shell, the path from light years to the light cylinder | shapes made up, light totals tied |
| `scenes3.py`, `redevelop3.py` | **third pass:** companions, thin discs with spiral waves, daylight print | see `compact-look-3.md` |
| `star3.cpp`, `star3.py` | **third pass:** smooth neutron star with measured caps; magnetar fireball; thin columns | paths and shifts exact |
| `web.cpp`, `web.py` | **third pass:** pulsar nebula and nova shell as webs of curves | light kept, depth order exact to a slice |
| `flight4.py` | **fourth pass:** ten second flight into the nebula, and the check for flicker | |
| `cost4.py` | **fourth pass:** error against cost for the star, disc, fireball, nebula and nova shell | |
| `../stars-look/donor.h` | **fourth pass:** the one surface of a lobe-filling star and its stream, shared with the star job | relief and mottling are chosen |
| `cost3.py` | default against cheap at 3024×1890 | |
| `brightness.py` | where every strength comes from | closed formulas |
| `clips2.py`, `compare.py`, `redevelop.py`, `old2.py` | clips, cost settings, developing again, first-pass bursts | |
| `common.py`, `ns.py`, `wind.py`, `feed.py`, `*_scenes.py`, `clips.py` | first pass; `common.py`, `ns.py` and `wind.py` are still used | |

    python scenes2.py OUT [names]        # W=960 for drafts, SPP = rays per pixel side; same for star2.py and nebula.py
    python clips2.py OUT hole|disc|dive && python clips2.py OUT hole join
    python -m unittest tests.test_look2.FlowT      # classes FlowT DiscT HoleT FilmT DonorT StarT NebulaT can run side by side
