/** The ready scenes of bent light and fast flight: each opens, stands where its old picture stood, and comes back whole from a link; the stars of a whole sky keep their light and their places. */
import { expect, it } from 'vitest';
import { bentScene, BEFORE_GALAXY, LENS_PLACES, readBent } from '../../../src/photometric/lens/places';
import { starSky, CELLS } from '../../../src/photometric/lens/points';
import { compileBandLut } from '../../../src/photometric/spectra';
import { makeDefaultObs } from '../../../src/session/defaults';
import { RADIATIVE_SPLAT_3D_FLOATS, Word } from '../../../src/photometric/types';
import { fedHole } from '../../../src/photometric/body/scene';
import { readSystem } from '../../../src/session/star-system';
import { PLACES } from '../../../src/ui/places';

const own = fedHole();
it('has each scene once, and says of the invented that they are', () => {
  expect(new Set(PLACES.map(p => p.id)).size).toBe(PLACES.length);
  for (const p of LENS_PLACES) expect([p.id, p.kind.startsWith('Hypothetical')]).toEqual([p.id, p.bent.kind === 'warp' || p.id.startsWith('dark') || /^Hypothetical/.test(p.note ?? '')]);
});
it('opens each from where its picture was taken, and keeps it in a link', () => {
  for (const p of LENS_PLACES) {
    const s = bentScene(own, p.bent, 0n); if (p.world) expect(p.bent).toMatchObject({ world: p.world }); expect(s.look, p.id).toBeDefined(); expect(Math.hypot(...s.look!.fwd)).toBeGreaterThan(.1); expect(s.spheres.length).toBeGreaterThan(0);
    expect(readBent(JSON.parse(JSON.stringify(p.bent))), p.id).toEqual(p.bent); expect(readSystem(JSON.parse(JSON.stringify(PLACES.find(q => q.id === p.id)!.system)))!.bent).toEqual(p.bent);
  }
  expect(readBent({ kind: 'flight', beta: [1, 1, 0] })).toBeNull(); expect(readBent({ kind: 'space', id: 'none', r: 50, above: 80 })).toBeNull(); expect(readBent({ kind: 'path', holes: [], balls: [] })).toBeNull();
});
it('stands the hole before the galaxy as in the old picture: 18.1 kpc from its middle, 13.7 above its plane', () => { expect(Math.hypot(...BEFORE_GALAXY)).toBeCloseTo(Math.sqrt(329), 6); expect(BEFORE_GALAXY[2]).toBeCloseTo(13.7 / .9925 * .9925, 0); });
it('sorts the stars into the cells the shader looks in, each with its light at its distance', () => {
  const n = RADIATIVE_SPLAT_3D_FLOATS, records = new Float32Array(3 * n), { lut, kExt } = compileBandLut(makeDefaultObs()), put = (i: number, at: number[]) => { records.set(at, i * n + Word.pos); records[i * n + Word.log_amp] = 1; records[i * n + Word.quat + 3] = 2; };
  put(0, [1, 0, 0]); put(1, [2, 0, 0]); put(2, [0, 0, -3]); const s = starSky([{ records, count: 3 }], [0, 0, 0], lut, kExt, 1);
  expect(s.count).toBe(3); expect(s.cells[CELLS[0] * CELLS[1]]).toBe(3); const at = (k: number) => Array.from(s.stars.subarray(8 * k, 8 * k + 8)), near = at(s.stars[3] === 1 ? 0 : 1), far = at(s.stars[3] === 1 ? 1 : 0);
  expect(near[3]).toBe(1); expect(near[5]! / far[5]!).toBeCloseTo(4, 4); expect(at(2).slice(0, 4)).toEqual([0, 0, -1, 3]); expect(starSky([{ records, count: 3 }], [0, 0, 0], lut, kExt, 1, 2.5).count).toBe(1);
});
