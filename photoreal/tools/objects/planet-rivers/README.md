# Rivers, falls, lakes

Design, sources, costs, results and faults: `photoreal/docs/objects/planet-rivers.md`. Pictures: branch `cloud/rivers-lakes-images`. Needs Rust, Node 22.18 or later, Python with NumPy and Pillow, ffmpeg for clips. Nothing here is imported from outside; stones, plants and film step are those of `../ground-close` and `../living-ground`, light in water is `../planet-water`.

```
node course.ts make 3 100                                   # the planet's river: about 4 minutes the first time -> out/river.bin
cargo build --release && cargo test --release
sh shot.sh out gravel-bank grow=gravel scale=0.42 spp=8     # a draft; scale=0.84 is 1612 wide; grow= names the plants of bank.ts
sh film.sh out gravel-low clip frames=48 scale=0.42 spp=6
target/release/planet-rivers gravel-bank x scale=0.3 care=1 count=1    # map reads a pixel
```

| File | Holds |
|---|---|
| `site.ts`, `course.ts` | find a river on the globe map; follow it through the nested maps |
| `hydro.rs` | width, depth, speed from flow, slope, stones, gravity |
| `course.rs`, `planet.rs` | a river as one line, bends, share of a pixel; the planet's own river |
| `flow.rs`, `fft.rs` | flow map: volume kept, steady waves, foam |
| `ripple.rs` | ripples carried in patches of place and time |
| `stretch.rs` | section, bars, banks, stones; the surface; what moves |
| `scenes2.rs`, `waters.rs` | kinds of water, cameras, falls, rock face, delta |
| `draw.rs` | paths of light through surface, bed and spray |
| `bank.ts` | plants of the bank |
| `still.py` | takes the sampler's grain out, steered by its own error |
| `queue.sh` | many pictures in a row |
