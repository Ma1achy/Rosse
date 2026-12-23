# Planet lava: reference implementation

Design, results and costs: `photoreal/docs/objects/planet-lava.md`. Sources: `lava-rendering-review.md` beside it. Pictures: branch `cloud/planet-lava-images`. Needs Node 22.18 or later and nothing else (the clip is joined with ffmpeg).

| File | What | Exact or not |
|---|---|---|
| `thermal.ts` | cooling of melt with time, crust thickness, light from temperature | exact for its inputs; emissivity grey |
| `lake.ts` | lava lake as moving rigid plates | motion law ours; births, losses and ages exact to a cell |
| `crust.ts` | relief, cracks and heat fixed to each plate | ours |
| `land.ts` | lava flows over ground: yield stress, levees, channels | approximate; volume kept |
| `fountain.ts` | clots in flight | drag linearised |
| `trace.ts` | ground march, melt as area lights, lit gas | one scattering plus a fudge for the rest |
| `sky.ts` | sky from `planet-surfaces/air.ts`, stars | as that file |
| `scene-*.ts`, `views.ts` | lake, land, ash column, whole worlds; the list of pictures | - |
| `develop.ts` | drops, stars, glare, exposure, film curve | display only |

```sh
node --test tests/lava.test.ts
node draw.ts lake-night,io-day --scale 0.4 --ss 2 --out out     # draft; leave --scale off for full size
node draw.ts clip --scale 0.5 --opt 0:96 --out out/clip         # frames of the lake turning over
```
Solved maps are kept in `<out>/cache`, named by their inputs. `THREADS=2` limits the threads.
