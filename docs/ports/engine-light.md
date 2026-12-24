# Light in the engine

Branch `cloud/engine-light`, from `foundation-next` 2952a7db. What was missing so that the live picture gets the light the owner approved. The offline side is `photoreal/tools/light` on `cloud/light-everywhere`. Air, clouds and sea of living planets are `port-living-planet`'s and were not touched.

**All numbers of work below are counts, not timings.** No graphics card was here; nothing was timed on one.

| Piece | Where | How it joins |
|---|---|---|
| Film for what a sun lights | `src/graph/film-curve.ts`, `look.wgsl` | in the one display step. Look and film meet by share: 0 in a galaxy, 1 on the ground or with a lit ball over 60 px in the middle, steady between |
| Exposure for the lit subject | `lit_key` in `auto-exposure-hist.wgsl` | log mean of the top three stops under the 98th hundredth; the glare within 20 degrees of the sun does not count, sky over land counts a quarter |
| Shadows of land in haze | `body/sunview.ts`, `sunview.wgsl`, `sunview-make.wgsl` | the sun view of modules.md 2.4; `air_on` reads it for both suns |
| Shadows of cloud, smoke, rain | the same sheets: depth, begin and end | a slot: a world with weather gives `veil_on` as text (`withVeil`). Ground and haze take it. Living planets shade their own haze already |
| Second sun | the light list had it | sheets for the two strongest, so each has its own shadows in the air |
| Lamps at night | `body/lamps.ts`, `lamps.wgsl`, `Sphere.lamps` | the weak half of the light list. Ground and haze take them; they go on as it gets dark there |
| Chooser on arrival | `body/arrive.ts`, `arrive-worker.ts`, `Engine.go`, `views()`, `see()` | a ball is met as a half or crescent with the sun out of the picture. On the ground `views()` offers places with their hour |

**One light list, one curve.** Suns stay with `light_at`, lamps with `lamp_at`; nothing else knows a direction. The curve is that of the offline tracers, digit for digit.

**Off means absent.** Without a body in the scene the share is 0, no sheet is made, and the look's own formula runs as before. A ball without air gets no sheets.

## Work, counted

| Pass | When | Work |
|---|---|---|
| Sun view | after a cut 6 sheets, in flight at most 2 a frame, at rest none | 65,536 lines a sheet, at most 288 steps a line, a height at two levels a step |
| Haze | in air near ground | 4 more texture loads a step and sun: 96 a ray for one sun, 192 for two |
| Ground | in air | 4 loads for the veil; with lamps 3 + 16 |
| Lamps | none of its own | a table of 64 x 35 texels a frame from the processor |
| Display | film share above 0 | two powers and one more colour matrix a pixel |
| Memory | | sheets 6.3 MB, lamps 36 KB |
| Chooser | when asked | 18,432 heights from page sheets, up to 112 drafts of 1440 rays, in a worker: .6 to 1.1 s on one core here (MEASURED) |

Bindings used in the trace: 19 and 21 uniform, 20 and 22 textures. No storage buffer was free, so the lamps are a texture. Leave out first: the third sheet, then the second sun's.

## Checked

**Shadows of land in the haze** against a walk towards the sun on the processor, 1500 places in the air up to 1.5 km over the steepest ground of the built-in world:

| Sun's height | In shadow | Of those found | Lit places called dark | Within 6 km: in shadow, found |
|---|---|---|---|---|
| -.6 | 56 % | 95 % | 1.5 % of all | 319, 318 |
| .9 | 30 % | 94 % | 3.6 % | 237, 236 |
| 2.4 | 13 % | 90 % | 3.3 % | 102, 95 |
| 4.6 | 2.7 % | 65 % | 3.1 % | 4, 3 |

The errors lie far off, where a texel is .5 to 4 km wide. The first version found none of the 319: a grazing line ran out of steps. That is why a line now has 288 steps, not 96.

**The curve** gives the offline film's numbers digit for digit (test). **Lamps**, sheets, meter and arrival have tests of their own; the shader text of the curve and the lamps is run by an interpreter against the TypeScript.

**Pictures** (`cloud/light-everywhere-images`, folder `engine`; body pass alone on a software card, developed by the same curve on the processor): haze with and without shadows of land, a place the chooser found, a town at night. A judge gave the haze picture 5 / 4: soft, no true dark, no subject. With usual dust the shadows in the haze are faint; the pictures have three times as much. The town's middle burns out: the meter does not hold back for lamps. **The whole engine's picture on a real card was not seen.**

**Tests.** The whole unit suite: 2248 passed, 3 failed, 5 left out by their own marks. The same three fail with the same numbers on the untouched foundation-next 2952a7db: the barred association median (.622, wants .65), a browser that should not be found, flux of the merger. All 131 shader files pass `validate:wgsl`. The browser parity tests (`test:parity`) were not run.

## Known limits

- A sun has no width in the sheets: shadows in haze are as sharp as a texel (47 m near, 1.7 km far, from the ground).
- Nothing yet stands between a lamp and a place. Lamps have no body of their own in the picture; from high up a town is lit ground.
- Nobody gives `Sphere.lamps` yet; settlements will. There is no button for `views()`: the interface is left to its owner.
- The clock is the universe's. `see(stand)` leaves it alone unless told to go to the stand's hour.
- `view_share` of the surface host must be multiplied into the same direct light when things stand on the ground.

Pictures of the body pass alone: `node tools/light/alone.mjs OUT jobs.json`.
