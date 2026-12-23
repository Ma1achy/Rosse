// Where the time of building a scene goes: npx vite-node tools/objects/nebula-census/timing.ts spiral
import { findScenario } from '../../../src/photometric/presets';
import { sfActivityOf } from '../../../src/photometric/scene/populations';
import { drawCensus, drawComplexes, censusSfr } from '../../../src/photometric/physics/nebular/census';
import { sceneDust } from '../../../src/photometric/physics/gas/birthplace';
import { buildGalaxyStructureContext } from '../../../src/photometric/subsystems/galaxy-field';
import { discMean, hiiClusters, clusterStars } from '../../../src/photometric/volume/hii-clusters';
import { remnants } from '../../../src/photometric/volume/remnants';
import { generateProceduralSplats } from '../../../src/photometric/procedural';
for (const id of process.argv.slice(2)) {
  const p = findScenario(id)!.params, out: string[] = []; let t = performance.now();
  const lap = (s: string) => { out.push(`${s} ${(performance.now() - t).toFixed(0)}`); t = performance.now(); };
  const ctx = buildGalaxyStructureContext(p), g = ctx.gas!, a = sfActivityOf(p); lap('context');
  drawComplexes(ctx, g, censusSfr(g, a)); lap('complexes');
  const c = drawCensus(ctx, g, a); lap('census (all)');
  const h = hiiClusters(g, c); lap('regions'); for (const x of h.clusters) clusterStars(x, 1, 1); lap('stars');
  const r = remnants(ctx, g, sceneDust(ctx), c, discMean(ctx, g)); lap('remnants');
  generateProceduralSplats(p); lap('whole scene');
  const old = r.shells.filter(s => s.kind === 0).map(s => 2 * s.radiusPc).sort((x, y) => x - y);
  console.log(id, out.join(' | '), '| shells', r.shells.length, 'old', old.length, 'median', old[old.length >> 1]?.toFixed(0), 'optical', r.optical, 'hidden', r.hidden);
}
