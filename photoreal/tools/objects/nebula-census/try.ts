import { drawCensus } from '../../../src/photometric/physics/nebular/census';
import { PHOTON_MYR_PER_MSUN } from '../../../src/photometric/physics/nebular/chain';
import { HA_PER_PHOTON } from '../../../src/photometric/physics/gas/ionisation';
import { discs, GALAXIES } from './galaxies';
console.log('photons x Myr per Msun', PHOTON_MYR_PER_MSUN.toExponential(3), 'KE12', (1.36e47).toExponential(3));
const med = (x: number[]) => x.length ? [...x].sort((a, b) => a - b)[x.length >> 1]! : NaN;
for (const name of process.argv[2] ? process.argv[2].split(',') : Object.keys(GALAXIES)) for (const seed of (process.argv[3] ?? '1').split(',').map(Number)) for (const { ctx, activity } of discs(name, seed)) {
  if (!ctx.gas) { console.log(name, 'no gas'); continue; }
  const t = performance.now(), c = drawCensus(ctx, ctx.gas, activity), ms = performance.now() - t;
  const L = c.regions.map(r => r.held * c.scale * HA_PER_PHOTON), n = (x: number) => L.filter(l => l > x).length;
  const top = c.complexes.map(x => x.top * x.msun).reduce((a, b) => a + b, 0) / Math.max(1, c.complexes.reduce((a, x) => a + x.msun, 0));
  // Slope above 1e37 (maximum likelihood).
  const hi = L.filter(l => l > 1e37), slope = 1 + hi.length / hi.reduce((s, l) => s + Math.log(l / 1e37), 0);
  const w = c.clouds.filter(x => x.msun > 3e4), idle = w.filter(x => !x.active).length / w.length;
  console.log(name, seed, `ms ${ms.toFixed(0)} sfr ${c.sfr.toFixed(3)} slots ${c.slots} complexes ${c.complexes.length} stars ${c.stars} scale ${(c.scale / .65).toFixed(2)} top ${top.toExponential(1)} | regions ${L.length} >1e36 ${n(1e36)} >1e37 ${n(1e37)} max ${L[0]?.toExponential(1)} slope ${slope.toFixed(2)} leak ${c.leaked.toFixed(2)} R med ${med(c.regions.map(r => r.radiusPc)).toFixed(0)} | cc ${c.ccRate.toFixed(2)} (${(c.sfr * 1.05).toFixed(2)}) ia ${c.iaRate.toFixed(2)} wr ${c.wolfRayet.length} | clouds ${c.clouds.length} >3e4 ${w.length} idle ${idle.toFixed(2)} max ${Math.max(0, ...w.map(x => x.msun)).toExponential(1)} refl ${c.clouds.filter(x => x.reflects).length} | holes>100 ${c.holes.filter(h => h.radiusPc > 100).length} >360 ${c.holes.filter(h => h.radiusPc > 360).length}`);
}
