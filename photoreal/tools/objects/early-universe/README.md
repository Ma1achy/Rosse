# early-universe: CPU reference

One seeded universe at any cosmic time. Design, sources and checks: `photoreal/docs/objects/early-universe.md`.

| File | What | Exact or approximate |
|---|---|---|
| `cosmology.py` | time, distance, growth, matter power, halo fits, recombination | exact integrals; fitted transfer function |
| `web.py` | endless seeded matter field, haloes, trees, satellites | field and first-order motion exact to kernel cut; haloes approximate |
| `galaxies.py` | one galaxy at one time, no history | published fits joined; stand-in until `cloud/galaxy-census` |
| `gas.py` | reionisation, heat, 21 cm, hydrogen forest | approximate |
| `light.py` | spectra, bands, redshift | star table exact to its grid; quasar and red source are models |
| `galaxy_view.py`, `glow_view.py`, `web_view.py`, `film.py`, `noise.py` | pictures | transport exact for a uniform step; one-bounce dust scattering |
| `lightcone.py`, `scenes.py`, `flight.py`, `quick.py` | deep field, stills, clip | |
| `calibrate.py`, `check_*.py` | one-time tuning and comparison with published fits | |

```
pip install -r requirements.txt
python -m pytest -q tests                                  # about a minute
for p in 0 1 2 3; do NUMBA_NUM_THREADS=1 EU_WORKERS=1 python lightcone.py out/cone_$p.npz 130 73.2 15 $p/4 & done; wait
python scenes.py out/final deep web0 clumpy                # names are listed in scenes.py
python quick.py out/try dusty                              # small and fast
for p in 0 1 2 3; do NUMBA_NUM_THREADS=1 python flight.py frames out/fly $p/4 & done; wait
python flight.py opening out/fly
python flight.py film out/fly out/flight.mp4
```
