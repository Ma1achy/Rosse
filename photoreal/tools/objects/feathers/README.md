# feathers: feathers as things

Every feather is grown barb by barb and laid on a skin. No textures, no packages. Used by `birds-2`; made for any body that has a skin (`aliens-2` may use it for plumes). Design, sources and faults: `photoreal/docs/objects/birds-2.md`.

```
cargo test --release            # laying, light, folding
```

| File | Holds |
|---|---|
| `pigment.rs` | `Dose` (melanins, carotenoids, sponge blue, melanin stack) and `look`: light sent back, let through and mirrored at any three wavelengths, dry or wet |
| `vane.rs` | `Make` and `grow`: shaft, barbs that hook, part, fray and draw together when wet, down at the base, waxy sheath while growing |
| `lie.rs` | `Skin` (what a body must answer), `Set`, `lay`: a sheet over the skin whose height rises evenly from root to tip |
| `wing.rs` | `Plan` (measured lengths), `Pose` (bones, air load), `build`: flight feathers and all rows of coverts, from shut to spread with one number |
| `plume.rs` | what comes out: `Feather`, `Barb`, `Pt`; and `par` |
| `check.rs` | `crossings`: share of overlaps where two feathers cut through each other |

## Using it

```rust
impl Skin for MyBody { fn dist(..) fn normal(..) fn flow(..) }            // flow: the way feathers point here
let sheet = lay(&body, root, &Set { len: 0.02, half: 0.005, lift: 0.25, roll: 0.09, .. });
grow(Feather { tract, seed, at, .. }, &Make { zip: 0.5, down: 0.3, .. }, &sheet, &mut plume);
let dose = species.paint(&feather, along, across);                        // asked at every hit: a pattern in amounts of pigment
let light = look(&dose, VISIBLE, cos, feather.wet);
```

Rules to keep:

- **One slope.** Neighbours rise at the same rate and lean the same way, like tiles. Then they cannot cross (test: 0.4 % of overlaps against 7 % for random slopes).
- **Paint in amounts.** Colour rules give pigment and layer thickness, never a colour.
- **Paint by the part that is seen.** `Feather::at` and `head` are measured at four fifths of the length, not at the hidden root.
- **Inner over outer.** In a wing each quill lies on the next one outward, shut or spread.

Units: metres, radians, nanometres. A strip (`Pt` to `Pt`) is a flat quad as wide as its barbules reach.
