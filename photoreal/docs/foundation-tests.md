# Tests of `foundation`

Newest first, one section a commit. OLD: the test fails on `arch/octree` too. NEW: it does not, or it has no such test.
Software WebGPU only; nothing here is a speed of the engine.

## 7bee5962 (and its parent a53f4f1a)

**The engine did not start on this commit.** Every start stopped at `WGSL import not found: dust-reads.wgsl`.
`src/shaders/photometric/dust-volume-march.wgsl:8` imports the file, and the hand-kept map in `src/photometric/renderer.ts`
(`resolveShaderImports`) did not hold it. Type check, `validate:wgsl` and the unit suite cannot see this: `validate:wgsl` reads
imports from disk. Mended on this branch in its own commit, with `tests/unit/renderer-shaders.test.ts`, which assembles every shader the
renderer asks for from that map (fails without the mend, passes with it).

| Check | Result |
|---|---|
| Type check | clean |
| `validate:wgsl` | 77 files, 0 errors |
| `compile:wgsl` | commit as it is: fails, engine never starts. With the mend: running |
| Unit suite | 169 files: 1363 pass, 9 fail, 3 marked skipped in the code itself |

One "Timeout calling onTaskUpdate" from vitest itself: the machine was busy with a browser at the same time. No test ran out of time.

### Failing tests

All nine also fail on the previous `foundation` commit a53f4f1a. The eight that exist on `arch/octree` pass there, on the same machine: all NEW against it.

1. `disc-structure.test.ts`, "gives the warm gas the contrast of its own turbulence, in the march and its twin". `VT_CALM` is 0 in
   `src/shaders/photometric/volume/vt-sample.wgsl:702` and `src/photometric/volume/sample-twin.ts:85`; the law (`CALM`,
   `physics/dust/gas-maps.ts:55`) gives .813. Both branches that were joined (`backup/universe`, `backup/full-spectrum`) have .81, and the
   comments and `physics/spectrum/DESIGN.md` still describe it. With 0 the warm atomic gas takes all the fine filaments. Either a switch
   left off or a choice nobody wrote down. Would change: back to .81 in both places.
2. Eight checksums of the splat catalogue: `abi-v2.test.ts` (spiral, barred, elliptical, antennae_merger), `galaxy-scene.test.ts`
   (spiral, barred), `ism-continuity.test.ts` (spiral, barred). The checksums came with `backup/universe`; the join then took two files
   from the spectrum side: `subsystems/diffuse-stellar.ts` (metals of old stars from `discMetals`, no old star under 1 Gyr) and
   `physics/data/gas.json` (lifted dust: height 1.44 to 1.6, share .03 to .04, most 1.7 to 2). Proof: with only those two files put back, all
   three catalogues dumped (spiral, barred, elliptical) are byte for byte those of `backup/universe`, and `abi-v2` and `galaxy-scene` pass.
   Same counts and same x, y; 230 lifted dust clouds stand 1.11 (1.6/1.44) higher, 4600 dust splats change optical depth, stars change metals only.
   So this looks like a meant change with checksums not taken again. The integrator should record them again; not done here.

Skipped in the code, not by this run: `real-galaxies.test.ts` (bar angle of real_m33 and real_m51), `vt-cloud-detail.test.ts` ("ruling 3: not met").
