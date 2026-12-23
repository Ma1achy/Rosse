// Scenes for the CPU renderer: real clusters of procedural galaxies with the tables and gas maps the shaders read.
//   npx vite-node tools/nebula-shapes/export.ts OUT_DIR [count]
import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { PRESETS } from '../../src/photometric/generated/config';
import { generateProceduralSplats } from '../../src/photometric/procedural';
import { buildGasMaps, GAS_MAP_R } from '../../src/photometric/physics/dust/gas-maps';
import { dustField } from '../../src/photometric/physics/dust/field';
import { sceneDust } from '../../src/photometric/physics/gas/birthplace';
import { HA_PER_PHOTON } from '../../src/photometric/physics/gas/ionisation';
import { spitzer } from '../../src/photometric/physics/nebular/front';
import { vtFillComp, vtGasBlock, vtSystemComps, vtSystemRows, VT_FILL_COMP_FLOATS } from '../../src/photometric/volume/fill-tables';
import { birthCloud, clusterStars, discMean, type HiiCluster } from '../../src/photometric/volume/hii-clusters';
import * as hiiGpu from '../../src/photometric/volume/hii-gpu';
import { VT_FRAME_ROWS, VT_SYSTEM_ROWS } from '../../src/photometric/volume/layout';
import { vtRootLevel } from '../../src/photometric/volume/lattice';
import { displayStretch, haPerMillionLsunR, NEBULA_LOG_AGE, nebularGroupLight, SURVEY_PRESETS, compileBandLut } from '../../src/photometric/spectra';
import { bandGrainOptics } from '../../src/photometric/physics/dust/grain';
import { makeDefaultObs } from '../../src/session/defaults';
import type { ObsState } from '../../src/photometric/types';

const out = process.argv[2]!, want = +(process.argv[3] ?? 64);
mkdirSync(out, { recursive: true });
copyFileSync('src/photometric/physics/data/gamer-lut.r16f', `${out}/gamer-lut.r16f`);
const TAU_PER_H = 4.88e-22 * 3.085677581e18;
// Procedural presets only, no named galaxy.
const jobs: [keyof typeof PRESETS, number][] = [['spiral', 1], ['spiral', 77], ['barred', 5], ['flocculent', 11], ['clumpy_vdi', 3], ['dwarf_irr', 8]];

const s = SURVEY_PRESETS.hst_true_halpha;
const obs = { ...makeDefaultObs(), presentMode: 1, surveyPreset: 'hst_true_halpha', cameraPreset: 'hst_acs', bandIds: s.bandIds } as ObsState;
const [main, ha] = nebularGroupLight(obs), stretch = displayStretch(obs), k = compileBandLut(obs);
writeFileSync(`${out}/colour.json`, JSON.stringify({ main: [...main!], ha: [...ha!], stretch, grain: [...s.bandIds, 'hst.acs.f658n'].map(b => bandGrainOptics(b)), lut: Object.fromEntries(Object.entries(k).filter(([, v]) => (v as { length?: number }).length === undefined || (v as { length: number }).length < 40)) }, null, 1));

