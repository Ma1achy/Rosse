# Ringed giants and rings of ice: CPU reference

Design, sources and errors: `photoreal/docs/objects/ringed-giants.md` (planets and rings from afar) and `photoreal/docs/objects/rings-ice.md` (exposure, middle distance, single pieces). Needs `../planet-giants`, `../planet-atmospheres`, NumPy, SciPy, Numba, Pillow.

1. In `../planet-giants`: `sh solve.sh saturn uranus neptune`, then `python3 presolve.py saturn uranus neptune` (about 25 minutes on four cores).
2. `python3 views.py OUT 2400 saturn-lit ...` draws the three known kinds (names are the keys of `V`). First use of a planet also bakes its map and light table (4 to 8 minutes).
3. `python3 invented.py OUT 2400 wide wide-in young young-close`; `python3 dusk.py OUT 2400 dusk` (or `night`).
4. **Rings of ice:** `python3 iceviews.py OUT 1920 h10m sun-ahead edge-waves ...` (names are the keys of `FAR`, `MID`, `NEAR`); `python3 iceflight.py OUT 960 0 1` for the dive; `python3 whitecard.py` for exposure; `python3 cost.py OUT` for work a pixel and the cheap version.
5. The older dive and boulders (`flight.py`, `closeup.py`, `boulders.py`) are kept for comparison; `nearby.py`, `pieces.py` and `packing.py` replace them.

Linear light is saved as `.npy` beside each picture (`iceviews.py`: only with `ROSSE_NPY=1`). Tests: `python3 -m pytest tests -q`. Shortcut against full tracing: `python3 tests/compare_bake.py`. Pieces against sheet: `python3 tests/handover.py` (even depth) and `tests/compare_pieces.py` (whole scene). Results are cached in `$ROSSE_GIANT_CACHE`.
