// Search. One line of text in, objects out, best first, as they are found.
//
//   const finder = new Finder({ sky, seed: 1 });
//   finder.move({ place, galaxy, at });                       // where the reader is
//   for await (const hit of finder.ask('ocean world with two suns', { signal, max: 20 })) ...
//
// Meant for a worker (search/worker.ts); it rests every few milliseconds, so a new line can
// stop an old one. Three ways, in this order: a number, a kind with properties, a name.
import { ETA_NOW } from '../universe/cosmology';
import { NOW, addressRow, mpcOf, openCatalogue, placeOf, type Sky } from '../universe/catalogue';
import type { Address, Place, Vec3 } from '../universe/interface';
import { isNumber, numberOf, readNumber } from '../names/number';
import { whereKey, type Family, type Where } from '../names/pack';
import { Namer, REGION, SECTOR, type Named } from '../names/name';
import { REAL } from '../names/real';
import { Resolver, type Here } from '../names/resolve';
import { isStar, LAWS, SUN_PC, type Thing } from '../contents/stars';
import type { Imagined, World } from '../contents/systems';
import { read, type Question } from './ask';
import { Book } from './book';
import { apart, axesOf, noWork, ready, walkGalaxies, walkThings, type Eye, type Found, type Work } from './walk';

export interface Hit {
  /** Empty for real things, which are shown by a preset. */ where?: Where; scene?: string;
  number?: string;
  /** The user's own name, else its name, if it has earned one; else null: show the number. */ title: string | null;
  /** Its name by the rules, whether earned or not. */ name?: string; full?: string; own?: string;
  /** What it is, in words. */ kind: string;
  /** Short facts, ready to show. */ facts: string[];
  /** pc; from the reader. */ distance?: number;
  how: 'number' | 'name' | 'like' | 'property' | 'book' | 'region';
}
export interface Told { note: string }
export interface AskOptions { max?: number; signal?: AbortSignal; /** pc. */ reach?: number; /** ms before it is given up; 30 s. */ time?: number }
export interface Look extends Eye { star?: Where }

/** How far the most of something is looked for when nobody says: galaxies 20 Mpc; stars a galaxy, planets 60 pc. */
const FAR = { galaxy: 2e7, thing: 1.5e5, world: 60, place: 25 };
/** Least things are the common ones: they are looked for near by only. */
const FAINT_FAR = 40;
/** Magnitudes a thing gains by being interesting. */
const CHARM: Partial<Record<Family, number>> = { 'open cluster': 2, 'globular cluster': 3, 'glowing nebula': 3, 'planetary nebula': 4, 'supernova remnant': 4 };
/** What has no light is judged as if it shone with this many Suns. */
const DARK: Partial<Record<Family, number>> = { 'black hole': 1500, 'dark nebula': 300, 'neutron star': 50 };
/** THE rule for a name: what can be seen without a telescope from where one is, or would be if interest were light. Magnitudes, larger is fainter. */
export const FAINTEST = 6.5;
export const magnitude = (light: number, pc: number) => light > 0 ? 4.83 - 2.5 * Math.log10(light) + 5 * Math.log10(Math.max(1e-6, pc) / 10) : 99;
export function fame(t: Thing, pc: number, worlds: readonly World[] = []): number {
  const lure = worlds.reduce((s, w) => Math.max(s, w.people ? 6 : w.life ? 4 : w.kind === 'ocean world' ? 2 : w.rings ? 1 : 0), 0);
  return magnitude(Math.max(t.light, DARK[t.inner.family] ?? 0), pc) - (CHARM[t.inner.family] ?? 0) - lure;
}
/** Planets go by their star, small things on them by less: half a star's magnitude budget each step down. */
const STEP = { planet: 0, moon: 3, place: 8 };

const said = (v: number) => v >= 1e4 || v < 0.01 ? v.toExponential(1).replace('e+', 'e') : v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toPrecision(2);
export const farSaid = (pc: number) => pc >= 1e6 ? `${said(pc / 1e6)} Mpc` : pc >= 1e4 ? `${said(pc / 1000)} kpc` : `${said(pc)} pc`;

