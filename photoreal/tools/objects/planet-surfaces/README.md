# Planet surfaces: reference implementation

Design, sources and results: `photoreal/docs/objects/planet-surfaces.md`. Pictures: branch `cloud/planet-surfaces-images`. Needs Node 22.18 or later and nothing else (charts need Python with matplotlib).

| File | What |
|---|---|
| `core.ts` | hashing, noise with its lost slope variance, cube sectors |
| `craters.ts` | counts, ages, wear, shapes, overlap |
| `network.ts` | river trees |
| `climate.ts`, `worlds.ts` | energy balance, rain, plates; the seven bodies and their large-scale maps |
| `height.ts`, `pages.ts` | the height function; surface pages and their cache |
| `materials.ts`, `sea.ts`, `air.ts`, `heat.ts` | spectra and ground laws; waves, glint, foam, water; a plain atmosphere; temperatures |
| `render.ts`, `views.ts`, `sheets.ts`, `draw.ts` | the ray march, cameras, list of pictures, drawing with threads |
| `measure.ts`, `charts.py`, `tests/` | numbers beside real bodies, charts, tests |

Land maps, rock and stones are in `../planet-land/`: `land.ts` (maps, four colours), `solve.ts` (rivers), `shape.ts` (ice, bends, deltas, scree), `sand.ts`, `lavafield.ts`, `forms.ts` (yardangs, volcanoes), `rocks.ts`, `walls.ts`. To look at them: `look.ts` one map, `mosaic.ts` the corner of four, `join.ts` do neighbours agree, `carry.ts` do rivers reach the finer map, `cost.ts` steps against error and reads a pixel.

```sh
node --test "tests/*.test.ts"
node draw.ts mars-ground --scale 0.25 --spp 1 --out out    # draft; leave the options off for full size
node measure.ts slopes moon                                # also counts, heights, albedo, zoom
```
