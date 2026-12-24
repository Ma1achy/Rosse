# Living planet in the engine

A planet with sea, weather, air and rivers, or a ball of gas with belts, drawn by the body pass from one record. It joins the fast sea and cloud shaders of `planet/`, which no engine file called before, to the one trace.

**Status: first pass, whole.** Seen only in a software WebGPU browser. No frame time on a graphics card exists. Pictures: branch `cloud/port-living-planet-images`.

## The record

`src/photometric/body/living/record.ts`, `Planet`: seed, gravity, age, share of sea, warmth, pressure, gases, haze, day, tilt, lean, `giant`. Everything else follows. `fromBody()` reads one from a body of `cloud/port-systems` (`universe/systems/record.ts`) by its fields alone; neither file imports the other. `WORLDS` holds the first four: wet, dry, thick air, ringed giant.

| Follows from the record | File | How |
|---|---|---|
| Slow map: sea share, ranges, warmth, wind, rain, cloud cover, rivers, lakes | `globe.ts` | On the processor, once, 1.4 s here. Vapour is carried with the wind for 60 half days; rain after Bretherton 2004; a flood from the sea inward finds every river's way (Barnes 2014) |
| Pages of ground | `relief.ts` | Same sheets, pages and store as the dry world. Valleys, rivers, lakes, beaches, snow line, leaves by warmth and rain |
| Weather map and cloud columns | `weather.ts` | In a worker, every half hour of the clock. Shaders only read it |
| Cloud passes | `clouds.ts` | `planet/cloud-light`, `cloud-march`, `cloud-resolve` |
| Waves | `sea.ts`, `waves.ts` | Spectrum of Elfouhaily 1997 into `planet/sea-fft`, `sea-mips`, `sea-patch` |
| Gas, water, drops by band | `gas.ts` | Tables from UV to radio |
| Warmth of the ground | `heat.ts` | Climate by latitude, a day's swing by weight of air |
| Belts, storms, colours of a giant | `giant.ts`, `giant.wgsl` | Reflectance by wavelength, methane bands |
| Everything on one ray | `world.wgsl`, `shade.wgsl` | Ground, sea, cloud, air, shadow of clouds and rings |

## The switch

- A sphere with `planet` is alive (`Sphere.planet`, `body/scene.ts`). In any star system the ball one is at wakes, if it is a liquid sea, a rock under thick air or a ball of gas (`body/system.ts`, `lives`). Scene list: *Wet world*, *Dry world*, *Thick air*, *Ringed giant* (ids `wet-world` and so on).
- **`Planet.clouds` is the one setting that bounds the cost:** `off`, `cheap`, `usual`, `fine`. `COSTS` in `clouds.ts` names all it changes. `still` marches every ray at once and is for tools only.
- `waves: 'off'` and `rivers: false` switch those parts.

**Off costs nothing.** `node tools/living/same.mjs OTHER_CHECKOUT` draws the built-in system with both checkouts: 365 calls to the device, every shader, buffer, texture and write the same in the same order, and every pixel the same, in visible and in thermal bands. The living ball is a part of the trace (`body/parts.ts`, id `living`): one block at the place `surface`, its functions behind. It is made in the background; until then the ball is drawn as without.

## Hooks in shared files

| File | Change |
|---|---|
| `body/scene.ts` | `Sphere.planet`; height of living ground is 0 until its map is there |
| `body/parts.ts` | `PartLayer.groups(pipe)`: bind groups of a part's own; `cuts`: strips it wants, 32 here in place of 8 |
| `body/pass.ts` | `LivingPass` in the list of parts; sets those groups and strips; `livingPass?.prepare()` before the ground is written, for it needs the eye; `airFor` and the kept air by `longest` |
| `names/place.ts` | `SavedPlace.system` may be any name |
| `body/system.ts` | `lives()`: `planet`, `land` and `air` of the ball one is at, from its record |
| `body/air.ts` | `airTables(..., longest)`, `airSteps(..., longest)` |
| `body/land/relief.ts`, `page.ts` | Hand over to `living/relief.ts`; `listOf()`; wetness and fresh water in the two state channels that were 0 |
| `body/land/store.ts`, `choose.ts` | Two more rows of substances on living ground; its own warmth; no fine pages under deep sea |
| `body/land/spectra.ts` | `leaves`, `snow` |
| `planet/planet.ts`, `planet/sea.ts` | `part`: only the passes used here |
| `ui/engine.ts`, `ui/digicam.ts` | The scene list reads `SYSTEMS` |
| `tools/compile-wgsl.mjs`, `compile-wgsl-known.json` | One more state, over a living sea |

