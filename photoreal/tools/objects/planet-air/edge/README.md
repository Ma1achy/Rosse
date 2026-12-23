# Edge: air that belongs to a place

Planets' air from orbit, at the edge, from 10 km and from the ground, with haze that changes from place to place. Design, measurements and cost: `photoreal/docs/objects/planet-air.md`, second part. Pictures: branch `cloud/planet-air-2-images`.

Clouds, weather and land are **used, not copied**: `ext` must hold (or link to) `photoreal/tools/objects` of `cloud/one-world-2`.

```sh
mkdir -p $W/tree && git archive origin/cloud/one-world-2 photoreal package.json src | tar x -C $W/tree      # W: the work folder, about 25 GB
ln -sfn $W/tree/photoreal/tools/objects ext
(cd ext/one-world/world && sh prepare.sh)                       # weather, cloud grains; its last step, winds of other shots, is not needed
(cd ext/one-world/world && node bake.ts shots/coast.rec 4-16)   # land pages; then the same for the other records, see prepare-land.sh
for w in earth ash mars titan venus hot moon; do python3 airs.py $w $W/airs; done
cargo build --release && cargo test --release
python3 draw.py ROUND SCALE [name ...] [key=value ...]          # pictures of shots.py into $W/pics/ROUND
python3 draw.py redo ROUND SCALE [name ...]                     # develop kept light again
```

The first picture of a world solves its light field: seconds to a minute for most, some 20 minutes for Venus. The first of Earth also makes the haze field, half a minute. Both are kept in `$W/airs`.

| File | What | |
|---|---|---|
| `airs.py` | what is even (gas, ozone), four kinds of haze, and the four cases the light field is solved for | records PRIOR |
| `src/haze.rs` | Earth's haze field by following simulated air backward; its fine map; its shade | sources OURS, means after published ones |
| `src/worlds.rs` | haze of Mars (simulated wind), Titan, Venus, a hot giant, a thin-aired moon | from descriptions |
| `src/march.rs` | the march; cloud light is one-world's | air within 5 % of Monte Carlo at the edge |
| `src/paint.rs` | camera of a flat planet, land, sea, star's disc; `profile`, `patch`, `strip` | sea and land shading are stand-ins |
| `src/glow.rs` | airglow shells | strengths PRIOR |
| `src/load.rs` | one shot to one scene | |
| `film.py` | glare, the star's own light as white, one exposure rule, film | curve OURS |
| `limb.py` | the edge against Monte Carlo (`truth`); profile chart (`plot`) | |
| `fieldview.py`, `stripcheck.py`, `sheet.py` | maps of a field; error between two pictures; contact sheets | |

Commands of the program: `draw`, `field` (numbers for `fieldview.py`), `profile` (light against height at the edge), `patch` (reflectance from above over sea, sand, forest), `strip` (the fast tables against every pixel).

Main keys of a record or shot: `world`, `lon lat` of the site; `x y` metres from it, `alt`; `az pitch` or `edge=A` (degrees above the planet's edge); `fov roll`; `sun saz` star height and bearing **below the camera** (`sunsite=1`: at the site); `flat` flattening; `even=a:b:c:d:H` one haze for all places, for comparison; `clouds shafts glow moon fog storm volcano billow heat soil`; `fieldw fieldz` size of the field; `q` step quality; `aa` marches a cloudy pixel.

Needs numpy, scipy, numba, Pillow, matplotlib, pytest, Node 22, Rust.
