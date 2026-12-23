# Discs and planetary systems: CPU reference

Design, sources and the record layout: `photoreal/docs/objects/discs-systems.md`. Needs Python 3 with numpy, scipy, numba, matplotlib, pillow, pytest.

| File | What it does |
|---|---|
| `core.py` | constants, the addressed hash, inverse distributions |
| `evolve.py` | star state; a copy from `cloud/stars-close`, delete on merge |
| `interior.py` | planet radius, temperature, own heat |
| `orbits.py` | integer phase, Kepler, slow changes, transits, shadows |
| `system.py` | the generator: `generate(mass, feh, age_myr, key, companion=None)` |
| `population.py` | survey numbers from many systems |
| `nbody.py` | independent stability check: `python nbody.py 120 1e5` |
| `dust.py` | small grains from the renderer's table, large ones by Mie |
| `field.py` | density of disc, envelope, planet disc |
| `transfer.py` | Monte Carlo temperature and scattering, ray march |
| `lines.py` | carbon monoxide channels |
| `belts.py` | debris belts and zodiacal dust |
| `hh30.py` | lane width by wavelength against HH 30 |
| `cost.py` | error against steps and table size |
| `pic.py`, `sheets.py` | glare, exposure, picture sheets: `python sheets.py bands 0.4` |

Tests: `python -m pytest test_system.py` and `python -m pytest test_transfer.py`, about half a minute each.

`transfer.py` clears its compiled cache when `field.py` changes; Numba does not notice that by itself.
