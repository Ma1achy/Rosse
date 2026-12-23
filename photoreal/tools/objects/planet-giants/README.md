# Gas and ice giants: CPU reference

Design, sources and errors: `photoreal/docs/objects/planet-giants.md`. Needs `../planet-atmospheres`, NumPy, SciPy, Numba, Pillow.

1. `sh solve.sh jupiter saturn clearing uranus neptune` solves the light tables (about 7 minutes on four cores).
2. `python3 presolve.py jupiter saturn uranus neptune` solves the flows (about 5 minutes each for the first two).
3. `sh finals.sh OUTDIR` draws every picture (one to seven minutes each).

Tests: `python3 -m pytest tests -q`. Comparison with measurement: `python3 validate.py jupiter`. Results are cached in `$ROSSE_GIANT_CACHE`; delete `col*` there after changing `columns.py`.
