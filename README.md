# Stars look: pictures

Code and design: branch `cloud/stars-look`, `photoreal/docs/objects/stars-look.md`. All light is computed linearly, then given eye-like glare and a film curve. Nothing uses a survey stretch or a local contrast filter.

| File | What | Colour |
|---|---|---|
| `before-after-*.png` | old and new beside each other: Sun, red supergiant, active M dwarf, O star, Wolf-Rayet star, feeding pair | |
| `sun_eye` | the Sun as the eye would see it, if it could | true, warm white balance |
| `sun_ha` | the disc in H-alpha: hair, filaments, prominences, spots | false (one line, printed orange) |
| `sun_multi` | composite of 30.4, 17.1, 19.3, 21.1, 9.4 nm and H-alpha | false |
| `spot`, `granules` | spot group and cells in one ordinary-light band | false (printed gold) |
| `spot_ha` | the same group in H-alpha | false |
| `limb_ha`, `grass` | prominence and spicules at the edge | false |
| `loops`, `flare` | an active region at the edge, and a flare arcade 33 minutes after onset | false, bands as `sun_multi` |
| `eclipse`, `cme` | scattered light round the covered Sun; a mass ejection behind an occulter | true (white light), prominences raised 9 times |
| `giant`, `rgb` | red supergiant, red giant | true, warm white balance |
| `mdwarf` | active M dwarf: ordinary light with H-alpha and extreme ultraviolet laid over it at a chosen gain | mixed |
| `ostar`, `be`, `wr` | O star, Be star, Wolf-Rayet star, with wind lines raised | star true, wind lines raised and partly false |
| `agb` | dust round a cool giant, lit from inside; star far overexposed | true |
| `pair` | a swollen cool star feeding a hotter, heavier one | true, hydrogen glow raised |
| `clip-*.mp4` | granules over half an hour, a prominence over 48 minutes, a flare with its loops over 2.4 hours | |
| `cheap-*.png` | reference, cheap setting, and their difference times 30 | |
| `rounds/` | a small sheet from each round | |
| `linear/` | linear light at half size, 16-bit float (`img`, `white` = the level called 1, `deg` = degrees a pixel) | |
