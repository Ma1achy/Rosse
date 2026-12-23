# planet-discs-2: pictures

Made by `photoreal/tools/objects/planet-discs-2/` on branch `cloud/planet-discs-2`; design, sources and faults in `photoreal/docs/objects/planet-disc-rendering-review.md` there. Processor reference renders: light transport on a 3D grid, then telescope glare and a film curve.

**Named on purpose:** the star is dimmed 50 times in visible and 200 times in infrared views, as an occulting disc does; the bright centre is held back by local exposure. Near and middle infrared are false colour with the bands listed; millimetre is a temperature scale. Background stars are invented.

| File | Shows |
|---|---|
| `bands.png` | one disc with three planets at 8, 50 and 87.5 degrees, in visible, near infrared, middle infrared and 1.25 mm. Single pictures: `visible-*`, `nir-*`, `mir-*`, `mm-*` |
| `gap-edge.png` | a young planet with its own small disc in the gap it cleared; inner disc and star beyond |
| `over-surface.png` | low over the surface, looking at the star |
| `young-0`, `young-1`, `young-2`, `young-nir` | a young system: ragged envelope, cut cavity, streamers falling in, shadows across the cloud |
| `heavy-0`, `heavy-1`, `heavy-mm` | a massive disc with arms of its own gravity |
| `broken-0`, `broken-1`, `broken-mm` | a tilted inner disc throwing two shadow lanes |
| `seeds.png` | ten seeds, ten systems |
| `approach.png` | far, middle and near |
| `sixty-years.mp4` | 60 years while the camera sinks to the edge: turning lumps, moving shadows, jet knots |
| `speed.png`, `speed-difference.png` | reference, default and cheap settings; their differences at 30 times contrast |
| `rounds/` | one sheet per pass (8 was run at full size and not kept as a sheet) |
| `linear/` | six linear pictures as half floats (`img` x `scale`), to develop again |
| `flow/` | the eight solved flow maps the renderer needs |
