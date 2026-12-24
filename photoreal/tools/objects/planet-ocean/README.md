# planet-ocean: CPU reference of the sea

Design, numbers and faults: `photoreal/docs/objects/planet-ocean.md`. Pictures: branch `cloud/ocean-2-images`. Rust without outside crates; Node 22 for the shared wind; Python with NumPy and Pillow for the camera; `ffmpeg` for clips.

| File | What | State |
|---|---|---|
| `../planet-water/` | light in any liquid, lace of foam, noise; for sea, lake and river | mirror and share exact, tables fitted |
| `src/spectrum.rs`, `src/tiles.rs` | waves by wind, liquid, gravity, gas; Fourier tiles, patches, short waves riding on long | published forms, tested |
| `src/foam.rs` | breakers, their trail, streaks | share exact, the rest approximate |
| `src/shore.rs` | swell over a bed, surf, wash, stand-in coasts | linear theory; the curl by hand |
| `src/under.rs` | sea bed and nets as seen from above the water by the older views | energy exact |
| `src/dive/` | **under water**: see `mod.rs` and `photoreal/docs/objects/underwater.md` | light by wavelength tested; shapes ours |
| `src/alien/` | **seas of other worlds and their life**; animals from `../life-core/sea.ts` on the flesh of `../animals`: see `mod.rs` and `photoreal/docs/objects/alien-seas.md` | parts marked there |
| `alien-clip.py`, `same.sh` | clips joined from several places; proof that the switches change nothing when off | - |
| `plant-reef.ts` | puts the life of `cloud/reef-life` on this floor | - |
| `dive.sh`, `clip.py` | a diver's camera for stills and clips | camera only |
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
# under water: no stored sky needed. Rock is made once a place and kept in OUT/../rock
$B dive lagoon --k 0.35 --ss 1 --fine 0.7 --out out/dive && sh dive.sh out/dive lagoon      # a draft; --k 0.84 --ss 2 is full size; names in src/dive/scenes.rs
$B dive lagoon --band nir --out out/nir                                                      # near infrared; uv for near ultraviolet
$B dive clip dive --k 0.5 --frames 96 --out out/clip && python3 clip.py out/clip/dive        # from the air to the floor in one take
$B dive lagoon --spots 26000 --csv spots.csv && REEF=<checkout of cloud/reef-life>/photoreal/tools/objects node plant-reef.ts spots.csv reef.scene 0 0 -1.5
$B dive lagoon --life reef.scene --out out/reef                                              # the same place with corals
$B alien stalks --k 0.4 --ss 1 --out out/alien && sh dive.sh out/alien stalks                # a place in an alien sea; names in src/alien/seas.rs; --life off for the empty sea; --err 0.35 is the one knob
$B alien dark --frames 120 --fps 20 --path 2,0,0.2,0,0 --k 0.4 --out out/clip && python3 alien-clip.py out/dark.mp4 20 out/clip:dark:-1.5:.8
$B alien climb --hour 23.5 --out out/night && sh dive.sh out/night climb                      # time of day, 0 to 24; --echo writes the depth of the climbing layer through a day
WHO=1 $B alien giant --k 0.3 --out out/alien                                                  # says what the place offers and who lives there; needs Node 22.18, see ../life-core
$B alien rafts --divers --lucky 0                                                             # divers for size (off by default); --lucky N: kinds a picture waits for, 0 the plain odds
$B alien study-bodies --first 12; $B alien study-sheet; $B alien study-grow                   # plans of seeds in order; reef builders
python3 pair.py old.png new.png both.png "what changed"                                       # OLD left, NEW right, written on the picture
sh same.sh 3d8170a2 out/same                                                                  # both switches off: same bits as before
$B dive lagoon --probe "0.4,0.8"                                                             # what lies under a place of the picture
```
