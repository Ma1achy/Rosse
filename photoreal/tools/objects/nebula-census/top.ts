// Brightest region and bright-end slope against the heaviest complex allowed: npx vite-node tools/objects/nebula-census/top.ts m31,m33 6
import { drawCensus } from '../../../src/photometric/physics/nebular/census';
import { HA_PER_PHOTON } from '../../../src/photometric/physics/gas/ionisation';
import { discs } from './galaxies';
const seeds = Number(process.argv[3] ?? 6);
for (const g of process.argv[2]!.split(',')) {
  const top: number[] = [], slope: number[] = [], n: number[] = [], leak: number[] = [], cl: number[] = [];
  for (let s = 1; s <= seeds; s++) { const { ctx, activity } = discs(g, s)[0]!, c = drawCensus(ctx, ctx.gas!, activity), L = c.regions.map(r => r.held * c.scale * HA_PER_PHOTON), hi = L.filter(l => l > 1e37);
    top.push(Math.log10(L[0]!)); slope.push(1 + hi.length / hi.reduce((a, l) => a + Math.log(l / 1e37), 0)); n.push(hi.length); leak.push(c.leaked); cl.push(Math.log10(Math.max(...c.clouds.map(x => x.msun)))); }
  const f = (x: number[], d = 2) => { const y = [...x].sort((a, b) => a - b); return `${y[0]!.toFixed(d)} ${y[y.length >> 1]!.toFixed(d)} ${y[y.length - 1]!.toFixed(d)}`; };
  console.log(g.padEnd(11), 'log max', f(top), '| slope', f(slope), '| >1e37', f(n, 0), '| leak', f(leak), '| cloud', f(cl, 1));
}
