# birds

Design, sources and faults: `photoreal/docs/objects/birds.md`.

```
cargo test
cargo run --release -- portrait mallard OUT.raw how=swim az=62 spp=24     # swim stand walk fly glide land run upend sleep preen dry dive plunge stoop
cargo run --release -- outline OUT w=300 h=270                            # add "fly" for gliding shapes
cargo run --release -- herd OUTDIR what=drawn                             # drawn, one (kind=...), imagined
cargo run --release -- scene lake OUT.raw places=DIR                      # lake marsh wood need places.ts first; cliff geese murmur takeoff glide dive do not
cargo run --release -- cost
node places.ts DIR lake,marsh,wood                                        # grows the plants with ../living-ground, about 1 GB
python3 sheet.py film OUT.raw OUT.png
```

A bands switch is `band=vis|nir|uv|heat`. A chick is `chick=0.1`, a hen `hen=1`.

| File | Holds |
|---|---|
| `genome.rs`, `kinds.rs` | the record; founders and kinds; imagined kinds, off by default |
| `pigment.rs` | pigments and layers to light at any wavelength; heat |
| `body.rs`, `pose.rs` | outline in feathers, waterline; poses and motion |
| `plumage.rs`, `wing.rs`, `parts.rs` | coat, wings, tail; bill, eyes, feet |
| `grow.rs` | one posed bird at the detail its size asks for |
| `water.rs`, `draw.rs` | ripples and wakes; reference path tracer |
| `live.rs`, `scenes.rs`, `stage.rs` | needs, numbers, flocks; places; single birds |
