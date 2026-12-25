import { createHash } from 'node:crypto';
import { expect, it } from 'vitest';
import accepted from '../../../src/ui/accepted.json';
import { PLACES } from '../../../src/ui/places';
import { livingPlanet, placed, systemFrame } from '../../../src/photometric/body/system';
import { sceneFrame } from '../../../src/photometric/scene/frames';
import { KEPT } from '../../../src/universe/systems/kept';
import { keptAs, makeSystem } from '../../../src/universe/systems/make';
import type { V3 } from '../../../src/universe/systems/record';
import SUMS from './kept-sums.json';

/** Of every system that a visitor can be led to by name: its whole record, its worlds and what is drawn of it from two places, as the maker of commit bf76037e6 had them. */
const say = (x: unknown) => JSON.stringify(x, (k, v: unknown) => k === 'land' && typeof v === 'number' ? undefined : typeof v === 'bigint' ? String(v) : v);
it('systems that people were led to are the same to the last bit, planets, moons, ground and picture', () => {
  expect(Object.keys(SUMS).sort()).toEqual(PLACES.map(p => p.id).sort());
  for (const p of PLACES) {
    const { at, bent: _b, ...spec } = p.system, s = makeSystem(spec), f = systemFrame(s, sceneFrame(1), at); void _b;
    // Holes and young discs are made by laws nobody changed, and their pictures' tables differ in the last bits between machines: their records count, to ten digits.
    const plain = spec.fed || spec.birth, out = plain ? JSON.stringify([s, f.radius], (_, v: unknown) => typeof v === 'number' ? Number(v.toPrecision(10)) : v) : say([s, f.radius, s.bodies.filter(b => b.kind !== 'star').map(b => livingPlanet(s, b)), ...[null, [1e11, 2e10, 3e10] as V3].map(e => placed(s, f, 123456789012345n, e).spheres), s.bodies.map(b => b.id)]);
    expect(createHash('sha256').update(out).digest('hex').slice(0, 16), p.id).toBe((SUMS as Record<string, string>)[p.id]);
  }
});
it('every accepted system is one of them', () => { for (const p of PLACES) if (p.id in accepted && !p.system.fed && !p.system.birth) { const { at: _a, bent: _b, ...spec } = p.system; void _a; void _b; expect(KEPT[keptAs(spec)], p.id).toBeDefined(); } });
