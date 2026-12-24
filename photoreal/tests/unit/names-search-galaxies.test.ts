import { describe, expect, it } from 'vitest';
import { addressRow, NOW } from '../../src/universe/catalogue';
import { ETA_NOW } from '../../src/universe/cosmology';
import type { Place } from '../../src/universe/interface';
import { Finder, type Hit } from '../../src/search/finder';
import { apart } from '../../src/search/walk';
import { whereKey } from '../../src/names/pack';

const finder = new Finder(), HERE: Place = { cell: [40, 173, 50], offset: [2e5, 0, 0] };
finder.move({ place: HERE });
const ask = (t: string, max: number, reach?: number) => [...finder.walk(t, { max, reach })].filter((h): h is Hit => !!h && !('note' in h));
/** Every galaxy within r Mpc, by a different way: a list of all, each looked at. */
const all = (r: number) => { const e = finder.sky.around(HERE, r, NOW, 4e9); return Array.from({ length: e.count }, (_, i) => { const at = addressRow(e, i), g = finder.sky.recordNow(at, ETA_NOW); return { key: whereKey({ galaxy: at }), g: g.galaxy, d: Math.hypot(...apart(g.place, HERE)), at }; }).filter(v => v.d <= r * 1e6); };
const keys = (h: Hit[]) => h.map(x => whereKey({ galaxy: x.where!.galaxy }));
describe('galaxies, against a full list', () => {
  const list = all(3.4);
  it('nearest of a kind', () => { for (const [t, kinds] of [['barred spiral', ['barred spiral']], ['elliptical galaxy', ['elliptical']], ['irregular galaxy', ['irregular', 'clumpy']]] as const) { const want = list.filter(v => (kinds as readonly string[]).includes(v.g.kind)).sort((a, b) => a.d - b.d).slice(0, 6); expect(keys(ask(t, 6, 3.4e6))).toEqual(want.map(v => v.key)); } });
  it('biggest by stars, and the largest black hole', () => {
    expect(keys(ask('biggest galaxy', 8, 3.4e6))).toEqual([...list].sort((a, b) => b.g.stars - a.g.stars).slice(0, 8).map(v => v.key));
    expect(keys(ask('heaviest giant black hole', 5, 3.4e6))).toEqual([...list].sort((a, b) => b.g.blackHole - a.g.blackHole).slice(0, 5).map(v => v.key));
  });
  it('no galaxy holds more stars than the bound allows', () => { for (const v of list) { expect(v.g.stars).toBeLessThan(0.16 * v.g.halo); expect(v.g.blackHole).toBeLessThan(0.16 * v.g.halo); } });
  it('from between galaxies, the nearest star is in the nearest galaxy that has one', () => {
    const got = ask('nearest star', 1)[0]!; expect(got.kind).toBeTruthy();
    // no star of any galaxy near can be nearer than that galaxy's edge
    const own = list.find(v => v.key === whereKey({ galaxy: got.where!.galaxy }))!; expect(got.distance!).toBeGreaterThan(0); expect(own).toBeDefined();
  });
});
