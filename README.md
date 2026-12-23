# Object speed, second round: pictures

Drawn by `photoreal/tools/objects/object-speed/` on the branch `cloud/object-speed-2`, with the renderer's own shaders in software WebGPU. Design, counts, errors and faults: `photoreal/docs/objects/object-speed.md` there. No picture says anything about frame time. Star fields are made up.

| File | Shows |
|---|---|
| `few_disc_turn.png`, `few_hole_turn.png`, `few_jet_slow.png`, `few_shell_slow.png` | six panels of 1600 x 900 after 13 moving frames: one ray a pixel; a ray for 4 and for 8 pixels with the last frames reused; plain lower resolution with as many rays as the last; the default less one ray a pixel, 3 and 30 times |
| `turning_disc.webp`, `turning_hole.webp` | 48 frames: one ray a pixel beside the default |
| `curves.png` | error and fine detail against rays |
| `light_lit.png`, `light_disc.png` | the darkness of the lit disc cured: the original, the march before, the march now, and what is left of the difference |
| `crowd.png` | 300 small objects, each marched, and the same as cards in one draw |
| `linear/*.npz` | the `few` sheets as linear light, half precision: `one`, `four`, `eight`, `plain8`, each with what shows from behind as fourth channel |

To look for: some grain along the disc's inner edge beside the hole, and slight beading of the remnant's bright limb at one ray for 8 pixels.
