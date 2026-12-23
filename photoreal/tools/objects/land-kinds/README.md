# land-kinds

Ground materials, hot springs, lands of many kinds and the biome table. Design: `photoreal/docs/objects/land-kinds.md`.

| File | What |
|---|---|
| `lib.ts` | patterns: noise, cells, ripples, stones, beds. Integer hashes only |
| `light.ts` | colour from spectra, water, sky |
| `matter.ts` | rock records and the routine that draws them; sand, mud, soil, snow, ice, salt, sulphur |
| `tiles.ts` | nested ground tiles, made by all workers together |
| `render.ts` | rays, sun, sky light, gloss, water, steam |
| `carve.ts` | ground worn by the river law of `planet-land` |
| `biomes.ts` | climate and ground to land kind and plant cover |
| `lands/` | the lands; `scenes.ts` lists them |

Needs Node 22 or later, no packages. `node draw.ts spring-ground --scale 0.4 --spp 2 --n 512` draws a quick look into `out/`. `sh look.sh a,b,c` makes a sheet (needs Python with Pillow). `sh snap.sh /tmp/copy out/full --n 1536 --spp 3` draws everything from a frozen copy. `node --test tests/land-kinds.test.ts` runs the tests in 3 s.

A rock record must be a constant, never built inside `matter` or `base`: colours are kept per record.
