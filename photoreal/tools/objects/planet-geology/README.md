# planet-geology

The ground of a world from its inside and its past: plates, crust, wear by water, rock, and detail down to a stone. Rust, no dependencies, CPU. The document is `photoreal/docs/objects/planet-geology.md`.

    cargo build --release
    target/release/planet-geology check terra                       # numbers against published values
    target/release/planet-geology laws terra belt-10km              # river laws on nested squares, and how well they agree
    target/release/planet-geology pop terra belt-stand              # does anything jump as the eye comes near
    target/release/planet-geology draw terra canyon,canyon-stand --w 1600 --hh 1000 --ss 2 --cells 1024
    target/release/planet-geology draw rime "orbit:20;10;285;12" --n 1024   # longitude; latitude; star's bearing; its rise under the eye
    target/release/planet-geology fly 240                           # orbit to cliff, frames in out/fly
    cargo test --release                                            # 19 tests, about 20 s

Worlds are records of a dozen physical numbers in `src/record.rs`; views are in `src/place.rs`. `--band 1` is near infrared, `--band 2` thermal. `THREADS=n` sets threads; the bits do not depend on it. `./full.sh` makes every picture.

| File | Holds |
|---|---|
| `record.rs` | the worlds, and how each gets rid of its heat |
| `plates.rs` | 440 Myr of moving crust |
| `globe.rs` | height from crust, volcanoes, blocks, magma seas; wear and the book of sediment for the round |
| `solve.rs` | rivers, uplift, slopes |
| `patch.rs` | nested squares, rivers, lakes |
| `rock.rs` | the pile of beds, folds, faults, granite; one reading for every scale |
| `craters.rs`, `ice.rs`, `forms.rs` | impacts; ridges of an ice shell; salt, granite domes, frost ground, arch, spring pools |
| `view.rs`, `optics.rs` | pictures; reflectance and air by wavelength |
| `measure.rs`, `tests.rs` | checks |

`m.rs`, `grid.rs` and `noise.rs` belong to `planet-climate` and are copied unchanged. `globe-*.bin` in `out/` is a cache.
