// Best first through a tree of bounds. What is asked for is a rank to be made least: distance,
// or minus a property. A box, a galaxy or a star stands in the queue with a rank that nothing
// inside it can beat, so what comes out first is truly first, and boxes that cannot matter are
// never opened. A walk yields null now and then, for its caller to rest or stop.
import { addressRow, mpcOf, NOW, type Sky } from '../universe/catalogue';
import { ETA_NOW } from '../universe/cosmology';
import type { Address, FarEntries, GalaxyRecord, Place, Vec3 } from '../universe/interface';
import type { Family, Where } from '../names/pack';
import type { Home, Namer } from '../names/name';
import { Contents, isStar, LAWS, sizeRange, STARS, SUN_PC, type Thing } from '../contents/stars';
import { landmarks, type System, type World } from '../contents/systems';
import type { Order, Question } from './ask';

export interface Found { where: Where; /** pc from the reader. */ distance: number; /** What it was ordered by. */ value: number; thing?: Thing; world?: World; system?: System; galaxy?: GalaxyRecord }
/** Where the reader is: in the universe; and inside a galaxy, pc from its centre on its disc's axes. */
export interface Eye { place: Place; galaxy?: Address; at?: Vec3 }
/** Counts of one walk. */
export interface Work { boxes: number; cells: number; things: number; systems: number; galaxies: number; held: number; /** Gave up for want of room. */ full?: boolean }
export const noWork = (): Work => ({ boxes: 0, cells: 0, things: 0, systems: 0, galaxies: 0, held: 0 });

/** Least rank first; ties in the order they came. */
class Heap<T> {
  private a: { k: number; n: number; v: T }[] = []; private n = 0;
  get size() { return this.a.length; }
  private less(i: number, j: number) { const p = this.a[i]!, q = this.a[j]!; return p.k < q.k || (p.k === q.k && p.n < q.n); }
  private swap(i: number, j: number) { const t = this.a[i]!; this.a[i] = this.a[j]!; this.a[j] = t; }
  push(k: number, v: T) { let i = this.a.push({ k, n: this.n++, v }) - 1; while (i) { const p = (i - 1) >> 1; if (!this.less(i, p)) break; this.swap(i, p); i = p; } }
  pop(): { k: number; v: T } | undefined {
    const top = this.a[0], last = this.a.pop();
    if (this.a.length && last) { this.a[0] = last; for (let i = 0; ;) { const l = 2 * i + 1; let m = i; if (l < this.a.length && this.less(l, m)) m = l; if (l + 1 < this.a.length && this.less(l + 1, m)) m = l + 1; if (m === i) break; this.swap(i, m); i = m; } }
    return top;
  }
}

