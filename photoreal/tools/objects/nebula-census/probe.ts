// Quick look at what the renderer holds today: donors, mapped regions, shells, and what each step costs.
import { generateProceduralSplats } from '../../../src/photometric/procedural';
import { findScenario } from '../../../src/photometric/presets';
for (const id of process.argv.slice(2)) {
  const t0 = performance.now(), b = generateProceduralSplats(findScenario(id)!.params, {}), c = b.structureCtx, t1 = performance.now();
  const h = c.hii, r = c.remnants, q = (h?.clusters ?? []).map(x => x.q).sort((a, b) => b - a);
  console.log(id, 'ms', (t1 - t0).toFixed(0), 'gas', !!c.gas, 'galaxies', b.galaxies?.length, 'regions', q.length, 'Qtot', h?.q.toExponential(2), 'smooth', h?.smoothQ.toExponential(2), 'top', q.slice(0, 3).map(x => x.toExponential(1)).join(' '),
    'cc', r?.ccRate.toFixed(2), 'ia', r?.iaRate.toFixed(2), 'shells', r?.shells.length, 'wind', r?.windBubbles, 'ledger', c.gas?.ionised.photons.toExponential(2), 'dig', (c.gas ? c.gas.ionised.diffuse / c.gas.ionised.photons : 0).toFixed(2));
  const old = (r?.shells ?? []).filter(s => s.kind === 0), med = (x: number[]) => [...x].sort((a, b) => a - b)[x.length >> 1] ?? NaN;
  console.log('   mapped', c.gas?.ionised?.mapped?.toFixed(1), 'used', h?.usedQ.toExponential(2), 'mass share', h?.massShare.toFixed(2), 'optical', r?.optical, 'old', old.length, 'median diameter', (2 * med(old.map(s => s.radiusPc))).toFixed(0), 'median n', med(old.map(s => s.n)).toFixed(2), 'balmer', r?.shells.filter(s => s.kind === 1).length, 'hidden', r?.hidden);
}