interface Entry { low: string; words: string[]; where?: Where; real?: number; weight: number; title: string }
/** Letters to change to make a the start of, or the whole of, b; more than `most` is given up. Two swapped letters are one slip. */
export function slipsBetween(a: string, b: string, most: number, start: boolean): number {
  const n = a.length, m = b.length;
  if (!start && Math.abs(n - m) > most || n - m > most) return most + 1;
  let two: number[] = [], one = Array.from({ length: m + 1 }, (_, j) => j), row = one;
  for (let i = 1; i <= n; i++) {
    row = [i]; let least = i;
    for (let j = 1; j <= m; j++) {
      let v = Math.min(one[j]! + 1, row[j - 1]! + 1, one[j - 1]! + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, two[j - 2]! + 1);
      row.push(v); if (v < least) least = v;
    }
    if (least > most) return most + 1;
    two = one; one = row;
  }
  return start ? Math.min(...row) : row[m]!;
}

export class Finder {
  readonly sky: Sky; readonly namer: Namer; readonly resolver: Resolver; book = new Book();
  private eye: Look = { place: { cell: [0, 0, 0], offset: [0, 0, 0] } };
  private entries: Entry[] = []; private built = ''; private from: Vec3 | undefined;
  /** Counts of the last question. */ work: Work = noWork();
  constructor(o: { sky?: Sky; seed?: number; imagined?: Imagined } = {}) { this.sky = o.sky ?? openCatalogue({ seed: o.seed }); this.namer = new Namer(this.sky, o.seed ?? 1, o.imagined); this.resolver = new Resolver(this.namer); }

  /** Where the reader is. A galaxy without a place in it means its centre. */
  move(e: Partial<Look> & ({ place: Place } | { galaxy: Address })) {
    if (e.galaxy) { const h = this.namer.home(e.galaxy); if (!h) throw new RangeError('No galaxy there'); const at = e.at ?? [0, 0, 0]; this.eye = { galaxy: e.galaxy, at, place: e.place ?? this.placeIn(e.galaxy, at), ...e.star ? { star: e.star } : {} }; }
    else this.eye = { place: e.place! };
  }
  get here(): Look { return this.eye; }
  private placeIn(g: Address, at: Vec3): Place { const r = this.sky.recordNow(g, ETA_NOW), ax = axesOf(r); const p = r.place; return placeOf(p.cell.map((c, i) => c + (p.offset[i]! + at[0] * ax[0][i]! + at[1] * ax[1][i]! + at[2] * ax[2][i]!) / 1e6) as Vec3); }
  private said(): Here { const m = mpcOf(this.eye.place); return { region: m.map(v => Math.floor(v / REGION)) as Vec3, galaxy: this.eye.galaxy, at: this.eye.at, star: this.eye.star }; }

