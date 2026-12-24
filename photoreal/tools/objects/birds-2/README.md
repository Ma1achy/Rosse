# birds-2: finished birds

Drake and duck mallard, kingfisher, robin, barn owl, grey heron. Bones and flesh from the shared builder (`../body`), feathers from `../feathers`, flight from `../motion`, developing from `../cinematic-light/develop.py`. Design, sources, numbers and faults: `photoreal/docs/objects/birds-2.md`.

```
cargo test --release
cargo build --release                       # needs a processor with AVX2
./shot.sh robin NAME w=1600 h=1067 spp=64 az=70 -- gain=.8        # portrait into out/NAME.png
./shot.sh heron NAME look=head az=60                              # the head
./shot.sh robin NAME wet=1 | wear=1 | moult=.3 | fluff=1.5 | bare=1 (flesh) | grey=1 | map=1 (tracts) | band=nir
./scene.sh heron NAME spp=200 -- gain=1.7                         # places: heron, kingfisher; off=sun|shafts|mist
./sheet.sh NAME ...                                               # all six on one sheet
./target/release/birds-2 clip owl out/clip from=0 to=72 slow=3 && python3 film.py out/clip 0.6 out/owl.mp4 30
```

`develop.py` needs numpy, scipy and pillow. `on=water` puts ducks afloat; `on=ground` is an empty setting.

| File | Holds |
|---|---|
| `kinds/*.rs` | one file a kind: `record` (measured lengths, outline volumes, bill), `posture`, `tract` (feather sizes by place), `paint` (pigment by feather and place on it), `bare` (horn, skin) |
| `bird.rs` | from record and posture to a bird; the common rule for tracts |
| `flesh.rs` | writes the shared builder's record for this bird and posture, and uses its flesh as the skin |
| `body.rs` | the skin as the coat sees it: distance, way of the feathers, which region |
| `coat.rs` | sows roots, lays feathers, passes them over or under the shut wing, sets the tail |
| `face.rs`, `leg.rs` | bill, eye, lids; shank, toes, claws, web, grip |
| `flight.rs` | bones and feather load from the motion system |
| `trace.rs` | path tracer over barbs and triangles, water, mist, drops |
| `place.rs`, `scenes.rs` | water, twigs, reeds; the two places |
