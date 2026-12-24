# The spine: specification for a builder. No code exists yet.

## Read first
- **I did not build it.** My role is design only: I may not change a working tree. There is no worktree, no branch `foundation-spine`, and no sha for the materials job. Nothing in any repository was changed.
- **What you need to do:** give this text to one local building agent. Commit A below is small and unblocks materials.
- **Materials cannot see a local commit.** `cloud/engine-materials` branches from `origin/foundation-next`, and you said "push nothing". Either have a work branch pushed after the credential check, or paste section 2 into that job.
- **How far I checked:** I read the tree at foundation-bar 5d463e7bf and ran nothing. Labels: COUNTED = from the source, DERIVED = worked out, TARGET = a goal nobody has measured.

### Weak points, worst first
1. **Shadows of stones and houses on the ground.** The ground is lit inside `body/trace.wgsl`, which the spine may not touch.
   - The join can darken the ground correctly only on an airless world with one sun.
   - With air, direct and sky light are already added together there, so any darkening is a guess.
   - Real fix: port-living-planet calls `view_share()` (section 6) inside its own lighting. Ask it to leave room for one depth texture array and one uniform.
2. **Hard edges.** The first form has one sample a pixel, so house edges will step. The format has 8 bits for cover. Filling them from four samples is the second form. Do not accept the look of the house before that.
3. **Items need a star system with at least one sphere.** `BodyPass.write` reads `f.eyeKm[0]!`, and the readers' switch comes from `body.scene`. A ship between stars must wait for H1.
4. **The octree cannot hold items.** COUNTED: `VtTree.addSystem` takes galaxies with a root grid, nodes are 80 bytes, and `VtResidency.select` chooses gas bricks. Items on a turning planet have no address there. Use a flat map behind the tree's interface (section 4), not a second tree.
5. **`docs/modules.md` has a hole.** `seen_what` carries no normal and no part, so Matter could not light a mesh. Mended in section 5.

## 1. Files (each under 600 lines)

| Path | Holds |
|---|---|
| `src/engine/kind.ts` | `Kind`, `Item`, `Level`, `GpuPart` (modules.md 1.1, plus the changes in section 9) |
| `src/engine/rows.ts` | `RowSpec` and the generator: WGSL reader, TS writer, TS reader |
| `src/engine/matter/{types,row}.ts`, `matter.wgsl`, `matter-light.wgsl` | `Matter`, material row, substance row, light leaving a surface |
| `src/engine/matter/{families/*,substances,tiles}` | **materials job only** |
| `src/engine/{choose,items,jobs,builds}.ts` | Level choice, list, the two queues |
| `src/engine/fields/{index,stubs}.ts`, `fields.wgsl` | Shared fields |
| `src/engine/surface/{host,planes,pool}.ts`, `{see,matter-pass,join}.wgsl` | Mesh and instance host |
| `src/engine/light/{view.ts,view.wgsl}` | Sun view |
| `src/kinds/index.ts`, `src/kinds/{template,loose-stones,laid-building}/` | The list and three kinds |
| `tests/unit/kinds/*`, `tools/kinds/scene.mjs` | Free tests, scene tool |

## 2. Commit A: matter (give this to the materials job)

**Two tables.** A **substance** is what something is made of: spectra with a source. A **material** says how substances lie at a point: a family plus numbers. Hundreds of materials must not mean hundreds of shaders.

```wgsl
struct Matter {
  sub: vec4u,      // substance rows, 0xffffffff = none
  share: vec4f,    // sum 1
  n: vec3f,        // shading normal, item frame
  rough: f32,      // spread of slope, INCLUDING relief lost below fp
  kelvin: f32,     // 0 = the engine's own temperature
  shade: f32,      // grey factor from piece to piece, about 1
  open: f32,       // share of the sky its own relief leaves free
  wet: f32,        // 0..1, from water and weather, never from the material
  film: u32, film_um: f32,   // thin coat: varnish, oxide, lichen, ice
  thick_m: f32,    // way through for light; 0 = opaque
  below: u32,      // row to show where this one is worn through
}
fn mat_at(row: u32, p: vec3f, n: vec3f, fp: f32, cause: Cause) -> Matter   // p: metres, item's REST frame; fp: metres a pixel
struct Cause { edge: f32, own: f32, up: f32, age: f32 }   // near an edge, this piece's own number, facing up, share of its life
fn mat_<family>(r: MaterialRow, p: vec3f, n: vec3f, fp: f32, c: Cause) -> Matter   // materials job writes these
```

