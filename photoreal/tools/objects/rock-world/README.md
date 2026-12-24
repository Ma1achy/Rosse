# rock-world

A dark, hot, high-pressure world of living rock, by light, by heat and by sound. The document is `photoreal/docs/objects/rock-world.md`. Node 22.18 or later, Rust, Python with NumPy and Pillow, ffmpeg for clips.

    node run.ts                                                     # numbers of the air and plans of bodies, to out/nums.txt
    node --test tests/laws.test.ts
    cd draw && cargo build --release && cargo test --release && cd ..
    ./draw/target/release/rock-draw basin out/b size=960x600 spp=8 view=eye+heat+sound at=0.12
    python3 film/develop.py out/b.eye out/b.png stops=-2.4 white=3000       # also .heat and .sound, each with its key
    ./draft.sh person vent                                          # small pictures on one sheet, out/s.png
    ./stills.sh person vent                                         # full ones
    ./clips.sh                                                      # the two clips with their sound

Places: basin, plain, three, person, build, vent, cliff, hill, wake. The planet from orbit: `python3 film/orbit.py out/orbit.png`.

| File | Holds |
|---|---|
| `air.ts` | dense carbon dioxide: weight, sound, light, heat |
| `world.ts` | the planet's record, the spawn rule, the dark, room for life, hills from lives |
| `sound.ts` | what surfaces do with sound |
| `../life-core/lith.ts` | plans of bodies |
| `draw/src/stone.rs` | the solid of a boulder and of a person, seams, hinges |
| `draw/src/people.rs` | waking, walking, standing, holding |
| `draw/src/life.rs` | crystals, living cliff, chimneys |
| `draw/src/land.rs`, `places.rs` | ground and melt; the places |
| `draw/src/trace.rs` | the tracer: light, heat, echoes, lit air |
| `film/` | exposure and keys, orbit view, sound of the clips |

Nothing here says which boulders live. Keep it so.
