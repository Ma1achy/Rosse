/**
 * Lists every nebula of a galaxy as JSON: npx vite-node tools/objects/nebula-census/dump.ts OUT.json m31,m33 1,2,3
 * regions: x y z (scene units) L(H-alpha, after dust, erg/s) radius(pc) age(Myr) stars(Msun) heaviest star n_e distance to its cloud(pc)
 *   then nearness to the crest, [O/H], height, distance downstream of the birthplace (pc), stars of its complex (Msun)
 * shells: x y z kind radius(pc) H-alpha n age(kyr) speed; clouds: x y msun radius active reflects; holes: x y radius
 */
import { writeFileSync } from 'node:fs';
import { sceneDust } from '../../../src/photometric/physics/gas/birthplace';
import { HA_PER_PHOTON } from '../../../src/photometric/physics/gas/ionisation';
import { drawCensus } from '../../../src/photometric/physics/nebular/census';
import { stellarBudget } from '../../../src/photometric/physics/galaxy-model';
import { planetaryNebulae, PN_FLOATS } from '../../../src/photometric/physics/planetary/population';
import { discMean } from '../../../src/photometric/volume/hii-clusters';
import { remnants } from '../../../src/photometric/volume/remnants';
import { discs } from './galaxies';

/** Which way the gas turns. */
const gasTurn = (ctx: { winding: number }) => -ctx.winding;
const out: Record<string, unknown[]> = {}, r4 = (x: number) => Number(x.toPrecision(5));
for (const g of process.argv[3]!.split(',')) for (const seed of process.argv[4]!.split(',').map(Number)) {
  const regions: number[][] = [], shells: number[][] = [], clouds: number[][] = [], births: number[][] = [], holes: number[][] = [], pns: number[][] = [], wr: number[][] = [], totals: Record<string, number> = { sfr: 0, stars: 0, hi: 0, h2: 0, cc: 0, ia: 0, wr: 0, wind: 0, pn: 0, line: 0, diffuse: 0, scale: 0, kpc: 1, hidden: 0 };
  for (const [disc, { ctx, activity }] of discs(g, seed).entries()) {
    const gas = ctx.gas; if (!gas) continue;
    const c = drawCensus(ctx, gas, activity), r = remnants(ctx, gas, sceneDust(ctx), c, discMean(ctx, gas)), pn = planetaryNebulae(ctx), pc = 1000 * gas.kpcPerUnit, off = 1e3 * disc, unit = HA_PER_PHOTON * c.scale;
    for (const x of c.regions) { const k = c.complexes[x.complex]!; regions.push([x.at[0] + off, x.at[1], x.at[2], x.held * unit, x.radiusPc, x.ageMyr, x.msun, x.star, x.n, Math.hypot(k.wanderPc, Math.hypot(...x.at.map((y, a) => y - k.at[a]!)) * pc), k.ridge, k.logZ, k.zPc, (k.moved[1] * x.at[0] - k.moved[0] * x.at[1]) / Math.hypot(x.at[0], x.at[1]) * pc * Math.sign(gasTurn(ctx)), k.msun].map(r4)); }
    for (const s of r.shells) shells.push([...s.centre, s.kind, s.radiusPc, s.ha, s.n, s.ageKyr, s.speed].map(r4));
    for (const x of c.clouds) { const k = c.complexes[x.complex]!; clouds.push([k.at[0] - k.moved[0] + off, k.at[1] - k.moved[1], x.msun, x.radiusPc, +x.active, +x.reflects].map(r4)); }
    if (g === 'lmc') for (const x of c.complexes) if (x.msun > 300 && x.ageMyr < 60) births.push([x.at[0] - x.moved[0], x.at[1] - x.moved[1], x.ageMyr].map(r4));
    for (const x of c.holes) { const k = c.complexes[x.complex]!; holes.push([k.at[0] + off, k.at[1], x.radiusPc].map(r4)); }
    for (let i = 0; i < pn.count; i++) pns.push([pn.data[i * PN_FLOATS]! + off, pn.data[i * PN_FLOATS + 1]!, pn.data[i * PN_FLOATS + 2]!, pn.data[i * PN_FLOATS + 3]!, pn.data[i * PN_FLOATS + 4]!].map(r4));
    for (const w of c.wolfRayet) wr.push([w.at[0] + off, w.at[1], w.msun].map(r4));
    const add = (k: string, v: number) => { totals[k]! += v; }, line = c.q * unit, held = c.regions.reduce((a, x) => a + x.held, 0) * unit;
    totals['kpc'] = gas.kpcPerUnit; totals['scale'] = c.scale / 0.65;
    add('sfr', c.sfr); add('stars', stellarBudget(ctx.params).stellarMass); add('hi', gas.tables.profiles.masses.mHI); add('h2', gas.tables.mH2); add('cc', c.ccRate); add('ia', c.iaRate); add('wr', c.wolfRayet.length); add('wind', r.windBubbles); add('pn', pn.count); add('line', line); add('diffuse', line - held); add('hidden', r.hidden);
  }
  (out[g] ??= []).push({ seed, ...totals, diffuse: totals['line'] ? totals['diffuse']! / totals['line']! : 0, regions, shells, clouds, holes, births, wrs: wr, pns: seed === 1 ? pns : [] });
}
writeFileSync(process.argv[2]!, JSON.stringify(out));
