# live-observer: the moving camera and one black hole in the live renderer (23 Dec 2026)

Built on `backup/octree`, after `relativity-2.md` (branch `cloud/relativity-2`, section 8). Code: `src/photometric/observer/`, `src/shaders/photometric/observer.wgsl`. Pictures and films: branch `cloud/live-observer-images`. Lengths near the hole are in its own masses, GM/c²; its horizon is at 2.

Labels: **TESTED** = held by a test here; **MEASURED** = read off the renderer in software WebGPU; **COUNTED** = operations counted from the shader text; **DERIVED** = worked out here. Nothing here is a timing: no graphics card was available.

## 1. Answers first

1. **With everything off nothing changes.** No existing shader file was edited. A settled frame is byte for byte the frame of the untouched build, and a scene loaded with a speed and a hole on, then switched off, equals one that never saw either (MEASURED, 256 × 256, `tools/observer/off.js`). No observer pipeline, buffer or pass exists until an effect is first on.
2. **One march, one point pass, one scene pass.** The observer's versions are the engine's own shader text with a few named lines changed (`variants.ts`). A line that moved makes the build throw.
3. **Colour comes from the spectra.** Each source is read at the shifted wavelength from the engine's own tables. No finished colour is multiplied.
4. **The galaxy, its dust and its stars bend round a hole**, from outside, from within the disc and from inside the horizon. Every star has both images with the right brightness; round a hole with fast spin, seen from very near, a few of the faintest second images are missing.
5. **A hole may spin.** Its light is traced by the document's four rows, in pipelines of its own. It is a reference: right, and far too slow for 60 frames a second at full size.
6. **Not done:** the warp bubble, gas round the hole, single far galaxies through a turned or bent view, a real timing. The time targets are therefore open.

## 2. The switches

`ObsState.observer` (`observer/state.ts`), also in the viewer under Navigation, Relativity. All start at 0. `observing()` is false, and nothing below runs, unless a hole is there or a speed and one of the first three switches are above 0.

| Switch, 0 to 1 | Off | On |
|---|---|---|
| `direction` | plain directions; near a hole those of a camera that hovers | the sky crowds towards the flight |
| `colour` | spectra stay | read at (wavelength seen) × g |
| `brightness` | stays | bolometric brightness × g⁴ |
| `delay` | a moving hole is seen where it is now | seen where its light left it |
| `beta`, `axis` | – | speed in c and its direction (default: where the camera looks) |
| `hole` | none | place, mass, velocity, and the carried camera if it falls |

- In between, a switch draws the true picture of a smaller effect; two pictures are never blended.
- Bending and the dark belong to the hole and have no switch.
- Inside the horizon nothing hovers. There `direction` keeps the falling camera's directions, sliding over between 1.9 and 1.02 horizon radii.
- Delay acts only on a moving hole. Stars, dust and gas are at rest in the galaxy's frame in this engine, so their delay changes nothing.

## 3. What was wired, and where

| Joint | File and line | What it does |
|---|---|---|
| Rays of the march and its kernels | `observer/variants.ts` `marchVariant`; compiled in `dust-volume.ts` `observerReady` | aims each ray by `ob_look`; footprint follows the bundle |
| The ray asked for by segments | `variants.ts` `ob_march` | straight to the bend, then along the bent line. A hole nearer than the near plane has only the second segment and uses the fast kernels |
| Light froxel | same | lit for the turned direction, at its own wavelength |
| Points | `variants.ts` `cullVariant`, `ob_image` in `observer.wgsl` | places each star by the inverse map; second images take a second set of slots (`renderer.ts` `ensureImages`) |
| Star dimming | `rasterVariant`, `brightVariant` | each star brings the dust opacity at its own shifted wavelength |
| Sky behind, edge of the dark | `sceneVariant` | looked up along the turned ray; the dark is cut here, at full resolution |
| Spectra | `spectra.ts` `bandRedshift`, `interpBandZ`; `observer/passes.ts` `nodeTables`, `bake` | 58 tables over g, a sixth of an octave apart, filled by the engine's own cull and deposit passes |
| Frame | `renderer.ts` `applyObserver` | writes one uniform block, swaps the pipelines in |
| Resolved stars outside the frame | `observer/source-camera.ts` | lists the whole galaxy, not only the plain camera's cone |
| Round holes | `observer/round.ts` | exact bend by Carlson's R_F, a 1024-entry table a frame, 1.5 ms on the CPU here |
| Carried camera | `observer/kerr.ts`, `fall.ts` | 64-bit fall, drop, orbit, any spin; port of `hole.py` |

