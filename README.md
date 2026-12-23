# Jets, second job: pictures

Drawn by `photoreal/tools/objects/jets-2/` on the branch `cloud/jets-2`. **The gas is solved** (3D flow with cooling, or with a magnetic field), its light follows from what the flow did, and the result is marched and photographed: linear light, glare with wide wings, exposure, film curve. No survey stretch, no painted noise on a shape. Background stars and galaxies are invented. All views are 1600×900.

| File | Shows |
|---|---|
| `youngstar-1.png` | A young star's whole flow, by eye (red hydrogen, orange-red sulphur, green-white oxygen at the fastest shocks). About 0.18 light year a side |
| `youngstar-6.png` | The same through line filters: sulphur red, hydrogen green, oxygen blue |
| `youngstar-2.png`, `youngstar-3.png` | The inner third of another star's flow: by eye, and through filters. Disc shadow with soft edges, starlight on dust, bows with caps, old wings |
| `youngstar-4.png`, `youngstar-5.png` | The same, near the star |
| `front-1.png`, `front-2.png` | One old front filling the frame: by eye and through filters |
| `double-1.png`, `double-2.png` | Powerful radio doubles: 0.15, 1.4 and 8 GHz as red, green, blue over an optical field. In 1 the two sides are two different solutions; in 2 the second side is the first turned round |
| `xray-1.png`, `xray-2.png` | Hot gas round `double-2` in X-rays, and divided by the undisturbed gas: hollows and the shocked shell |
| `plume-1.png` | A slow source: bright near the galaxy, then wide plumes that fade; two different solutions for the two sides |
| `tail-1.png` | Two jets bent by the wind of a moving galaxy |
| `m87-1.png`, `m87-2.png` | A kiloparsec jet at 20 degrees: by eye, and in radio (wider, with wound edges) |
| `litcone-1.png`, `litcone-2.png` | A galaxy's gas lit by a hidden nucleus: with starlight, and lines only |
| `seeds-young.png`, `seeds-double.png`, `seeds-plume.png`, `seeds-tail.png` | Ten seeds of each kind, at lower resolution |
| `clip-young.mp4` | 11 s, 62 years: fronts leave, brighten, spread and fade |
| `clip-tail.mp4` | 10 s, about 8 million years: tails tearing in the wind |
| `compare-ways.png` | One source four ways: full solve, coarse solve, coarse solve with carried detail, closed forms |
| `cost-settings.png` | Reference, default, cheap; below, the difference raised 30 times |
| `linear/` | Linear light of the main views (half floats, `im` × `scale`), to develop again |
| `rounds/` | r1 to r10, one small sheet a round |

Lobes, tails and hot gas cannot be seen by eye. Those pictures show radio and X-ray light.

| Round | Worst faults | What fixed the cause |
|---|---|---|
| 1 | stars like lamps; beam near the star invisible; both sides mirror images | field scale; stronger, faster pulses; own gas for each side, shared launch dates |
| 2 | box edges visible; fronts smooth as glass | outer gas continued by its own rule; jet uneven across its width |
| 3 | slab of dust with an edge; radio lobes thin, beam too bright | cloud that ends softly; lighter jet; the two lobes push on each other |
| 4 | front blurred; galaxy gas in blobs; beam still outshines the lobe | twice the cells for the last part of the run; finer gas; electrons shine only after a shock |
| 5 | front cut by the box; lit gas too dark | framing and fade; exposure |
| 6 | straight upper edge on the old wings | wider fade |
| 7 | M87-like jet a row of blobs without a jet | its own long box inside its old hollow |
| 8 | the first try kinked into the wall | heavier, faster beam; it now has wound edges and knots |
| 9 | slow sources ended in bright caps | beam barely faster than sound; the single view is right, but the ten seeds were **no better**: the coarse grid had widened their beams and doubled their power |
| 10 | the seeds again | finer grid, weaker jets: seven of ten now fade outward, three keep a cap |
