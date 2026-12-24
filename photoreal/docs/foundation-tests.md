# Tests of `foundation`

Newest first, one section a commit. OLD: the test fails on `arch/octree` too. NEW: it does not, or it has no such test.
Software WebGPU only; nothing here is a speed of the engine.

## 7f494827

Tested from this branch, which is that commit plus test changes. dc78e992, pushed 8 minutes of work earlier, was skipped for it.

| Check | Result |
|---|---|
| Type check | clean |
| `validate:wgsl` | 0 errors |
| `compile:wgsl` | not run yet on this commit |
| Unit suite | 1473 pass, 17 fail, 3 skipped in the code itself |

### Failing tests

None of the 17 fails on the previous `foundation` commit 441c0457: all NEW against it. "Nebula parent" is `backup/nebulae-next`, where the same files were run too.

**Mended on this branch, each in its own commit**

- `band-order` (4) and `dust-mean` (1): the tests' own stand-ins for a graphics card had no `writeTexture` (`volume/hii-gpu.ts:218`), no region scene
  (`volume/host.ts:409`) and no region cells (`dust-volume.ts:828`). They have them now; no check changed. `band-order` draws no regions of
  its own, so the regions' light after a change of bands is tested nowhere.
- `milky-way`, far ultraviolet: 0.776 of what the star formation rate wants, the bound is 0.85. The test sums packets, and the clusters of regions with a
  front map are in no packet since this commit. With them it is 0.89. Fails on the nebula parent too (0.726).
- `free-port`: `tools/_neb_capture.mjs` and `tools/transport-split/render.mjs` asked vite for port 0, which gives its default port. They use `freePort()` now. Both parse; neither was run.

**For the integrator**

- `young-light`, H alpha of the star formation rate (3): .576, .547 and .321 for milky_way, real_m31 and barred; the test wants .65. Two laws met here.
  The spectrum side takes a fixed share of the photons the star formation rate implies (`physics/gas/ionisation.ts:21`, which says it is to be replaced by the nebula laws). The nebula side
  sums the clusters it draws (`volume/hii-clusters.ts` `hiiClusters`: `usedQ`, `diffuseQ`, `smoothUsed`) and `subsystems/hii-nebulae.ts` divides those by the rate. For the Milky Way what is left
  of the drawn photons is .65, but only 88 % of the photons are drawn; in the barred galaxy 49 %. So a galaxy's H alpha now hangs on which clusters its seed draws. Would change: scale the
  drawn photons to the rate once per galaxy, or decide that the scatter is meant and test the mean over seeds. Not done: it is a choice of law.
- `starlight`, "counts the light of the catalogue once" (1): 0/0. With mapped regions no packet is a compact region (`hii-nebulae.ts`: `microDetail: dig || ctx.hii ? .1 : 2.85`), so `regions` is empty.
  The numbers themselves are finite. The test should pass `mappedStars(ctx)` to `starlightBudget` and use a galaxy without maps for the packet part.
- `splat` Test 4 (1): a merger's light differs from the sum of its two galaxies by .27 %, bound 1e-5. Galaxies in a collision get no gas maps and so no mapped regions (`ctx.hii` is not set), alone they do, and the two ways do not give the same
  light: packets 4453, maps 4538 (1e6 L_sun) of 32030. Also means that no nebula with a front map is drawn in a merger. Fails on the nebula parent too (.24 %).
- `birth-snapshot`, outer layer (1): a small change of thickness and warp changes the number of single stars, 641248 to 638768 floats (155 stars). Their number follows `resolvedStarLum1e6LsunR`, which now holds the stars of mapped clusters
  (`procedural.ts:644`, `clusterStarLum`), and clusters find their place in the gas by its height. Stars will appear and vanish while those sliders move. Passes on the nebula parent.
- `ism-continuity` (3): two checksums of the gas disc, which had to change with the nebulae (the nebula parent has stale ones as well), and the barred median of young light on dense gas, .622 for a bound of .65. The nebula parent has another version of that test.
- `film-presets` (1): the band table changed because the lines of the regions did (`spectra.ts:283`, `gridLogU`). Film settings are the same. Record again if the new line ratios are meant.

## 441c0457

| Check | Result |
|---|---|
| Type check | clean |
| `validate:wgsl` | 77 files, 0 errors |
| `compile:wgsl` | not run on this commit. Run on 7bee5962 with the missing file added, whose code differs from this one only in comments and tests: 0 faults, 35 modules, 122 pipelines, 18 of them with empty bodies |
| Unit suite | 170 files: 1385 pass, 0 fail, 3 skipped in the code itself |

NEW failures: none. The nine of 7bee5962 are settled here: eight checksums recorded again, and `VT_CALM` = 0 written down as a choice.
Its comment says 0 and .81 have not been compared on the one-sum noise; still so.

The run still ended with "Timeout calling onTaskUpdate", which makes vitest report failure although every test passes. Vitest gives up on a
worker that is silent for 60 s; two tests in `near-groups.test.ts` hold the thread 45 to 50 s on a free processor. They now let it go between places
(own commit on this branch; no number, count or limit changed, all nine tests pass).

### Shaders no check draws

- Never put together by `compile:wgsl` (parsed only): `dust-composition.wgsl`, `dust-field-probe.wgsl`, `body/ground.wgsl`, `specials/splats-to-samples.wgsl`,
  `volume/neb-fields.wgsl`, `volume/neb-fields-probe.wgsl`. The tool lists them itself. The browser suites that use some of them were not run.
- Made and matched to their layouts, never run: `build_lum_histogram`, `sky_cells_pass`, `expose_cells`, `fs_cells`, `convolveLayers`,
  `compare_scene`, `scanner_light`, `dye_x`, `dye_y`, `white_x`, `white_y`, `leak_ambient`, `leak`, `spread`, `print`, `sheet`, `pinhole`, `separate`,
  `isolateRaster`, `splitReflection`, `reflectPupil`, `decimate`, `upsample`, `restrict2x`, `conv64Rgb`, `brightGather`, `extractBrightStars`, `deposit`,
  `mergeDeposits`, `cl_fill`, `cl_near`.

### Pictures

In progress.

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
| `compile:wgsl` | commit as it is: fails, engine never starts. With the mend: 0 faults |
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
