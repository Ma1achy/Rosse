# Planet weather: reference implementation

Design, sources, costs and faults: `photoreal/docs/objects/planet-weather.md`. Pictures and clips: branch `cloud/planet-weather-images`.
Nothing here draws a picture of its own: `one-world/world` uses these files where they stand (`#[path]` in its `src/main.rs`).

| File | What |
|---|---|
| `src/drops.rs` | drops of six liquids: size, fall speed, extinction, drying, bow angles |
| `src/wet.rs` | how wet a place is now, wet reflectance, hollows that fill and join, rings on water |
| `src/falling.rs` | the weather record of a picture; mist, lifted snow, dust wall; drops, flakes and splashes near the lens |
| `src/lying.rs` | pools and snow on the land's pages; what weather does to a surface |
| `bow.py` | light turned by rain, with both bows, for a liquid |
| `shots/*.rec` | the pictures and clips |

```sh
cargo test --release && cargo run --release          # tests; table of liquids and streak counts
cd ../one-world/world && export W=$PWD/work && sh prepare.sh      # weather, airs, winds
python3 ../../planet-weather/bow.py $W/rain.f32 && python3 ../../planet-weather/bow.py $W/methane.f32 1.284,1.279,1.276 8 1.7 0.03
(cd ../../planet-air && python3 air.py titan $W/titan.air)
S=../../planet-weather/shots
node bake.ts $S/plot.rec 4-25                          # land; PAGE=1024 for titan.rec (6-24) and dust.rec (6-22)
target/release/world draw $S/after.rec out=$W/after.lin && python3 develop.py $W/after.lin after.png fov=66
target/release/world film $S/puddle.rec out=$W/puddle
target/release/world rain $S/front.rec                 # map of where it rains; `bows` lists sunlit shafts by star position
```

Keys of a shot: `rainrate` mm/h at the eye (left out: what the storm gives), `rained=rate:minutes it lasted:minutes since`, `soakmap=1` wetness from the storm's own track,
`steady=rate:base:top:depth` a wide raining deck, `squall=...` a line of storms, `gust=speed:toward`, `shutter` s, `snow` m, `freeze` m (snow above), `lifts` m/s, `mist` 1/m,
`dust=x:y:toward:height:density`, `flash=x:y:height:light`, `rains=methane`, `frost`, `murk` 1/m.
Coarse pages (levels 4 to 12) are the same for `home`, `plot` and `bow`: link them instead of baking again.
