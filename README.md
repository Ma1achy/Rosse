Pictures of procedural remnants, wind bubbles and planetary nebulae (branch `cloud/variety`, notes in `photoreal/docs/objects/variety.md`). All are our own renders. Full-colour PNG.

**Sheets of 100, none picked or left out** (`before-*`: the parent branches; `after-*`: this branch; both developed the same way). Remnants and bubbles come from the Milky Way scene's own population in the order of a hash of their seeds, drawn by the renderer's own shaders in software. An object in `before` is not the same object as its number in `after`: the counts changed. Planetary nebulae are seeds 1 to 100 of the CPU model, the same in both. "After" sheets also show neighbours in the frame.

**`best/` and `worst/`**: twelve each, chosen by eye, 1200 x 1200, numbers as on the sheets.

| Worst | Why |
|---|---|
| remnant 41, 99 | three or four loose patches of a large shell |
| remnant 10, 59 | too faint beside their own bright spots |
| remnant 38, 32 | feathers and ribs where the front leans steeply |
| bubble 21, 38 | a ball with one even texture |
| bubble 29 | a bow lost in front of its neighbours |
| planetary 6, 20, 100 | the bright coin: one disc, one rim |

`rounds/`: remnant sheets on the way: 2 (first 31 with surroundings), 3 (steep curtains and feathers still in).

Light: linear, one exposure each, wide glare from the true brightness, a film curve, a made-up star field. No asinh. Red-pink: H-alpha with H-beta and low ions, reddened by one magnitude of dust for remnants and bubbles. Blue-green: [O III]. The linear frames are too large for git (23 MB each); `photoreal/tools/variety/README.md` has the commands that make them again, bit for bit from the seeds.
