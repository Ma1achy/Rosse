# Foundation-next tests, 0de8008e

Job foundation-next-tests-2, 24 December 2026. Software WebGPU (SwiftShader) on 4 cores; no time here is a speed of the engine.
Tools: `tools/foundation-views.mjs` (settled pictures of listed views, any checkout), `tools/count-bindings.js`.

## 1. Type check and unit suite

| Check | Result |
|---|---|
| Type check | clean |
| `validate:wgsl` | 117 files, 0 errors |
| Unit suite, 223 files | 16 tests fail at first; 6 of them only for time, 4 mended here, 6 left |

The suite was cut off after 25 minutes with 218 files done; the other 5 were run by themselves and pass.
Vitest also reports "Timeout calling onTaskUpdate" when a test holds its thread for over 60 s; no test fails by it.

**Only slow (pass by themselves with a longer limit):** `hii-light` (1), `starfield-copy-count` (2), `ob-donor-catalogue` (1), `edit-cache` (1),
`stellar-ages` (1). The machine was busy; they took 64 to 83 s against a limit of 60 s.

**Mended here:** `flow-march` (3). The test wrote its own binding (24) and primitive kind (5) for the stored flow; both moved to 27 and 6 when
remnants came in, so it marched through an empty box. It takes them from the engine now. The shader is right.

**Left:**

- `planetary`, "shows the nebulae of a galaxy without gas". REAL. `volume/pn-gpu.ts` `pnGalaxy` returns nothing when `ctx.gas` is missing. Taking that
  condition away would make the test green and draw nothing: `volume/host.ts` (`gals.map`, `ctx.gas!`) builds its scene from galaxies with gas only.
  An elliptical with a little gas (the preset) has its nebulae; one with none has not.
- `galaxy-census`, "keeps the mass of the record": mass is 1.69 times the record's. `census/drawn.ts` packs the record's mass over light into
  `params.ages`, and nothing reads it (`types.ts` says "Carried, not yet read"); `physics/galaxy-model.ts` `stellarBudget` works out its own.
- `splat` Test 4: a merger's light differs from its two galaxies' by 0.35 % (bound 1e-5; was .27 % on 7f494827). Galaxies in a collision have no mapped regions.
- `ism-continuity`, barred median of young light on dense gas: .622, bound .65. Same number as on 7f494827.
- `stellar-continuity`, spiral dust heating: .999949 for a bound of 5e-5. Misses by 1e-6 only.
- `soft-browser`, "refuses where there is none": this machine has the Chromium that `findShell` falls back to. The test should name another place; not a fault of the engine.
- `free-port`: `tools/objects/dark-matter/shoot.mjs` served with vite without `freePort()`. Mended (parsed and tested by that test, the tool itself not run).