  // --- one object ------------------------------------------------------------------
  /** All about an object, or null if there is none at this address. */
  about(w: Where, how: Hit['how'] = 'number', f?: Partial<Found>): Hit | null {
    let g = f?.galaxy;
    if (!g) try { g = this.sky.recordNow(w.galaxy, ETA_NOW); } catch { return null; }
    const home = w.inner ? this.namer.home(w.galaxy) : null, eye = this.eye, facts: string[] = [], G = g.galaxy;
    let kind: string, distance: number, faint: number;
    if (!w.inner) {
      if (w.body) return null;
      distance = Math.sqrt(apart(g.place, eye.place).reduce((s, v) => s + v * v, 0)); faint = magnitude(G.seen.r, distance) - 5;
      if (w.as === 'cluster') { if (G.halo < 1e13) return null; kind = G.halo > 1e14 ? 'cluster of galaxies' : 'group of galaxies'; facts.push(`${said(G.halo)} Suns in all`); faint -= 2; }
      else if (w.as === 'hole') { if (!(G.blackHole > 0)) return null; kind = 'black hole at the centre of a galaxy'; facts.push(`${said(G.blackHole)} Suns`); }
      else { kind = G.kind === 'merger' ? 'merging galaxy' : `${G.kind} galaxy`; facts.push(`${said(G.stars)} Suns in stars`, `${said(G.radius)} kpc half-light radius`); }
    } else {
      const t = f?.thing ?? home?.contents.thing(w.inner);
      if (!t || !home) return null;
      const near = eye.galaxy && eye.at && whereKey({ galaxy: eye.galaxy }) === whereKey({ galaxy: w.galaxy });
      distance = f?.distance ?? (near ? Math.sqrt(t.at.reduce((s, v, a) => s + (v - eye.at![a]!) ** 2, 0)) : Math.sqrt(apart(g.place, eye.place).reduce((s, v) => s + v * v, 0)));
      const star = isStar(w.inner.family), s = star ? f?.system ?? home.system(t) : null, b = w.body;
      kind = w.inner.family; faint = fame(t, distance, s?.worlds);
      if (star && kind === 'giant') kind = t.kelvin < 4200 ? 'red giant' : 'orange giant';
      if (star && (kind === 'great star' || kind === 'blue giant')) kind = t.kelvin < 4700 ? 'red supergiant' : t.kelvin < 7500 ? 'yellow supergiant' : t.kelvin < 15500 ? 'white supergiant' : kind;
      if (!b || (b.star && b.planet === undefined)) {
        const sun = b?.star ? s!.suns[b.star - 1] : undefined;
        if (b?.star && !sun) return null;
        if (sun && b!.star! > 1) { kind = 'companion star'; facts.push(`${said(sun.kelvin)} K`, `${said(sun.mass)} Suns`); }
        else if (star) { if (t.kelvin) facts.push(`${said(t.kelvin)} K`); if (t.light) facts.push(`${said(t.light)} times the Sun's light`); facts.push(`${said(t.mass)} Suns`); if (s!.suns.length > 1) facts.push(`${s!.suns.length} stars`); if (s!.worlds.length) facts.push(`${s!.worlds.length} planet${s!.worlds.length > 1 ? 's' : ''}`); }
        else { facts.push(`${said(2 * t.size)} pc across`); if (t.shape) facts.push(t.shape); if (w.inner.family.endsWith('cluster')) facts.push(`${said(t.mass)} Suns`, `${said(t.age * 1000)} million years old`); }
      } else {
        const p = b.planet === undefined ? undefined : s?.worlds[b.planet], v = b.moon ? p?.moons[b.moon - 1] : p;
        if (!p || !v || b.star) return null;
        if (b.ring !== undefined) { if (!v.rings || b.ring > 0) return null; kind = 'rings of a planet'; }
        else if (b.place) { const l = home.landmarkNames(v)[b.place - 1]; if (!l) return null; kind = l.mark.kind; facts.push(`${said(l.mark.size)} km`, `${Math.abs(l.mark.lat)}° ${l.mark.lat < 0 ? 'south' : 'north'}`); faint += STEP.place; }
        else {
          kind = b.moon ? `moon, ${v.kind}` : v.kind; faint += b.moon ? STEP.moon : STEP.planet;
          facts.push(`${said(v.kelvin)} K`, `${said(v.radius)} Earths wide`); if (v.rings) facts.push('rings'); if (v.moons.length) facts.push(`${v.moons.length} moon${v.moons.length > 1 ? 's' : ''}`); if (s!.suns.length > 1) facts.push(`${s!.suns.length} suns`); if (v.people) facts.push('people'); else if (v.life) facts.push('life');
        }
      }
    }
    const note = this.book.get(w), n: Named | null = this.namer.name(w), earned = !!n && (faint <= FAINTEST || note?.visit !== undefined || !!note?.mark);
    if (note?.mark) facts.push('marked'); if (note?.visit !== undefined) facts.push('visited');
    return { where: w, number: numberOf(w), title: note?.name ?? (earned ? n!.name : null), ...n ? { name: n.name, full: n.full, ...n.own ? { own: n.own } : {} } : {}, kind, facts, distance, how };
  }
  private real(i: number, how: Hit['how']): Hit { const r = REAL[i]!; return { title: r.names[0]!, name: r.names[0], full: r.names.join(', '), kind: r.kind, facts: r.scene ? ['real'] : ['real', 'not in the engine yet'], scene: r.scene, how }; }

