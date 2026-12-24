# Sea islands

Land that floats because something holds it up. Code: `photoreal/tools/objects/planet-ocean/src/isle/` (CPU reference, Rust, no outside crates). Pictures and clips: branch `cloud/sea-islands-images`.

**Labels.** SUMMARY (only a search summary of the source was read, not the paper) · COUNTED (by the program) · DERIVED (arithmetic) · PRIOR (memory) · OURS (chosen by eye). No paper was read in full in this job.

---

## 1. In short

1. **One record, one field.** `plan.rs` holds an island as some 25 numbers. Shape, weight, lift, trim, light and life all read the same field, so what is weighed is what is drawn.
2. **It must float.** `float.rs` sums weight and lift over cells of that field and finds how many floats are needed, how deep the island sits and how it leans. A test asks that every kept island closes to 0.2 %.
3. **The one invented rule:** a colony grows shut tubes of lime and skin, *quills*, a chamber at a time, and fills them with gas. All else follows: cliffs are quills of long ago fused by reef; a fringe of young ones stands out of the sea round the rim; a side that sheds its quills goes down.
4. **Three kinds of lift:** pumice or gassy peat (Earth's own), quills, and one old animal that is itself a float.
5. **One island, all views.** Places of plants and animals come from the ground's own triangles and the seed, never from the camera.
6. **One path of light** through air, surface, water, leaf and rock (`see.rs`). A clip moves the rays, not the shapes.

## 2. What was there before, and what is new

| Job | What it has | Kept | Not repeated |
|---|---|---|---|
| alien-seas-2, `rafts` | a thin drifting mat, a sheet .5 m thick, seen only from below | roots, tufts, fans, baskets, curtains, hangers, shells, the whole animal builder and its food web, water, waves | the mat |
| wild-worlds, `aloft` | rafts of gas bags with gardens, high in a giant's air | the thought that lift is paid for by volume | bags in air |
| cinematic-light | the developing step | used as it is, an unchanged copy | - |

