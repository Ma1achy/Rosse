# Object speed: pictures

Drawn by `photoreal/tools/objects/object-speed/` on the branch `cloud/object-speed`, with the renderer's own shaders in software WebGPU. Design, counts and errors: `photoreal/docs/objects/object-speed.md` there. No picture says anything about frame time.

The comparison sheets have four panels, each 1600 x 900: the original renderer of the branch that owns the look; the shared march at its default setting; their difference in exposed light, 3 times; the same, 30 times (grey: no difference). Star fields are made up.

| File | Shows |
|---|---|
| `disc.png` | feeding disc of a dwarf nova, gas only (no stream, wind or companion) |
| `lit.png` | disc lit by its own centre. Ours is 10 % too dark, with fewer torn blobs at the rim |
| `hole.png` | the disc 46 GM/c2 from a black hole, X-rays as colours, light paths bent |
| `jet_whole.png`, `jet_lobe.png` | a young star's jet; the lobe with one ray for 3 x 3 pixels |
| `shell.png` | an old supernova remnant, against small even steps |
| `sizes.png` | all three from 240 pixels in radius down to 2; the light stays the same |
| `crowd.png` | 300 objects at once, 6 to 40 pixels across, enlarged twice; brightness of the three kinds evened out by hand |
| `disc_turning.webp` | the disc over 36 frames, 0.15 of an orbit at its rim |
| `linear/*.npz` | the same sheets as linear light, half precision: `ours`, `theirs`, `shows` (what still shows behind), `white`, `stops` |

Pictures of the rounds in between were overwritten while working and are not here; the document lists the faults found on the way.
