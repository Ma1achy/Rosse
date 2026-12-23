# Planet elements: reference implementation

Review: `photoreal/docs/objects/surface-composition-review.md`. Design, build table, results: `photoreal/docs/objects/planet-elements.md`. Pictures: branch `cloud/planet-elements-images`. Node 22.18 or later; pictures need Python with NumPy and Pillow.

| File | What |
|---|---|
| `minerals.ts` | formulas, optical and mechanical numbers; elements, strength, density |
| `crust.ts` | bulk chemistry to rocks: melting, floating, norm |
| `optics.ts` | grains, mixing, exposure; colour tables |
| `strata.ts`, `rays.ts` | what craters dig up; long rays |
| `skin.ts` | shares at a place to colour and elements; called by `planet-surfaces/render.ts` |
| `worlds.ts` | the presets |
| `probes.ts` | element, band, gamma-ray and neutron views |
| `shots.ts`, `shoot.ts`, `run.sh`, `finals.sh` | views; drawing them to linear floats |
| `develop.py`, `sheets.py` | camera step, map colours, instruments in the picture |
| `stats.ts`, `check.ts`, `sites.ts` | surveys, comparison with published numbers, finding craters |

    node --test tests/elements.test.ts
    node check.ts moon          # or clementine, mercury, mars
    sh run.sh out 0.3 1 moon moon-map && python3 develop.py out quick 1 moon
    node cheap.ts 100 moon      # cost against looks
    sh finals.sh out && python3 sheets.py out pictures
