# planet-climate

From a world's record (stars, orbit, tilt, spin, air, relief) to warmth, wind, rain, rivers, soil, plants, snow and ice, and pictures of them from orbit down to standing height. The full account, with sources, checks and open faults, is `photoreal/docs/objects/planet-climate.md`.

Rust, no crates. Land comes from `../planet-land` and grown plants from `../living-ground` (both TypeScript, Node 22). Python with numpy, scipy, matplotlib and Pillow for maps and for developing pictures. Everything written goes to `out/`, which git ignores.

```
cargo build --release
cargo test --release                      # 15 checks, a few seconds
./make.sh terra                           # one world: plates, climate, worn land, final climate, rivers. About 40 s
python3 maps.py terra sheet.png           # warmth, wind, rain, rivers, cover in two seasons
node site.ts out/terra 512 160.7 -4.5 out/terra/range.site     # finer land round one place, 2 to 5 minutes
target/release/planet-climate globe terra --land out/terra/land.f32 --lon 150 --lat 5 --sun 42 --out g.f32
python3 develop.py g.f32 g.png 0.1        # eye | nir | heat, then the star's kelvin
./shot.sh NAME terra range 3.5 --eye 900 --az 36 --el -9       # from the air or the ground
./fly.sh NAME terra range 3.5             # one move from orbit to standing height
```

Worlds: `terra`, `terra-ice` (the same land in an ice age), `swift` (fast spin), `eyeball` (one face to a red star), `dune` (little sea), `twins` (two suns), `winter` (long tilted year), `earth` (Earth's own heights, see `earth.py`).

| File | Holds |
|---|---|
| `record.rs` | the few numbers a world is made from |
| `grid.rs`, `m.rs` | cube of cells, flows between them, multigrid; exact sums, same bits on any number of threads |
| `climate.rs` | warmth, wind, vapour, rain, snow, soil water, currents, cloud: twelve months |
| `rivers.rs`, `delta.rs` | where water runs, lakes, salt; land built at river mouths |
| `life.rs` | `cover()`: shares of ground from climate and place. The one rule for all distances |
| `optics.rs` | the only file that knows how anything looks: eight wavelengths |
| `planet.rs`, `clip.rs`, `stand.rs`, `plants.rs` | height and cover at any place and size; pages round the eye; one tree at a time; grown plants |
| `air.rs`, `weather.rs`, `view.rs` | light through the air, one moment of cloud, the picture |

`noise.rs` comes from `planet-clouds`, `lg/` from `living-ground/draw`.
