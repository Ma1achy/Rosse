import { describe, expect, it } from 'vitest';
import { addressRow, NOW, openCatalogue } from '../../src/universe/catalogue';
import type { Address, Vec3 } from '../../src/universe/interface';
import { Lexicon, shuffle, TONGUES } from '../../src/names/sounds';
import { why } from '../../src/names/refuse';
import { Namer } from '../../src/names/name';
import { Resolver, type Here } from '../../src/names/resolve';
import { FAMILIES, whereKey, type Where } from '../../src/names/pack';
import { LAWS } from '../../src/contents/stars';

const sky = openCatalogue(), namer = new Namer(sky, 1, { life: true, people: true }), resolver = new Resolver(namer), far: Here = { region: [900, 900, 900] };
const G: Address = { level: 10, cell: [107, 334, 77], path: [0] };
const find = (t: string, h: Here = far) => { const out: Where[] = []; for (const r of resolver.resolve(t, h)) if (r && 'where' in r) out.push(r.where); return out; };

describe('sounds', () => {
  it('shuffle can be undone and hits everything once', () => { for (const w of [1, 2, 7, 1000, 1023]) { const s = new Set<number>(); for (let i = 0; i < w; i++) { const v = shuffle(i, w, 5); expect(shuffle(v, w, 5, true)).toBe(i); s.add(v); } expect(s.size).toBe(w); } });
  it('every word turns back into its number, and no two are alike', () => {
    for (const [i, t] of TONGUES.entries()) {
      const l = new Lexicon(t, 40 + i), seen = new Set<string>();
      let none = 0, all = 0;
      for (let n = 0; n < 3000; n++) { const w = l.word(n); all++; if (!w) { none++; continue; } expect(l.index(w)).toBe(n); expect(seen.has(w)).toBe(false); seen.add(w); }
      expect(none / all, t.id).toBeLessThan(0.12);
    }
  });
  it('refuses what it should', () => { for (const w of ['Mordor', 'Mordorr', 'Paris', 'Vega', 'Tatooine', 'Tatoine', 'Hitler', 'Maria', 'Shitan', 'Banana']) expect(why(w), w).not.toBeNull(); for (const w of ['Tolvane', 'Sarreth', 'Vellane', 'Thamboth']) expect(why(w), w).toBeNull(); });
});
describe('a name is the way to its object', () => {
  it('for regions near and far, none alike', () => {
    const seen = new Set<string>(); let none = 0, n = 0;
    const one = (r: Vec3) => { n++; const w = namer.regionWord(r); if (!w) { none++; return; } expect(seen.has(w)).toBe(false); seen.add(w); expect(namer.regionOf(w)).toEqual(r); };
    for (let x = -6; x < 6; x++) for (let y = -6; y < 6; y++) for (let z = -6; z < 6; z++) one([x, y, z]);
    for (let i = 0; i < 1000; i++) one([i % 100 - 50, 40 + i % 13, -1 - i % 57]);
    expect(none / n).toBeLessThan(0.002);
  });
  it('for galaxies and their satellites', () => {
    const e = sky.around({ cell: [40, 173, 50], offset: [0, 0, 0] }, 6, NOW, 4e10), seen = new Set<string>();
    let named = 0;
    for (let i = 0; i < e.count; i++) { const at = addressRow(e, i), n = namer.name({ galaxy: at }); if (!n) continue; named++; expect(seen.has(n.full)).toBe(false); seen.add(n.full); if (!n.full.includes('?')) expect(find(n.full).map(whereKey)).toContain(whereKey({ galaxy: at })); }
    expect(e.count).toBeGreaterThan(100); expect(named / e.count).toBeGreaterThan(0.9);
  });
  it('for stars, clusters, nebulae, planets, moons and places in a galaxy', () => {
    const h = namer.home(G)!, count: Record<string, number> = {}, lost: string[] = [];
    let named = 0, n = 0;
    const one = (w: Where) => { n++; const x = namer.name(w); if (!x) return; if (x.full.includes('?')) return; named++; const f = find(x.full).map(whereKey); if (!f.includes(whereKey(w))) lost.push(`${x.full} -> ${f}`); };
    for (const f of FAMILIES) for (let i = 0; i < 4000 && (count[f] ?? 0) < 25; i++) {
      const c = LAWS[f].cell, R = f === 'globular cluster' ? 1 : Math.round(7000 / c), cell: Vec3 = f === 'globular cluster' ? [i % 5 - 2, Math.floor(i / 5) % 5 - 2, Math.floor(i / 25) % 5 - 2] : [R + i % 20, Math.floor(i / 20) % 20 - 10, Math.floor(i / 400) - 1];
      for (const t of h.contents.cell(f, cell).slice(0, 2)) {
        count[f] = (count[f] ?? 0) + 1; const w: Where = { galaxy: G, inner: t.inner }; one(w);
        if (f === 'sunlike star') h.system(t).worlds.forEach((b, p) => { one({ ...w, body: { planet: p } }); b.moons.forEach((_, m) => one({ ...w, body: { planet: p, moon: m + 1 } })); if (b.rings) one({ ...w, body: { planet: p, ring: 0 } }); one({ ...w, body: { planet: p, place: 1 } }); });
      }
    }
    expect(Object.keys(count).length).toBe(FAMILIES.length); expect(n).toBeGreaterThan(500); expect(named / n).toBeGreaterThan(0.95); expect(lost).toEqual([]);
  });
  it('near by, the first word is enough', () => {
    const h = namer.home(G)!, here: Here = { region: [0, 0, 0], galaxy: G, at: [7000, 30, 5] };
    let found = 0, all = 0;
    for (let i = 0; i < 27; i++) for (const t of h.contents.cell('sunlike star', [875 + i % 3, 3 + Math.floor(i / 3) % 3, Math.floor(i / 9)])) { const n = namer.name({ galaxy: G, inner: t.inner }); if (!n) continue; all++; const f = find(n.name, here).map(whereKey); if (f.includes(whereKey({ galaxy: G, inner: t.inner }))) found++; }
    expect(all).toBeGreaterThan(5); expect(found).toBe(all);
  });
});
