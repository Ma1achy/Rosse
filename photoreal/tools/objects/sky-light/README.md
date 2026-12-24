# Sky light: CPU reference

Design, numbers and faults: `../../../docs/objects/sky-light.md`. Sources: `light-rendering-review.md` there. Pictures: branch `cloud/sky-light-images`.
Rust without crates; Python 3 with NumPy, Numba and Pillow; Node 22. Air, clouds, fog, weather and ground are the code of the sibling folders, compiled in by path and not changed.

| File | What | Exact or approximate |
|---|---|---|
| `inputs.py` | air records and drop phase functions at four bands | exact for round drops; records PRIOR |
| `src/ice.rs` | light through six-sided crystals | geometric optics; diffraction as one lobe |
| `src/phase.rs` | phase tables, how to draw from them, the table of small bends | exact in the small-angle limit |
| `src/field.rs` | the scene both sides read | cloud law tested equal to planet-clouds |
| `src/truth.rs` | the tracer, backward and forward | without bias but for the four things it names |
| `src/grid.rs` | the light grid | approximate; errors in the notes |
| `src/diffuse.rs` | diffusion, plain and flux-limited, for the bake-off | approximate |
| `src/look.rs` | the march from the eye, with every method of the bake-off | approximate |
| `src/scenes.rs` | the places | - |
| `gpu/sweep.wgsl`, `gpu/check.mjs` | the grid's pass as a shader, and its check in Chromium | equal to the reference to 1e-4 |
| `slab1d.py` | a slab with 40 streams: how good scaling can be | exact to its streams |
| `bench.sh`, `bakeoff.sh`, `score.py` | truths, methods, errors by region | - |
| `curves.sh`, `curves.py`, `curveplot.py` | error against work | - |
| `shots.txt`, `shots.sh`, `pair.py`, `camera.py` | pictures; truth, ours and error side by side | - |
| `clip.sh`, `clipfilm.py`, `flicker.py` | noon to night, and what flickers | - |

```sh
python3 inputs.py                                # out/*.air, out/*.ph: half a minute
cargo build --release && target/release/sky-light ice
node ../planet-clouds/relief.ts -82 27 45 900 out/R1.f32; node ../planet-clouds/relief.ts -70 -8 45 900 out/M1.f32 mars
cargo test --release                             # about a minute
target/release/sky-light pic heap out/heap.lin w=640 h=360 spp=4 && python3 camera.py out/heap.lin out/heap.png
target/release/sky-light truth heap out/heap-truth.lin w=240 h=168 spp=300
target/release/sky-light export heap out/block.f32 cell=4 && NODE_PATH=$(npm root -g) node gpu/check.mjs out/block.f32
```
Views from orbit need planet-clouds' weather in `out/w`: in `../planet-clouds`, `node land.ts 1152 L`, `node land.ts 2048 out/land2k.f32`, `planet-clouds climate --land L --out out/w --nx 192 --days 26`, `planet-clouds fine --out out/w --w 2048` (6 minutes).
`TELL=1` prints passes and seconds. Options: `how=grid,now,oct,slab,bounce`, `by=lines,cold,six,p1,fld,dark`, `cell=` width factor, `tol=`, `most=` passes, `fine=` steps, `near=` steps to the star, `bend=1`, `disc=1`, `el=`, `az=`.
`.cargo/config.toml` builds for this machine's processor; delete it for a portable program.
