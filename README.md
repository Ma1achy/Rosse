# One world: pictures

Code and design: branch `cloud/one-world` (`photoreal/tools/objects/one-world/`, `photoreal/docs/objects/one-world.md`).
Everything here is one procedural galaxy, seen from one address: `OW1:4711/15.467.-227.-9.9/2@-28.0753,85.9366`. Nothing is painted: the sky is the renderer's own dust and nebula shaders plus the galaxy's own stars, in the same unit of light as the ground.
1600 x 1000, linear light developed with one exposure, glare and film curve. `linear/` holds the light at half size (`light * scale`, numpy; unit: the home star's light on its planet).

| Picture | What |
|---|---|
| `11`, `12` | the night sky from the place, 449 pc from the nebula; the second marks it |
| `21`, `22`, `23`, `24` | the same mountain standing, from 10 km, from 400 km; the globe |
| `31` to `35` | the nebula from 445, 220, 100, 45 and 12 pc |
| `41`, `42`, `43` | looking back from inside; a telescope at the home star; the same, marked |
| `journey.mp4` | the whole flight without a cut: 360 frames, 15 s, 640 x 400. Time stands still; only the camera and its exposure move |
| `rounds/` | small sheets of earlier rounds. Rounds 1 and 2 show a nebula about 300 times too bright, from a shader fault found and fixed here; round 3 is its first honest light |

Known faults: a straight edge in the dust at the top of `11`; a thin straight wall, a seam of two land maps, lower left in `22`; clouds are a single shell; the cluster's heart is a smooth ball in `35`.