**Places left.** `cloud/whole-weather`: `column()` in `weather.ts` is the one place that says what cloud, rain and wind there are; rain is worked out and not drawn. `cloud/living-coast`: surf and wet sand are three lines in `waves.wgsl` and `relief.ts`.

## Counts at 3024 x 1890, `usual`

COUNTED from the code, not timed.

| Pass | Work a frame |
|---|---|
| Cloud march | 89,000 rays (a sixteenth of half the picture's width and height), at most 160 steps near and 48 far |
| Cloud resolve | 1.43 million pixels, some 20 reads |
| Cloud shadow | 6 of 96 slices of 256 x 256, at most 18 columns each |
| Waves | 4 tiles of 128 x 128: two passes, four of means; only below 60 km and when the clock moves |
| Trace, over the plain one | Air: up to 48 steps, 24 without cloud before it. Sea: 10 more for the mirrored sky, 24 reads of slopes, and nearer than 1.5 km a walk of 10 steps |
| Submissions | Trace in 32 strips |

Bindings of the trace with rings and a star, over all groups: 7 storage buffers of 8, 14 textures of the portable 16, 9 uniform buffers of 12, 3 storage textures of 4. The two textures left are for the maps of shadows; a black hole in the same scene takes them both.

**Shadows of things.** `view_share(p, n, src)` in `world.wgsl` returns 1 until `src/engine/light/view.wgsl` takes its place. It darkens `o.beams[k]` in `falls()` and nothing else; the sky's light is added after.

**A picture at rest** hangs on place and time only: cloud pages and the plane of the waves lie on lattices, and a view that stands is gathered anew in a fixed order. The price: the clouds soften for a quarter of a second when the eye stops.


**Memory** at that size with `usual`, from the sizes in the code: cloud history 34 MB, cloud shadow 25 MB, cloud pages 12 MB, lumps 8 MB, waves 7 MB, weather map 1 MB: some 87 MB. Ground pages use the store that was there.

## Checks

| Check | Result |
|---|---|
| Slopes of the sea against Cox and Munk 1954 at 5, 9 and 14 m/s | within a third |
| Share of sea against the record | within 4 % of the globe |
| Rivers | none runs up; none stands on a wall |
| Light tables of the clouds | red at the horizon, none below it |
| Column of the wet world's air | clear in the visible, at 2.2 um, 10.8 um and 3 cm; shut at 2.7, 6.3 and 15 um and in the far infrared |
| Pages under a deep sea | a view from 4 m over it: 58 pages, 1,656 before |
| A view from 14,000 km at `usual` | had a grid of holes in the clouds; mended by a least height in `cloud_on_ray` |
| Off changes nothing, after the last merge | 365 of 365 calls and every pixel the same |
| `npm run typecheck`, `npm run validate:wgsl` | clean; 168 files, 0 errors |
| All unit tests, on `foundation-next` 48d2d8cb | 2,856 pass, **3 fail:** `ism-continuity`, `soft-browser`, `vt-face-walk`. The same 3 fail on `foundation-next` without this work. After the merge of acbc5ddc only the tests of this part, bodies, systems, names, interface, engine and universe ran: 653 pass, none fails |
| `npm run compile:wgsl`, on 48d2d8cb | **ends with 1:** 61 modules, 26 faults; `foundation-next` alone: 54 modules, 25 faults. New with this work: `prefix_flux` was reached and is now off the known list (not run again after that), and a refused pass `drawn`, see the faults |
| Whole engine in software | three pictures at 448 x 280, made before the last merge; after it the body pass alone was drawn, and the check above draws a living sea in the whole engine |
| On a card | **never run.** No time, no driver but the software one |

`node tools/living/alone.mjs OUT jobs.json` draws the body pass alone in seconds; `tools/living/capture.mjs` the whole engine in minutes.

## The ten points of the review before the join

| | Point | State |
|---|---|---|
| 1 | `view_share`, room for one texture array and one uniform buffer | done, returns 1 |
| 2 | Direct and sky light added after it | done |
| 3 | One light, one clock, one store of pages, no long pass, shaders by `gpu/pipelines.ts`, off changes nothing | done |
| 4 | One law for rings | done: `body/ring.ts` alone |
| 5 | Rings and a living ball in one trace | done by the fixed places of `body/parts.ts`; `body-parts.test.ts` now takes the real part in place of a stand-in, in every mix |
| 6 | `view_share` in `falls()` on `o.beams[k]` only | done |
| 7 | `planet` filled in `body/system.ts` | done |
| 8 | Nothing made on the spot | done for the living trace |
| 9 | Clouds at rest end at one picture | done: one view from 900 km, reached straight and by two others, is the same in every bit |
| 10 | Substances | later |

## The review after the join with the sliced air and heat

| Point | State |
|---|---|
| `longest` in `airSteps` and in the key of the kept air | done; for every ball with a planet, so what `prepare` makes is what the picture asks for |
| `planet` in `heatKey`, its heat in `heatOf` | done |
| `prepare(scene)` asks for the living shader | done; it does not wait for it, the ball is drawn as without until then |
| One mean colour | done: `LivingPass.mean` also for the plain sphere, whether the living shader is there or not |
| `sunViewCode()` in the trace | **not done.** Name, arguments and metres agree and the bindings are free, but the trace still takes a `view_share` that is 1: things cast no shadow on a living planet. It needs `sun_view`, `sun_depth`, `sun_near` in group 3, a new binding when `depth` changes, and `bare` in `surface/host.ts` off for this ball |
| `land_hit`, `ask()`, `follow()` | not touched here, but for the heights that `choose()` is given (`heightsOf`) |
| Part `living` at `surface`, groups 2 and 3, 32 strips | done |
| `view_share` at `beam` | not done, with the point above |
| `airFor` | takes a living planet's own air |
| The ground carries the stones it does not show | **not done.** Living ground reads neither `land.matter` nor `carried_there` |

## Faults still seen

- **The air is dear.** Up to 58 steps of some 14 reads on every pixel. The fast table of `planet/air-view.wgsl` is not joined; it should be, before anyone times this.
- **Clouds:** the sides of a heap are flat where a page's texel ends, and small heaps at the horizon stand in rows. Weather goes on in half-hour steps and jumps from one to the next. Only the first sun lights them; others add by a factor.
- **Climate has no seasons:** the tilt turns the light, not the warmth.
- **Thick air** is worked out with one scattering and an even rest, which is too dark and too clear. Pressing of gases on each other is missing, so its heat view beyond 5 um is wrong.
- **Sea:** surf also breaks in sheltered shallows. An eye under water sees nothing right.
- **Rivers** bend, but have no deltas, and their levels step where the coarse map and the fine ground disagree.
- **Close ground** is smooth: no stones, no plants.
- **On arrival** a ball changes from its plain colour to its living one when its shader and its map are there. Until the map is there the ground's height for walking is 0.
- **Typed from memory (PRIOR):** gas bands, water's and sand's and leaves' reflectance, colours of giants. Good to a factor of two in the bands, no better.
- **Links and saved places** keep a living world in a star system, not the four scenes *Wet world* and so on: `names/place.ts` knows only `two-suns` by name.
- Its own warmth on an airless or thin-aired world (`dry`) is the simple climate, not the heat law of `land/heat.ts`.

## Faults found in shared code, not mended here

- **`renderer.ts`, drawn looks.** `render()` hands `this.frameCtx.between` to the drawn stage also in a frame that did not set the context up. It is then the last frame's, and finishes an encoder that was already sent: "The device refused pass 'drawn'. Command encoding already finished." It shows when drawn looks follow slow frames, as those of a living planet, for only then are passes sent one by one. Every double finish in the log had this form. Likely cure, not tried: clear `between`, `cut` and `guard` where `render()` sets `this.pieces = null`.
- **Software browser, look glare.** `textureLoad(view, p, 0)` through a view that begins at mip 1 gives a half-size copy there (a test of that one call shows it). `look.wgsl`, `up`, reads so: in software a dim small second ball stands up and left of a planet. With the look off it is gone. `planet/sea-mips.wgsl` reads the same way, so the far waves in software pictures are not to be trusted either.

## Next

1. Air from a table; then the first timing on a card.
2. `cloud/whole-weather` into `column()`; blend two moments of weather; rain shafts and wet ground after rain.
3. `cloud/living-coast` into `waves.wgsl`; deltas.
4. Gas, water and sand into the shared substances (`src/engine/matter`).
5. Seasons in `globe.ts`.