  // --- names near by ----------------------------------------------------------------
  /** Names that can be found while still being typed: real things, the book, what is bright or near here. */
  private *index(): Generator<true | null> {
    const e = this.eye, gal = e.galaxy ? whereKey({ galaxy: e.galaxy }) : '', moved = !this.from || !e.at || Math.sqrt(this.from.reduce((s, v, a) => s + (v - e.at![a]!) ** 2, 0)) > 15, key = `${gal}|${this.eye.place.cell}`;
    if (key === this.built && !moved) return;
    this.entries = []; this.built = ''; this.from = undefined;
    const add = (where: Where, faint: number) => { const n = this.namer.name(where); if (n) for (const title of n.own ? [n.name, n.own] : [n.name]) this.entries.push({ low: title.toLowerCase(), words: title.toLowerCase().split(' '), where, weight: faint, title }); };
    if (e.galaxy && e.at) {
      const home = this.namer.home(e.galaxy)!, list: { t: Thing; m: number }[] = [], C = home.contents, at = e.at;
      const cells = function* (f: Family, r: number) { const c = LAWS[f].cell, lo = at.map(v => Math.round((v - r) / c)), hi = at.map(v => Math.round((v + r) / c)); for (let x = lo[0]!; x <= hi[0]!; x++) for (let y = lo[1]!; y <= hi[1]!; y++) for (let z = lo[2]!; z <= hi[2]!; z++) yield [x, y, z] as Vec3; };
      let n = 0;
      for (const [f, r] of [['great star', C.reach('great star')], ['blue giant', 1500], ['giant', 500], ['white star', 300], ['yellow-white star', 90], ['sunlike star', 45], ['red dwarf', 12], ['black hole', 200], ['globular cluster', C.reach('globular cluster')], ['open cluster', 2000], ['glowing nebula', 3000], ['supernova remnant', 3000], ['planetary nebula', 1500], ['dark nebula', 1000]] as [Family, number][]) for (const c of cells(f, r)) {
        if (C.holds(f, c, 1)) for (const t of C.cell(f, c)) { const m = fame(t, Math.max(1, Math.sqrt(t.at.reduce((s, v, a) => s + (v - at[a]!) ** 2, 0)))); if (m <= FAINTEST || f === 'great star' || f === 'globular cluster') list.push({ t, m }); }
        if (++n % 400 === 0) yield null;
      }
      list.sort((a, b) => a.m - b.m);
      for (const [i, { t, m }] of list.slice(0, 6000).entries()) { add({ galaxy: e.galaxy, inner: t.inner }, m); if (i % 20 === 19) yield null; }
      add({ galaxy: e.galaxy }, -20);
      if (e.star?.inner) { const t = C.thing(e.star.inner); if (t) home.system(t).worlds.forEach((w, p) => { const v: Where = { galaxy: e.star!.galaxy, inner: e.star!.inner, body: { planet: p } }; add(v, -10); w.moons.forEach((_, m) => add({ ...v, body: { planet: p, moon: m + 1 } }, -8)); }); }
    }
    yield true;
    yield* ready(this.sky, e.place, 6, 3e11);
    const g = this.sky.around(e.place, 6, NOW, 3e11);
    for (let i = 0; i < Math.min(g.count, 400); i++) { const a = addressRow(g, i); add({ galaxy: a }, -5 - Math.log10(g.rank[i]!)); if (i % 20 === 19) yield null; }
    this.built = key; this.from = e.at ? [...e.at] : undefined;
    yield true;
  }
  private *match(text: string): Generator<{ e: Entry; score: number }> {
    const low = text.toLowerCase().replace(/^the /, ''), most = low.length < 4 ? 0 : low.length < 8 ? 1 : 2, out: { e: Entry; score: number }[] = [];
    const book: Entry[] = [], entry = (title: string, weight: number, o: Partial<Entry>): Entry => ({ low: title.toLowerCase(), words: title.toLowerCase().split(' '), title, weight, ...o });
    for (const n of this.book.all()) { if (n.name) book.push(entry(n.name, -60, { where: n.where })); if (n.visit !== undefined || n.mark || n.name) { const own = this.names.get(whereKey(n.where)) ?? this.namer.name(n.where)?.name ?? ''; this.names.set(whereKey(n.where), own); if (own) book.push(entry(own, -50, { where: n.where })); } }
    REAL.forEach((r, i) => r.names.forEach(t => book.push(entry(t.replace(/^the /, ''), -40, { real: i }))));
    for (const e of [...book, ...this.entries]) {
      const s = e.low === low ? 0 : e.low.startsWith(low) ? 1 : e.words.some(w => w.startsWith(low)) ? 1.5 : 9;
      if (s < 9) { out.push({ e, score: s }); continue; }
      if (most) { const d = Math.min(slipsBetween(low, e.low, most, true), ...e.words.length > 1 ? e.words.map(w => slipsBetween(low, w, most, true)) : []); if (d <= most) out.push({ e, score: 2 + d }); }
    }
    yield* out.sort((a, b) => a.score - b.score || a.e.weight - b.e.weight);
  }
  private names = new Map<string, string>();

