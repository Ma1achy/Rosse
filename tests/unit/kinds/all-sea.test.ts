import { expect, it } from 'vitest';
import { ALL_SEA, ALL_SEA_ANIMALS, PORTERS, allSeaScene, type AllSeaView } from '../../../src/alien-seas/all-sea';
import old from './all-sea.old.json';

/** Written by the old program (cloud/ocean-world 7fa49decd, `planet-ocean porter …` at its full size): of what stands free in a view shapes, triangles, copies, lamps, skins, and the sums of the places, sizes and corners. */
type Then = readonly [shapes: number, triangles: number, copies: number, lamps: number, hides: number, places: readonly [number, number, number], sizes: number, corners: number];
it('knows the thirteen animals and the four porters of its family', () => { expect(ALL_SEA_ANIMALS.length).toBe(13); expect(PORTERS.length).toBe(4); expect(Object.keys(old).every(k => (ALL_SEA as readonly string[]).includes(k))).toBe(true); });
it.each(Object.entries(old as unknown as Record<string, Then>))('%s is as the old program set it out', (view, was) => {
  const { life: l } = allSeaScene(view as AllSeaView), sum = (f: (c: typeof l.copies[number]) => number) => l.copies.reduce((a, c) => a + f(c), 0), near = (a: number, b: number, by: number, what: string) => expect(Math.abs(a - b), `${what}: ${a}, then ${b}`).toBeLessThan(by);
  expect([l.meshes.length, l.meshes.reduce((a, m) => a + m.nt, 0), l.copies.length, l.embers.length, l.hides.length]).toEqual(was.slice(0, 5));
  [3, 7, 11].forEach((k, i) => near(sum(c => c.m[k]!), was[5][i]!, 1e-4 * (1 + l.copies.length) * (1 + Math.abs(l.eye[2]) / 100), `places ${i}`)); near(sum(c => Math.hypot(c.m[0]!, c.m[4]!, c.m[8]!)) / was[6], 1, 1e-4, 'sizes');
  let corners = 0; for (const m of l.meshes) for (let i = 0; i < 3 * m.nv; i++) corners += Math.abs(m.p[i]!); near(corners / was[7], 1, 1e-4, 'corners');
}, 600_000);
