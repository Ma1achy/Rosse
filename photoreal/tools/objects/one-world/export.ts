/**
 * The galaxy as the march reads it: the renderer's own tables, gas maps, cloud and H II prims, line colours, and the
 * smooth star light on a grid. npx vite-node tools/objects/one-world/export.ts OUT [seed]
 */
import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { buildGasMaps, GAS_MAP_R, GAS_PARAM_VEC4 } from '../../../src/photometric/physics/dust/gas-maps';
import { vtFillComp, vtGasBlock, vtSystemComps, vtSystemRows, VT_FILL_COMP_FLOATS } from '../../../src/photometric/volume/fill-tables';
import { hiiScene } from '../../../src/photometric/volume/hii-gpu';
import { cloudPrims } from '../../../src/photometric/volume/prims';
import { VT_FRAME_ROWS, VT_SYSTEM_ROWS, VT_GAS_BLOCK_ROWS } from '../../../src/photometric/volume/layout';
import { vtRootLevel } from '../../../src/photometric/volume/lattice';
import { STIR_N, stirTile } from '../../../src/photometric/physics/nebular/stir';
import { nebularGroupLight, observedFluxScale, SURVEY_PRESETS } from '../../../src/photometric/spectra';
import { bandGrainOptics } from '../../../src/photometric/physics/dust/grain';
import { evalDiscWarpZ } from '../../../src/photometric/subsystems/galaxy-field';
import { makeDefaultObs } from '../../../src/session/defaults';
import type { ObsState } from '../../../src/photometric/types';
import { density, galaxy, type Galaxy, type V3 } from './galaxy';
import { FADE, ladder, msT, shownAt } from './ladder';
import { bandColour, SUN_NU } from './colour';

export const GRID = { r: 128, phi: 256, z: 40, rMax: 5.2, zTop: 0.5 } as const;