Lines, all under `src/` (as of the last commit of this branch):

| Joint | Line |
|---|---|
| Decide whether a frame shows an observer | `photometric/renderer.ts:630` |
| Apply it: display, readback | `renderer.ts:2623`, `:3513`; defined at `:656` |
| Second images: buffers, slot count | `renderer.ts:636`, `:1729` |
| Cluster members, resolved stars from all round | `renderer.ts:1701`, `:1720` |
| March pipelines and bindings | `photometric/dust-volume.ts:342`, used at `:1275`; light froxel `:1035` |
| Spectra summed for one table step | `dust-volume.ts:376`; light groups `photometric/volume/host.ts:416` |
| Band tables at a shift | `photometric/spectra.ts:228` |
| Lines changed: march, points, raster, scene | `photometric/observer/variants.ts:104`, `:178`, `:224`, `:236` |
| Bright stars drawn apart | `photometric/gpu/telescope.ts:955` |
| Viewer controls | `ui/schema.ts:576` |

**The four rows a frame.** Light seen along d has energy and direction linear in d, in the frame of a camera falling freely from far away. That frame exists at every radius, so nothing divides by zero at the horizon. The shader never evaluates a metric. A fifth row gives the energy for the camera as it really moves, so colour can be on while directions are off.

**Mass and kind of space** are parameters of one lens. `mass` is any length in scene units: the same code drew a hole of 10⁻⁹ and one of 0.012 disc lengths, with dust in front of it. For round spaces a table is the only thing that knows the space, so any round lens fits by filling another table. `spin` switches to the traced ray (`ob_trace` in `observer.wgsl`), with the rows from `rows` in `kerr.ts`.

**The bend of a heavy lens** sits as far ahead of the camera as the hole is now (rule of `cloud/lensing-system`, 3.2). Good to a few masses in position; not good enough to look at dust within some tens of masses of a galaxy-sized lens.

## 4. Colour, source by source

| Source | Rule |
|---|---|
| Stars drawn as points | own age and metal content read in the table at their own g |
| Unresolved starlight | eight populations, each summed at every table step from the same catalogue |
| Gas lines | each line enters and leaves a filter at its shifted wavelength; the steps blur a filter's edge by 12% |
| Glow of young clusters | cluster's own light times the change of the young populations: an approximation |
| Scattered light in dust | light, opacity, albedo and direction of scattering all at the shifted wavelength |
| Heat glow of dust | the engine's infrared spectra; slides into view above g ≈ 5 |
| Far galaxies | only their mean light, from the engine's model |

**Where the engine has no light:** below 0.1 µm. A channel fades to black as it slides past 0.107 to 0.093 µm, so straight behind at 0.99 c the sky is black. Above 1000 µm likewise. The preset's own narrow Hα layer is shown at rest only.

**Exposure** is the engine's own meter: it follows the frame and keeps highlights off white, within the camera's shutter and ISO limits.


## 5. Checks

| Check | Result |
|---|---|
| Everything off against the untouched build | same bytes (MEASURED) |
| A hole too far to show (ring under half a pixel) against off | same bytes (MEASURED) |
| Speed 10⁻⁷ with every effect on, against off | 30 of 65,536 pixels differ, by one level in 255 (MEASURED) |
| Full turn of the sky at 0.5, 0.9 and 0.99 c, shader against closed forms | directions within 3×10⁻⁶ rad, g and squeezing within 3×10⁻⁶ (TESTED) |
| Bend against a stepped path, camera from 1000 down to 0.3 masses | 10⁻⁶ rad (TESTED) |
| Dark, hovering camera at 6, 10, 30, 100, 1000 masses, against Synge's formula | 10⁻⁵ (TESTED) |
| Ring, same distances, against a stepped path | under 0.1% (TESTED) |
| Shader's bent map against 64 bits | 10⁻⁴ rad (TESTED) |
| Star images far from the hole, against the weak lens | places and total brightness 3/√5 within 1% (TESTED) |
| Starlight kept, 2000 even stars through the lens at 30 masses, 30° and more from the hole | within 3% in each zone (TESTED) |
| Spin → 0 against the round hole | 10⁻³ rad (TESTED) |
| Spin, star images of 150 even stars, none drawn twice | every first image. Second images: over 95% at 60 masses and spin 0.9, 91% at 12 masses and spin 0.95. The missing ones carry about 1% of their star's light, next to the dark (TESTED) |
| Spin 0.9, sides of the dark against photon orbits, from 1000 masses | 0.4% (TESTED) |
| Carried camera | unit lengths and right angles to 10⁻⁹, energy to 10⁻⁴, fall time to 10⁻⁴; spin 0 and 0.9 (TESTED) |
| Colour | hot and cool stars change by different factors; Hα leaves its filter; black below 0.1 µm; dust heat slides in (TESTED) |

