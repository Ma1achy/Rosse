# Ground history: ground made by what happened to it

23 Dec 2026. Job `ground-history`. Code: `photoreal/tools/objects/ground-history/`. Pictures: branch `cloud/ground-history-images`.

**Status: the interface below is ready to build on. The rest of this document is being filled in.**

## 1. The interface

World -> conditions at a place -> history -> ground state -> picture. Import these; do not copy them.

| Step | Call | File | Gives |
|---|---|---|---|
| World | `World`, `WORLDS`, `stands(w, T)`, `airDensity`, `airColumn` | `world.ts` | gravity, air, star, liquid, swings of temperature, wind, hits, age, life. Named worlds are presets; no process reads a name |
| Rock | `Stone`, `STONES` | `stone.ts` | what it is made of, strength, porosity, how it dissolves and decays, beds, sheets, melt. **Never cracks, pits, coats or stones** |
| Place | `Spot` | `conditions.ts` | what the land maps know: height, slope, hollow, walls above, drainage area, distance carried, sink, sand supply, waves, warm water |
| Conditions | `conditions(world, spot, grainDensity)` -> `Cond` | `conditions.ts` | temperature, rain, run-off, dryness, frost share, wind over its threshold, sand flow, flood depth, largest grain moved, grain that floats |
| Laws | one function each | `laws.ts` | numbers with their source beside them |
| History | `historyOf(world, stone, years)` -> `Episode[]` | `history.ts` | ordered list of `{ process, years, then? }`; `then` holds what was different about the world at that time |
| Working through | `live(world, stone, spot, episodes, palette)` -> `Ground` | `history.ts` | the ground state at one place |
| Operators | `OPS[process](state, step)` | `operators.ts` | one for each process; leaves the state untouched when its means are missing |
| Ground state | `NAMES`, `G`, `get`, `set` | `state.ts` | a row of plain numbers, below |
| Page | `makePage(body, n, cell, x, y)` -> `Page` | `page.ts` | worn heights, and the state as maps of a quarter of the size each way |
| Reading | `heightAt(page, x, y)`, `stateAt(page, x, y, row)` | `page.ts` | smooth reads; states blend, so kinds have no borders |
| Picture | `ground(row, body(stone, seed), site, out)` | `ground.ts` | height above the page, colour, gloss at any pixel size. Reads the row and the rock only |

**Ground state** (lengths marked log2 are kept as powers of two)

| Group | Numbers |
|---|---|
| Loose cover | `cover` depth m, `grain` log2 m, `sort` spread, `rnd` roundness, `fine` share of silt and clay, `damp`, `cr cg cb` colour |
| Stones | `stones` share of ground, `stoneL` largest (log2 m), `stoneR` roundness, `stoneCut` planed by wind, `sunk` buried share, `er eg eb` colour |
| Cracks of the cover | `plate` width (log2 m), `plateD` depth, `plateO` opening, `plateE` raised rim, `plateF` stones in the rims, `plateHex` pattern, `plateOn` strength |
| Break of the rock | `block` spacing (log2 m), `open`, `step` how far blocks stand out, `hex` columns, `worn` corner radius, `flakeT` `flake` sheets, `shell` glass chips |
| Holes | `pit` (log2 m) `pitA` share `pitBed` along beds; `bub` `bubA` gas bubbles |
| Wind | `flute`, `polish`, `wx wy` direction, `rip ripH` ripples, `rip2 rip2H` large ripples of thin air |
| Skins | `rust`, `varn`, `dust` with `dr dg db`, `lime`, `salt`, `frost`, `glass`, `rope`, `rind`, `bleach` |
| Life | `mat` with `mr mg mb`, `lichen`, `turf` |
| No air | `pock`, `pockMin`, `ripe` |
| Built by water | `terrace`, `rill` |

**For sister jobs**

| Job | Take | Give |
|---|---|---|
| ground-close | the stones, cover, crack and skin groups as the input of your shapes | better shapes behind `ground()`; keep its arguments |
| rivers-lakes | `Cond.q`, `depth`, `moves`, `floats` and the operator `run` | `Spot.area`, `km`, `sink`, water level |
| ocean-2 | `Spot.surf`, the operator `salts` | wave strength along the coast |
| plant-kinds, living-ground | `turf`, `lichen`, `mat` shares, `cover`, `fine`, `damp`, `Cond.moist` and `T` | cover shares back into `turf`; it shields ground from wind and run-off |

To add a process: write one operator, add its name to `Process` and to the order in `historyOf`, and add a test that it leaves nothing without its means.
