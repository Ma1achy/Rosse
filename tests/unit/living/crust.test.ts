/** Worlds whose lands come from the history of their crust (living/crust.ts, basins.ts), their maps of what lies below, and the worlds that have none. */
import { createHash } from 'node:crypto';
import { beforeAll, describe, expect, it } from 'vitest';
import { atAge, crustCause, heatOf, type Crust } from '../../../src/photometric/body/living/crust';
import { N, readAt, type Globe } from '../../../src/photometric/body/living/globe';
import { WORLDS, type Planet } from '../../../src/photometric/body/living/record';
import { globeOf, livingSheet } from '../../../src/photometric/body/living/relief';
import { belowMaps } from '../../../src/photometric/body/maps/below';
import type { V3 } from '../../../src/photometric/body/light';

const R = 6.371e6, round = (n: number): V3[] => Array.from({ length: n }, (_, i) => { const z = 1 - (2 * i + 1) / n, a = i * 2.399963, r = Math.sqrt(1 - z * z); return [r * Math.cos(a), r * Math.sin(a), z]; });
it('leaves a planet without a crust as it was, to the last bit', () => {
  const g = globeOf(WORLDS.wet as Planet, R), h = createHash('sha256'); expect(g.crust).toBeUndefined();
  for (const k of ['warmth', 'rain', 'rivers', 'lakes', 'start', 'list', 'moist', 'flows'] as const) h.update(new Uint8Array(g[k].buffer)); expect(h.digest('hex').slice(0, 16)).toBe('cfb7e0861aa297a4');
}, 60000);
it('gives a world heat by its mass and age, and by its seed one great land or many', () => {
  const at = (gravity: number, age: number) => heatOf({ gravity, age }); expect(at(9.81, 4.5)).toBeCloseTo(.092, 3); expect(at(9.81, 1)).toBeGreaterThan(1.6 * at(9.81, 4.5)); expect(at(3.7, 4.5)).toBeLessThan(.04);
  const grains = Array.from({ length: 200 }, (_, seed) => crustCause({ ...WORLDS.wet, seed } as Planet).grain); expect(Math.min(...grains)).toBeLessThan(.6); expect(Math.max(...grains)).toBeGreaterThan(2.5); for (const g of grains) expect(g >= .45 && g <= 3).toBe(true);
});
describe('a world with a crust', () => {
  let planet: Planet, g: Globe, c: Crust; const places = round(12000);
  beforeAll(() => { const p = { ...WORLDS.wet, seed: 5 } as Planet; planet = { ...p, crust: crustCause(p) }; g = globeOf(planet, R); c = g.crust!; }, 120000);
  it('has the share of land that its water leaves, chains, shelves and an old floor that lies deep', () => {
    const h = places.map(d => readAt(c.h, c.n, d)), land = h.filter(x => x > 0); expect(land.length / h.length).toBeCloseTo(1 - planet.water, 1); expect(Math.max(...h)).toBeGreaterThan(4000); expect(Math.min(...h)).toBeLessThan(-6000); expect(h.filter(x => x < 0 && x > -200).length / h.length).toBeGreaterThan(.008);
    const deep = (from: number, to: number) => { const l = places.filter(d => { const a = readAt(c.floorAge, c.n, d); return a > from && a < to && readAt(c.thickKm, c.n, d) < 3; }).map(d => readAt(c.h, c.n, d)); return l.reduce((a, b) => a + b, 0) / l.length; }; expect(deep(0, 10)).toBeGreaterThan(deep(100, 160) + 1500);
  });
  it('fills no shut basin with the sea', () => {
    const b = g.basins!, W = N + 1; expect(b.level.length).toBeGreaterThan(1); for (const l of b.level.slice(1)) expect(l === -1 || l > 0).toBe(true);
    for (let f = 0; f < 6; f++) { const s = livingSheet({ planet, radiusM: R, globe: g }, f, 1, 0, 0, 129, 129); for (let i = 0; i < s.h.length; i++) { expect(Number.isFinite(s.h[i]!)).toBe(true); const x = Math.round(i % 129 * N / 128), y = Math.round(Math.floor(i / 129) * N / 128); if (b.shut[(f * W + y) * W + x] && b.at[(f * W + y) * W + x]) expect(s.h[i]!, `face ${f}, ${x} ${y}`).toBeGreaterThan(0); } }
  }, 60000);
  it('gives its maps, whose numbers are in their scales', () => {
    const maps = belowMaps({ planet, radiusM: R, globe: g }), of = (id: string) => maps.find(m => m.id === id)!; expect(maps.map(m => m.id)).toEqual(['plates', 'active', 'quakes', 'floor-age', 'folded', 'fires', 'crust', 'heat']); expect(belowMaps({ planet: WORLDS.wet as Planet, radiusM: R })).toEqual([]);
    const p = of('plates'), n = (p.scale as { count: number }).count; for (const d of places.slice(0, 2000)) { const k = p.read(d); expect(Number.isInteger(k) && k >= 0 && k < n).toBe(true); expect(Math.hypot(...p.way!(d))).toBeLessThan(p.fastest! * 1.001); expect(p.says!(d)).toMatch(/mm a year$/); }
    expect(new Set([...p.edges!.all()].map(e => e.kind))).toEqual(new Set([0, 1, 2])); expect([...of('fires').spots!.all()].length).toBeGreaterThan(50); for (const d of places) { const a = of('active').read(d); expect(a >= 0 && a <= 5).toBe(true); }
    expect(new Set(places.map(d => of('active').read(d))).size).toBeGreaterThan(4);
  });
  it('carries lands with their plates between two kept times', () => {
    const l = c.ages.list, a = l[4]!, b = l[5]!, mid = (a.ago + b.ago) / 2; expect(a.ago - b.ago).toBe(40); let same = 0, whole = 0;
    for (const d of places.slice(0, 3000)) { const x = atAge(c, d, mid), y = atAge(c, d, a.ago), z = atAge(c, d, b.ago); expect(Number.isFinite(x.h) && x.plate >= 0).toBe(true); if (y.plate === z.plate) { whole++; if (x.plate === y.plate) same++; } } expect(same / whole).toBeGreaterThan(.97);
    expect(l[l.length - 1]!.ago).toBe(0); expect(l[0]!.ago).toBeGreaterThan(400);
  });
});
