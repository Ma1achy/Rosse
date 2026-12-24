# body: the shared body builder

**Interface, first version (24 December).** One text record goes in; out come skeleton, muscles, fat, skin, landmarks and hard parts, at rest or in any pose. It is for animals-2, birds-2, aliens-2 and the cousins of Earth's animals. No packages.

```
cargo build --release && cargo test --release
./target/release/body records/red-deer.body male=1 rut=1 cond=.2 seed=7 pose="humerus.l 20; radius.l 60; neck* -8" out=stag.bdy shot=a.png,40:8 shot=m.png,side,all,0,muscles
```

```rust
let b = Body::grow(&text, &|name| read(name), Who { seed: 7, male: 1.0, ..Who::default() });   // record -> animal
let s = b.skin(1.0);                       // resting skin: s.m (points, triangles, normals), s.b (bone weights), s.hide, s.flow, s.part, s.fat
let fr = b.bones.pose(&b.pose_text("radius.l 60"));      // or b.bones.follow(...) for joints that the motion module found
let now = b.posed(&s, &fr, &tone);         // now.p, now.n: same points, moved flesh, slid and folded skin; now.squeeze: how much and which way it is pushed together
let hard = b.hard(&fr, 1.0);               // eyes, ears, hooves, claws, horns, antlers as meshes with uv
let f = b.field(&fr, &[]); f.at(p);        // distance to the flesh at any point
b.mark("nose", &fr);                       // a named place and its frame
```

Other languages: `out=FILE.bdy` writes named number lists (layout at the top of `src/out.rs`): `rest p n t weight weight-bone flow fat thick slack squeeze part frames`, `bone:NAME`, `part:NAME`, `mark:NAME`, `ear:NAME:p` and so on. Point k of `rest` and of `p` is the same place on the skin, so a coat is planted once and carried.

**Units:** metres, kilograms, degrees. x forward, y left, z up, ground at 0.

## Who

`male age old cond winter rut seed`: `age` 0 newborn to 1 grown, `cond` -1 starved to 1 fat. The record says what each does through `mod` lines, so a record can add its own rules.

## The record

One thing a line: `kind name words key=a,b,c`. `#` starts a remark. Indented lines belong to the line above. `~` after a name makes a left and a right one. A later line with the same kind and name replaces the earlier.

| Line | Words and keys |
|---|---|
| `body NAME cell=` | size of the first net, metres; about 1/230 of the height. All small distances go with it |
| `use NAME scale= skip=` | another record first, its flesh times `scale` |
| `bone NAME PARENT` | `len`, `dir` (degrees in side view: 0 forward, 90 up, -90 down, 180 back), `splay` outward, `from=t,f,o` on the parent (else its end), `r=start,end` or `r=start,middle,end` gives it bulk, `range=flex,flex,abduct,abduct,twist,twist` from rest, `front=x,y,z`. Parent `-` is the root |
| `chain NAME PARENT n=` | the same, n bones in a row, `dir` a list along it |
| `loft NAME kind=bone\|organ\|fat k=` | sections as indented lines: `BONE t up down halfwidth [square-up square-down] f= o=` |
| `muscle NAME P : P : P` | each P is `BONE t f o`. `w=` half widths along it, `t=` half thickness, `belly=`, `tend=` tendon shares at both ends, `roll=`, `lie=PARTS hold=` to rest on other flesh |
| `sheet NAME ... lie=` | a wide flat muscle that raises what it lies on |
| `knob`, `ball` `NAME BONE t f o r=a,b,c` | bony point, soft ball |
| `cut` (like loft), `groove` (like muscle) | taken away: nostril, mouth line, gill |
| `swell`, `dent`, `pad` `NAME BONE t f o r= amp=` | a soft push out or in; `pad` counts as fat |
| `eye NAME BONE t f o` | `r yaw pitch tilt open h=up,down lid` |
| `ear hoof claw horn antler NAME BONE t f o` | keys above each function in `src/parts.rs` |
| `skin BONES thick= gap= slide= edge= flow=` | hide by bone: thickness, how far it may span off the flesh, how freely it slides, triangle size, way the coat lies |
| `fine NAME BONE t f o r= edge=` | smaller triangles round a place |
| `vein NAME P : P r= show=` | shows in lean animals |
| `mark NAME BONE t f o` | a named place; marks called `foot...` stand on the ground |
| `mod STATE NAMES FIELD x` | times x when the state is 1, or `+x` added. States: male female young grown old thin fat winter summer rut |
| `vary NAMES FIELD sd [add]` | seeded difference between animals |

`t` is the share along a bone; `f` metres to its front, `o` outward. The front of a limb bone is forward; of spine, neck and head it is the back and brow.

## How it works

Flesh is a set of tubes joined by soft minima. A muscle is a tube between ties on bones: when the ends come together it thickens, and its volume stays the same (tested within 3 %). Skin starts as a net over the flesh and is pulled tight: it rests on what stands out and spans the valleys up to `gap`. In a pose the bones carry it, then it is laid back on the moved flesh with edges that resist stretch more than squeeze, held in place by `1 - slide`. Where it stays squeezed it folds across the squeeze; thick skin makes long folds.

No history: any pose can be asked for directly. A deer of 138 000 points grows in 23 s on four cores and takes a pose in 5 s (measured); `fine=1.5` is four times quicker and good enough for shaping.

**Known fault of this version:** skin crumples at strongly folded joints (dark scraps at elbow and fetlock). The interface will not change when that is mended.

Records: `red-deer` (worked on), `lizard pigeon trout six-legs` (plans only, to show the range). `cargo run --release --example jumps RECORD` finds places where flesh is torn.

## Thin skins without bones (`src/film.rs`, added by cloud-life)

| Line | Words and keys |
|---|---|
| `cell NAME` | a gas cell held by ribs: `gores lobe twist t skin n nv`, with sections as indented lines `BONE t radius-front radius-out [shift]`; radius 0 shuts an end |
| `film NAME CHAIN : CHAIN` | a sail or curtain between two chains: `billow scallop holds trim (how far the hem is drawn back between the two tips) ripple from=a,b t skin n=along,across` |
| `cord NAME CHAIN` | a thread or tentacle: `r=start,..,end beads bulge skin n nu` |

`film::films(&body, &frames, fine, &state)` gives them as meshes that follow any pose; `state` says how full each cell is and how far it is squeezed.
