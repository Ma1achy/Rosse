# The shared interface of the landform jobs

For `landforms-fire`, `landforms-water` and `landforms-dry`. First written by `landforms-fire`, 23 Dec 2026. Code: `patch.ts` in this folder.

**One page of ground.** A landform is a function that reads and changes a `Patch`: a square map in metres, z up, x east, y north, cell centres at `(i + 0.5) size / n - size / 2`. It holds named planes in shared memory, so worker threads can fill rows.

| Plane | Meaning | Unit |
|---|---|---|
| `h` | top of the solid ground | m |
| `mat` | top material, one of `MAT`; nearest-cell read | code |
| `id` | which flow, sheet or block the cell belongs to, -1 for none | number |
| `thick` | thickness of that flow or sheet | m |
| `ash` | loose cover lying on the material | m |
| `age` | years since the top was laid down or cut | yr |
| `veg`, `snow` | share of plants and snow, filled last from climate and age | 0..1 |
| `water` | level of standing water, `NOWATER` where none | m |
| `open` | share of the sky seen, filled last | 0..1 |
| `tint` | oxidised or altered colour | 0..1 |
| `heat` | temperature of hot ground, 0 where cold | K |
| `dx`, `dy` | direction the material moved | unit vector |

**Site.** The world's record at the place (`Site` in `patch.ts`): gravity, air, temperature, rain, wind, sea level, seed. A form asks these, never the name of a planet.

**A form gives three things.**
1. *Cause:* `(site, maps) -> how many per area, how big`, zero where it cannot happen.
2. *Shape:* `(patch, parameters, seed) -> void`, joined to the ground it finds: it reads `h` first and builds on it, cuts it or floods it.
3. *Names:* the planes above, so that colour and fine relief follow from material, age and flow, not from the form.

**Order is time.** Forms run oldest first on one page; a later one covers or cuts an earlier one. Between them, call `rivers()` (water at work, `landforms-fire/grow.ts`, on the solver of `planet-land/solve.ts`), and `refine()` to pass to a finer page. Plants, snow and openness are filled after the last form.

**Joining the land maps.** The page is a window in a land map: start `h` from `planet-land`'s `ground()`, add `h_after - h_before` back to the map, and pass `mat`, `ash` and `age` as extra planes. Keep the change zero at the frame. NOT YET WIRED to the globe maps: our pages stand on their own country for now.

**Same everywhere.** Only seeded integer hashes; no thread order. `Math.exp`, `sin` and `pow` may differ in the last bit between engines (`planet-land/det.ts` has exact ones for whatever decides a river's way).

**Adding a plane or material:** append to `PLANES` or `MAT`, never renumber.
