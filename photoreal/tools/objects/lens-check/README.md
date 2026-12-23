# lens-check

Independent reference for bent light, test skies, and the comparison with our lensing code. Findings: `photoreal/docs/objects/lens-check.md`. Pictures: branch `cloud/lens-check-images`. Python 3 with NumPy, SciPy, Numba, Pillow. Run from this folder.

| File | Holds |
|---|---|
| `truth.py` | exact rays round one hole (spin, charge), shadow edge, rings, disc crossings, falling and moving viewers |
| `numeric.py` | second road: Hamilton's equations; exact static pair, orbiting pair, moving hole |
| `skies.py` | test skies, cameras, exact lines, error maps |
| `ours.py` | the code under test, through its public entry points |
| `holes.py`, `cases.py`, `joins.py`, `pairs.py`, `background.py` | comparisons; numbers in `results/` (`*before*` = before the fixes) |
| `gallery.py` | the other sheets |
| `reference.py`, `reference/` | small set of numbers and pictures for the engine's test suite |
| `fetch-others.sh` | copies `cloud/metrics` and `cloud/compact-objects` into `other/`, needed by `cases.py charged fall` |

    sh fetch-others.sh
    python3 -m pytest tests          # about 3 minutes
    python3 holes.py table 0.9; python3 cases.py surface disc; python3 joins.py steps

After editing a kernel set `NUMBA_CACHE_DIR` to a new folder, or delete `__pycache__`: stored copies do not notice changes in other files.