  // --- asking -------------------------------------------------------------------------
  /** The walk of a question, yielding null where it may rest. */
  *walk(text: string, o: AskOptions = {}): Generator<Hit | Told | null> {
    this.work = noWork();
    const t = text.slice(0, 300).replace(/\p{C}/gu, ' ').trim(), max = o.max ?? 20;
    if (!t) return;
    let count = 0;
    if (isNumber(t)) {
      let slip = '';
      for (const r of readNumber(t, this.eye.galaxy)) if ('ok' in r) { const h = this.about(r.ok); if (h) { count++; yield h; } else slip = 'There is nothing at that number'; } else slip = r.wrong;
      if (!count) yield { note: slip };
      return;
    }
    const seen = new Set<string>(), once = (h: Hit | null) => { if (!h) return null; const k = h.where ? whereKey(h.where) : `real ${h.title}`; if (seen.has(k)) return null; seen.add(k); count++; return h; };
    // `... in Velmar`, `... near Tolvane`: asked from there
    const place = / (?:in|near|around) (.+)$/i.exec(t), asked = read(place ? t.slice(0, place.index) : t);
    const own = REAL.findIndex(r => r.names.some(n => n.toLowerCase().replace(/^the /, '') === t.toLowerCase().replace(/^the /, '')));
    if (own >= 0) { yield once(this.real(own, 'name')); if (!this.eye.galaxy) return; }
    if (asked.question && !asked.rest) {
      const was = this.eye;
      if (place && !/^(?:here|this galaxy)$/i.test(place[1]!)) {
        let there: Hit | null = null;
        for (const h of this.byName(place[1]!, 1)) { if (!h) { yield null; continue; } there = h; break; }
        if (!there?.where) { yield { note: `Nothing here is called ${place[1]}` }; return; }
        const w = there.where, at = w.inner && this.namer.home(w.galaxy)?.contents.thing(w.inner)?.at;
        this.move({ galaxy: w.galaxy, at: at ?? [0, 0, 0] });
      }
      try { for (const f of this.byProperty(asked.question, o)) { if (!f || 'note' in f) { yield f; continue; } const h = once(this.about(f.where, asked.question.book ? 'book' : 'property', f)); if (h) yield h; if (count >= max) return; } } finally { this.eye = was; }
      if (this.work.full) yield { note: 'Stopped: too much to look through. Ask for less, or nearer' }; else if (!count) yield { note: 'Nothing like that within reach' };
      return;
    }
    for (const h of this.byName(t, max)) { const g = h && once(h); if (g) yield g; else yield null; if (count >= max) return; }
    if (!count) yield { note: asked.question ? `Not understood: ${asked.rest}` : 'No such name here. A full name (star, sector, galaxy, region) is found from anywhere' };
  }
  private *byProperty(q: Question, o: AskOptions): Generator<Found | Told | null> {
    if (q.book) {
      const rows: { f: Found; v: number }[] = [];
      for (const n of this.book.all()) if (q.book === 'mark' ? n.mark : q.book === 'visit' ? n.visit !== undefined : n.name !== undefined) { const h = this.about(n.where); if (h) rows.push({ f: { where: n.where, distance: h.distance!, value: 0 }, v: q.book === 'visit' ? -n.visit! : h.distance! }); if (rows.length % 50 === 49) yield null; }
      for (const r of rows.sort((a, b) => a.v - b.v)) yield r.f;
      return;
    }
    const of = q.aim.of, least = of === 'thing' && ['small', 'faint', 'cold'].includes(q.order), lim = { reach: o.reach ?? q.range.distance?.[1] ?? (q.order === 'near' ? Infinity : least ? FAINT_FAR : FAR[of]), work: this.work, room: 1e6 };
    if (q.order !== 'near' && !(of === 'galaxy' && q.order === 'bright')) yield { note: `Looked at ${of === 'thing' && lim.reach >= FAR.thing ? 'this galaxy' : `all within ${farSaid(lim.reach)}`}` };
    if (of !== 'galaxy') { yield* walkThings(this.namer, this.eye, q, lim); return; }
    if (q.order === 'near') lim.reach = Math.min(lim.reach, 3e8);
    yield* walkGalaxies(this.namer, this.eye, q, lim);
  }
  private *byName(text: string, max: number): Generator<Hit | null> {
    const show = (e: Entry, how: Hit['how']) => e.where ? this.about(e.where, how) : this.real(e.real!, how), chained = text.includes(','), seen = new Set<string>();
    let n = 0;
    const first = function* (rows: Iterable<{ e: Entry; score: number }>, lo: number, hi: number): Generator<Hit | null> { for (const { e, score } of rows) if (score >= lo && score < hi) { const h = show(e, score < 2 ? 'name' : 'like'); if (h) { if (h.where) seen.add(whereKey(h.where)); n++; yield h; } if (n >= max) return; } };
    // what is held answers at once, whole matches first
    if (!chained) yield* first(this.match(text), 0, 0.5);
    const more = function* (this: Finder): Generator<Hit | null> { yield* first(function* (this: Finder) { for (const r of this.match(text)) if (!r.e.where || !seen.has(whereKey(r.e.where))) if (r.e.real === undefined || !reals.has(r.e.real)) { if (r.e.real !== undefined) reals.add(r.e.real); yield r; } }.call(this), 0, 9); }, reals = new Set<number>();
    for (const slip of [false, true]) {
      if (slip && n) break;
      for (const r of this.resolver.resolve(text, this.said(), slip)) {
        if (!r) { yield null; continue; }
        if ('region' in r) { n++; yield { title: this.namer.regionWord(r.region), kind: 'region', facts: [`${farSaid(REGION * 1e6)} wide`], how: r.slip ? 'like' : 'region', distance: 1e6 * Math.sqrt(mpcOf(this.eye.place).reduce((s, v, a) => s + ((r.region[a]! + 0.5) * REGION - v) ** 2, 0)) }; continue; }
        if (!seen.has(whereKey(r.where))) { const h = this.about(r.where, r.slip ? 'like' : 'name'); if (h) { seen.add(whereKey(r.where)); n++; yield h; } }
        if (n >= max) return;
      }
      if (slip || chained) continue;
      // then names that begin so, then names one or two letters away
      yield* more.call(this);
      if (n >= max) return;
      for (const stage of this.index()) { if (stage) { yield* more.call(this); if (n >= max) return; } else yield null; }
    }
  }
  /** Hits as they are found. Rests every 6 ms; stops when `signal` says so, at `max` hits, or after `time`. */
  async *ask(text: string, o: AskOptions = {}): AsyncGenerator<Hit | Told> {
    const start = performance.now(), max = o.max ?? 20, time = o.time ?? 30000;
    let last = start, n = 0;
    for (const h of this.walk(text, o)) {
      if (h) { yield h; if (!('note' in h) && ++n >= max) return; }
      const now = performance.now();
      if (now - last > 6) { await new Promise<void>(r => setTimeout(r, 0)); last = performance.now(); }
      if (o.signal?.aborted) return;
      if (now - start > time) { yield { note: 'Stopped: it took too long' }; return; }
    }
  }
}
export { SECTOR, SUN_PC };
