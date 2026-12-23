# Many suns

Light from any number of sources at every point, partly covered suns, eclipses, star systems on orbits. Design, sources, errors, cost: `photoreal/docs/objects/many-suns.md`. Pictures: branch `cloud/many-suns-images`.

| File | What | |
|---|---|---|
| `src/share.rs` | seen part of a limb-darkened disc behind any covers, by level strips | error in the document |
| `src/suns.rs` | sources, covers, rings, planets with air; **`List::at`**, the one light function; ranking | |
| `src/shade.rs` | how far sky light wanders; sky light under a moon's shadow | APPROXIMATE |
| `src/star.rs` | star light and edge darkening by wavelength | black body; the Sun's edge from tables |
| `src/orbit.rs`, `src/system.rs` | nested orbits, limits for lasting layouts, seeded systems, presets, tree to light list | EXACT orbits, no pull between pairs |
| `src/climate.rs` | heat by latitude from all stars, small climate, numbers for the weather simulation | APPROXIMATE |
| `suns.wgsl`, `suns_check.wgsl` | the same share for the live renderer, and the pass that tests it | |
| `src/wood.rs` | trees over a path: leaves as covers | trees are a stand-in |
| `src/space.rs` | ringed giant, Earth before the Sun, red moon, close pair | |
| `py/corona.py`, `py/rings.py` | maps from `cloud/stars-look-3` and `cloud/rings-ice` | |
| `py/charts.py`, `py/clip.py` | diagrams, clips | |

The joined world (`../one-world/world`) includes the first five files by path and is lit by them.

```sh
cargo build --release && cargo test --release && node --test tests/wgsl.test.mjs     # the last needs Playwright's Chromium
python3 py/corona.py STARS_LOOK_DIR $W/corona.f32; python3 py/rings.py RINGED_GIANTS_DIR $W/rings.f32
target/release/many-suns saturn $W/home.air $W/rings.f32 out.lin fov=20              # then ../one-world/world/develop.py out.lin out.png ev=0
target/release/many-suns wood $W/home.air floor out.lin es=1.03 ex=.18 ey=.12        # leaf light in a partial eclipse
cd ../one-world/world                                                                # its README says how to make $W
target/release/world draw shots/eclipse.rec out=$W/ecl.lin                           # also shadow, twosuns, farstar, twosuns-nir
target/release/world series shots/eclipse.rec out=$W/clip frames=84 vary=ex:-1.6:1.6 ease=2.6
```

Record keys added: `suns=el:az:kelvin:half-width deg:light;...`, `lift_suns`, `eclipse=size:x:y` with `es ex ey` (all in the first sun's half-widths), `corona=FILE`, `system=PRESET` with `when=DAYS`. Another band: `ROSSE_BAND=.76:1.06 python3 airs.py home $W/nir.air`.
