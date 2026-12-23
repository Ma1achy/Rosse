# Pictures: galaxy census

Made on `cloud/galaxy-census` by `photoreal/tools/objects/galaxy-census/`. Law, sources and gaps: `photoreal/docs/galaxy-census.md` there. Nothing is set by hand but the camera: every galaxy comes from the census, and each sheet keeps one scale and one exposure. `*_linear.npz` holds the linear light at half size (`rgb` × `scale`).

| File | Shows |
|---|---|
| `sheets/sheet_00_gyr_back.png` | 48 galaxies drawn at random from today, in proportion to nature, above 10⁸ Suns of stars |
| `sheets/sheet_03_…`, `sheet_07_…`, `sheet_10_gyr_back.png` | The same, 3, 7 and 10 billion years back. Same exposure: early galaxies really are brighter for their size |
| `sheets/one_life.png` | One name asked at eight ages |
| `sheets/cluster_and_empty.png` | 26 at random from a cluster, 26 from an empty region |
| `sheets/showcase.png` | What the Surprise button would favour with `?census=1` |
| `sheets/live_*.png` | Census galaxies in the live renderer (software WebGPU, 256 px), to check the hand-over |
| `curves/1` to `6` | Census (blue), rules in use today (orange), measurements (black). Numbers in `curves/report.json` |
| `rounds/` | Small pictures from each round, faults included |

## The rounds, and what was wrong
1. Star clusters as equal hard dots, no nebulae, combed texture in dwarfs.
2. Fur-like texture, clumps too weak early on, the edge of the marched ball in view.
3. Dust like curly hair; tails as broad smears.
4. Mergers convince; the clumpy early disc is still too even.
5. First sheet: edge-on dwarfs as needles (a fault of the record, not the picture), tile edges, a ring too perfect.
6. Ten billion years back: ellipticals end as hard balls, an edge-on disc cut off. Labels showed big smooth discs called "irregular".
7. The cluster's giant only 4 kpc in radius (a fault of the record): merger law corrected.
8. The live renderer showed strong bars in dwarfs and clumpy discs (a fault of the record): weakened.
9. Final sheets.

## What still gives it away
Dust is noise, not flow. Arms are too regular in the largest spirals. Edge-on discs lack a separate thin bright layer. Nebulae are there but small at this scale.
