# creature-generator

A world's numbers and a seed go in; its animals and plants come out with bones, flesh and covering, and they move. Bodies are grown by `../body`, laws of movement and wind come from `../motion`. No packages. The document is `photoreal/docs/objects/creature-generator.md`.

```
cargo build --release && cargo test --release       # ten tests, about half a minute
C=./target/release/creature-generator
$C world sel w7                                     # a world, its two first families, its ways of life with watts and numbers by km2
$C record sel 5                                     # the body record of seed 5 on Sel, with the causes of its sizes: readable, and any body tool can take it
$C sheets OUTDIR sel                                # seeds 1 to 64 as black shapes, grey bodies and covered, with what the filter turned away
$C family OUT.png sel fam=0                         # twelve ways of life of one family beside a person
$C worlds OUT.png sel life=grazer                   # one plan under three pulls and two airs
$C mix OUT.png lyre:1 w5:0                          # two families mixed, and parts lent by name
$C plants OUT.png vesper                            # seeds 1 to 64 of its plants
$C scene OUT.png lyre life=grazer fam=1 at=2        # an animal in its place; secs=6 and OUT.mp4 for a clip
$C line OUT.mp4 w1:walker w2:walker red-deer        # a walk over rough ground: WORLD:SEED, WORLD:walker, or any body record
$C check red-deer outrigger w3:walker               # sliding, sinking, joints, balance, snapping
$C cost sel                                         # seconds and counts by level of detail
python3 label.py SHEET.png 8;  python3 tag.py LINE.png    # names on pictures
```

`w7` is world number 7; `lyre sel vesper terra` are places we have. Set `BODY_KEEP=DIR` to keep grown skins between runs.

| File | Holds |
|---|---|
| `src/world.rs` | the numbers of a world, worlds from a seed, plant growth, `unfit` |
| `src/kin.rs` | laws, ways of life and their food, families, species, mixing |
| `src/form.rs` | a body as lengths, angles and girths, written out as a builder record |
| `src/gait.rs`, `src/rig.rs` | which foot when; bones from planted feet up, as a function of time |
| `src/go.rs` | moving without walking: slither, loop, roll, swim, fly, hang, stand rooted |
| `src/taste.rs`, `learn.py`, `judged/` | the filter, its nine numbers, how its weights were learned |
| `src/dress.rs` | pigment on the skin |
| `src/plant.rs` | plant families, species, growth, wind |
| `src/place.rs`, `src/pic.rs`, `src/sheet.rs`, `src/web.rs` | places, the small tracer, sheets, thin living skins |
| `src/judge.rs`, `examples/probe.rs` | hard measures of a walk |
| `anchors/`, `anchors.ts` | the 36 designs of aliens-2 as builder records |

`imaginedLife` is off unless a world says so (`World::imagined_life`); then `unfit()` still has the last word.
