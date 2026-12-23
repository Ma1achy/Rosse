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
/** One spiral with set stars, gas (Msun), star formation (Msun/yr; left out: by its own H2), size against the scene's own, and oxygen. */
function spiral(stars: number, gas: number, sfr?: number, size = 1, oh?: number): ProceduralGalaxyParams {
  const p = { ...scene('spiral'), gasFraction: gas / (gas + stars), knots: 1 };
  if (sfr) p.starFormationRate = sfr;
  if (oh) p.gasOH = [oh, -0.03];
  p.intrinsicLum1e6LsunR *= stars / stellarBudget(p).stellarMass;
  p.kpcPerUnit = (p.kpcPerUnit ?? 3.5) * size;
  return p;
}
/**
 * Three ways to change one spiral, name_value. age (Gyr): 3.3e10 Msun of gas turns into stars over 5 Gyr, 0.4 of each generation comes
 * back, oxygen as in a closed box, 8.69 when a fifth of the gas is left [A]. gas: its share at 3e10 Msun of stars, star formation
 * by the renderer's own H2. size: the same stars, gas and rate on a disc that many times as wide. mass (log Msun): usual gas and size for it.
 */
for (const t of [2, 4, 7, 10, 13]) GALAXIES[`age_${t}`] = () => { const M = 3.3e10, f = Math.exp(-t / 5); return spiral(M * (1 - f), M * f, M * f / (5e9 * 0.6), 1, 8.69 + Math.log10(Math.log(1 / f) / Math.log(5))); };
for (const f of [0.03, 0.08, 0.2, 0.4, 0.6]) GALAXIES[`gas_${f}`] = () => spiral(3e10, 3e10 * f / (1 - f));
for (const s of [0.5, 0.7, 1, 1.4, 2]) GALAXIES[`size_${s}`] = () => spiral(3e10, 7e9, 1.5, s);
for (const m of [8, 8.75, 9.5, 10.25, 11]) GALAXIES[`mass_${m}`] = () => { const M = 10 ** m, f = Math.min(0.8, 0.2 * 10 ** (-0.45 * (m - 10.5))); return spiral(M, M * f / (1 - f), undefined, 10 ** (0.27 * (m - 10.5)), 8.8 + 0.35 * (m - 10.5)); };
/** The galaxy's discs in their own frames (a merger has two), with the star formation each is given. */
export function discs(name: string, seed?: number): { ctx: GalaxyStructureContext; activity: number }[] {
  const p = GALAXIES[name]!();
  if (seed !== undefined) p.seed = seed;
  const s = buildGalaxyScene(p);
  if (s.galaxies.length === 1) return [{ ctx: buildGalaxyStructureContext(p), activity: sfActivityOf(p) }];
  return s.galaxies.map(g => ({ ctx: buildGalaxyStructureContext(g.spec.params, true), activity: sfActivityOf(g.spec.params) * (s.starburstGain ?? 1) }));
}
