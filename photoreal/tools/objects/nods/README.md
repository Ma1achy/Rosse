# Nods: records, rule and drawings

Contains spoilers. Document: `photoreal/docs/worlds/nods.md`.

- `records/*.json`: one nod each. Sources are named only in the document.
- `nods.ts`: which nod is where and when. `nodAt(seed, host, all(), { on, much })`, `home`, `spot`, `open`, `next`, `page`, `relative`.
- `node --test tests/*.test.ts`
- `draw/`: offline drawings. `cd draw && cargo build --release`, then `./run.sh NAME "w=960 h=540 spp=12"` (needs NumPy, SciPy, Pillow). Shots and exposures: `shots.txt`. `label.py` writes the words on the pictures.
- Uses unchanged files of `space-builders` and `cinematic-light`; when those branches are merged, theirs count.
