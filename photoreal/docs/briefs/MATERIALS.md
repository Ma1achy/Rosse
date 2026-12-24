# MATERIALS: the catalogue of every surface we have or need

**CHANGE OF ORDER, 24 December 17:45 UTC, for the running job materials.** The owner has paused everything that does not build the one engine (UNIFY.md, PAUSED.md). So turn your work into the engine now: save what you have, then branch `cloud/engine-materials` from origin/foundation-next. Write the shared material as docs/modules.md wants it (`Matter`: substances and kelvin, never colours): the row of a material with bytes, one table of spectra with sources, families and ageing laws in WGSL with a twin in TypeScript, the filter with distance, tiles made on demand within a budget. Fifteen kinds are enough at first: the best of the catalogue (shingle, scree, seabed sand, granite, limestone, soil, snow, ice, laid stone, brick, plaster, planks, worn steel, painted hull, leaf). Plus the endless maker's address: seed and place in, row out. A coming part `src/engine/` (branch foundation-spine) will hold the mesh host that uses it: agree through the interface in docs/modules.md, stay in `src/engine/matter/` and tests. No more offline picture rounds than you need to check it.

For the job materials, and for everybody who makes a thing with a surface. One line a kind, as JSON, in `materials/land.jsonl`, `materials/life.jsonl`, `materials/built.jsonl` beside this page (all three are here), with notes in `materials/*-notes.md`. Quality 0 to 3 was given by eye at full size: 3 passes close by, 2 from afar, 1 looks like clay, 0 bad or not seen.

**Land and water: 200 kinds. 143 made (6 of quality 3, 66 of 2, 62 of 1, 9 of 0), 19 only shown, 4 only named, 34 missing.**

## Correction for the job materials, before anything else
`cloud/one-light`, named there as your base, lacks the mended rock: no `rock-look/`, no `ground-close/`, and old versions of `land-kinds/matter.ts` and `ground-history/ground.ts`, so the vertical streaks would come back. Take `rock-look`, `land-kinds` and `ground-history` from `cloud/rock-look` and `ground-close` from `cloud/ground-close` into your branch now. Keep what you have made.

## What the shared maker must do that none does today
1. Steep things are bodies or carry detail asked in space, never heights on a grid with stretched noise.
2. Parts at real sizes (grains, crumbs, plates, chips), each with its own shade; not one noise at all sizes.
3. Light through: ice, snow, salt, quartz, marble, wax, leaves.
4. Roughness that changes over a surface from the same causes as colour and height.
5. Edges worn by age and place, not one radius for all.
6. One table of spectra with a source for each. Today there are at least nine, typed from memory, that disagree (Mars dust at 0.55 um: 0.155, 0.170, 0.132).
7. Room in the engine: its land page holds six substances, five a page, and no roughness, coat or light-through channel. Several hundred kinds need a change there: propose it, with bytes.

The five ways in `materials/land-notes.md` ('Five ways that should become the shared one') are where to begin: lift them, do not write them again. The 21 separate systems listed there are what the shared maker takes the place of.

**Living things, real and imagined: 187 kinds. 150 made (quality 3: 8, 2: 71), 6 only shown, 5 only named, 26 missing.** 36 of the made ones were never drawn: the best described fur (`animals-2`), feathers (`birds-2`), scales (`reptiles`), wings and shells (`small-animals`) and moss (`small-green`) have code and no picture. Draw one close picture of each before you judge or replace them. Notes: `materials/life-notes.md`, with five more ways worth lifting and 23 more systems.

**Made things, of people, ships and imagined peoples: 267 kinds. 146 made, 31 only shown, 15 only named, 75 missing (each needed new, old and ruined). Of those that exist: one of quality 3 (the fitted wall of rock-world), 51 of 2, 87 of 1, 53 of 0.** Notes: `materials/built-notes.md`. Three causes to mend at once:
- Blotches on walls: `wearOf` in `buildings/age.ts` adds noise without a cause, and `built.rs` has one pattern for mud, limewash and plaster. Without both, unevenness in open light falls from 8.9 to 3.2 %.
- Pale patches on brick are a bug: the mortar sheet swells through the bricks. Mended on `cloud/architecture`; still in `cloud/buildings` (`solid.ts:84`) and `cloud/settlements` (line 82): take the mend over.
- The rim of the turning wheel looks like a tyre: 137,000 blocks of nearly one dark dull matte on a round tube with even hoops, gaps under a pixel. It needs panels of a few kinds, sizes and ages, and a finish that takes over their mean when they fall under a pixel.

**All together: 654 entries, and 60 separate systems counted in the three parts (a few of both appear in more than one part), to be replaced by one.**

## The plan (owner, 24 December)
'Yeah, just take the best things from all of the material systems, like the best looking materials. And then the ones that are weak, we can just improve. And then if they're all like procedural, then that's great, because then it means we can then just eventually create a system to infinitely generate materials.'

1. **Take the best.** For each family the best version we have goes in as it is, by quality mark and by your eye, with its numbers and tests. Old and new must look the same after the move (a picture pair for each). Do not write again what is good.
2. **Mend the weak**, worst first, through the shared laws, so that one mend lifts many kinds.
3. **Then no list at all: a maker of endless materials.** A material is a point in one space: substances (minerals, metals, pigments, polymers, water, tissue, glass, imagined ones with true index and absorption) x build (crystals, layers, fibres, foam, grains, cells, courses, weave, scales, shells) x making (cooled, pressed, grown, fired, beaten, woven, poured) x history (heat, water, wind, life, touch, time, radiation). Our kinds are named points in it.
   - From a seed AND a place: the rock of a world from its chemistry and heat, a people's plaster from that rock, a beast's coat from its climate and pigments. The same address always gives the same material.
   - Rules keep it possible: which substances meet, what holds together, hardness, melting, colour from absorption and not from a colour wheel. Under `imaginedLife` or a named broken rule more is allowed.
   - Relatives, children of two, and a walk between two materials that is believable at every step.
   - Taste: a cheap score that throws out mud, noise and glare, learned from the quality marks of this catalogue and from judges; a dial from quiet to strange. Show 200 unpicked ones on one sheet, then the share a fresh judge calls real, and beautiful.
   - Cost stays the same however many there are: the engine holds families and numbers, never one shader for each kind.

## The interface for the engine (from SPINE.md beside this page; `src/engine/matter/`)
The spine's builder writes types, row, `plain` and `matter_light` on his own branch. If they are not on origin/foundation-next yet, write the same files with the same names; they will be joined. Your part: `families/`, `substances`, `tiles`.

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

