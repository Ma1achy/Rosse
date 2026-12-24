# Exact ground

The ground that decides footsteps, collision and paths has the same bits on every machine. This page says how that was checked, how to use it, and what must stay true.

## Do the bits agree?

**Yes.** The first comparison did not: an arm64 Mac gave `902dadc710c6cb65`, x64 gives `df659ae890fdcad0`. The ground was not the cause. The test chose its 60 places with the engine's own `Math.sin`, and one of them (`Math.sin(29 * 5.3 + 1)`) has another last bit on arm64. An arm64 Node 22.24 under emulation gives the Mac's sum exactly, and with places from whole numbers both give one sum. The test now uses our own sine; its sum is `1b08d83d04e0b436`.

The wider test reads 5.2 million heights and slopes on six worlds (9 km to 12 100 km in radius): scattered, at poles and cube corners, on page and face edges, in the steepest blocks found, crowded, and along walks uphill where each step hangs on the last. That is 36 sums, kept in `tools/objects/exact-ground/cases.txt`. All 36 agreed in:

| Where | How |
|---|---|
| Node 22.24 and 24.24, x64 | TypeScript in two orders of reading, and WebAssembly, on 4 workers |
| Node 22.24, arm64 (emulated) | TypeScript |
| Chromium 159; Bun 1.5 (JavaScriptCore); QuickJS (no compiler) | TypeScript |
| Rust 1.97, x64 | optimised, not optimised, and built for a processor with fused operations |
| Rust 1.97, arm64 (emulated) | optimised |

The code as it was before this work gives the same 36 sums. Not tried: Firefox, a real arm64 machine for the 36 sums, 32-bit processors.

**Check your machine**, from `photoreal/`: `node tools/objects/exact-ground/check.mjs` (6 s here). `--bundle F` writes one script for any other engine. Native: `cargo run --release` in `tools/objects/exact-ground` (1 s).

## Using it

```ts
const f = new Footing(firm(land, radiusM));       // no need of the slower `world`
f.at(d)                   // { height, rise }: m over the sphere; a vector up the slope, as long as its tangent
f.cell(d)                 // { face, i, j, p, q }: the cell, about 1 m wide, and the place in it
f.block(face, a, b)       // 9 x 9 heights of 8 x 8 cells; read only
f.bound(face, i, j)       // { low, high }: no height in the cell is outside. boundBlock: of 8 x 8 cells
new Ahead(f, w).near(d, 60)   // blocks within 60 m from a worker, nearest first; call as often as you like
```

- `d` is a direction on the ground's own turning axes, of any length but 0.
- A block that comes late changes no answer: `at` makes what it lacks. So never ask whether a block is there, and never let that decide anything.
- To sweep a body: walk the cells under its path with `cell`, skip those whose `high` is under it, then test the rest. Over a face's edge take the direction, not `i + 1`.
- **Rust:** `rosse_exact_ground::Footing` has `at`, `cell`, `block`, `bound`, `bound_block`, `put`. **WebAssembly:** `land/core.ts`; build it with `build.sh`.

## What it costs

A 4-core Intel Xeon at 2.3 GHz, a cloud machine with nothing else running; milliseconds a block of 8 x 8 cells. Mars-like, then Moon-like, which has the most craters.

| | Before | TypeScript | WebAssembly | Rust |
|---|---|---|---|---|
| Next to blocks already made | 0.97, 4.4 | **0.14, 0.35** | 0.09, 0.21 | 0.07, 0.25 |
| Far from any other | 2.2, 5.1 | 0.66, 1.0 | 0.27, 0.55 | 0.22, 0.50 |

- **A walk of 1 km**, a read every 10 cm: 156 blocks, 0.006 ms a read (0.021 before). **Known ground:** 0.29 microseconds a read (0.38), in Rust 0.07.
- **The worker** laid in the 404 blocks within 60 m in 85 ms in Chromium, start of the worker included.
- **Why it is faster:** neighbours share their coarse nodes, cells of craters, corners of noise and thrown blocks. Nothing is worked out that the height does not ask for. No sum was put in another order.

