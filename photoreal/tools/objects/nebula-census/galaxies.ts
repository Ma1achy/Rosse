/** The census's galaxies: scenes of the renderer, and three more made from published totals the same way. */
import { findScenario } from '../../../src/photometric/presets';
import { stellarBudget } from '../../../src/photometric/physics/galaxy-model';
import { buildGalaxyScene } from '../../../src/photometric/scene/galaxy-spec';
import { sfActivityOf } from '../../../src/photometric/scene/populations';
import { buildGalaxyStructureContext, type GalaxyStructureContext } from '../../../src/photometric/subsystems/galaxy-field';
import type { ProceduralGalaxyParams } from '../../../src/photometric/types';

const scene = (id: string) => structuredClone(findScenario(id)!.params);
/** A small galaxy on the LMC's recipe: stars, hydrogen, star formation [P: SMC 4.6e8, 4e8, 0.04; starburst dwarf after NGC 1569: 3e8, 1.5e8, 0.4]. */
function small(stars: number, gas: number, sfr: number, kpc: number, oh: number, bar: number): ProceduralGalaxyParams {
  const p = scene('real_lmc');
  p.intrinsicLum1e6LsunR *= stars / stellarBudget(p).stellarMass;
  return { ...p, gasFraction: gas / (gas + stars), starFormationRate: sfr, knots: 1, bar, gasOH: [oh, 0], kpcPerUnit: (p.kpcPerUnit ?? 1) * kpc };
}
export const GALAXIES: Record<string, () => ProceduralGalaxyParams> = {
  milky_way: () => scene('milky_way'), m31: () => scene('real_m31'), m33: () => scene('real_m33'), lmc: () => scene('real_lmc'),
  smc: () => small(4.6e8, 5.5e8, 0.04, 0.8, 8.03, 0), grand_spiral: () => scene('spiral'), flocculent: () => scene('flocculent'), barred: () => scene('barred'),
  lenticular: () => scene('quenched_s0'), elliptical: () => scene('elliptical'), starburst_dwarf: () => small(3e8, 1.5e8, 0.4, 0.35, 8.2, 0), merger: () => scene('antennae_merger'),
};
/** The galaxy's discs in their own frames (a merger has two), with the star formation each is given. */
export function discs(name: string, seed?: number): { ctx: GalaxyStructureContext; activity: number }[] {
  const p = GALAXIES[name]!();
  if (seed !== undefined) p.seed = seed;
  const s = buildGalaxyScene(p);
  if (s.galaxies.length === 1) return [{ ctx: buildGalaxyStructureContext(p), activity: sfActivityOf(p) }];
  return s.galaxies.map(g => ({ ctx: buildGalaxyStructureContext(g.spec.params, true), activity: sfActivityOf(g.spec.params) * (s.starburstGain ?? 1) }));
}
