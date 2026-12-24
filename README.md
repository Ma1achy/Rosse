# Photo real: pictures

Made by `photoreal/tools/objects/photo-real` on branch `cloud/photo-real`; read `photoreal/docs/objects/photo-real.md` there. Everything is procedural: no scans, photo textures or imported models. Drawn by our own path tracer with **no denoiser**. These are the reference for the live renderer, not a view of it.

**They do not yet pass for photographs at full size.** Fresh judges, told nothing, called every one a rendering. What gives each away is in section 6 of the document.

| File | What | Rays a pixel | Last judge |
|---|---|---|---|
| `final/valley-3024.png`, `-1600` | A: glacial valley in layered limestone, 28 mm, sun 31 degrees | 194 | rendering, 85 %; 60 % at a glance |
| `final/wood-3024.png`, `-1600` | B: old beech and oak wood, fallen log, 35 mm, sun 43 degrees | 261 | rendering, 96 % |
| `final/lake-3024.png`, `-1600` | C: clear lake, stones under water, wooded slopes, 28 mm, sun 40 degrees | 283 | rendering, 88 % |
| `final/*-raw-beside-finished.png` | left the light as traced, right after the camera; nothing smoothed in either | | |
| `final/valley-walk.mp4` | three seconds, 4 m up the valley, 1280 x 720, 16 samples a pixel | about 50 | mean light steady to 0.13 % a frame |

`rounds/a`, `rounds/b`, `rounds/c`: one picture a round. `00-start.png` is what this job began from. `*-second-camera.png` is the same light with only the camera changed.
