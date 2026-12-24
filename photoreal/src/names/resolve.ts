// From a nice name back to the object: `Tolvane, Sarreth 41, Velmar, Orsuthe`, or any end of
// it left out that the reader's own place supplies. Each step turns a word into a number and
// looks at one cell, one tile or one star; nothing is searched but the reader's neighbourhood.
import type { Address, Vec3 } from '../universe/interface';
import type { Inner, Where } from './pack';
import { SECTOR, WARD, type Home, type Namer } from './name';

/** Where a name is said. */
export interface Here { region: Vec3; galaxy?: Address; /** pc from its centre, on its disc's axes. */ at?: Vec3; star?: Where }
type Scope = { region: Vec3 } | { galaxy: Address; as?: 'cluster' | 'hole' } | { galaxy: Address; sector: Vec3; ward: number } | { thing: Where } | 'all';
const same = (a: string, b: string) => a.toLowerCase().replace(/^the /, '') === b.toLowerCase().replace(/^the /, '');
const COMPANION = / ([abc])$/i;

/** All words one slip away: a letter lost, added, changed, or two swapped. */
export function slips(w: string): string[] {
  const out = new Set<string>(), s = w.toLowerCase(), L = 'abcdefghijklmnopqrstuvwxyz';
  for (let i = 0; i <= s.length; i++) {
    const a = s.slice(0, i), b = s.slice(i);
    if (b) out.add(a + b.slice(1));
    if (b.length > 1) out.add(a + b[1] + b[0] + b.slice(2));
    for (const c of L) { if (b) out.add(a + c + b.slice(1)); out.add(a + c + b); }
  }
  out.delete(s);
  return [...out];
}

