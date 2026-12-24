# space-builders

Things built beyond the ground, grown from records, held to a physical budget, drawn by a path tracer of our own. Rust, no packages; Python with numpy, scipy, pillow (and matplotlib for one chart) for developing. The design is in `photoreal/docs/objects/space-builders.md`.

| Command | Does |
|---|---|
| `cargo test --release` | limits, energy, areas against budget, same picture every time |
| `cargo run --release -- budget` | the table of power, heat, stress and mass |
| `./round.sh "ring span" "w=1920 h=1080 spp=48"` | draws named shots of `shots.txt` into `out/` (`-` for all) |
| `./run.sh NAME SCENE "render keys" "develop keys"` | one picture; `band=near` or `band=thermal` for other bands |
| `./film.sh 168` | the flight to the door; can be stopped and started |
| `./bands.sh "w=960 h=540 spp=10"`, `./relatives.sh` | sheets: six places in three bands; four designs with relatives and mixes |
| `python3 far_view.py out/far` | a star and a galaxy with swarms, seen from far, in two bands |

`records/` holds the builders, `records/peoples/` the peoples (version 1 of `cloud/settlements`). `src/`: `budget` physics, `parts` things that work, `skin` surfaces, `scenes`, `places`, `great` places, `far`, `globe` closed forms, `trace` light, `dials` who built and where.

## Stations and great works (branch `cloud/space-stations`)

- `stations.txt`, `draw.sh "names or -" "keys" [dir]`: the places. `sheets.sh`: all kinds to scale, and mixes. `extras.sh`: eight dates, three bands. `clips.sh in|ride`: the two clips. `motion_sheet.py OUT.png`: how things fall. `caption.py`: writes the label.
- `builders holds`: what stands and how things move. `builders counts`: things in sight. `cargo test --release`.
- `records/kinds.json`: a kind is a list of parts; `{"p": "from", "kind": ..., "only": ..., "size": ..., "move": ...}` borrows parts of another. Document: `photoreal/docs/objects/space-stations.md`.
