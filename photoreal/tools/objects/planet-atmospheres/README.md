# Planet air, clouds and weather: CPU reference

Needs Python 3, NumPy, SciPy, Numba, Pillow, Matplotlib, pytest. Design and sources: `../../../docs/objects/planet-atmospheres.md`.

| File | What | Exact or approximate |
|---|---|---|
| `optics.py` | starlight, eye response, Rayleigh, Lorentz-Mie | formulas exact; input tables typed from memory |
| `worlds.py` | records: Earth, Mars, Venus, Titan, giants, hot Jupiter | inputs; particle colours adjusted to measured albedos |
| `truth.py` | spectral Monte Carlo in spherical shells | exact up to noise (unpolarised, no refraction) |
| `cheap.py` | the proposed method, and Hillaire's closure beside it | approximate, error measured |
| `weather.py` | noise, divergence-free wind, tracing, generations | approximate: a picture of weather, not a solution |
| `earthlike.py`, `giant.py` | an Earth-like world; Jupiter, Saturn, Neptune | approximate |
| `clouds.py` | voxel clouds: bubbles, storm, path tracer, cheap march | `path()` truth but for the droplets' forward peak; `march()` approximate |
| `fit_clouds.py` | fits the cheap cloud light and prints its error | - |
| `globe.py`, `scenes.py` | whole planets; views near and in cloud, with spectral air | approximate |
| `refract.py` | bent rays, low star, eclipse ring | exact for round still air |
| `aurora.py` | aurora, airglow, lightning | approximate |
| `validate.py` | cheap sky against truth | - |
| `sheets.py` | every picture | - |

Tests: `python3 -m pytest tests -q` (about a minute). Pictures: `python3 sheets.py OUT name ...`, one to five minutes each on four cores.
Solved skies are cached in `$ROSSE_AIR_CACHE` (default under the temporary folder). Delete it after changing `worlds.py`, `optics.py` or `cheap.py`.