export class Resolver {
  constructor(readonly namer: Namer) {}
  private star(home: Home, g: Address, word: string, where?: { sector: Vec3; ward: number }): Scope[] {
    const c = COMPANION.exec(word), i = home.starOf(c ? word.slice(0, -2) : word, where);
    if (!i) return [];
    const w: Where = { galaxy: g, inner: i }, n = c ? 'abc'.indexOf(c[1]!.toLowerCase()) + 1 : 0;
    if (n) { const t = home.contents.thing(i)!; if (home.system(t).suns.length < n) return []; w.body = { star: n }; }
    return [{ thing: w }];
  }
  /** What the word means one step further in. `make`: may haloes be made for it. */
  step(s: Scope, word: string, make = true): Scope[] {
    const N = this.namer;
    if (s === 'all') { const r = N.regionOf(word); return r ? [{ region: r }] : []; }
    if ('region' in s) {
      const cluster = / cluster$/i.test(word), hole = /^heart of /i.test(word), g = N.galaxyOf(word.replace(/ cluster$/i, '').replace(/^heart of /i, ''), s.region, make);
      return g ? [{ galaxy: g, ...cluster ? { as: 'cluster' as const } : hole ? { as: 'hole' as const } : {} }] : [];
    }
    if ('thing' in s) return this.inside(s.thing, word);
    const home = N.home(s.galaxy);
    if (!home) return [];
    if ('sector' in s) {
      if (!s.ward) for (const [n, i] of home.sights(s.sector)) if (same(n, word)) return [{ thing: { galaxy: s.galaxy, inner: i } }];
      return this.star(home, s.galaxy, word, s);
    }
    const out: Scope[] = [], m = /^(.*?)\s+(\d{1,2})$/.exec(word), hole = /^heart of (.*)$/i.exec(word);
    if (/^old /i.test(word)) { const i = home.globeOf(word.slice(4)); if (i) out.push({ thing: { galaxy: s.galaxy, inner: i } }); }
    out.push(...this.star(home, s.galaxy, word));
    const c = home.sectorOf(m ? m[1]! : word);
    if (c && (!m || (+m[2]! >= 1 && +m[2]! <= 64))) out.push({ galaxy: s.galaxy, sector: c, ward: m ? +m[2]! : 0 });
    const sat = N.satelliteOf(hole ? hole[1]! : word, s.galaxy);
    if (sat) out.push({ galaxy: sat, ...hole ? { as: 'hole' as const } : {} });
    return out;
  }
  private inside(w: Where, word: string): Scope[] {
    const home = this.namer.home(w.galaxy), t = w.inner && home?.contents.thing(w.inner);
    if (!home || !t || w.body?.star || w.body?.place) return [];
    const s = home.system(t), names = home.worldNames(t, s), p = w.body?.planet, out: Scope[] = [], to = (body: NonNullable<Where['body']>) => out.push({ thing: { ...w, body } });
    if (p === undefined) names.forEach((n, i) => { if (same(n.name, word)) to({ planet: i }); else if (s.worlds[i]!.rings && same(`Rings of ${n.name}`, word)) to({ planet: i, ring: 0 }); if (s.worlds[i]!.people && same(home.people(s.worlds[i]!).word(1) ?? '', word)) to({ planet: i }); });
    else {
      const m = w.body!.moon, body = m ? s.worlds[p]?.moons[m - 1] : s.worlds[p];
      if (!m) names[p]?.moons.forEach((n, i) => { if (same(n, word)) to({ planet: p, moon: i + 1 }); });
      if (body) home.landmarkNames(body).forEach((n, i) => { if (same(n.name, word) || (n.own && same(n.own, word))) to({ ...w.body!, place: i + 1 }); });
    }
    return out;
  }
  /** Places a name may start from, the reader's own first. */
  scopes(h: Here): Scope[] {
    const out: Scope[] = [];
    if (h.star) { if (h.star.body?.planet !== undefined) out.push({ thing: { ...h.star, body: { planet: h.star.body.planet, ...h.star.body.moon ? { moon: h.star.body.moon } : {} } } }); out.push({ thing: { galaxy: h.star.galaxy, inner: h.star.inner! } }); }
    if (h.galaxy) {
      if (h.at) {
        const mid = h.at.map(v => Math.round(v / 4) * 4), grid = (size: number, r: number) => { const q: { c: Vec3; d: number }[] = [], o = mid.map(v => Math.floor(v / size)); for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) for (let z = -r; z <= r; z++) q.push({ c: [o[0]! + x, o[1]! + y, o[2]! + z], d: x * x + y * y + z * z }); return q.sort((a, b) => a.d - b.d).map(v => v.c); }, n = SECTOR / WARD;
        for (const c of grid(WARD, 2)) out.push({ galaxy: h.galaxy, sector: c.map(v => Math.floor(v / n)) as Vec3, ward: c.map(v => ((v % n) + n) % n).reduce((a, v) => a * n + v, 0) + 1 });
        for (const c of grid(SECTOR, 1)) out.push({ galaxy: h.galaxy, sector: c, ward: 0 });
      }
      for (let k = h.galaxy.path.length; k > 0; k--) out.push({ galaxy: { ...h.galaxy, path: h.galaxy.path.slice(0, k) } });
    }
    out.push({ region: h.region });
    for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) if (x || y || z) out.push({ region: [h.region[0] + x, h.region[1] + y, h.region[2] + z] });
    out.push('all');
    return out;
  }
  /** Every object a name can mean here. Yields between steps so that a caller can stop; `slip`: one letter may be wrong in one word. */
  *resolve(text: string, here: Here, slip = false): Generator<{ where: Where; slip: boolean } | { region: Vec3; slip: boolean } | null> {
    const parts = text.split(/\s*,\s*/).map(p => p.trim().replace(/\s+/g, ' ')).filter(Boolean).slice(0, 12).reverse();
    if (!parts.length || parts.some(p => p.length > 48 || p === '?')) return;
    const seen = new Set<string>();
    let tiles = 0;
    for (const start of this.scopes(here)) {
      // neighbours' regions count only where their haloes are held, and slips only near or from the outside in
      const away = start !== 'all' && 'region' in start && start.region.some((v, a) => v !== here.region[a]);
      if (slip && away) continue;
      let front: { s: Scope; slip: boolean }[] = [{ s: start, slip: false }];
      for (const [k, word] of parts.entries()) {
        const next: typeof front = [];
        for (const f of front) {
          const tail = / (\d{1,2}|[abc]|cluster|nebula)$/i.exec(word)?.[0] ?? '', core = word.slice(0, word.length - tail.length), whole = f.s !== 'all' && !('region' in f.s);
          const tries = slip && !f.slip && core.length > 3 && !(f.s !== 'all' && 'thing' in f.s) ? [word, ...slips(core).map(v => v + tail)] : [word];
          let n = 0;
          for (const w of tries) {
            const wrong = w !== word;
            // a slip in a galaxy's word can ask for many tiles: the held ones are free, then a few more
            const make = !away && (!wrong || whole || f.s === 'all' || tiles++ < 60);
            for (const s of this.step(f.s, w, make)) next.push({ s, slip: f.slip || wrong });
            if (++n % 16 === 0) yield null;
          }
        }
        front = next;
        if (!front.length) break;
        if (k < parts.length - 1) yield null;
      }
      for (const { s, slip: wrong } of front) {
        if (s === 'all' || slip !== wrong) continue;
        if ('region' in s) { const k = `r${s.region}`; if (!seen.has(k)) { seen.add(k); yield { region: s.region, slip: wrong }; } continue; }
        const w: Where | null = 'thing' in s ? s.thing : 'sector' in s ? null : { galaxy: s.galaxy, ...s.as ? { as: s.as } : {} };
        if (!w) continue;
        const k = JSON.stringify(w);
        if (!seen.has(k)) { seen.add(k); yield { where: w, slip: wrong }; }
      }
      yield null;
    }
  }
}
export type { Inner };