**Material row: 16 words, 64 bytes**

| Word | Holds |
|---|---|
| 0 | family 8 bits, form 8, flags 16 |
| 1 | seed |
| 2, 3 | four substances, u16 each |
| 4 | their shares, unorm8x4 |
| 5 | film substance u16, film thickness in um f16 |
| 6 | rough f16, relief in m f16 |
| 7, 8 | piece length, height, depth, joint, in m, f16 |
| 9, 10 | how strongly it answers to heat, water, wind, life; touch, time, radiation, spare: unorm8x4 |
| 11-15 | ten f16 numbers of the family |

**Substance row on the GPU: 4 x vec4f, made again only when the band changes**

| vec4f | rgb | w |
|---|---|---|
| 0 | share sent back | refractive index |
| 1 | mirror share of a metal | 1 = metal |
| 2 | loss per m | scatter per m |
| 3 | 1 - share sent back (heat glow) | thermal inertia |

```ts
interface Substance { id: string; um: number[]; sent: number[]; metal?: { n: number[]; k: number[] };
  lossPerM?: number[]; scatterPerM?: number; index: number; inertia: number; source: string; measured: boolean }
interface Family { id: string; wgsl: string; twin(r: MaterialRow, p: V3, n: V3, fp: number, c: Cause): Matter; numbers: string[] }
const material: (seed: number, place: PlaceFacts) => MaterialRow;   // the endless maker: seed + place in, row out
```

**Rules**
- Never a colour. One substance table for the whole engine.
- `src/photometric/body/land/spectra.ts` says its own numbers were typed from memory. Bring them in with `measured: false`.
- A family returns the **mean over fp**. Relief smaller than fp goes into `rough`: `rough² += variance of the lost slope`.
- Wear needs a cause from `Cause`. No free noise: drop `wearOf`.
- The switch over families is generated from the list. A kind never branches on a family.

**Tests:** row packs and unpacks to the same bytes; shares sum to 1; twin against WGSL on 4096 points; mean at 8 fp equals the mean of 64 samples at fp; no share sent back above 1; every substance has a source.

**Spine's part:** a `plain` family, one grey substance, and `matter_light`. The materials job replaces nothing, it only adds.

## 3. Rows
- **Declaration:** `{ fixed: { size: 'f32', mat: 'material' }, time: {...}, band: {...} }`. Types: `f32 u32 vec2f vec3f vec4f quat material unorm4 half2`.
- **One buffer for all kinds**, `pool: array<u32>`, read by generated `K_read(o: u32) -> K_Row`. Typed buffers, one a kind, would break the limit of 8 storage buffers.
- Blocks lie in the order fixed, time, band, so a change of band writes only the last.
- The TS offset table and the WGSL text come from the same walk. Tests write random rows and read them back.

## 4. Choice, list, queues

```ts
interface ItemIndex {                       // today a Map; later runs hanging from tree nodes
  put(cell: Address, kind: string, items: Item<any>[]): void;
  drop(cell: Address): void;
  near(eye: FramePosition, reachM: number): Iterable<Entry>;   // sorted by address, never by arrival
}
choose(entry, eye, focalPx, e): number      // coarsest ready level with lengthM * focalPx / distM < e and light error < 1 % x e
jobs.ask(kind, name, record, address, priority); jobs.take(maxBytes)
builds.ask(kind, name, item, estimateMs); builds.run(enc, budgetMs)
```