## What must stay true

- **Only + - * / and square roots on doubles, and whole numbers.** `Math.sin`, `exp`, `log`, `pow`, `tanh`, `atan2`, `hypot`, `cbrt` and `**` are not the same everywhere. Nor may tests choose places with them.
- **The order of every sum is part of the rules.** The TypeScript and the Rust say each expression in one order; change both or neither, then run both checks.
- **Rust:** plain `rustc` never fuses on its own, at any `opt-level` or `target-cpu`. Forbidden: `mul_add`, the `algebraic_*` and `f*_fast` operations, `-C llvm-args=-fp-contract=fast`, and `sin`, `exp`, `powf` and their kin; `clippy.toml` catches the methods. Rust's `round`, `max` and `min` differ from JavaScript's at halves and at -0: use those in `det.rs`.
- **WebAssembly:** no relaxed SIMD, no `wasm-opt --fast-math`. Plain wasm has no fused operation.
- **C or C++, if ever:** `-ffp-contract=off`, no `-ffast-math`. Compilers for arm64 fuse unless told not to. 32-bit x86 needs SSE2.
- **The host** must not flush tiny numbers to zero on the thread (some audio code does).
- **Not exact:** `matter`, what lies on the ground. Its table of histories (`weathered.ts`, `history/`) uses the engine's own functions. It agreed between x64 and arm64 here, but nothing promises that. Friction or anything else that decides must not hang on it yet.

## Faults found in the ground, not mended

The rules make sheer steps where no cliff was meant. Mending them changes bits, so it is left to whoever next changes the rules.

1. **Terraces of wide craters.** How much of a terrace is there is drawn anew for each step, and jumps between steps: 122 m within one cell on the Mars-like world, 168 m on the Moon-like. The draw should run on smoothly with height on the wall.
2. **Edges of old wet craters.** Their levelling does not come back to 0 at three radii, where the crater ends: steps of 9 to 66 m. It should fade out before that.
3. **Craters thrown out by wide ones** are only looked for within a fixed way of the parent, though they fly farther. A fifth (22 % on the Moon-like world) are never drawn, and the line cuts through others: 187 m in one case. The line runs along block edges, so there two blocks give their shared nodes different heights. The search should reach 6 radii of the parent.

The smallest world of the test has Mars's volcanoes on a 9 km ball. That is a test of numbers, not a world.

## How the other jobs would join

Read on 24 December, while both were being written. Nothing was changed there.

**cloud/solid-ground** (`src/solid/ground.ts`) has the same grid, level and blocks.

- Its `Relief.heights(face, level, x0, y0, 8)` is `maker.block(face, x0 / 8, y0 / 8)`. `block` must stay 8: by fault 3, blocks of another size can give other heights. Blocks from the worker go into its `accept`.
- **It cuts each cell into two triangles; `Footing.at` bends one sheet through the four corners.** They differ by up to a quarter of `h00 + h11 - h10 - h01` in mid cell. Feet and collision must use one. I suggest its triangles, and `Footing` for blocks and bounds only.
- It needs `top(d, reach)`, a cheap upper bound over a wide place. `boundBlock` gives it near by. Far off there is only `TOP_M`, 23 km; bounds by coarse page are still to be made.

**cloud/exact-minds** (Rust, `motion`) asks for `Land`, a function of flat x and y that several threads may call.

- `Footing::at` keeps blocks and so needs `&mut`. Make the blocks under a company's area first and hand over a table that is only read, or give each worker its own `Footing`: the bits are the same.
- The flat place must become a direction by one written rule with a fixed origin for each block of time, never the camera's.
- Its `det.rs` has the same series summed in another order, so last bits differ from `universe/det.ts` and from the one here. Each is exact in itself, but the ground must keep its own.
