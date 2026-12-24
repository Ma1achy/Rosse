# Ringed giants: CPU reference

Design, sources and errors: `photoreal/docs/objects/ringed-giants.md`. Needs `../planet-giants`, `../planet-atmospheres`, NumPy, SciPy, Numba, Pillow.

1. In `../planet-giants`: `sh solve.sh saturn uranus neptune`, then `python3 presolve.py saturn uranus neptune` (about 25 minutes on four cores).
2. `python3 views.py OUT 2400 saturn-lit ...` draws the three known kinds (names are the keys of `V`). First use of a planet also bakes its map and light table.
3. `python3 invented.py OUT 2400 wide wide-in young young-close`; `python3 dusk.py OUT 2400 dusk` (or `night`).
4. `python3 flight.py OUT 2400 frame 0 128 215` for stills, `python3 flight.py OUT 1200 clip 0 1` for every frame of the dive.

Linear light is saved as `.npy` beside each picture. Tests: `python3 -m pytest tests -q`. Shortcut against full tracing: `python3 tests/compare_bake.py`. Results are cached in `$ROSSE_GIANT_CACHE`.