- **An item is a patch, not a stone.** Each frame the processor works out the patch's place from the eye in doubles, through `commonFrame` and `convert` in `src/core/frames.ts`. Its pieces hold f32 metres from the patch. DERIVED: patches up to 1 km keep pieces within about 0.06 mm.
- Choice has no memory (no hysteresis), so frame N does not depend on the path taken.
- Look at `src/universe/pool.ts` before writing a worker pool. `body/land/store.ts` keeps its own worker until its port ends.
- Builds use `GpuClock` in `gpu/submit-budget.ts` for cost. No second clock.
- Caps: 4096 item draws a frame, 65535 pieces an item, pool 32 MB (the portable binding size). Over a cap, drop the farthest and count it in the debug panel.

## 5. The mesh host

**Planes, made only when the first item appears**

| Plane | Format | Holds |
|---|---|---|
| `seen_dist` | r32float | metres along the ray, 0 = none |
| `seen_what` | rg32uint | x: item 24, cover 8. y: part 16, edge 8, own 8 |
| `seen_form` **(new)** | rg32uint | x: normal, octahedral 2x16. y: uv 2x16 |
| depth | depth32float | reversed, no far plane |
| joined light, through, dist | r32uint, rgba8unorm, r32float **km** | same formats as the body's |

COUNTED: the three colour targets take 20 bytes a pixel, under the portable 32.

**Passes, after `body-trace`**
1. **See.** A full-screen triangle first sets depth from the body's distance (km x 1000, `dist_to_depth`), only where the body covers the whole pixel; elsewhere 0. Then one indexed draw an item: `instanceCount` = pieces, `firstInstance` = first piece, whose first word names the item row. Vertices are read from the pool by `K_pose(row, piece, v, t)`.
2. **Matter and light.** One compute pipeline **a kind**, over the screen rectangle of its items, leaving at once where the pixel is another kind's. Adding a kind then recompiles nobody else.
3. **Join.** c = cover, i = item, b = body, T = share passing:

| Case | Light | Through | Distance |
|---|---|---|---|
| Item nearer, or no body | c (L_i soft + haze) + (1 - c) L_b | (1 - c) T_b | t_i |
| Item behind a half-covered edge or air | L_b + T_b c L_i | (1 - c) T_b | t_b |
| No item | copy | copy | copy |

`soft` and `haze` come from `air_on(..., far = t_i)` in `body/air.wgsl`, or 1 and 0 without air. Light goes in as radiance x omega / len³, through `pack_light`, exactly as at the end of `trace.wgsl`.

**Storage buffers in pass 2:** 4 of `light.wgsl` + air + pool + matter = 7 of 8. So `K_matter` may not read ground pages. What an item needs of the ground goes into its row when it is placed.

**Taking the light without touching the body pass:** `body.frame` is public and holds `balls`, `sources`, `pairs`, `cover`. Upload copies, import `body/light.wgsl`, bind group 0, 1-4. The item gives `BodyPoint { body it stands on, up, edge, height in km }`. Air: call the exported `airTables` for a copy of its own. I did not read the bindings in `air.wgsl`; check them.

**Hooks outside `src/engine`, complete as far as I found**

| File | Change |
|---|---|
| `gpu/frame-graph.ts` | Three passes after `bodyTracePass` in `TILE_RADIATIVE_PASSES`, `enabled: ctx => ctx.b.items.on`. They read and write `layer`; check that `PassGraph` allows a second writer |
| `renderer.ts` 1510-1511, 1549-1551, 2704 | Bind `layer.light/through/dist`, an accessor that returns **the body's own textures** when no item is drawn |
| `renderer.ts` about 1397 | Size with the body's planes; `invalidateBindGroups()` when the accessor changes |
| `renderer.ts` 894, 912 | Join `shed` and `remake` |
| `renderer.ts` after `body.write` (about 1929) | `items.write(camera, frames, body.frame)` |

The line numbers may move with the ports. Drawn mode (3293) reads `body.frame` and will not show items yet.

**Off:** no planes, no pipelines, no passes, the same bind groups. Test: the pass list and the bound texture ids equal those without the engine; then one picture compared by hash.

**Errors:** each pass has its own label and goes through the existing guard and `computePipeline`. A refused pass leaves the accessor on the body's planes, so the frame is right without items. Only `device.lost` is a loss.

