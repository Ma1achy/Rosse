# One world, joined: land, sea, air and weather in one march

Report: `photoreal/docs/objects/one-world.md`, part B. Pictures: branch `cloud/one-world-2-images`.
Nothing here draws a part of its own. The parts are used where they stand (`#[path]` in `src/main.rs`, imports in the TypeScript files).

| File | What |
|---|---|
| `record.ts`, `src/record.rs` | the shared record: one `key=value` file a shot, read by every program; units and axes at its head |
| `shots/*.rec` | the pictures and the flight |
| `airs.py`, `grains.py` | planet-air's records plus one new air; light turned by cloud drops at its 16 wavelengths |
| `bake.ts`, `pagefile.ts` | pages of land about a place: height, reflectance, masks, texels halving from 12 km to 0.76 m |
| `shore.ts` | the coast: distance to the water's edge, depth, beach or rock; read by land, sea and foam |
| `sea.ts` | planet-ocean and planet-wind answering for each sample of sea the camera sees |
| `src/ground.rs` | reading the pages, first meeting of a ray, the mountains' shadow for every height, pools of cold air |
| `src/join.rs` | loading; what the hills and the breeze say to the clouds |
| `src/march.rs` | the march through air, cloud, rain and fog; the one map of cloud toward the star; the sky as ground and water see it |
| `src/paint.rs` | camera, light on land and sea, exposure, moon, airglow, the flight |
| `develop.py` | planet-air's camera, exposed by the light at the camera |
| `src/tests.rs`, `tests/coast.test.ts` | tests |

```sh
W=work; mkdir -p $W; export W                       # shots name their work folder as $W
sh prepare.sh                                       # weather, airs, grains, wind: about 15 minutes on 4 cores
node bake.ts shots/coast.rec                        # land of the home coast: about 25 minutes the first time
cargo build --release && cargo test --release && node --test tests/coast.test.ts
target/release/world draw shots/coast.rec out=$W/coast.lin && python3 develop.py $W/coast.lin coast.png fov=62
target/release/world film shots/film.rec out=$W/film; sh film.sh $W/film flight.mp4
```

The Mars-like sunset is developed with `ev=-1.4 grad=0.3:0.68:3` (a graduated filter), the coast with `ev=-0.9`, the young world `ev=-0.3`, the storm `ev=-0.35`, the night `stars=1 ev=-2.1`. `watch.py FOLDER` looks for jumps in a flight. The bake needs some 20 GB of disk for a place, most of it planet-land's map cache.
