# Crags: rock faces, cliffs and mountain relief

Design, sources, results and costs: `photoreal/docs/objects/crags.md`. Pictures: branch `cloud/crags-images`. Needs Rust, and Python with NumPy and Pillow. Uses `photo-real`'s files for light, camera, land, water and plants, in place.

```sh
cargo build --release && cargo test --release
./target/release/crags lake 1600 16 out/lake.f32        # or valley: width, rays a pixel, file, [rock cells per pixel]
OLD=1 ./target/release/crags lake 1600 16 out/old.f32   # the walls as photo-real draws them
./target/release/crags rock 2 200 50 38 1600 20 out/r.f32   # kind, metres away, sun degrees round from behind the eye, sun height
./target/release/crags film in 0 800 8 out/in 100       # 5 km to 2 m; film along: a flight past the wall
./crop.sh lake .72,.04,.95,.28 10 part .9               # part of the 3024 wide picture at its true size
LOOK=grey ... | LOOK=flat ...                           # light and form only | colour only
python3 develop.py .5 r                                 # out/r.f32 -> out/r.png, by the light that falls
python3 relief.py NAME=picture.png:x0,y0,x1,y1 ...      # tone, shadow, contrast by size, lines: for pictures and photographs alike
```

| File | Part |
|---|---|
| `relief.rs` | the massif: slopes that rock keeps and debris cuts; true bound on distance |
| `mass.rs` | rock as a solid: blocks of every size, chips, columns; the table of rocks |
| `crag.rs` | rubble, snow, colour from what happened, layers of each rock |
| `net.rs` | skin of pixel-wide triangles from any solid |
| `places.rs`, `main.rs` | lake and valley with new walls; one wall for each rock; films |

To use the rock elsewhere: make a `Relief` from a `Plan`, a `Mass` from it and a `Rock`, a `Crag` from that; ask `at(p, footprint)` for form and `paint(p, normal, footprint)` for colour. A new rock is a new row.

`photo-real` has four small hooks for this (`valley::SHAPE`, `valley::DRAW`, `lake::SCREE`, some fields made public). With none set it draws as before.
