// Where the brightest regions lose their light: npx vite-node tools/objects/nebula-census/giants.ts lmc,m33,m31 6
// For each seed: heaviest complex of any age and of those now alight, its light if all its stars were born at once and kept
// (peak), what they give today, what stays inside, and the brightest region an aperture of 185 pc radius holds (as 30 Doradus and NGC 604 were measured, about 370-400 pc across).
import { drawCensus } from '../../../src/photometric/physics/nebular/census';
import { PHOTON_MYR_PER_MSUN } from '../../../src/photometric/physics/nebular/chain';
import { HA_PER_PHOTON } from '../../../src/photometric/physics/gas/ionisation';
import { discs } from './galaxies';
const seeds = Number(process.argv[3] ?? 6), from = Number(process.argv[4] ?? 1), med = (x: number[]) => [...x].sort((a, b) => a - b)[x.length >> 1] ?? NaN;
for (const g of process.argv[2]!.split(',')) {
  const rows: number[][] = [];
  for (let s = from; s < from + seeds; s++) {
    const { ctx, activity } = discs(g, s)[0]!, c = drawCensus(ctx, ctx.gas!, activity), k = HA_PER_PHOTON * c.scale, pc = 1000 * ctx.gas!.kpcPerUnit, lit = c.complexes.filter(x => x.ageMyr < 8);
    const by = new Map<number, [number, number]>(); for (const r of c.regions) { const v = by.get(r.complex) ?? [0, 0]; v[0] += r.q; v[1] += r.held; by.set(r.complex, v); }
    const best = [...by.entries()].sort((a, b) => b[1][0] - a[1][0])[0]!, x = c.complexes[best[0]]!, near = (d: number) => Math.max(...c.regions.slice(0, 40).map(r => c.regions.reduce((a, o) => a + (Math.hypot(o.at[0] - r.at[0], o.at[1] - r.at[1]) * pc < d ? o.held : 0), 0)));
    const top = c.complexes.map(y => y.top).sort((a, b) => b - a), sum = lit.reduce((a, y) => a + y.msun, 0);
    rows.push([c.sfr, c.scale / 0.65, sum / (c.sfr * 8e6), Math.log10(Math.max(...c.complexes.map(y => y.msun))), Math.log10(Math.max(...lit.map(y => y.msun))), Math.log10(top[top.length >> 1]!), Math.log10(top[0]!), Math.log10(x.msun * PHOTON_MYR_PER_MSUN / 3.5 * k), Math.log10(best[1][0] * k), Math.log10(best[1][1] * k), Math.log10(near(185) * k), Math.log10(c.regions[0]!.held * k), x.ageMyr, c.wolfRayet.length, c.wolfRayet.length / c.sfr]);
  }
  const names = ['sfr', 'scale', 'stars<8Myr/mean', 'M max', 'M max lit', 'top med', 'top max', 'L peak', 'L now', 'L held', 'L in 185 pc', 'L region', 'age', 'WR', 'WR/sfr'];
  const ap = rows.map(r => r[10]!).sort((a, b) => a - b); console.log(g, 'share of seeds above 39.5:', (ap.filter(x => x > 39.5).length / ap.length).toFixed(2));
  console.log(g + '\n' + names.map((n, i) => `  ${n.padEnd(16)} ${med(rows.map(r => r[i]!)).toFixed(2).padStart(8)}   ${rows.map(r => r[i]!.toFixed(2)).join(' ')}`).join('\n'));
}
