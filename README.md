# Noise budget: pictures

For `photoreal/docs/noise-budget.md` on `cloud/noise-budget`. Every panel is 1024 x 640 rendered pixels at full size.

| files | view | outcome |
|---|---|---|
| `face_d0-*` | face-on, Hubble ACS | still picture as today for 4.4 marches a tile instead of 16 |
| `edge_d1-*` | edge-on, SDSS | the same for 1.27 marches |
| `disc_d71-*` | disc from inside, human eye (very dark, as the eye would see it) | the same for 1.09 marches |
| `sun_film35.single-*` | near the Sun, Portra 400, one 60 s negative | no saving: the grain does not cover the march |

- `-moving`: today, new, truth on the first frame. `-still`: the same after sixteen.
- `-detail`: a 256 x 160 part, four times.
- `-difference`: differences x 8, mid grey is none. The first four are against the converged march at the same step (noise). The last two are against the truth (brightness error, which no budget changes).

"Truth" is a step eight times finer, three frames, with the same camera noise. Its few frames leave some speckle on the brightest knots. The edge-on and eye pictures hold marched light only, without stars.
