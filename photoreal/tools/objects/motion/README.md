# motion: how everything alive or loose moves

One module that takes a form (joints, sizes, weight), a world (gravity, air, ground, wind), a seed and a time, and says where every part is. Forms stay with the jobs that make them. No packages, no files, no clips. The design, sources, measurements and faults are in `photoreal/docs/objects/motion.md`.

```
cargo test --release                 # rules for walkers, fliers, groups, plants, loose things
sh build.sh && node --test tests/motion.test.ts   # motion.wasm for TypeScript, and its test
sh others.sh                         # only for the films: bodies from the other branches, in film/others (not committed)
cd film && node forms.ts out/forms tree && node forms.ts out/forms meadow && node forms.ts out/forms beast
cargo build --release --features others && ./target/release/motion-film deer-walk out     # one film; `sheet.sh deer-walk 30 4` a contact sheet of every 30th frame
```

| File | Holds | State kept |
|---|---|---|
| `walk.rs` | `Walker`: any number of legs, starts, stops, turns, feeding, lying, flight; `gait`, `lag`, `push`; `Mark` to take up a walk in the middle; `plain` for far bodies | 384 B for four legs, 576 B for eight, and the tail |
| `limb.rs` | `Limb`: a leg of any number of joints reaches a point and keeps its way of bending | none |
| `late.rs` | `Chain` (tail, ear, thread, tentacle, vine), `Sheet` (cloth, tissue), `Soft` (belly, dewlap) | 24 B a point |
| `alive.rs` | breath, blink, gaze, ear flick, shifting weight | none |
| `fly.rs` | `Bird`: stand, leap, climb, cruise, glide, bank, hover, land; wings that bend; skins that belly | 168 B |
| `group.rs` | `Group`: shoals and flocks that part, pass on fear and close | 32 B a member |
| `swim.rs` | body wave, limp rays, `Giant` (rowing paddles), `Jelly` (a bell that pushes and coasts) | none for the giant; 56 B for a bell |
| `wind.rs` | `Wind`: 26 waves on the mean wind; `felt` is a spring's exact answer to them | none |
| `plant.rs` | `Tree` (one spring for each limb), `leaf`, `blade`, `hang`, `Surge` for weed and sea fans | none |
| `loose.rs` | falling leaves, dust, snow, spray, stones | none |
| `detail.rs` | shares of near, middle and far motion by size on screen | none |

## Calling it

```rust
let mut w = Walker::new(build, seed, g, x, y, yaw, &ground);        // `Build`: legs as lists of joints from the hip, neck, tail, mass
w.run(t + DT, &ground, &|t| Order { speed: 1.2, yaw: 0.3, ..Default::default() });
let f = w.frame(t);                                                 // any t inside the last step: joints of every leg, neck, head, tail, breath, lids, ears
let (p, axes) = f.back(s);                                          // place and turn along the back, s -1 at the last hips .. 1 at the first
```

- **Units** are metres, kilograms, seconds and radians. x forward, y left, z up.
- **Steps** are 1/120 s for bodies and 1/30 s for groups, whatever the frame rate. A frame reads between two steps by a cubic, so 24, 60 and 144 frames a second give the same body at the same time (tested).
- **Motion vectors:** ask for the frame at both times and carry the vertex with both. Planted feet give exactly zero.
- **To start in the middle:** `enter(mark)` puts the feet where the clock says they fell; the rest settles in two strides, the trunk to under half a millimetre, the feet to under a centimetre.
- **To drive your own skeleton**, see `film/src/pairs.rs`: `Deer::pose` hands a frame to the bones of `animals`, `takeoff` to the birds' pose, `Beast::pose` to `life-core` bodies.
- **Wind:** `planet-wind` stays the source of the mean and the gust strength. This module makes the waves near the eye from them.
