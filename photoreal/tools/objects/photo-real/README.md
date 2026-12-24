# Photo real: three places drawn whole, and the parts they share

Design, sources and results: `photoreal/docs/objects/photo-real.md`. Pictures: branch `cloud/photo-real-images`. Needs Rust, and Python with NumPy and Pillow; Node 22 with Playwright for the WebGPU check. No Rust packages.

```sh
cargo build --release && cargo test --release
sh shot.sh a 1200 16 draft                 # a valley, b wood, c lake: width, rays a pixel, name -> out/draft.png
STOPS=0.3 sh shot.sh b 1600 96 wood        # half a stop up or down in the development
sh shot.sh a 1200 16 plain grey            # one grey for all: light and shape only.  flat: colour only
CROP=.3,.3,.7,.7 sh shot.sh a 1600 64 part # only this part of the picture
ASK=".5,.4;.2,.6" ./target/release/photo-real a 600 1 out/x.f32     # what the eye meets there
TRUTH=1 ... | PLAIN=1 ...                  # every bounce traced | no learnt directions
./target/release/photo-real film 1280 16 out/film 72                # the walk, linear frames
./target/release/photo-real parts out/parts.bin && node gpu/check.cjs   # WebGPU form against this one
python3 measure.py picture.png ...         # contrast by size, slope, blacks: for pictures and photographs alike
python3 raw.py out/x.f32 out/raw.png .3 .3 .7 .7                    # raw light beside the finished picture
```

| File | Part |
|---|---|
| `air.rs`, `cache.rs` | light: sun, sky, air, thin cloud; light kept in the world, directions learnt |
| `rock.rs`, `tint.rs` | steep rock as form; colour from what happened to it |
| `stone.rs`, `contact.rs` | broken stone; soil that rises against it |
| `camera.py` | lens, exposure, white, noise, curve |
| `gpu/parts.wgsl` | the shared parts for the live engine, one error knob |
| `plant.rs` | leaves, fronds, moss, bark, stems, crowns, grass |
| `valley.rs`, `wood.rs`, `lake.rs` | the three scenes |
| `draw.rs`, `scene.rs`, `noise.rs` | the path tracer, no denoiser. `m.rs` and `bvh.rs` come from `ground-close` |