export interface Tables { tables: Float32Array; hiiRow: number; systemRow: number }
export function exportGalaxy(g: Galaxy, out: string): Tables {
  mkdirSync(out, { recursive: true });
  const { ctx, pc } = g, gas = ctx.gas!, maps = buildGasMaps(gas, ctx), n = GAS_MAP_R, f32 = (name: string, a: Float32Array) => writeFileSync(`${out}/${name}`, Buffer.from(a.buffer, a.byteOffset, a.byteLength));
  copyFileSync('src/photometric/physics/data/gamer-lut.r16f', `${out}/gamer-lut.r16f`);
  // the renderer's tables: frame rows, one system, its gas block, the regions (VtHost.build)
  const comp = new Float32Array(VT_FILL_COMP_FLOATS); vtFillComp(comp, 0, { rotation: [1, 0, 0, 0, 1, 0, 0, 0, 1], scale: 1, centre: [0, 0, 0], layer: 0, primary: true });
  const radius = Math.max(4.8, gas.tables.maxR / gas.tables.kpcPerUnit), gasRow = VT_FRAME_ROWS + VT_SYSTEM_ROWS, hiiRow = gasRow + VT_GAS_BLOCK_ROWS;
  const sys = vtSystemRows({ ctx, ism: ctx.params as never, lutReady: true, gasParams: maps.params, localPerWorld: 1, rootLevel: vtRootLevel(radius), maxLevel: 10 });
  vtSystemComps(sys, comp, () => gasRow);
  const hii = hiiScene([{ ctx, kept: (maps as unknown as { kept: number }).kept }], hiiRow), tables = new Float32Array(4 * hiiRow + hii.rows.length);
  tables.set(sys, 4 * VT_FRAME_ROWS); tables.set(vtGasBlock(maps.params), 4 * gasRow); tables.set(hii.rows, 4 * hiiRow);
  // colours: band light against the Sun's, so (1, 1, 1) is sunlight; row 4, 5 of the optics are albedo and asymmetry
  const s = SURVEY_PRESETS.alexa65_rgb, obs = { ...makeDefaultObs(), presentMode: 1, surveyPreset: 'alexa65_rgb', cameraPreset: 'alexa65', bandIds: s.bandIds } as ObsState;
  // the band tables carry the flux of the observation's distance; here light is luminosity
  const flux = observedFluxScale(obs.distanceMpc, obs.redshiftZ), neb = nebularGroupLight(obs).map(x => x / flux), grain = s.bandIds.map(b => bandGrainOptics(b));
  for (let row = 0; row < 4; row++) for (let c = 0; c < 3; c++) tables[4 * (8 + row) + c] = neb[4 * row + c]! / SUN_NU[c]!;
  // Lines are pure colours, which wide filters blur into yellow. Each group keeps its band energy but goes where the CIE observer
  // puts its lines in linear sRGB: [O III] 501 nm teal, H-alpha with H-beta rose, [N II] and [S II] deep red (hand-set, within 15 % of energy).
  { const t = (row: number, f: (r: number, g: number, b: number) => number[]) => { const o = 4 * (8 + row); tables.set(f(tables[o]!, tables[o + 1]!, tables[o + 2]!), o); };
    t(0, (r, g, b) => [0.1 * r, 0.62 * g, 0.55 * g + b]); t(1, (r, g, b) => [r + 0.1 * g, 0.36 * g, b + 0.35 * g]); t(2, (r, g, b) => [r, 0.02 * r, 0.5 * b]); }
  f32('tables.f32', tables);
  const tex = new Float32Array(8 * n * n);
  [maps.map, maps.aux].forEach((m, l) => { for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let c = 0; c < 4; c++) tex[4 * (l * n * n + j * n + i) + c] = m[4 * (i * n + j) + c]!; });
  f32('gas.f32', tex);
  const N = STIR_N + 1, tile = stirTile(1.33), stir = new Float32Array(4 * N ** 3);
  for (let i = 0; i < N ** 3; i++) { const o = i % N % STIR_N + STIR_N * (Math.floor(i / N) % N % STIR_N + STIR_N * (Math.floor(i / N / N) % STIR_N)); for (let c = 0; c < 4; c++) stir[4 * i + c] = tile[4 * o + c]!; }
  f32('stir.f32', stir);
  const clouds = cloudPrims(maps.clouds, maps.params[4 * (GAS_PARAM_VEC4 - 1)]!, null), prims = [...hii.prims, ...clouds], P = new Float32Array(20 * prims.length);
  prims.forEach((q, i) => { const m = q.rows ?? [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; P.set([...q.centre, q.kind, ...m[0]!, ...m[1]!, ...m[2]!, ...(q.params ?? [0, 0, 0, 0]), Math.hypot(...q.hi.map((x, a) => x - q.centre[a]!)) / (q.kind === 3 ? Math.sqrt(3) : 1), 0, 0], 20 * i); });
  f32('prims.f32', P);
  // smooth star light: density and star-forming share over radius (squared spacing), azimuth and height above the warped plane
  const D = new Float32Array(2 * GRID.r * GRID.phi * GRID.z), warp = new Float32Array(GRID.r * GRID.phi);
  for (let i = 0; i < GRID.r; i++) for (let j = 0; j < GRID.phi; j++) {
    const r = GRID.rMax * (i / (GRID.r - 1)) ** 2, a = 2 * Math.PI * j / GRID.phi, x = r * Math.cos(a), y = r * Math.sin(a), z0 = evalDiscWarpZ(ctx, r, a); warp[i * GRID.phi + j] = z0;
    for (let k = 0; k < GRID.z; k++) { const u = 2 * k / (GRID.z - 1) - 1, d = density(g, [x, y, z0 + GRID.zTop * Math.sign(u) * u * u] as V3), o = 2 * ((i * GRID.phi + j) * GRID.z + k); D[o] = d.total * g.lightPerDensity; D[o + 1] = d.young; }
  }
  f32('stars.f32', D); f32('warp.f32', warp);
  // its unresolved share against x = limit x distance^2, in bands, for old and star-forming places: the same mix of stars as the ladder
  const NX = 128, U = new Float32Array(6 * NX), rs = ladder(g), x0 = Math.log(1e-14), x1 = Math.log(10), all = [0, 0];
  const mix = (young: number, M: number) => { const giants = M > 3.5 ? 0 : M < 0 ? 0.92 - 0.75 * young : 0.55 - 0.35 * young, a = bandColour((M < -1 ? 3700 : M < 0.4 ? 4250 : M < 1.4 ? 4750 : 5050) * 1.01), b = bandColour(msT(M)); return a.map((q, c) => giants * q + (1 - giants) * b[c]!); };
  for (let y = 0; y < 2; y++) for (const r of rs) all[y]! += r.lum * r.perDensity;
  for (let i = 0; i < NX; i++) for (let y = 0; y < 2; y++) for (const r of rs) { const w = r.lum * r.perDensity / all[y]! * (1 - shownAt(r.lum / Math.exp(x0 + (x1 - x0) * i / (NX - 1)))), c = mix(y, r.M); for (let b = 0; b < 3; b++) U[6 * i + 3 * y + b]! += w * c[b]!; }
  f32('left.f32', U);
  const ion = gas.ionised as unknown as Record<string, number>, dig = Object.fromEntries(Object.entries(ion).filter(([, v]) => typeof v === 'number'));
  writeFileSync(`${out}/scene.txt`, [`pc ${pc}`, `regions ${hii.prims.length}`, `prims ${prims.length}`, `hiiRow ${hiiRow}`, `rows ${tables.length / 4}`, `gridR ${GRID.r}`, `gridPhi ${GRID.phi}`, `gridZ ${GRID.z}`, `rMax ${GRID.rMax}`, `zTop ${GRID.zTop}`, `nLeft ${NX}`, `left0 ${x0}`, `left1 ${x1}`, `fade ${FADE}`,
    ...[0, 1, 2].map(c => `grain${c} ${grain[c]!.k} ${grain[c]!.albedo} ${grain[c]!.g}`), `rootLevel ${vtRootLevel(radius)}`].join('\n') + '\n');
  const regions = hii.regions.map((r, i) => ({ i, id: r.c.id, centre: r.c.centre, q49: r.c.q / 1e49, age: Math.max(r.c.ageMyr, 0.02), rMax: r.rMax, radius: r.radius, d2g: 10 ** r.c.logZ, at: r.cloud.at, sigma: r.cloud.sigma, peak: r.cloud.peak, giantAt: r.cloud.giantAt, giantPeak: r.cloud.giantPeak, wide: r.cloud.wide, cloudPc: r.c.cloudPc, core: r.core, stars: r.stars, mass: r.c.massMsun }));
  writeFileSync(`${out}/regions.json`, JSON.stringify(regions)); writeFileSync(`${out}/ionised.json`, JSON.stringify(dig));
  console.log(`galaxy ${g.seed}: ${hii.prims.length} regions, ${clouds.length} clouds, colours`, [...neb].map((x, i) => i % 4 < 3 ? +(x / SUN_NU[i % 4]!).toFixed(3) : '|').join(' '), 'grain', JSON.stringify(grain), JSON.stringify(dig));
  return { tables, hiiRow, systemRow: VT_FRAME_ROWS };
}
