# planet-wind: one wind for everything that moves

A function of place, height and time. No history: the same record, seed and time give the same wind on every call. Node 22.18 or later, no packages.

```ts
import { BODIES, Wind } from '../planet-wind/wind.ts';
const w = new Wind(BODIES.earth, seed);           // (body, seed, weather?, ground?)
const o = w.at(d, z, t, texel);                   // d: unit direction in the body frame (+z = spin axis), z m above ground, t s
o.v; o.mean; o.gust; o.U10; o.ustar; o.z0; o.stab; o.depth; o.left; o.pool; o.sea;
```

**This interface is fixed.** Numbers inside may improve; names, units and meaning will not change. New fields may be added.

| Call | Gives | Use it for |
|---|---|---|
| `w.mean(d, t)` | ten-minute mean at 10 m, friction speed, roughness, stability, cold pools | maps, wave growth, dust lifting |
| `w.at(d, z, t, texel, out?, rise?)` | mean at height z plus gusts down to `texel`; `rise` adds up and down motion | spray, blowing sand and snow, plants |
| `w.weather.at(d, t, state)` | weather only: wind over open sea, air-sea difference, mixing depth, shower chance, pressure | clouds |
| `w.page = new Page(...)` in `terrain.ts` | shelter, funnelling, crests, sea breeze from a height function | anything near land |
| `w.extraPools`, `weather.extra` | a chosen gust front, low or hurricane | set scenes |
| `export.ts`, `read.py` | the same as float32 grids | Python and Rust jobs |

- **Vectors** are in the body frame, tangent to the sphere unless `rise` is set. `eastNorth(d)` gives the local axes.
- **`left`** is the rms of the gusts finer than `texel`. Widen your own statistics by it instead of dropping it.
- **Your own climate:** pass `new MapWeather(body, maps)` with east and north wind grids. The `planet-clouds` simulation can fill it.
- **Bodies:** `earth`, `ocean`, `locked`, `mars`, `titan`, or any record with the same fields.
- **Cost:** `mean` sums some 30 turning systems and 8 noise reads; a gust octave reads noise at most 8 times. Both are for making maps on a worker. The GPU reads the maps: globe at 128 texels a cube face, then nested 256 x 256 pages near the camera.

## What is exact and what is not

| Part | Basis | State |
|---|---|---|
| Drag over sea | Charnock 0.014 with smooth-flow term | standard form, tested against drag coefficients |
| Height profile | logarithmic with Businger-Dyer stability, flattened above a tenth of the mixed layer | standard below, approximate above |
| Gust strength by scale | Kaimal's neutral spectrum plus rolls of the whole layer | spectrum exact in total, octaves approximate |
| Divergence | gusts come from stream functions; with `rise`, up and down motion is fed by matching sideways flow | tested |
| Mean wind | belts, lows with cold fronts, highs, hurricanes, seeded; global mean and spread over sea match Earth | statistical, not a forecast |
| Near land | one-layer mass-keeping solve, wakes, crest speed-up, sea breeze | approximate |

Weather converges into lows and showers near the ground on purpose; air rises there.

Tests: `node --test tests/wind.test.ts`.
