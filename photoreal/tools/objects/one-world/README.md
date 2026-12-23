# One world: reference implementation

Design, sources, proofs and costs: `photoreal/docs/objects/one-world.md`. Pictures and clip: branch `cloud/one-world-images`. Needs Node 22.18, clang++, python3 with numpy, scipy and Pillow, and ffmpeg for the clip. Run from `photoreal/`.

| File | What |
|---|---|
| `galaxy.ts`, `ladder.ts` | the galaxy from its seed; every star of it at one place for all observers |
| `address.ts`, `site.ts` | address to star, system, planet and place; where to stand, and when |
| `view.ts`, `shots.ts`, `journey.ts` | one camera in nested frames, split into the planet's job and the galaxy's; stills and the flight |
| `export.ts`, `cpu/` | the renderer's own tables, and its shaders transpiled to C++ (with `tools/nebula-shapes/wgsl2cpp.py`) |
| `ground.ts` | the planet: light and transmittance per pixel, pages kept on disk |
| `compose.py`, `develop.py`, `picture.py`, `film.py` | sky behind planet, then exposure, glare and film |
| `measure.py`, `summit.ts`, `outlook.py`, `tests/` | light of the nebula by distance; the summit by texel; where a nebula is seen from; proofs |

```sh
R="npx vite-node tools/objects/one-world/run.ts"; T=tools/objects/one-world; export PAGES=out/pages
sh $T/cpu/build.sh out/sky && $R export out/galaxy 4711
$R views out/galaxy out/v night,standing 0.4 && $T/draw.sh out/sky out/galaxy out/v night standing
$T/clip.sh out/sky out/galaxy out/clip 360 640 400
npx vitest run --dir $T/tests
$R light out/galaxy out/l && LINES=284 out/sky out/galaxy out/l/l600 out/l/l1250 out/l/l5000 && python3 $T/measure.py light out/galaxy out/l
```
