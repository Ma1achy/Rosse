# Falling into a gas giant: CPU reference

Design, sources, errors and known faults: `photoreal/docs/objects/giant-descent.md`. Needs `../planet-atmospheres`, `../planet-giants`, `../ringed-giants`, Rust, NumPy, SciPy, Numba, Pillow, ffmpeg.

    export ROSSE_GIANT_CACHE=somewhere            # solved weather and pages are kept here
    (cd ../planet-giants; python3 presolve.py jupiter saturn neptune)      # weather, about five minutes a planet
    RUSTFLAGS="-C target-cpu=native" cargo build --release
    python3 -m pytest tests -q                    # half a minute
    python3 stills.py OUT                         # every picture; or name some
    python3 film.py OUT                           # frames, then two films; carries on where it stopped
    python3 film.py OUT 0 100                     # only some frames

| File | Does |
|---|---|
| `model.py` | record to pressure, temperature, height, gas, haze and decks |
| `scene.py` | stored weather to pages; builds a scene; camera, rings, exposure, film |
| `src/volume.rs` | cloud blocks: decks, storms, what falls |
| `src/light.rs` | later scatterings, lightning, light budget |
| `src/lib.rs` | scene, beam, reads, the door to Python |
| `src/render.rs` | the march |
| `photons.py` | the same clouds with one photon at a time: the truth the solver is held to |
| `cost.py`, `bricks.py` | what a ray costs, what cheaper settings lose, bricks held |
| `stills.py`, `film.py`, `pops.py` | the finished pictures, the film, and a search for jumps in it |

A scene for the whole planet takes about 7 GB and three minutes; `NEAR` blocks about half of both. `python3 model.py saturn` prints a planet's decks.
