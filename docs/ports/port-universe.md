# port-universe: the sky is the catalogue

24 December 2026, from `foundation-next` 2d5abcd6. Pictures: branch `cloud/port-universe-images`. MEASURED: by the scripts named, on a 4-core server without a graphics card. COUNTED: from the lists or the code. **No frame rate was measured.**

**In one paragraph.** With one switch the galaxies behind the scene are those of the seeded catalogue (`src/universe`), at their real places, and can be picked, linked and flown to. They go into the buffers of the painted deep field in its own format, so **no shader changed**. Near enough, the largest one becomes the scene: a full galaxy in the one march, made from its own record. The one left behind folds back into a row of the sky. One galaxy is full at a time.

## Switch

`obs.universeSky`, in the interface *Sky, Real places*; off by default. It needs *Background galaxies* on. `obs.universeAt` holds the address of the galaxy the scene is, so a link opens there.

Off, the code of the universe is not even loaded (it is imported at first use), and the renderer takes its old branch. MEASURED, 2d5abcd6 against this branch before its first merge (7dc27d48), the same wide view in the software browser: the picture is the same file, byte for byte, and the page asks for the same 49 shaders, 92 buffers, 36 textures and 81 pipelines. The long marches were emptied for that run (`sky-view.mjs --sky`), so it compares the sky, the points, the optics and all that is asked of the device, not the marched dust.

## How it works