type Cand = { g: number; c: HiiCluster; pc: number; row: object };
const all: Cand[] = [];
jobs.forEach(([preset, seed], g) => {
  const params = { ...PRESETS[preset], seed };
  const ctx = generateProceduralSplats(params, undefined as never).structureCtx;
  if (!ctx?.gas || !ctx.hii) { console.log(preset, 'no gas'); return; }
  const gas = ctx.gas, maps = buildGasMaps(gas, ctx), n = GAS_MAP_R, pc = 1000 * gas.kpcPerUnit;
  const comp = new Float32Array(VT_FILL_COMP_FLOATS);
  vtFillComp(comp, 0, { rotation: [1, 0, 0, 0, 1, 0, 0, 0, 1], scale: 1, centre: [0, 0, 0], layer: 0, primary: true });
  const radius = Math.max(4.8, gas.tables.maxR / gas.tables.kpcPerUnit);
  const sys = vtSystemRows({ ctx, ism: ctx.params as never, lutReady: true, gasParams: maps.params, localPerWorld: 1, rootLevel: vtRootLevel(radius), maxLevel: 10 });
  const gasRow = VT_FRAME_ROWS + VT_SYSTEM_ROWS;
  vtSystemComps(sys, comp, () => gasRow);
  const block = vtGasBlock(maps.params), tables = new Float32Array(4 * gasRow + block.length);
  tables.set(sys, 4 * VT_FRAME_ROWS); tables.set(block, 4 * gasRow);
  writeFileSync(`${out}/g${g}.tables`, Buffer.from(tables.buffer));
  // Shader texture: x radius, y azimuth; layer 0 columns, layer 1 aux.
  const tex = new Float32Array(8 * n * n);
  [maps.map, maps.aux].forEach((m, l) => { for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let c = 0; c < 4; c++) tex[4 * (l * n * n + j * n + i) + c] = m[4 * (i * n + j) + c]!; });
  writeFileSync(`${out}/g${g}.gas`, Buffer.from(tex.buffer));
  const dust = sceneDust(ctx), field = (p: [number, number, number], w: number) => dustField(dust, null, p, w), mean = discMean(ctx, gas);
  console.log(preset, seed, 'pc/unit', pc, 'clusters', ctx.hii.clusters.length, 'maxR', gas.tables.maxR);
  for (const c of ctx.hii.clusters) {
    const u = 1 / pc, st = clusterStars(c, seed >>> 0), stars = gas.ionised.mappedStars * c.massMsun / ctx.hii.mass;
    all.push({ g, c, pc, row: null as never });
    (all[all.length - 1] as { row: unknown }).row = () => {
      const b = birthCloud(c, pc, field, mean), d2g = 10 ** c.logZ, tau = TAU_PER_H * d2g, rMax = Math.max(8 * c.sigmaPc, 2.5 * c.cloudPc, 30);
      return { g, id: `${preset}.${seed}.${c.id}`, centre: c.centre, pc, q49: c.q / 1e49, age: Math.max(c.ageMyr, 0.02), mass: c.massMsun, rMax, reach: ((hiiGpu as { HII_REACH?: number }).HII_REACH ?? 1.2) * rMax, d2g, host: !!c.host, cloudPc: c.cloudPc, nPeak: c.nPeak,
        at: b.at, sigma: b.sigma, peak: b.peak * tau, giantAt: b.giantAt, giantPeak: b.giantPeak * tau, wide: b.wide, drawn: b.drawn, tau,
        line: HA_PER_PHOTON * 1e49 / haPerMillionLsunR(NEBULA_LOG_AGE, 0), stars: stars * (1 - st.share), radius: spitzer(c.q, 100, c.ageMyr),
        list: st.stars.map(x => [...x.at, x.light * stars]), meanN: mean(c.centre as never), fieldAt: field(c.centre as never, 2 * u) };
    };
  }
});
// Spread the picks over ionising light, age and birth density: farthest-point choice on those three.
const f = (a: Cand) => [Math.log10(a.c.q / 1e49) / 1.2, a.c.ageMyr / 3, Math.log(a.c.nPeak) / 1.7, a.g * 0.25, a.c.host ? 0.4 : 0];
const F = all.map(f), dist = all.map(() => Infinity), pick: number[] = [];
let next = 0;
while (pick.length < Math.min(want, all.length)) {
  pick.push(next);
  let best = -1;
  all.forEach((_, i) => { const d = Math.hypot(...F[i]!.map((x, j) => x - F[next]![j]!)); dist[i] = Math.min(dist[i]!, d); if (dist[i]! > best) best = dist[i]!; });
  next = dist.indexOf(best);
}
const rows = pick.map((i, n) => ({ n, ...(all[i]!.row as unknown as () => object)() }));
writeFileSync(`${out}/regions.json`, JSON.stringify(rows, null, 0));
console.log(all.length, 'regions in all;', rows.length, 'picked');
console.log('single stars in all', all.reduce((a, x) => a + clusterStars(x.c, 1).stars.length, 0));
