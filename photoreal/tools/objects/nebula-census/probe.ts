// Quick look at what the renderer holds today: donors, mapped regions, shells, and what each step costs.
import { generateProceduralSplats } from '../../../src/photometric/procedural';
import { findScenario } from '../../../src/photometric/presets';
import { molecularSite } from '../../../src/photometric/physics/gas/clouds';
import { birthplace, sceneDust } from '../../../src/photometric/physics/gas/birthplace';
for (const id of process.argv.slice(2)) {
  const t0 = performance.now(), b = generateProceduralSplats(findScenario(id)!.params, { captureObRootDonors: true } as never), c = b.structureCtx, t1 = performance.now();
  const h = c.hii, r = c.remnants, q = (h?.clusters ?? []).map(x => x.q).sort((a, b) => b - a);
  console.log(id, 'ms', (t1 - t0).toFixed(0), 'gas', !!c.gas, 'galaxies', b.galaxies?.length, 'regions', q.length, 'Qtot', h?.q.toExponential(2), 'smooth', h?.smoothQ.toExponential(2), 'top', q.slice(0, 3).map(x => x.toExponential(1)).join(' '),
    'cc', r?.ccRate.toFixed(2), 'ia', r?.iaRate.toFixed(2), 'shells', r?.shells.length, 'wind', r?.windBubbles, 'ledger', c.gas?.ionised.photons.toExponential(2), 'dig', (c.gas ? c.gas.ionised.diffuse / c.gas.ionised.photons : 0).toFixed(2));
  if (c.gas) {
    const g = c.gas, seed = g.frame.params.seed >>> 0, d = sceneDust(c);
    let t = performance.now(); for (let i = 5000; i < 7000; i++) molecularSite(g, i, seed);
    const a = performance.now() - t; t = performance.now();
    for (let i = 5000; i < 5200; i++) { const s = molecularSite(g, i, seed); birthplace(c, g, d, i, 0, s.r, s.phi); }
    console.log('  us per site', (a / 2).toFixed(1), 'per birthplace', ((performance.now() - t) * 5).toFixed(0));
  }
}