## 6. Sun view, first form
- The strongest source only. Three squares round the eye, 32 m, 256 m and 2 km wide, 1024² depth32float each, moved in whole texels along axes fixed to the ground.
- `view_share(p, n, src) -> f32`: 16 reads. The blur is the source's angular width x the distance to the blocker, so shadows widen with distance.
- It multiplies `Lit.light` in one wrapper, `light_on(point, n, src)`, the only light call a kind gets. Beyond 2 km it returns 1.
- Drawn again only when the sun has moved by a quarter texel, the eye has crossed a texel, or an item has changed.

## 7. Shared fields
One reader a field, `fields.height(body, dir, level)`, with a WGSL twin; owners and operator order as in modules.md 2.3. `register(owner)` throws on a second owner, and a cycle stops the start with the names in it.

| Field | Stub |
|---|---|
| `land.height` | 0 m; on the present planet `systemFrames(scene).solid[].height`, which exists |
| `land.matter` | grey substance, dry |
| `water.level` / `flow` | none / 0 |
| `climate` | 288 K, 2 mm rain a day, every month |
| `medium` | air 1.2 kg/m³, still, 288 K |
| `cover` | none |
| `air`, `sky.light` | none |

## 8. The three kinds

| Kind | Level 0 (nothing ready) | Then |
|---|---|---|
| `template` | grey ball, 20 faces, in the vertex shader | 320 faces; 5120 faces from a job |
| `loose-stones` | 20-face stone shaped from its row in `K_pose` | cut stone from a job |
| `laid-building` | walls and roof as boxes from the record | faces with openings; laid pieces from a job |

- **Stones:** law from `cloud/ground-close` bf3e85e17, `photoreal/tools/objects/ground-close/src/{place,stone}.rs` (`Law::share`, `lot`, `Solid`). Below one pixel a stone is not drawn: it belongs to `land.matter`. Sink each by a third of its height, since the drawn ground may be coarser than the processor's.
- **House:** `cloud/architecture` 3b760193d, `photoreal/tools/objects/buildings/solid.ts` and `architecture/build.ts`, run in a worker. Replace `mat()`, which gives RGB, with material rows; `tone` becomes `own`. Take the brick mortar from this branch, the only one where it is mended.
- **Scene tool:** `node tools/kinds/scene.mjs <id>`: flat ground, one sun, 480 px, three bands, software browser. It must refuse to run on this Mac.

## 9. Corrections to `docs/modules.md`
1. 2.2: `seen_form` added; `seen_what.y` is part, edge, own; uv moves to `seen_form`.
2. 1.1: an item may hold `pieces`; `K_pose` and `Hit` get `piece`/`part`.
3. 1.2: the new `Matter`; kinds call `mat_at` and `light_on`.
4. 1.2: `K_matter` may not read fields; placing does.
5. 2.1: See for the ground stays in the body pass until H-steps split it; until then the join carries the weight.
6. 2.4: name `view_share` as the call every ground shader must make.
7. State that items live in a flat map until the tree takes them.

## 10. Order and gates

| Commit | Content | Gate |
|---|---|---|
| **A** | `matter/types`, `row`, `matter.wgsl`, `plain` family | Section 2 tests. **Tell materials** |
| **B** | `kind`, `rows`, `fields` with stubs | Round trip, second owner refused, cycle refused. **First milestone** |
| **C** | `choose`, `items`, `jobs`, `builds` | Same choice from any order and thread count |
| **D** | Host, planes, join, ball | Off is identical; ball in front of, behind and across the planet's edge; no jump between levels |
| **E** | Sun view | Shadow width against the sun's angle on a flat plate |
| **F, G** | Stones, then the house | **Second milestone:** ball, stones, house and galaxy sky in one picture |

After D, ask the bench lane (a5e9b78f439989ad5) for a slot. TARGET: every submission under 100 ms. The cost of the three passes is unknown until then.

## Decisions for you
1. **Who builds.** I suggest one agent for A to G, since the join and the interface change together.
2. **How materials gets commit A:** push a work branch, or paste section 2.
3. **Ground shadows on worlds with air:** ask port-living-planet now to call `view_share`, or accept that a house there casts no true shadow at the second milestone. I recommend asking now; that file is already open.
