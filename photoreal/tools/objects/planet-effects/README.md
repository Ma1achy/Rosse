# Planet effects

Light between things, optics of air, ice and water, and things that move on one wind. Design, sources, counts and faults: `photoreal/docs/objects/planet-effects.md`; review of sources: `effects-rendering-review.md`. Pictures: branch `cloud/planet-effects-images`.

Rust without outside packages, Node 22.18 or later, Python with NumPy, Numba, SciPy and Pillow, ffmpeg. Places, stones, plants, water, sea, suns, air and clouds are the code of the sibling folders, compiled in by path or called; none of it is copied.

| File | What | State |
|---|---|---|
| `src/draw/light.rs` | `River::walk`, paths of light: the truth. `Field`: stored light fixed in the world | truth without bias but for one sample cap; `Field` approximate, errors in the document |
| `src/draw/screen.rs` | contact by a mask of directions; cascades, few rays and a filter, for the comparison | approximate |
| `src/draw/frame.rs` | a frame as an engine makes it; mist; sparkle; light the ripples throw up | approximate |
| `src/optics.rs` | haloes, drops, stars, dust light, night cloud, thin even cloud, bent air | tables exact in geometric optics or Mie; the rest approximate |
| `src/state.rs` | the state of a place and the laws from state to amounts | published forms, some constants ours |
| `src/blow.rs` | the shared wind, loose pieces, thrown pieces | closed form in time |
| `src/heaven.rs` | the sky of a place: a stored dome and a list of lamps | - |
| `src/places.rs`, `src/shots.rs`, `src/clips.rs` | places, named pictures, clips | lava is a stand-in |
| `src/bench.rs` | ways of lighting against many paths | - |
| `sky/` | domes from `sky-light`, `planet-air`, `planet-clouds` | theirs |
| `coast/` | sea and shore of `planet-ocean` as numbers | theirs |
| `py/tables.py` | tables from `planet-air/phases.py` and `planet-aurora` | theirs |
| `py/film.py`, `py/calm.py`, `py/sheet.py` | camera with a meter and night sight; grain; sheets | camera only |
| `wind.ts`, `grove.ts` | the shared wind as numbers; a swaying tree over grass | theirs |

```sh
(cd ../sky-light && python3 inputs.py)                       # air and drop inputs, half a minute
(cd sky && cargo build --release); (cd coast && cargo build --release); cargo build --release
sh skies.sh                                                  # domes, some ten minutes
python3 py/tables.py ice 20 2.2; python3 py/tables.py drops; python3 py/tables.py aurora
(cd ../ground-close && node wood.ts ../living-ground); ln -sf ../../ground-close/out/wood.scene out/wood.scene
sh plants.sh                                                 # plants of the river banks
sh shot.sh out-name forest scale=0.42 pass=4                 # a draft; scale=0.84 pass=12 is 1612 wide; new=0 is the old light
sh bench.sh                                                  # tables of error against cost
target/release/planet-effects clip move:forest out/clip frames=48
cargo test --release
```
A picture's name is a place, a sky and a state (`src/shots.rs`). Change the state on the command line (`mean=14 air=-12 snow=1`) and the effects follow; there is no switch for an effect.
