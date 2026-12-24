# alien-technology: what the six peoples make and use

Design, sources and faults: `photoreal/docs/objects/alien-technology.md`. Node 22.18 or later, no packages; Rust for the tracer in `../living-ground/draw` and the body skins in `../life-core/flesh`; Python with NumPy, SciPy and Pillow for the film step. Under `imaginedPeople`, off by default.

```
(cd ../living-ground/draw && cargo build --release); (cd ../life-core/flesh && cargo build --release)
node --test tests/tech.test.ts                       # KEEP=1 writes tests/bits.json anew
node run.ts out study n=noon-engine who=1            # one thing; grey=1, state=broken, years=300, t=1.2, kin=3
node run.ts out terrace                              # a place of places.ts
node run.ts out seeds                                # 48 new things by seed; the refused are named
sh times.sh rolling-jar                              # new .. a million years
node film.ts out/film engine 77                      # a clip, frame by frame
node sound.ts noon-engine 9.6 out/engine.wav
node outlines.ts out/o.pgm && python3 label.py out/o.pgm out/o.json out/outlines.png "words"
```

| File | Holds |
|---|---|
| `records/` | one file for each thing, and the index |
| `clock.ts` | sine, power and logarithm from + - * /; every way to move |
| `tree.ts` | worlds, bodies, abilities; what a people can come to know, and what bars the rest |
| `stuff.ts` | looks, weights, the skill each needs, and what time does |
| `parts.ts` | the shared pieces |
| `thing.ts` | the builder: sums, frames, links, breaks, mends, ageing, weight, faults; relatives, refits, loans |
| `compose.ts`, `invent.ts` | new machines from old parts; the measures that refuse |
| `views.ts`, `places.ts`, `remains.ts`, `crowd.ts` | pictures |
| `film.ts`, `sound.ts` | clips and sound |

Copy `records/rolling-jar.json` to begin a new thing. `wrong(thing)` says what its people could not have made.
