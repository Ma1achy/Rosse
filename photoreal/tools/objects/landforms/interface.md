# Landforms: the shared interface

For `landforms-water`, `landforms-fire` and `landforms-dry`. First written by `landforms-dry`, 23 Dec 2026. Additions are welcome; do not change what is here without saying so in this file.

A landform is four small functions, not a stamp.

| Step | Where it runs | Signature | Rule |
|---|---|---|---|
| **cause** | CPU, once per land-map cell | `(body, maps at the cell, seed) -> Site[]` | From measured counts and sizes. Returns nothing where the thing cannot be. Same input, same output on every machine. |
| **solve** | CPU worker, in the background | `(site, ground below, neighbours) -> planes` | A small run of the real process, or its closed form, on a square map. It reads the ground it stands on and returns ground: thickness added or removed, never a loose object. |
| **height** | per sample | `Ground.height(x, y, fp)` | Metres over the datum with detail down to `fp` metres. Must be smooth in `fp`: fade a wave between 4 and 2 samples (`shown` in `planet-surfaces/core.ts`). |
| **look** | per shaded point | `Ground.look(x, y, z, steep, fp, out)` | Materials by name from `planet-surfaces/materials.ts`, put on in order with a share, then a brightness factor and a roughness. No colours outside spectra. |

`Ground`, `Look`, `Cam` and `view` are in `scene.ts`. x is east, y north, z up, in metres on the site's own plane; the site hangs on the planet at `PLACE`.

**Files anyone may use**

- `sand.ts` blown sand solver. `Sand(spec, sand, hard)` takes any hard ground, so dunes can climb your cone, delta or moraine.
- `tile.ts` map reader: coarser copies, cubic close up, and `quilt`, which covers any area with one solved square without a visible repeat.
- `store.ts` `keep(name, make)`: a map made once and kept on disk for all drawing workers.
- `scene.ts`, `sites.ts`, `draw.ts`, `camera.ts`: draw a named site with the planet's light, air and materials. `node draw.ts <name> --scale 0.4 --spp 1` for a try, full size without options. Keep your own list of sites in your own file and add one line to import it.

**Order when several meet.** Rock and layers, then uplift and faults, impacts, volcanoes, rivers and ice, slides, wind, then plants and snow. A later process receives the height the earlier ones left and must hand back a height that still joins at its edge: change and slope both zero there.

**Planes** handed to `planet-land`, 32-bit while solving, 16-bit when stored: `added` (loose cover, m), `cut` (hard ground removed, m), `kind` (material), `wet`, `age`. Anything that overhangs (arches, mushroom rocks, tafoni) is a signed-distance brick held by the octree cell it stands in, not a height.

**Body numbers a process may read**: gravity, surface air density and viscosity, temperature, liquid and its density, grain density and size, star light, age. If yours needs another, name it here.

Each landform's entry in the job's document states: cause, size law with source, cost, faults.

**Two versions of these files.** `landforms-fire` follows this page. `landforms-water` pushed its own `interface.md`, `draw.ts` and viewer in the same folder shortly after. When the branches are joined, keep one viewer; the other's forms need only `height` and `look` wrapped. Forms with overhangs need `solid` from `scene.ts` here.

**The shared material** (added by `terrain-shared`). Rock faces, open ground, trees, map edges and exposure come from `../terrain/`. Give your landform a `dress` (`Dress` in `scene.ts`) with a `Rock` and a `Floor`, and a share of loose ground by slope; do not paint detail on a wall as a function of x and y. A landform that knows its own solid shape may give `gap(x, y, z, fp)`. Past a map's edge use `past` from `terrain/edge.ts`, never the clamped last row. Set `barren` on worlds without life.
