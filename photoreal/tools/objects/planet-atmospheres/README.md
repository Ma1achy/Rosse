# Planet air, clouds and weather: CPU reference

Needs Python 3, NumPy, SciPy, Numba, Pillow, Matplotlib, pytest. Design and sources: `../../../docs/objects/planet-atmospheres.md`.

| File | What | Exact or approximate |
|---|---|---|
| `optics.py` | starlight, eye response, Rayleigh, Lorentz-Mie | formulas exact; input tables typed from memory |
| `worlds.py` | records: Earth, Mars, Venus, Titan, giants, hot Jupiter | inputs; particle colours adjusted to measured albedos |
| `truth.py` | spectral Monte Carlo in spherical shells | exact up to noise (unpolarised, no refraction) |
| `cheap.py` | the proposed method, and Hillaire's closure beside it | approximate, error measured |
