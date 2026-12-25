import { it } from 'vitest';
import { withLife } from '../../src/universe/common';
import { makeSystem } from '../../src/universe/systems/make';
import { hasPlants, livingPlanet } from '../../src/photometric/body/living/of-body';
import { globeOf } from '../../src/photometric/body/living/relief';
import { faceOf } from '../../src/photometric/body/land/cube';
import { causeFor, companyOf, growthOf } from '../../src/flora/sites/grown';
import { closure } from '../../src/flora/sites/causes/cause';
import { landOf, taken } from '../../src/alien/wild/claim';
import type { StarAt } from '../../src/names/where';
it('grow', { timeout: 3e6 }, () => { let n = 0; const t0 = Date.now();
  for (let i = 0; i < 6000 && n < 110; i++) { const s = withLife(makeSystem({ seed: 52000 + i, mass: 1, light: [.02, .1, .4, 1, 2][i % 5]!, age: 1 + i % 10, metals: 0, crowd: 8 }), { imagined: 1, peoples: 0 });
    for (const b of s.bodies) { if (b.make !== 'sea') continue; const p = livingPlanet(s, b); if (!hasPlants(p)) continue; n++;
      const R = b.radius, t1 = Date.now(), g = growthOf({ planet: p, radiusM: R, globe: globeOf(p, R), grown: true }), land = landOf(p.imagined, p, p.past!.star); let dry = 0, wood = 0, most = 0, held = 0, green = 0; const N = 400;
      for (let k = 0; k < N; k++) { const z = 1 - (2 * k + 1) / N, r = Math.sqrt(1 - z * z), a = k * 2.399963, d = [r * Math.cos(a), r * Math.sin(a), z] as [number, number, number], f = faceOf([...d]), [x, y] = g.causes.onFace(f.face, f.u, f.v), h = g.causes.at(f.face, x, y); if (h.bank < 0 || h.h < 0) continue; dry++;
        if (h.grass > .15) green++; if (land && taken(land, h, d) > .1) held++;
        const open = h.whole * (1 - h.snow); if (open < .5 || h.soil < .1) continue; let c = 0; for (const { step, share } of g.steps(f.face, x, y, h)) { const r2 = companyOf(step, g.home); if (r2.kinds.length) c += share * closure(causeFor(step)); } most = Math.max(most, c); if (c > .3) wood++; }
      console.log(`G ${s.spec.seed} ${b.id} T ${(p.warmth - 273.15).toFixed(0)} g ${(p.gravity / 9.81).toFixed(2)} bar ${(p.pressure / 1e5).toFixed(2)} water ${p.water.toFixed(2)} star ${p.past!.star.toFixed(0)} light ${p.past!.light.toFixed(2)} still ${p.still ? 1 : 0} o2 ${p.gases.o2} | dry ${dry} green ${green} wood ${wood} most ${most.toFixed(2)} | ${land?.name ?? '-'} held ${held} | ${Date.now() - t1} ms`); } }
  console.log('ALL', n, Date.now() - t0); });