**Films**, 48 frames of 384 × 240, one sample a frame as in flight, checked by `tools/observer/check.py`:

| Film | Mean step | Largest pop in a 32-pixel block | Grain |
|---|---|---|---|
| rest to 0.99 c | 1.2 levels | 1.9; 0.06 in steps ten times finer | 0.2 |
| hole across the galaxy | 3.5 levels | 14.7; 2.6 in steps ten times finer | 0.6 |

- The speed film has no pop and no seam at any step of the colour table.
- The pass has one flicker: the galaxy's small bright nucleus behind fine dust, where the ring stretches it. One sample a pixel hits or misses. Moving frames now sample the whole length of a stretched pixel, which cut the usual step by 40% and the worst by a quarter.

- The pass shows seams no stronger than the same frames without a hole (9.2 against 8.4 to 9.9 levels).

**Suite:** 1237 unit tests pass, 3 are skipped, none fail. Types are clean; 68 shader files, 0 errors. The Playwright parity suites were not run.

## 6. What it costs

COUNTED from the shader text, one add, multiply or simple function = 1. `n` = 5.7 million pixels at 3024 × 1890; the march runs at a quarter of them.

| Piece | Per march ray | Per pixel in the scene pass | Per star | Together, per pixel |
|---|---|---|---|---|
| Boost, directions, colour and brightness | 190 | 80 | 530 | about 135 |
| Round hole | 300 | 190 | 1,500 an image, two images | about 300 |
| Spin | 9,000 | 3,000 to 9,000 | up to 250,000 an image | 6,000 to 12,000 |

- **Not timings.** At 1 to 1.5×10¹² useful operations a second, the boost would take 0.5 to 0.8 ms and a hole filling the view 1.1 to 1.7 ms on top of the march. So by this count the hole's 4 ms look likely and **the boost's 0.3 ms do not look met**. Its largest parts are the mixing of ten spectra a ray and the scene pass.
- A bent view also marches differently: near a hole the engine may not fade fine dust noise by tile, so those tiles cost their full price.
- A hole 100 pixels wide costs the same bend lookup in every pixel. None of its rays can go straight: the weak bend is still many pixels at the edge of the frame. Rays that a more distant hole bends by less than a twentieth of a pixel do keep the plain path, after one comparison. A hole whose ring is under half a pixel leaves the ordinary frame at no cost, so a star it would magnify by chance is not brightened. With no hole and no speed the cost is zero.
- On the CPU: 1.5 ms a frame for a round hole's table. The first time a shift is needed, about 10 ms for each table step, up to 0.6 s in all at 0.99 c.
- Memory: 0.15 MB for the spectra, 0.3 MB for the band tables, and with a hole a second set of star slots.

**To be measured:** `tools/observer/README.md` gives three commands that time all off, boost only, a hole filling the view and a hole 100 pixels wide at 3024 × 1890 on a real card. It has never been run on one.

## 7. What still gives it away

1. Grain in the smooth light of the pictures: 4 of the engine's 16 samples, to save time here.
2. Looking out from deep inside, a pale plume under the galactic centre. It is one cell of the engine's light froxel wide; ultraviolet light makes it visible.
3. In the same picture a hard edge of a dark cloud at the upper left, which strong ultraviolet dust brings out.
4. The flicker of the nucleus in the pass film.
5. Outside the galaxy the sky is black but for neighbours: far galaxies are drawn as their mean light only, because their lists are cut to the plain camera's screen.
6. The hole is bare: no gas, no disc.
7. Star clusters slide with the mean colour of young stars, not their own.
8. The engine itself remembers a little of its first camera: two ordinary runs that start in different places differ in 34 of 65,536 pixels by one level. The off check therefore starts both runs in the same place.
9. Survey cameras with extra filter layers show their three main filters while the observer is on.

**Next:** time it on the real card; if the boost is over its aim, mix the spectra in a small pass over directions instead of in every ray; bins of far galaxies over the whole sky; a two-angle table for spin, made once a frame; then the bubble, which is one more round table.
