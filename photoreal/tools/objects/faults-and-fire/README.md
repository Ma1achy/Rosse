# faults-and-fire

The ground that moving plates and rising melt make, from 10 km down to 1 cm. Rust, no dependencies, CPU. It reads `../planet-geology/src` as it stands and changes nothing there. The document is `photoreal/docs/objects/faults-and-fire.md`.

    cargo build --release
    target/release/faults-and-fire probe terra 4            # where the plates pull, slide and rise on a world
    target/release/faults-and-fire draw ridge-stand --w 1600 --hh 1000 --ss 2 --cells 1024
    cargo test --release                                    # 14 tests
    ./try.sh "scarp neck" "--map 1"                         # quick pictures, two at a time, with shaded maps
    ./all.sh; ./more.sh                                     # every picture at full size, for the background

`--band 1` is near infrared, `--band 2` thermal; `--grey 1` leaves only light and shape; `--az --el` place the sun. `KEEP=1` reuses globes on disk, `THREADS=n` sets threads. World `terra4` is planet-geology's `terra` with seed 4.

Pictures: `rift-air rift-fly scarp mud ridge-air ridge-stand ridge-down columns maar lake skylight rope rope-close slip slip-stand folds cone ash neck shield-space shield-rim wrinkle ice ice-air io ladder`.

| File | Holds |
|---|---|
| `cause.rs` | what the plates say about a place |
| `laws.rs` | published laws, one function each, source beside the number |
| `faults.rs` | breaks as a population |
| `work.rs` | slip and rivers on one square, step by step |
| `fire.rs` | cones, pits, lakes of melt, necks, dikes, flows, ropes, drying mud, wrinkle ridges |
| `sheet.rs` | pages: two heights and the distance to the wall between them |
| `blocks.rs` | walls as pieces, loose stones |
| `draw.rs`, `gas.rs`, `matter.rs` | the reference tracer, volumes, substances by wavelength |
| `scenes.rs`, `scenes2.rs`, `shots.rs` | places and cameras |
| `tests.rs` | checks |

`out/` is a cache.
