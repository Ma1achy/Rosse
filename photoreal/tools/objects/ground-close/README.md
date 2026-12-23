# Ground close: reference for rocks, loose ground and the bare surface

Design, sources and results: `photoreal/docs/objects/ground-close.md`. Pictures: branch `cloud/ground-close-images`. Needs Rust, Python with NumPy and Pillow, and Node 22 for the two bridges. No packages are fetched.

```sh
cargo build --release
sh shot.sh out/p 0.4 6 shingle mars        # drafts; 0.875 16 for the sheets on the images branch
node land.ts dry                           # once, about two minutes: the solved land under the spot-* places
node wood.ts FOLDER_OF_LIVING_GROUND       # once: trees, plants and leaves for forest-floor (from cloud/living-ground)
./target/release/ground-close film out/clip 216 0.5 6      # frames from 1500 m down to 10 cm
./target/release/ground-close cost mars spot-1m            # counts for a 3024 x 1890 frame
python3 jumps.py out/clip                                   # develops the frames and looks for jumps
cargo test --release
```

Places: `kinds-a kinds-b minerals`, `spot-1km spot-100m spot-10m spot-1m spot-10cm`, `scree-far scree-middle scree-near`, `river-bed shingle pavement pavement-near clay salt`, `tor columns karst honeycomb slate obsidian cinder`, `forest-floor glacier glacier-near snow snow-near`, `mars moon titan europa io`.

A new rock is a new record in `src/kinds.rs`. A new place is a height, a list of loads (law, kinds with their past, how they rest) and a surface, in `src/places*.rs`. Finished shapes are kept in `out/shapes`, named by the code that made them; delete the folder at any time. `m.rs`, `bvh.rs`, `sky.rs` and `scene.rs` are copies from `../living-ground`, which owns them.
