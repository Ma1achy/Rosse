// Star formation drawn over the galaxy's own, and that the first slots are the census's: npx vite-node tools/objects/nebula-census/check.ts
import { drawComplexes, censusSfr } from '../../../src/photometric/physics/nebular/census';
import { CYCLE } from '../../../src/photometric/physics/nebular/chain';
import { discs } from './galaxies';
for (const g of (process.argv[2] ?? 'm31,m33,lmc,smc,grand_spiral,milky_way').split(',')) for (const seed of (process.argv[3] ?? "1,2").split(",").map(Number)) {
  const { ctx, activity } = discs(g, seed)[0]!, sfr = censusSfr(ctx.gas!, activity); let t = performance.now(); const part = drawComplexes(ctx, ctx.gas!, sfr, 1134).list, a = performance.now() - t; t = performance.now();
  const all = drawComplexes(ctx, ctx.gas!, sfr).list, b = performance.now() - t, sum = all.reduce((s, x) => s + (x.msun >= 100 ? x.msun : 0), 0);
  console.log(g, seed, 'made/wanted', (sum / (sfr * 1e6 * CYCLE)).toFixed(3), 'same', JSON.stringify(part.slice(0, 1134)) === JSON.stringify(all.slice(0, 1134)), 'ms', a.toFixed(0), b.toFixed(0), 'n', all.length);
}
