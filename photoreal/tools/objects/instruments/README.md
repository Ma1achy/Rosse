# Instruments

Things that look, listen and send, grown from what must be noticed, where, and by whose hands. Method, checks and limits: `photoreal/docs/objects/instruments.md`.

    cargo build --release
    ./target/release/instruments table          every record with its plan
    ./target/release/instruments views          what cloud/observe needs to look through each
    ./target/release/instruments cost           triangles by width on screen
    ./target/release/instruments seeds          48 drawn records
    ./shot.sh NAME SCENE "render keys" "develop keys"     one picture into out/ (shots.txt holds ours)
    ./look.sh NAME "id id 7 8"                  small studio pictures of records or seeds
    python3 outlines.py out/outlines.png        black outlines to scale
    python3 sheets.py seeds|kinds|kin|bands|through OUT_DIR
    cargo test --release

| File | Holds |
|---|---|
| `records/` | 58 records, `index.json`, peoples |
| `src/need.rs` | record, hands, the laws, plan, views |
| `src/kit.rs` | parts for any instrument |
| `src/ground.rs` | ours on the ground |
| `src/space.rs` | craft |
| `src/others.rs` | for those who feel warmth, sound, charge, touch, or live under cloud |
| `src/sky.rs`, `src/clock.rs` | clear sky and dusk; orbits, glints, nights, roofs, arrays |
| `src/grow.rs` | plan to shape, mixing, relatives, draws, lent parts |
| `src/scenes.rs` | places and hours |

A record: `need` {signal, wave (m), sharp (arc seconds), faint, field (degrees), aim}, `place` {where, sun (W/m2), home (m)}, `step` (stone, bronze, brass, iron, now, next, far), `craft` (any number of the step, moved), `people`, `switch`, `seed`, and `parts` {add, swap} for things lent by others.
Needs `../space-builders` beside it, and Python with numpy, scipy and pillow for developing.
