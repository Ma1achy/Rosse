# planet-ocean: CPU reference of the sea

Design, numbers and faults: `photoreal/docs/objects/planet-ocean.md`. Sources: `ocean-rendering-review.md` there. Pictures: branch `cloud/planet-ocean-images`. Node 22.18 or later, no packages; `ffmpeg` for clips, Python with Pillow for contact sheets.

| File | What | State |
|---|---|---|
| `spectrum.ts` | waves by wind, fetch, time, depth, gravity, liquid; swell; whitecap law | published forms, tested |
| `fft.ts`, `field.ts` | Fourier tiles, mips, patches without repeat, reading heights and slopes | exact for Gaussian waves, but for the weights' gradient |
| `winds.ts` | the shared wind as pages around the camera, surface film | film is ours |
| `foam.ts` | birth, fading, cover and texture of foam | approximate |
| `surf.ts`, `ice.ts`, `isles.ts` | beach waves, pack ice, stand-in islands | approximate |
| `sky.ts` | stand-in sky, cloud, haze, water colour | approximate |
| `render.ts` | mesh or direct rays, light, spray | approximate |
| `develop.ts` | glare, exposure, white balance, film curve | camera only |
| `scene.ts`, `views.ts`, `draw.ts`, `finals.sh` | setting up, named views, drawing | - |
| `repeat.ts`, `distance.ts`, `measure-foam.ts` | the repeat test, light at every distance, foam cover | - |

```sh
node --test tests/sea.test.ts tests/field.test.ts
node draw.ts gale-boat --k 0.4 --out out                    # draft; --tier 1 or 2 for the cheaper settings
node draw.ts orbit --set '{"sunEl":25}' --out out            # change any value of a view
sh finals.sh out                                             # everything, about an hour on 4 threads
```
