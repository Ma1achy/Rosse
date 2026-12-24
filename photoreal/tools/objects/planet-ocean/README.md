# planet-ocean: CPU reference of the sea

Design, numbers and faults: `photoreal/docs/objects/planet-ocean.md`. Pictures: branch `cloud/ocean-2-images`. Rust without outside crates; Node 22 for the shared wind; Python with NumPy and Pillow for the camera; `ffmpeg` for clips.

| File | What | State |
|---|---|---|
| `../planet-water/` | light in any liquid, lace of foam, noise; for sea, lake and river | mirror and share exact, tables fitted |
| `src/spectrum.rs`, `src/tiles.rs` | waves by wind, liquid, gravity, gas; Fourier tiles, patches, short waves riding on long | published forms, tested |
| `src/foam.rs` | breakers, their trail, streaks | share exact, the rest approximate |
| `src/shore.rs` | swell over a bed, surf, wash, stand-in coasts | linear theory; the curl by hand |
| `src/under.rs` | nets of light, bed, view from below | energy exact |
| `src/ice.rs`, `src/flow.rs` | ice; eddies, slicks, blooms, wave trains | approximate |
| `src/sky.rs`, `src/air.rs` | stored sky of planet-clouds, or clear air of any planet; haze | approximate |
| `src/render.rs`, `src/camera.rs` | mesh, light, spray | approximate |
| `src/views.rs` | named views, checks | - |
| `wind-pages.ts`, `winds.ts`, `isles.ts` | the shared wind as pages | - |
| `develop.py`, `develop.sh`, `clips.sh` | exposure, glare, film; clips | camera only |

```sh
cargo test --release; (cd ../planet-water && cargo test --release)
cargo build --release; B=target/release/planet-ocean
# skies: needs planet-clouds (branch cloud/planet-clouds-4), its maps in $W and its program in $B; see skies.sh
$B lagoon --skies $W/dome --out out && sh develop.sh out out lagoon      # --tier 1 or 2 is cheaper, --k 0.4 a draft
$B titan --out out && sh develop.sh out out titan                         # needs no stored sky
$B gale-boat --k 0.6 --tier 1 --frames 96 --skies $W/dome --out out      # numbered frames of a clip
$B check                                                                  # does it repeat, is the light the same from every height
```

## The coast (`src/coast/`)

Design, laws and faults: `photoreal/docs/objects/living-coast.md`. Pictures: branch `cloud/living-coast-images`.

| File | What | State |
|---|---|---|
| `det.rs` | own sine, exponential, logarithm | 1e-12, same bits everywhere |
| `map.rs` | the solved map of a stretch of coast | linear waves; published fits for breaking |
| `sea.rs` | waves by number, lip, bore, wash, foam at any moment | closed forms, tested |
| `site.rs`, `mass.rs`, `relief.rs`, `brick.rs`, `noise.rs`, `m.rs` | loose bed, rock as solid blocks (from the job `crags`), bricks | by hand per site |
| `spray.rs` | packets of drops; shadow and height pages | fall tested |
| `draw.rs`, `shots.rs` | light on all of it; the named shots | approximate |

```sh
B=target/release/planet-ocean
$B coast strand --skies $W/dome --out out && python3 photo.py out strand   # also stack storm shingle pass cove pool strand-air isle far
$B coast stack --old --skies $W/dome --out out                              # the same place by the older method
$B coast shingle --cut 9 --from -4 --to 14 --out out > c.txt; python3 cut.py c.txt cut.png -4 14   # waves in section
sh film.sh out $W/dome 960 2 2 240 24 strand                                # a clip of 10 s
```
Skies: `gold`, `storm`, `fair` from `sky.sh` (planet-clouds); without them the sky is clear air. Solved maps are kept in `OUT/kept`.
