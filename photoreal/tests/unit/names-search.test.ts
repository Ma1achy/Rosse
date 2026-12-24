import { describe, expect, it } from 'vitest';
import type { Address, Vec3 } from '../../src/universe/interface';
import { Finder, type Hit, type Told } from '../../src/search/finder';
import { FAMILIES, whereKey, type Family, type Where } from '../../src/names/pack';
import { isStar, LAWS, SUN_PC, type Thing } from '../../src/contents/stars';
import type { World } from '../../src/contents/systems';
import { numberOf } from '../../src/names/number';

const G: Address = { level: 10, cell: [107, 334, 77], path: [0] };
const finder = new Finder({ imagined: { life: true, people: true } });
const hits = (l: Iterable<Hit | Told | null>) => [...l].filter((h): h is Hit => !!h && !('note' in h));
interface Row { where: Where; t: Thing; w?: World; suns: number; d: number; moon?: boolean }
/** Everything within `r` pc, by looking in every cell. */
function all(at: Vec3, r: number, families: readonly Family[], bodies: boolean): Row[] {
  const home = finder.namer.home(G)!, out: Row[] = [];
  for (const f of families) {
    const c = LAWS[f].cell, lo = at.map(v => Math.floor((v - r) / c) - 1), hi = at.map(v => Math.ceil((v + r) / c) + 1);
    for (let x = lo[0]!; x <= hi[0]!; x++) for (let y = lo[1]!; y <= hi[1]!; y++) for (let z = lo[2]!; z <= hi[2]!; z++) for (const t of home.contents.cell(f, [x, y, z])) {
      const d = Math.hypot(...t.at.map((v, a) => v - at[a]!)); if (d > r) continue;
      const s = isStar(f) ? home.system(t) : null, where: Where = { galaxy: G, inner: t.inner };
      if (!bodies) out.push({ where, t, suns: s?.suns.length ?? 0, d });
      else s?.worlds.forEach((w, p) => { out.push({ where: { ...where, body: { planet: p } }, t, w, suns: s.suns.length, d }); w.moons.forEach((m, i) => out.push({ where: { ...where, body: { planet: p, moon: i + 1 } }, t, w: m, suns: s.suns.length, d, moon: true })); });
    }
  }
  return out;
}
const STARS = FAMILIES.slice(0, 11), PLACES: Vec3[] = [[7000, 30, 5], [600, -200, 40], [-15000, 9000, -300]];
describe('nearest is nearest and most is most: against a look in every cell', () => {
  const cases: [string, readonly Family[], boolean, number, (r: Row) => boolean, (r: Row) => number][] = [
    ['nearest black hole', ['black hole'], false, 90, () => true, r => r.d],
    ['white dwarf', ['white dwarf'], false, 40, () => true, r => r.d],
    ['star brighter than 5 suns', FAMILIES.slice(0, 7), false, 60, r => r.t.light >= 5, r => r.d],
    ['star with two suns hotter than 6000 K', FAMILIES.slice(0, 7), false, 45, r => r.suns === 2 && r.t.kelvin >= 6000, r => r.d],
    ['brightest star', FAMILIES.slice(0, 7), false, 40, () => true, r => -r.t.light],
    ['biggest star', FAMILIES.slice(0, 7), false, 40, () => true, r => -r.t.size],
    ['smallest star bigger than 0.5 suns', FAMILIES.slice(0, 7), false, 25, r => r.t.size / SUN_PC >= 0.5, r => r.t.size],
    ['hottest star', FAMILIES.slice(0, 7), false, 40, () => true, r => -r.t.kelvin],
    ['ocean world with two suns', STARS, true, 40, r => !r.moon && r.suns === 2 && r.w!.kind === 'ocean world', r => r.d],
    ['ringed planet warmer than 300 K', STARS, true, 40, r => !r.moon && r.w!.rings && r.w!.kelvin >= 300, r => r.d],
    ['hottest planet', STARS, true, 25, r => !r.moon, r => -r.w!.kelvin],
    ['biggest planet', STARS, true, 25, r => !r.moon, r => -r.w!.radius],
    ['heaviest moon', STARS, true, 25, r => !!r.moon, r => -r.w!.mass],
    ['coldest moon', STARS, true, 20, r => !!r.moon, r => r.w!.kelvin],
    ['gas giant with at least 5 moons', STARS, true, 40, r => !r.moon && ['gas giant', 'hot giant'].includes(r.w!.kind) && r.w!.moons.length >= 5, r => r.d],
  ];
  for (const [text, families, bodies, reach, keep, rank] of cases) it(text, () => {
    let some = 0;
    for (const at of PLACES) {
      const r = at[0] === 600 ? reach / 3 : reach, want = all(at, r, families, bodies).filter(keep).sort((a, b) => rank(a) - rank(b));
      finder.move({ galaxy: G, at });
      const got = hits(finder.walk(text, { max: 12, reach: r }));
      expect(got.length).toBe(Math.min(12, want.length));
      // equal ranks may come in either order
      const value = new Map(want.map(w => [whereKey(w.where), rank(w)]));
      got.forEach((h, i) => expect(value.get(whereKey(h.where!)), `${text} ${i} ${h.number}`).toBeCloseTo(rank(want[i]!), 9));
      some += got.length;
    }
    expect(some).toBeGreaterThan(0);
  });
  it('bounds hold for everything drawn', () => {
    const home = finder.namer.home(G)!;
    for (const f of FAMILIES) { const L = LAWS[f]; let n = 0; for (let i = 0; i < 6000 && n < 300; i++) for (const t of home.contents.cell(f, [i % 30 - 15, Math.floor(i / 30) % 30 - 15, Math.floor(i / 900) - 3])) { n++; expect(t.light).toBeGreaterThanOrEqual(L.light[0]); expect(t.light).toBeLessThanOrEqual(L.light[1]); expect(t.mass).toBeLessThanOrEqual(L.mass[1]); expect(home.contents.holds(f, t.inner.cell, 1)).toBe(true); expect(home.contents.thing(t.inner)).toEqual(t); } expect(n, f).toBeGreaterThan(5); }
  });
});
describe('asking', () => {
  it('finds by number whatever it lists, and only what is there', () => {
    finder.move({ galaxy: G, at: PLACES[0]! });
    for (const h of hits(finder.walk('planet with rings', { max: 10 }))) { const [b] = hits(finder.walk(h.number!)); expect(b!.where).toEqual(h.where); expect(b!.kind).toBe(h.kind); }
    const none = [...finder.walk(numberOf({ galaxy: G, inner: { family: 'sunlike star', cell: [875, 4, 0], index: 200 } }))].filter(Boolean);
    expect(none).toEqual([{ note: 'There is nothing at that number' }]);
    expect([...finder.walk('UnS 1Y7W 7214-1VM EW8 KG5-A')].filter(Boolean)[0]).toHaveProperty('note');
  });
  it('finds names whole, begun and mistyped', () => {
    finder.move({ galaxy: G, at: PLACES[0]! });
    const lit = hits(finder.walk('nearest giant', { max: 40 })).filter(h => h.title).slice(0, 8);
    expect(lit.length).toBeGreaterThan(4);
    let begun = 0, slip = 0;
    for (const h of lit) {
      const t = h.title!;
      expect(hits(finder.walk(t)).map(x => x.number)).toContain(h.number);
      if (hits(finder.walk(t.slice(0, -1))).some(x => x.number === h.number)) begun++;
      if (hits(finder.walk(t.slice(0, 2) + t[3] + t[2] + t.slice(4))).some(x => x.number === h.number)) slip++;
    }
    expect(begun).toBe(lit.length); expect(slip).toBeGreaterThanOrEqual(lit.length - 1);
  });
  it('mends one slip in a full name from another place', () => {
    finder.move({ galaxy: G, at: PLACES[0]! });
    const h = hits(finder.walk('nearest giant', { max: 1 }))[0]!, parts = h.full!.split(', ');
    finder.move({ place: { cell: [900, 0, 0], offset: [0, 0, 0] } });
    expect(hits(finder.walk(h.full!)).map(x => x.number)).toContain(h.number);
    for (const i of [0, 1]) { const bad = parts.map((p, k) => k === i ? p[0] + p.slice(2) : p).join(', '); expect(hits(finder.walk(bad)).map(x => x.number), bad).toContain(h.number); }
  });
  it('keeps marks, visits and renames, and finds both names', () => {
    finder.move({ galaxy: G, at: PLACES[0]! });
    const h = hits(finder.walk('ocean world', { max: 3 }))[2]!, old = h.name!;
    finder.book.rename(h.where!, 'Grandmother’s Garden'); finder.book.mark(h.where!); finder.book.visit(h.where!);
    const again = hits(finder.walk('grandmoth'))[0]!;
    expect(again.title).toBe('Grandmother’s Garden'); expect(again.number).toBe(h.number); expect(again.name).toBe(old);
    expect(hits(finder.walk(old)).map(x => x.number)).toContain(h.number);
    expect(hits(finder.walk('bookmarks')).map(x => x.number)).toEqual([h.number]); expect(hits(finder.walk('visited')).length).toBe(1);
    finder.book.undo(); finder.book.undo();
    expect(finder.about(h.where!)!.title).toBe(old);
    expect(hits(finder.walk('renamed'))).toEqual([]);
  });
  it('knows real things by their names', () => { for (const [t, n] of [['milky way', 'Milky Way'], ['M31', 'Andromeda Galaxy'], ['Sun', 'Sun'], ['andromdea', 'Andromeda Galaxy']] as const) expect(hits(finder.walk(t))[0]!.title).toBe(n); });
  it('stops at once when told to', async () => {
    const c = new AbortController(), t = performance.now(); let n = 0;
    setTimeout(() => c.abort(), 60);
    for await (const h of finder.ask('biggest planet', { signal: c.signal, reach: 400, max: 5 })) if (!('note' in h)) n++;
    expect(n).toBe(0); expect(performance.now() - t).toBeLessThan(600);
  });
});
