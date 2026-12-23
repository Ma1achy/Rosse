# Metrics reference tracer

One 64-bit ray tracer for every space-time in `docs/objects/metrics.md`. Needs Python with NumPy and Numba (Pillow for pictures).

- `spacetimes.py` line elements, one interface. `trace.py` general tracer and cameras (the truth). `fast.py` separable form.
- `orbits.py` horizons, light rings, innermost orbits, disc table. `curvature.py` field-equation check. `draw.py`, `sheets.py` pictures.
- Tests, from this folder: `python -m unittest tests.test_fields tests.test_orbits tests.test_rays` (split the files to run them side by side).
