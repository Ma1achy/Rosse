# Planet clouds and weather: CPU reference

Design, numbers and faults: `../../../docs/objects/planet-clouds.md`. Sources: `cloud-rendering-review.md` there. Pictures: branch `cloud/planet-clouds-2-images`.
Rust without crates (the worker language allowed in `PLANETS.md`), Node 22 for the land map, Python 3 with NumPy, SciPy, Numba, Pillow, Matplotlib for air tables and pictures.

| File | What | Exact or approximate |
|---|---|---|
| `src/m.rs` | own exp, ln, sin; threads | exact to 3e-6 relative; same bits everywhere by design |
| `src/gcm.rs` | climate and weather simulation; records of Earth, Mars, hot giant | approximate |
| `src/weather.rs` | fine page by following air backward; hurricanes; pattern generations | approximate |
| `src/clouds.rs` | cloud kinds, column pages, density at a point, decks of other worlds | approximate; light kept between levels within 7 %, tested for five kinds of weather |
| `src/cyclone.rs` | the cloud of a hurricane in its own frame | approximate; turning of the rings exact |
| `src/sunvol.rs` | stored depth toward the star | exact for small cells |
| `src/noise.rs` | seeded noise, the billow block | exact statistics, tested |
| `src/render.rs` | the march: air, cloud, ground, lightning | approximate; air tables and cloud source from `../planet-atmospheres` |
| `src/views.rs` | cameras, maps, the approach | - |
| `src/tests.rs` | known limits | - |
| `land.ts` | land maps from `../planet-surfaces` | - |
| `export_air.py` | air tables from `../planet-atmospheres` | - |
| `develop.py`, `hdr.py` | camera: glare, exposure, film, stars; linear files | - |
| `sheets3.sh`, `clips3.sh` | pictures and clips of the third pass | - |
| `test_light.py` | where the bows and the glory stand | - |
| `climate.py`, `mapview.py`, `measure.py`, `scout.sh` | charts, cover by latitude, albedo, finding places | - |

Second pass: `sheets.sh` (Earth views), `worlds.sh SCALE SPP [name]` (other worlds), `descent.sh`, `steady.py` (does the descent pop or swim), `spectrum.py` (pattern against a real cloud map, not included), `gray.py`, `zoom.sh`, `tune.sh`, `sheet.py` (looking at maps). `--cheap 1 --q 0.5` is the cheap setting; `--bands violet` and `--bands heat` are false colour. `air_titan-ir.bin` comes from `python3 export_air.py titan $W/air_titan-ir.bin ir`.

```sh
cargo build --release && cargo test --release
export W=out B=target/release/planet-clouds; mkdir -p $W
node land.ts 1152 $W/land1152.f32; node land.ts 4096 $W/land4k.f32          # seconds
python3 export_air.py earth $W/air_earth.bin                                  # half a minute
$B climate --land $W/land1152.f32 --out $W/c192 --nx 192 --days 26            # 3 to 4 minutes on 4 threads
$B fine --out $W/c192 --w 2048                                                # half a minute
./draw.sh globe .0194 0 --lon -118 --lat -24 --alt 25000 --fov 31 --el 62 --az 290 --pages 11000:6000
./sheets.sh; ./clips.sh approach; ./clips.sh motion                          # every picture; hours
```
`--pages half:size[:ahead]` lists the square pages in km, coarse to fine. `--el`, `--az` place the star at the point below the camera.
`sheets.sh` also needs `air_mars.bin`, `air_venus.bin`, `air_titan.bin`, `air_hot.bin`, and Mars and hot-giant runs in `$W/mars`, `$W/hot` (`--world mars`, `--world hot --nx 64 --days 14`), with fine pages made with the same `--world`. The clips read `$W/m`, a copy of `$W/c192` with its own fine page.

Third pass: `--sun half:cells:levels:top[:ahead]` stores depth toward the star; `--q` scales the number of steps (0.5 default for motion, 1.5 or more for reference); `--plain 1` leaves out billows; `--ride 1` lets the camera drift with the clouds; `--grain n` changes the grain from frame to frame; `--shafts 1` shadows the air; `--probe x:y` prints what one ray meets. Pages leave out texels that are neither seen nor throw a shadow on what is seen.
