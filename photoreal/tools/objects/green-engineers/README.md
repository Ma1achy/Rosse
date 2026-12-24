# green-engineers

The bodies, faces and clothes of the little green engineers. Document: `photoreal/docs/worlds/green-engineers.md`. They take the place of `little-system/people/tupple.body`, which looked like a frog.

```
sh ../little-system/shared.sh        # lays the shared builder and the shared tracer beside, at fixed commits (never changed here)
pip install numpy pillow scipy; cargo build --release
./target/release/green-engineers list x     # eighty people by seed
./target/release/green-engineers cost x     # triangles, bones, bytes
./one.sh a one "seed=37 face=grin pose=grin dress=suit hat=bowl pack at=0,35,90" "ev=1"     # one person into out/a.png
./finals.sh [NAME ...]               # the pictures of the document into out/final
```

| Path | Holds |
|---|---|
| `people/engineer.body` | the body as a record of the shared builder: 19 bones, flesh, what age, sex and weight change |
| `src/face.rs` | a face as one row of numbers, seven named faces, and `felt(courage, fool, danger)` |
| `src/figure.rs` | `Person::of(seed)`, head, hair, cloth, `reach` (a mitten to a place), `cost` |
| `src/gear.rs` | eyes, glasses, collar, pack, clear bowl, hard hat, colander |
| `src/paint.rs` | reflectances by wavelength |
| `src/places.rs`, `src/work.rs` | sheets, and the six places at work |

Keys of `one`: `seed face pose danger courage fool astray dress=bare|overall|suit hat=bowl|hard|colander pack head grey at fine w h spp lens`.
