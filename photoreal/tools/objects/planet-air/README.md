# Planet air

Clear air, haze, twilight and limb for any planet record. Design: `photoreal/docs/objects/planet-air.md`; sources: `air-rendering-review.md`.

    cargo build --release                      # solver and view renderer (Rust, no dependencies)
    python3 phases.py && python3 phases.py plate 20      # drop and ice tables, about 2 minutes, once
    python3 weathermap.py 20 out/w20.map       # stand-in clouds for views from orbit
    python3 draw.py final 1.0 [scene ...]      # pictures; a second argument of 0.3 gives quick ones
    python3 draw.py redo final [scene ...]     # develop kept light again
    python3 clip.py 108 1600 out/sunset.mp4
    python3 -m pytest -q tests

| File | What | |
|---|---|---|
| `air.py` | records and export of profiles, cross-sections, phase functions | tables PRIOR |
| `src/air.rs` | sunlight table with bending; harmonic solver; one ray | APPROXIMATE, errors in the document |
| `src/view.rs`, `src/land.rs` | march, sea, cloud sheets, fog, stand-in land | pictures only |
| `check.py`, `compare.py`, `green.py`, `polar.py` | against Monte Carlo; cost and error; green cast; polarisation | truth EXACT up to noise |
| `phases.py` | rainbow, glory, halo | Mie EXACT for spheres; ice by geometric optics |
| `develop.py` | glare, white balance, film | choices are OURS |

Needs numba, scipy, Pillow, pytest, ffmpeg.
