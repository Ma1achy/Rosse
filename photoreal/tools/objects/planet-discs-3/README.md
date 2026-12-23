# planet-discs-3

Discs in which planets form, third pass. Design, checks, costs and limits: section 9 of `photoreal/docs/objects/discs-systems.md`. Pictures: branch `cloud/planet-discs-3-images`.

| File | What |
|---|---|
| `disc.py` | the dust: flow map, ice fronts, billows, two-level star-centred grid |
| `light.py` | starlight, many scatterings, heat, the shared jet, a planet's own disc; `Scene`, `Camera` |
| `scenes.py` | eight systems by cause, and a young one still falling together |
| `flows.py`, `jetrun.sh` | the solves: new disc flows; the jet, with `../jets-2` as it stands |
| `proplyd.py` | discs evaporated by a hot star |
| `look.py` | sky behind, glare, film (tone curve from `../planet-discs-2/develop.py`) |
| `views.py`, `flight.py`, `batch.sh` | the kept pictures and the ten-second flight |
| `baked.py` | error against cost of a short march through baked textures |
| `scout.py`, `try.py` | quick looks |

Needs numpy, scipy, numba, Pillow, matplotlib and a C++ compiler (for the jet). Before the first picture: copy `flow/*.npz` from this branch's pictures and from `cloud/planet-discs-2-images` into `cache/`, or solve them with `flows.py`; then `sh jetrun.sh` (30 to 60 minutes on four cores).

    python views.py one:giants        # one system; also gap, surface, bands, angles, young, kinds
    python -m pytest -q test_discs.py