/** Axes of a galaxy's disc in the universe's axes: turned by `turn` about `axis`. */
export function axesOf(g: { axis: Vec3; turn: number }): [Vec3, Vec3, Vec3] {
  const z = g.axis, a: Vec3 = Math.abs(z[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0], c = (p: Vec3, q: Vec3): Vec3 => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
  let x = c(a, z); const l = Math.sqrt(x[0] ** 2 + x[1] ** 2 + x[2] ** 2); x = x.map(v => v / l) as Vec3;
  const y = c(z, x), C = Math.cos(g.turn), S = Math.sin(g.turn);
  return [x.map((v, i) => C * v + S * y[i]!) as Vec3, y.map((v, i) => C * v - S * x[i]!) as Vec3, z];
}
/** pc from b to a. */
export const apart = (a: Place, b: Place): Vec3 => a.cell.map((c, i) => (c - b.cell[i]!) * 1e6 + a.offset[i]! - b.offset[i]!) as Vec3;
const long = (v: readonly number[]) => Math.sqrt(v[0]! * v[0]! + v[1]! * v[1]! + v[2]! * v[2]!);

const EARTH_SUNS = 109.2;
/** Largest value of a property in a family, for order `o`. */
function best(f: Family, o: Order): number {
  const L = LAWS[f];
  switch (o) {
    case 'near': return 0;
    case 'bright': return L.light[1]; case 'faint': return -L.light[0]; case 'heavy': return L.mass[1]; case 'big': return sizeRange(f)[1]; case 'small': return -sizeRange(f)[0];
    case 'hot': return isStar(f) ? hottest(f) : 1e4; case 'cold': return isStar(f) ? -coldest(f) : 0;
  }
}
const heat = (light: number, radius: number) => 5772 * Math.sqrt(Math.sqrt(light) / radius);
const hottest = (f: Family) => f === 'neutron star' ? 2e6 : f === 'great star' || f === 'blue giant' ? 44000 : f === 'giant' ? 5100 : heat(LAWS[f].light[1], LAWS[f].radius[0]);
const coldest = (f: Family) => f === 'black hole' ? 0 : f === 'great star' || f === 'blue giant' ? 3400 : heat(LAWS[f].light[0], LAWS[f].radius[1]);
const valueOf = (t: Thing, o: Order) => { switch (o) { case 'near': return 0; case 'bright': return t.light; case 'faint': return -t.light; case 'heavy': return t.mass; case 'big': return t.size; case 'small': return -t.size; case 'hot': return t.kelvin; case 'cold': return -t.kelvin; } };
const worldValue = (w: World, o: Order) => { switch (o) { case 'near': return 0; case 'bright': return w.radius * w.radius * w.bright; case 'faint': return -w.radius * w.radius * w.bright; case 'heavy': return w.mass; case 'big': return w.radius; case 'small': return -w.radius; case 'hot': return w.kelvin; case 'cold': return -w.kelvin; } };
/** Nothing a star can own is better than this. */
function worldBest(o: Order, light: number, mass: number, moon: boolean, heavy = mass): number {
  switch (o) {
    case 'near': return 0; case 'big': return moon ? 6 : 18.5; case 'small': return 0; case 'heavy': return moon ? 150 : 2500; case 'cold': return -3; case 'faint': return 0; case 'bright': return 18.5 * 18.5;
    // the innermost orbit there can be, black ground and the thickest air (systems.ts): round the star alone, or round it and a close second one
    case 'hot': {
      const at = (l: number, a: number) => 278.6 * Math.sqrt(Math.sqrt(l) / a) * 1.9 + 25, m = 0.98 * Math.min(8, heavy), second = m < 0.43 ? 0.034 : m < 2 ? m ** 4 : m ** 3.5;
      return Math.max(at(light + 1e-6, 0.0269 * Math.exp(0.6 * Math.log(Math.max(0.1, mass)))), at(light + second, 0.236)) * 1.001;
    }
  }
}
const inside = (v: number, r?: [number, number]) => !r || (v >= r[0] && v <= r[1]);
/** Could a family pass at all? */
function possible(q: Question, f: Family) {
  if (q.aim.of !== 'thing') return true;
  const meets = (r: [number, number] | undefined, lo: number, hi: number) => !r || (r[0] <= hi && r[1] >= lo), L = LAWS[f];
  return meets(q.range.light, L.light[0], L.light[1]) && meets(q.range.mass, L.mass[0], L.mass[1]) && (!isStar(f) || meets(q.range.radius, L.radius[0], L.radius[1])) && meets(q.range.kelvin, isStar(f) ? coldest(f) : 0, isStar(f) ? hottest(f) : 1e4);
}

type Node =
  | { t: 'box'; home: Home; g: Address; eye: Vec3; f: Family; lo: Vec3; n: number }
  | { t: 'star'; home: Home; g: Address; thing: Thing; d: number }
  | { t: 'galaxy'; at: Address; eye: Vec3 }
  | { t: 'shell'; far: number }
  | { t: 'hit'; found: Found };

export interface Limits { /** pc. */ reach: number; work: Work; /** Most boxes and finds held at once. */ room: number }
/** Least mass of haloes looked at for `nearest`: the least the catalogue makes. */
const LEAST_HALO = 4e9;

/** Stars, nebulae, planets, places: from the reader's galaxy outwards. */
export function* walkThings(namer: Namer, eye: Eye, q: Question, lim: Limits): Generator<Found | null> {
  const heap = new Heap<Node>(), o = q.order, near = o === 'near', bodies = q.aim.of !== 'thing', moon = q.aim.of === 'world' && !!q.aim.moon, work = lim.work, reach = Math.min(lim.reach, q.range.distance?.[1] ?? Infinity);
  const families = (q.aim.of === 'thing' ? q.aim.families : STARS).filter(f => possible(q, f));
  const rank = (f: Family, d: number) => near ? d : bodies ? -worldBest(o, LAWS[f].light[1], LAWS[f].mass[0], moon, LAWS[f].mass[1]) : -best(f, o);
  const boxAway = (b: { eye: Vec3; lo: Vec3; n: number }, c: number) => { let s = 0; for (let a = 0; a < 3; a++) { const lo = (b.lo[a]! - 0.5) * c - b.eye[a]!, hi = lo + b.n * c, d = lo > 0 ? lo : hi < 0 ? -hi : 0; s += d * d; } return Math.sqrt(s); };
  const box = (home: Home, g: Address, e: Vec3, f: Family, lo: Vec3, n: number) => {
    if (!home.contents.holds(f, lo, n)) return;
    const b = { t: 'box' as const, home, g, eye: e, f, lo, n }, d = boxAway(b, LAWS[f].cell);
    if (d <= reach) heap.push(rank(f, d), b);
  };
  const enter = (at: Address, e: Vec3) => { const home = namer.home(at); if (!home) return; for (const f of families) { const n = 2 ** Math.ceil(Math.log2(2 * home.contents.reach(f) / LAWS[f].cell + 2)); box(home, at, e, f, [-n / 2, -n / 2, -n / 2], n); } };
  const known = new Set<string>(), key = (a: Address) => `${a.level}/${a.cell}/${a.path}`;
  if (eye.galaxy && eye.at) { known.add(key(eye.galaxy)); enter(eye.galaxy, eye.at); }
  // other galaxies come in only when nothing nearer is left; for the most of something, they are left out unless reach asks for them
  if (near || !eye.galaxy) heap.push(near ? (eye.galaxy ? 2e4 : 0) : -Infinity, { t: 'shell', far: eye.galaxy ? 1e5 : 2e5 });
  let ticks = 0;
  const offer = (home: Home, g: Address, t: Thing, d: number) => {
    if (!bodies) {
      if (inside(t.light, q.range.light) && inside(t.mass, q.range.mass) && (!isStar(t.inner.family) || inside(t.size / SUN_PC, q.range.radius)) && inside(t.kelvin, q.range.kelvin)) {
        let system: System | undefined;
        if (q.range.suns || q.range.moons) { if (!isStar(t.inner.family)) return; system = home.system(t); work.systems++; if (!inside(system.suns.length, q.range.suns) || !inside(system.worlds.reduce((s, w) => s + w.moons.length, 0), q.range.moons)) return; }
        const value = near ? d : Math.abs(valueOf(t, o));
        heap.push(near ? d : -valueOf(t, o), { t: 'hit', found: { where: { galaxy: g, inner: t.inner }, distance: d, value, thing: t, system } });
      }
    } else heap.push(near ? d : -worldBest(o, t.light, t.mass, moon), { t: 'star', home, g, thing: t, d });
  };
  for (let top = heap.pop(); top; top = heap.pop()) {
    const { k, v } = top;
    work.held = Math.max(work.held, heap.size);
    if (++ticks % 64 === 0) yield null;
    if (heap.size > lim.room) { work.full = true; return; }
    switch (v.t) {
      case 'hit': yield v.found; break;
      case 'box': {
        work.boxes++;
        if (v.n > 1) { const h = v.n / 2; for (let i = 0; i < 8; i++) box(v.home, v.g, v.eye, v.f, [v.lo[0] + (i >> 2) * h, v.lo[1] + (i >> 1 & 1) * h, v.lo[2] + (i & 1) * h], h); break; }
        work.cells++;
        for (const t of v.home.contents.cell(v.f, v.lo)) { const d = long(t.at.map((x, a) => x - v.eye[a]!)); work.things++; if (d <= reach) offer(v.home, v.g, t, d); }
        break;
      }
      case 'star': {
        const s = v.home.system(v.thing), aim = q.aim; work.systems++;
        if (!inside(s.suns.length, q.range.suns)) break;
        const test = (w: World, p: number, m?: number) => {
          if (aim.of === 'world' && (!!aim.moon !== (m !== undefined) || (aim.kinds && !aim.kinds.includes(w.kind)))) return;
          if (!inside(w.kelvin, q.range.kelvin) || !inside(w.mass, q.range.mass) || !inside(w.radius, q.range.radius) || !inside(w.moons.length, q.range.moons) || !inside(w.far, q.range.far) || (q.ringed && !w.rings) || (q.life && !w.life) || (q.people && !w.people)) return;
          const body = { planet: p, ...m === undefined ? {} : { moon: m + 1 } }, where: Where = { galaxy: v.g, inner: v.thing.inner, body }, put = (wh: Where, value: number, r: number) => heap.push(near ? v.d : -r, { t: 'hit', found: { where: wh, distance: v.d, value, thing: v.thing, world: w, system: s } });
          if (aim.of === 'place') { landmarks(w).forEach((l, i) => { if (l.kind === aim.kind) put({ ...where, body: { ...body, place: i + 1 } }, l.size, near ? 0 : o === 'big' ? l.size / 1e5 : worldValue(w, o)); }); return; }
          const x = worldValue(w, o); put(where, near ? v.d : Math.abs(x), x);
        };
        s.worlds.forEach((w, p) => { test(w, p); w.moons.forEach((m, i) => test(m, p, i)); });
        break;
      }
      case 'galaxy': work.galaxies++; enter(v.at, v.eye); break;
      case 'shell': {
        if (k > reach) break;
        yield* ready(namer.sky, eye.place, v.far / 1e6 + 0.2, LEAST_HALO);
        const e = namer.sky.around(eye.place, v.far / 1e6 + 0.2, NOW, LEAST_HALO);
        for (let i = 0; i < e.count; i++) {
          const at = addressRow(e, i);
          if (known.has(key(at))) continue;
          known.add(key(at));
          const r = namer.sky.recordNow(at, ETA_NOW), to = apart(eye.place, r.place), ax = axesOf(r), local = ax.map(u => u[0] * to[0] + u[1] * to[1] + u[2] * to[2]) as Vec3, c = new Contents(r.galaxy), d = Math.max(0, long(local) - 1.75 * Math.max(...families.map(f => c.reach(f)), 0));
          if (d <= reach) heap.push(near ? d : -Infinity, { t: 'galaxy', at, eye: local });
        }
        // galaxies whose centre is within far + 200 kpc are known, and none is wider than that
        if (near && v.far < Math.min(reach, 3e7)) heap.push(v.far, { t: 'shell', far: v.far * 1.7 });
        break;
      }
    }
  }
}
/** Makes the haloes a question about a ball will need, one tile at a time. */
export function* ready(sky: Sky, at: Place, radius: number, least: number): Generator<null> { for (const _ of sky.tilesNear(at, radius, NOW, least)) yield null; }

/** Stars are at most this share of a halo's mass: the cosmic share of ordinary matter. */
const STARS_MOST = 0.16;
/** Galaxies, clusters of galaxies and their black holes. */
export function* walkGalaxies(namer: Namer, eye: Eye, q: Question, lim: Limits): Generator<Found | null> {
  if (q.aim.of !== 'galaxy') return;
  const sky = namer.sky, aim = q.aim, work = lim.work, reach = Math.min(lim.reach, q.range.distance?.[1] ?? Infinity) / 1e6, seen = new Set<string>();
  const fits = (r: GalaxyRecord) => (!aim.kinds || aim.kinds.includes(r.galaxy.kind)) && inside(r.galaxy.stars, q.range.mass);
  const make = (e: FarEntries, i: number, least = 0): Found | null => {
    const at = addressRow(e, i), k = `${at.level}/${at.cell}/${at.path}`;
    if (seen.has(k) || (aim.cluster && at.path.length > 1)) return null;
    const r = sky.recordNow(at, e.eta[i]!);
    work.galaxies++;
    if (!fits(r) || (aim.cluster && r.galaxy.halo < 5e13) || r.galaxy.halo < least) { seen.add(k); return null; }
    return { where: { galaxy: at, ...aim.cluster ? { as: 'cluster' as const } : aim.hole ? { as: 'hole' as const } : {} }, distance: long(apart(r.place, eye.place)), value: 0, galaxy: r };
  };
  const k = (f: Found) => `${f.where.galaxy.level}/${f.where.galaxy.cell}/${f.where.galaxy.path}`;
  if (q.order === 'near') {
    const least = aim.cluster ? 5e13 : LEAST_HALO;
    for (let r = aim.cluster ? 20 : 0.4, last = 0; last < reach; last = r, r = Math.min(reach, r * 1.5)) {
      yield* ready(sky, eye.place, r, least);
      const e = sky.around(eye.place, r, NOW, least), rows: Found[] = [];
      for (let i = 0; i < e.count; i++) { const f = make(e, i); if (f) rows.push(f); if (i % 64 === 63) yield null; }
      for (const f of rows.sort((a, b) => a.distance - b.distance)) { if (f.distance > r * 1e6) continue; seen.add(k(f)); f.value = f.distance; yield f; }
    }
    return;
  }
  // brightest, as seen from here: cut by cut, each ten times fainter than the last
  if (q.order === 'bright' && !aim.cluster && !aim.hole) {
    for (let cut = 6; cut <= 17; cut += 1.5) {
      // coarse first: a cut that needs new tiles is walked in slices of distance
      const e = sky.look({ ...NOW, origin: eye.place, apex: eye.place, axis: [0, 0, 1], cosHalf: -1, chi: [0, reach], cut: { magnitude: cut } });
      for (let i = 0; i < e.count; i++) { const f = make(e, i); if (!f) continue; seen.add(k(f)); f.value = e.rank[i]!; yield f; }
      yield null;
    }
    return;
  }
  // the most stars, halo or hole: heavy haloes first; what a lighter halo could hold at most tells when a find is safe
  const heap = new Heap<Found>(), sign = q.order === 'small' || q.order === 'faint' || q.order === 'cold' ? -1 : 1;
  const value = (r: GalaxyRecord) => aim.cluster ? r.galaxy.halo : aim.hole ? r.galaxy.blackHole : q.order === 'hot' || q.order === 'cold' ? 0 : r.galaxy.stars, top = (halo: number) => aim.cluster ? halo : halo * STARS_MOST;
  const floor = aim.cluster ? 5e13 : LEAST_HALO;
  for (let least = sign > 0 ? 10 ** 14.5 : floor; ; least = Math.max(floor, least / 10 ** 0.5)) {
    yield* ready(sky, eye.place, reach, least);
    const e = sky.around(eye.place, reach, NOW, least);
    for (let i = 0; i < e.count; i++) { const f = make(e, i); if (f) { seen.add(k(f)); f.value = value(f.galaxy!); heap.push(-sign * f.value, f); } if (i % 64 === 63) yield null; }
    const last = least <= floor;
    for (let h = heap.pop(); h; h = heap.pop()) { if (!last && h.v.value < top(least)) { heap.push(h.k, h.v); break; } yield h.v; }
    if (last) return;
  }
}
export { EARTH_SUNS, mpcOf };
