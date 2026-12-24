# Whole weather: scenes from the weather's own state

Design, table of kinds, numbers and faults: `../../../docs/objects/whole-weather.md`. Pictures: branch `cloud/whole-weather-images`. Rust without crates; Python 3 with NumPy, Numba and Pillow; ffmpeg for clips.

| File | What | Exact or approximate |
|---|---|---|
| `../planet-clouds/src/state.rs` | the air over a place at a tick | text-book closed forms; approximate |
| `../planet-clouds/src/kinds.rs` | clouds, storms, rain, fog read out of it; names last | approximate |
| `../planet-clouds/src/shapes.rs` | one operator for every layer; ice roof, shelf, trails, holes; layer plans as pages | approximate |
| `../planet-clouds/src/ground.rs` | showers, gusts, lightning, thunder, whirls, snow, soil, pools, bows | angles exact; the rest approximate |
| `src/scene.rs` | place and moment to a scene for `sky-light` | - |
| `src/kinds_sheet.rs` | finds each kind in three years of weather and draws it | - |
| `src/near.rs` | drops and flakes seen one by one | approximate |
| `src/census.rs` | a year counted at 18 places | - |
| `picture.py`, `clip.py`, `sheet.py`, `blind.py` | camera, clips, sheets, numbered sheets for judges | - |

```sh
cd ../sky-light && python3 inputs.py && cargo build --release && target/release/sky-light ice   # what the light reads
node ../planet-clouds/relief.ts -82 27 45 900 out/R1.f32                                         # mountains, 3 minutes
cargo test --release --lib ground::                                                             # weather on the ground
cd ../whole-weather && cargo build --release
target/release/whole-weather census world=earth step=6
target/release/whole-weather say site=plain day=172 hour=14            # the whole state in numbers
./story.sh plain 60 0 48 6                                             # hour by hour, in names
target/release/whole-weather find                                      # where and when each kind is clearest
./kinds.sh out/k 960 600 1                                             # draws them all
target/release/whole-weather pic out/a.lin site=beach day=200 hour=15 look=200 tilt=12 w=960 h=600 && python3 picture.py out/a.lin out/a.png
./clips.sh day && python3 clip.py out/f-day out/day.mp4 fov=66
./worlds.sh out/worlds
```
Options of `pic`: `site= day= hour= world= look= tilt= fov= eye= x= y= sx= sy=` (where the storm stands) `flash= trails= vary=`; quality: `spp= rough=` (cells of light, times wider) `tol= vox= fine= near=`. In `film` any number may be `a:b`.
