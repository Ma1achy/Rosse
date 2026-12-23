# Stars close up: CPU reference

Design and sources: `photoreal/docs/objects/stars-close.md`. Needs Python 3.10+, NumPy; Pillow for pictures.

| File | What | Exact or approximate |
|---|---|---|
| `core.py` | constants, hashing, noise, Planck | exact |
| `evolve.py` | mass, age, metals to radius, light, phase | approximate |
| `atmosphere.py` | spectra and limb darkening by band | approximate opacities, exact integral, flux scaled to sigma T^4 |
| `shape.py` | spheres, fast rotators, stretched and touching stars | exact geometry |
| `field.py` | magnetic field at any time | exact zero divergence, no currents |
| `star.py` | the generator: `Star(mass, age_myr, feh, period_days, seed)` | exact light budget, approximate patterns |
| `corona.py` | corona, loops, prominences, flares, ejections, winds, dust | approximate |
| `vary.py` | pulsation, orbits, eclipses, streams, companions, clusters | mixed, see file |
| `join.py` | the renderer's own point-star light and the join | twin to 1.4 % |
| `render.py`, `sheets.py` | camera, telescope, picture sheets | |

    python -m unittest test_stars            # about a minute; name a class to run one group
    STARS_PROCS=4 python sheets.py OUT       # all sheets; add names to pick some

`point_light.json` is output of `compileBandLut` for six filters: [filter][metallicity][age], per 1e6 Lsun in r.