| Piece | Where |
|---|---|
| Entries of the catalogue to rows of the sky; colours; tiles' lists; picking; glow of the unlisted; first light | `src/universe/sky.ts` |
| Where the scene stands, questions to the catalogue, hand-over, flights, links | `src/session/universe.ts` |
| Tiles kept in the browser between visits (IndexedDB, under the build's name) | `src/universe/store.ts` |

1. **Size on screen decides.** Under a pixel a galaxy is one row: a point with all its light. Above, two rows: spheroid and disc, each with its own colour, size and tilt, without arms: the painted field's two bold arms, alike for all, are not the galaxy's own. Above `FULL_PX` (14 pixels of half-light radius on a picture 1000 high) it is made in full.
2. **Colour** comes from the record's eight bands after dust, shifted, dimmed by 1 / (distance² (1 + z)) and by the hydrogen on the way. Past 2 µm: dust as a grey body, then the radio law; X-rays from the record. The band's middle wavelength is used, not the filter's curve.
3. **Hand-over.** The next galaxy's catalogue is made in the worker, before anything made ahead of need, while the old scene is still drawn. No clock: a flight waits at four fifths of its way until the goal is there. Then the frame changes under a resting eye: place, axes, unit and speed are written anew in the new galaxy's frame, and until its volumes are built both galaxies are rows and **no ray is marched**. Then it is shown and its row is taken out in the same frame. This follows `volumes.md`: swap, do not fade.
4. **Depth.** A field is listed from the magnitude that shows about twenty galaxies to two magnitudes past it, or until the next step would pass the list's limit. That hangs on the width of the field alone, so a place at rest shows the same sky on every machine.
5. **Between galaxies** nothing of the scene is drawn. A free flight goes faster there, by the distance to the nearest listed galaxy.
6. **Scenes that are no record** (presets, mergers, the Milky Way) stand in for the record at their address, by default the larger spiral of the scene `group`. They fold back into a row made from their parameters and come back unchanged.
7. **Glow.** Galaxies too faint to be listed are one even light: `mean` of the catalogue summed along the sight line. MEASURED: 4.8 nW m⁻² sr⁻¹ at 0.62 µm (`universe-glow.test.ts`).
8. **First light** is a black body of 2.7255 K times (1 + z of the eye), added to that glow. A place for `cloud/cmb` and `cloud/early-universe`: `firstLight()` in `sky.ts`. No ripples.

## Picking, names and links

A click tells what is there, a double click flies to it. `Universe.pick`, `targets`, `record` and `flyTo` take and give `{ galaxy: Address }`, the shape `Where` of `cloud/names-and-search`, so its finder can be joined without a change. Discs turn by the rule of its `axesOf`, sign for sign. That rule takes the record's `turn` (0 to 1) as radians, so discs turn by at most one radian: a fault of both, to be mended in both at once. Names are not shown yet, because that branch is not in the foundation.

## Mass and light agree

`params.ages` was carried and not read, so the engine worked the mass back from the light with its own mixture of stars. MEASURED on 12 records of the home group: 1.2 to 3 times too heavy, and the gas with it. Now `stellarBudget` (`physics/galaxy-model.ts`) takes mass, spheroid light and the light of stars under a billion years from the record. All eight test galaxies weigh what their records say (`census-mass.test.ts`). Presets carry no ages and stay as they were. A side effect: the dusty early galaxy of `eight.json`, which crashed the emitter before, is made.

## Hooks in shared files

| File | Hook |
|---|---|
| `photometric/renderer.ts` | Sky lists and mean from `owner.universe` when set; no painted neighbours then; the volume off and no points while `empty`; `sceneState`, `canPrepare`, `makeNext` |
| `photometric/renderer-owner.ts`, `gpu/context.ts` | `universe` beside `bodies`; it outlives the device |
| `photometric/physics/galaxy-model.ts` | The record's mass and shares |
| `photometric/types.ts`, `export.ts`, `graph/observe.ts`, `ui/schema.ts` | The two settings, their stage and their line |
| `session/renderer-session.ts` | Follows the switch each frame, pace of free flight, preset changes |
| `ui/engine.ts`, `ui/digicam.ts` | Double click, words for a click |
| `headless.ts` | `universe()` for tools |
| `universe/catalogue.ts`, `pool.ts` | Narrow cones get no more spare room than their own width; `size`, `save`, `load` |

## Cost

Bound by one setting: `MOST_GALAXIES` = 2048 in `sky.ts`. COUNTED at 3024 x 1890 with `tools/universe/sky-counts.ts`; the full list is made of the brightest home galaxies repeated, so it is nearer the worst case than the usual one.

| View | Galaxies, rows | Sources in a tile: mean, most | Reads a pixel: mean, most | Sent to the card when the eye moves | List made in, one core here |
|---|---|---|---|---|---|
| Home, 50 degrees, to magnitude 10 | 15, 29 | 0.08, 3 | 5.4, 20 | 0.37 MB | 2.7 ms |
| The list full | 2048, 3823 | 12.7, 43 | 69, 220 | 1.8 MB | 20 ms |
| The same through a lens ten times as long | 68, 122 | 1.0, 31 | 9.9, 160 | 0.46 MB | 2.8 ms |

Reads are rows of 16 bytes or single words in the sky's pass for wide views (`cone_field`); narrow views use the painted field's cells and sharp lists and read less.

Passes: none new. Memory on the card: none new (the painted field's 16 MB buffer). While the eye is between galaxies the march and the points are not run.

## Errors

A question that fails leaves the sky as it was, with the reason in `Universe.trouble`; a catalogue that cannot be opened leaves the painted sky. Lists that would not fit the buffer are halved until they do. Everything lives in ordinary memory, so after a lost device the next frame writes it again. Nothing here compiles a shader.

## Pictures looked at

All from the engine in a software browser, 320 x 256, one to three of the march's sixteen frames.

- **Sky**, 50 degrees, magnitude 13: groups, clusters, pairs and empty stretches, blue and yellow galaxies, where the painted field showed a dozen dots.
- **Flight** to a spiral 6.8 Mpc from home: it arrives as a full marched galaxy with arms, dust and star-forming regions, its lenticular companion beside it as a row.
- **Hand-over** from one place: row and full galaxy agree in place, tilt, angle and size. At 12 pixels of half-light radius the light on the finished picture agrees to 2 % in red, 3 % in green and 17 % in blue (the full one is bluer), the middle to 2 pixels. The structure still changes at once: in full it has patches and its own arms, as a row it is smooth.
- **From one built galaxy to another**: in software the goal stood under four minutes after the start of the flight. Before the last mend it did not in 28.
- Found by looking and mended: stored pages of the last galaxy showed through while it was folded back; every disc had the same two bold arms (still in pictures 02 and 04); a flight that waited for its goal asked for frames all the time and starved the building of it.

## Not good enough yet

1. **The first sky is slow.** Making the web takes 0.25 to 0.4 s a tile, and that is the catalogue's own cost. MEASURED: a field 46 degrees wide to magnitude 12 took 69 s in one thread; a field 2.3 degrees wide showed 4 galaxies to magnitude 15 after 76 s. A telescope's field of a few minutes of arc therefore stays almost empty for a long time, where the painted field shows hundreds. This is why the switch is off by default. Tiles are kept in the browser for the next visit, which helps only then: a search of 6 Mpc round home took 5.3 s the first time and 13 ms with kept tiles, 1.3 MB, the same galaxies (MEASURED in Chromium, `tools/universe/store-check.mjs`; only builds keep tiles, not the development server).
2. **One full galaxy, not a few.** A second near one stays a smooth row, however large. `placements` can hold up to four, but all share one set of parameters today.
3. A row lies behind the scene's dust even when its galaxy is nearer than the scene's.
4. A preset's row takes its light before dust, so it is a little too bright and blue against the full one.
5. Spheroids' share of each band comes from two average spectra, not from the record.
6. Light has the catalogue's own faults: too few bright spirals, 0.6 of the measured counts at magnitude 17.8 (`universe-catalogue.md`).
7. The glow is even over the sky; `density` of the catalogue is not used.
8. **Not tried:** a graphics card; a click, a double click and a link in the page itself (their logic is tested without a page, and the flights in the pictures were started from a tool); any picture in microwaves or far infrared (first light is checked by number only: 384 MJy/sr at its peak).
9. A preset's row against its full galaxy was not compared.

## Next

1. Tiles for home shipped with the page, and noise made in blocks of eight.
2. `placements` with parameters and axes of their own, then two or three full galaxies.
3. Join `names-and-search`; ripples from `cloud/cmb`.
4. Rows in front of the scene through `local_group`, which already stands before the dust.

## From the join (24 December 2026)

Joined at 74f8ecfb. What the join asked for, and what became of it:

1. *Depth must not hang on the speed of the machine:* done, by the width of the field.
2. *No clock in `arrive()`:* done; it waits for `sceneState`, and `makeNext` puts the wanted galaxy before what is made ahead.
3. *Say what the first sky waits for, build first what the start needs:* not done. The wait was told in the bar until the foundation took waits after the start out of it (2952a7db). Tiles for the start are not shipped, so the sky stays off by default.
4. *A word in the sky's shader instead of `THIN`:* not done. The job's own rule is that no shader changes while the switch is off, and a new branch would change it. The density trick costs nothing and is tested (`universe-sky.test.ts`). It can go when the painted field goes.
5. *`sceneState` reads cache keys:* it still has two callers, `show` and `arrive`.
6. *Tables:* filled.
7. *`turn` as radians:* not done. It must change in `cloud/names-and-search` in the same commit, and this job may push only to its own branches.

## Tests

On this branch merged with c498408d: `npm run typecheck` and the shader check pass (127 files). Unit tests: 2423 pass, 3 fail (`ism-continuity`, barred association median; `soft-browser`, no shell to refuse on this machine; `splat`, test 4). The same three fail with the same numbers on `foundation-next` 2952a7db without this branch. Own tests: `universe-sky`, `universe-session`, `universe-glow`, `census-mass`; in a browser `tools/universe/store-check.mjs`.
