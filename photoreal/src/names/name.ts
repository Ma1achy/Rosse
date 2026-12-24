// Nice names, and back. Every name is a function of the universe's seed and the address.
//
// The words of a galaxy, its sectors and its stars are whole numbers written in sounds
// (sounds.ts), and the numbers are the address in parts. So a full name is an address on an
// envelope: `Tolvane, Sarreth 41, Velmar, Orsuthe` is the star Tolvane in ward 41 of the
// sector Sarreth of the galaxy Velmar in the region Orsuthe, and is found from anywhere with no
// list and no search. A shorter one is read from where one is.
import type { Galaxy } from '../photometric/census/galaxy';
import { child, uniform, type Name } from '../photometric/census/chance';
import type { Address, Vec3 } from '../universe/interface';
import { TILE } from '../universe/interface';
import { ETA_NOW } from '../universe/cosmology';
import type { Sky } from '../universe/catalogue';
import { Contents, isStar, LAWS, type Thing } from '../contents/stars';
import { landmarks, systemOf, type Imagined, type Landmark, type System, type World } from '../contents/systems';
import { cellOf, shellOf, type Family, type Inner, type Where } from './pack';
import { Lexicon, mix, shuffle, TONGUES } from './sounds';
import { CLUSTER, MOON, NEBULA, NEBULA_HOW, RINGED, SIDES, THEMES, WORLD } from './words';
import { why } from './refuse';

/** Side of a region (Mpc), a sector and a ward (pc). */
export const REGION = 256, SECTOR = 256, WARD = 64;
export interface Named {
  /** As one would say it. */ name: string;
  /** With all it lies in, outermost last. */ full: string;
  /** What its own people call it. */ own?: string;
}
const floor = (c: readonly number[], n: number) => c.map(v => Math.floor(v / n)) as Vec3;
const wrap = (v: number, n: number) => ((v % n) + n) % n;
const zig = (v: number) => v < 0 ? -2 * v - 1 : 2 * v, zag = (v: number) => v & 1 ? -(v + 1) / 2 : v / 2;
/** Two whole numbers as one, and back. */
const pair = (a: number, b: number) => (a + b) * (a + b + 1) / 2 + b;
const unpair = (n: number): [number, number] => { let w = Math.floor((Math.sqrt(8 * n + 1) - 1) / 2); while (w * (w + 1) / 2 > n) w--; while ((w + 1) * (w + 2) / 2 <= n) w++; const b = n - w * (w + 1) / 2; return [w - b, b]; };
/** Squares of a plane in one row, from the middle outwards. */
const ringOf = (x: number, y: number) => { const r = Math.max(Math.abs(x), Math.abs(y)); if (!r) return 0; const n = (2 * r - 1) ** 2, w = 2 * r; return y === -r && x < r ? n + x + r : x === r && y < r ? n + w + y + r : y === r && x > -r ? n + 2 * w + r - x : n + 3 * w + r - y; };
const squareOf = (n: number): [number, number] => { if (!n) return [0, 0]; let r = Math.ceil((Math.sqrt(n + 1) - 1) / 2); while ((2 * r - 1) ** 2 > n) r--; while ((2 * r + 1) ** 2 <= n) r++; const k = n - (2 * r - 1) ** 2, w = 2 * r, s = Math.floor(k / w), t = k % w; return s === 0 ? [t - r, -r] : s === 1 ? [r, t - r] : s === 2 ? [r - t, r] : [-r, r - t]; };
/** Sectors of a disc: those near its plane have the short numbers. */
const sectorNumber = (c: Vec3) => { const q = ringOf(c[0], c[1]), z = zig(c[2]); const m = q * 6 + z; return z < 6 ? 8 * Math.floor(m / 7) + m % 7 : 8 * pair(q, z - 6) + 7; };
const sectorCell = (n: number): Vec3 => { const k = n % 8, m = Math.floor(n / 8) * 7 + k, [q, z] = k === 7 ? unpair(Math.floor(n / 8)).map((v, i) => i ? v + 6 : v) as [number, number] : [Math.floor(m / 6), m % 6]; return [...squareOf(q), zag(z)]; };

/** Which stars have a word in which part of space, brightest first. idx: how many of one cell. */
interface Block { family: Family; idx: number }
const IN_SECTOR: Block[][] = [[{ family: 'blue giant', idx: 16 }], [{ family: 'giant', idx: 24 }, { family: 'white star', idx: 24 }]];
const IN_WARD: Block[][] = [[{ family: 'yellow-white star', idx: 8 }, { family: 'sunlike star', idx: 8 }, { family: 'black hole', idx: 8 }], [{ family: 'white dwarf', idx: 8 }, { family: 'neutron star', idx: 8 }, { family: 'red dwarf', idx: 24 }, { family: 'brown dwarf', idx: 8 }]];
const inSector = (f: Family) => IN_SECTOR.some(b => b.some(q => q.family === f));
/** Its own number in a cube of space: first members of all cells, then second ones, block after block. */
function serial(blocks: Block[][], side: number, i: Inner): number | null {
  let base = 0;
  for (const b of blocks) {
    let wide = 0, at = -1, room = 0;
    for (const q of b) { const n = side / LAWS[q.family].cell; if (q.family === i.family) { at = wide + (wrap(i.cell[0], n) * n + wrap(i.cell[1], n)) * n + wrap(i.cell[2], n); if (i.index >= q.idx) return null; } wide += n ** 3; room = Math.max(room, q.idx); }
    if (at >= 0) return base + i.index * wide + at;
    base += wide * room;
  }
  return null;
}
function unserial(blocks: Block[][], side: number, corner: Vec3, v: number): Inner | null {
  for (const b of blocks) {
    const wide = b.reduce((s, q) => s + (side / LAWS[q.family].cell) ** 3, 0), room = Math.max(...b.map(q => q.idx));
    if (v >= wide * room) { v -= wide * room; continue; }
    const index = Math.floor(v / wide);
    let at = v % wide;
    for (const q of b) { const n = side / LAWS[q.family].cell; if (at >= n ** 3) { at -= n ** 3; continue; } return index < q.idx ? { family: q.family, index, cell: [corner[0] * n + Math.floor(at / n / n), corner[1] * n + Math.floor(at / n) % n, corner[2] * n + at % n] } : null; }
  }
  return null;
}

/** One galaxy with its words. */
export class Home {
  readonly contents: Contents; readonly key: number; readonly lex: Lexicon;
  private readonly sectors: Lexicon; private readonly greats: Lexicon; private readonly globes: Lexicon;
  constructor(readonly at: Address, readonly record: Galaxy, tongue: number, readonly imagined: Imagined) {
    this.contents = new Contents(record); this.key = mix(record.name.hi, record.name.lo);
    this.lex = new Lexicon(TONGUES[tongue]!, this.key); this.sectors = this.lex.as(mix(this.key, 1)); this.greats = this.lex.as(mix(this.key, 2)); this.globes = this.lex.as(mix(this.key, 3));
  }
  sectorWord(c: Vec3) { return this.sectors.word(sectorNumber(c)); }
  sectorOf(word: string): Vec3 | null { const n = this.sectors.index(word); return n === null ? null : sectorCell(n); }
  private local(sector: Vec3, ward = -1) { return this.lex.as(mix(this.key, 4 + ward, ...sector)); }
  /** The part of space that names a star. */
  placeOf(i: Inner): { sector: Vec3; ward: number } {
    const c = LAWS[i.family].cell, sector = floor(i.cell, SECTOR / c), w = floor(i.cell, WARD / c).map(v => wrap(v, SECTOR / WARD));
    return { sector, ward: isStar(i.family) && !inSector(i.family) ? (w[0]! * 4 + w[1]!) * 4 + w[2]! + 1 : 0 };
  }
  /** Word of a star, or null if it has only its number. */
  starWord(i: Inner): string | null {
    if (i.family === 'great star') { const z = zig(i.cell[2]); return i.index < 4 && z < 8 ? this.greats.word((ringOf(i.cell[0], i.cell[1]) * 8 + z) * 4 + i.index) : null; }
    if (i.family === 'globular cluster') return i.index < 4 ? this.globes.word(Number(shellOf(i.cell)) * 4 + i.index) : null;
    const { sector, ward } = this.placeOf(i), n = ward ? serial(IN_WARD, WARD, i) : serial(IN_SECTOR, SECTOR, i);
    return n === null ? null : this.local(sector, ward).word(n);
  }
  /** The star of a word: in a sector or ward, or among those whose words count in the whole galaxy. */
  starOf(word: string, where?: { sector: Vec3; ward: number }): Inner | null {
    let i: Inner | null = null;
    if (!where) { const n = this.greats.index(word); if (n !== null) { const m = Math.floor(n / 4), [x, y] = squareOf(Math.floor(m / 8)); i = { family: 'great star', cell: [x, y, zag(m % 8)], index: n % 4 }; } }
    else { const { sector, ward } = where, n = this.local(sector, ward).index(word); if (n !== null) i = ward ? unserial(IN_WARD, WARD, wardCorner(sector, ward), n) : unserial(IN_SECTOR, SECTOR, sector, n); }
    return i && this.contents.count(i.family, i.cell) > i.index ? i : null;
  }
  globeOf(word: string): Inner | null { const n = this.globes.index(word); if (n === null) return null; const i: Inner = { family: 'globular cluster', cell: cellOf(BigInt(Math.floor(n / 4))), index: n % 4 }; return this.contents.count(i.family, i.cell) > i.index ? i : null; }

  private plain = new Map<string, Map<string, Inner>>();
  /** Nebulae and open clusters of a sector by plain name: no two alike. */
  sights(sector: Vec3): Map<string, Inner> {
    const k = sector.join(), old = this.plain.get(k);
    if (old) return old;
    const out = new Map<string, Inner>(), all: Thing[] = [];
    for (const f of ['glowing nebula', 'supernova remnant', 'planetary nebula', 'dark nebula', 'open cluster'] as const) if (this.contents.count(f, sector) < 40) all.push(...this.contents.cell(f, sector));
    all.sort((a, b) => b.light - a.light || b.mass - a.mass);
    for (const t of all) {
      const u = (l: number) => uniform(t.name, l), from = <T>(l: readonly T[], lane: number) => l[Math.floor(u(lane) * l.length)]!, cluster = t.inner.family === 'open cluster';
      for (let q = 0; q < 24; q++) {
        const noun = cluster ? from(CLUSTER, 400 + q) : from(NEBULA[t.shape!]!, 400 + q), H = NEBULA_HOW, how = q < 2 && u(470) < 0.6 ? '' : from([...cluster ? [] : t.size > 25 ? H.large : t.size < 0.4 ? H.small : [], ...t.inner.family === 'supernova remnant' ? H.old : [], ...t.inner.family === 'glowing nebula' ? H.cool : t.inner.family === 'planetary nebula' ? H.hot : [], ...H.any], 430 + q);
        const name = `${how ? how + ' ' : ''}${noun}${cluster ? '' : ' Nebula'}`;
        if (!out.has(name)) { out.set(name, t.inner); break; }
      }
    }
    if (this.plain.size > 3000) this.plain.clear();
    this.plain.set(k, out);
    return out;
  }
  system(t: Thing): System { return systemOf(t, this.imagined); }
  /** Names of the worlds of a star, in order, and of each one's moons. */
  worldNames(t: Thing, s: System): { name: string; moons: string[] }[] {
    const u = (l: number) => uniform(t.name, l), used = new Set<string>(), lex = this.lex.as(mix(t.name.hi, t.name.lo)), short = lex.steps[0]!;
    // words of one star are kin: they begin alike, or end alike
    const kin = u(480), lead = (lex.word(0) ?? 'An').toLowerCase(), like = kin < 0.4 ? (w: string) => w[0]!.toLowerCase() === lead[0] : kin < 0.75 ? (w: string) => w.endsWith(lead.slice(-1)) && w.length === lead.length : () => true;
    let n = 1;
    const word = () => { for (let q = 0; q < 160; q++) { const w = lex.word(n++ % short); if (w && !used.has(w) && (q > 120 || like(w))) { used.add(w); return w; } } return `World ${n}`; };
    const pick = (l: readonly string[], c: Name) => { for (let q = 0; q < 12; q++) { const w = l[Math.floor(uniform(c, 490 + q) * l.length)]!; if (!used.has(w)) { used.add(w); return w; } } return word(); };
    const plain = u(481) < 0.35, small = plain ? MOON : THEMES[Object.keys(THEMES)[Math.floor(u(482) * Object.keys(THEMES).length)]!]!, tale = u(483) < 0.3;
    return s.worlds.map(w => {
      const name = plain ? pick(w.rings && uniform(w.name, 488) < 0.6 ? RINGED : WORLD[w.kind], w.name) : word();
      return { name, moons: w.moons.map(m => plain || tale ? pick(small, m.name) : word()) };
    });
  }
  /** Names of landmarks, all from one theme; where people live, in their own words. */
  landmarkNames(w: World): { name: string; own?: string; mark: Landmark }[] {
    const keys = Object.keys(THEMES), list = THEMES[keys[Math.floor(uniform(w.name, 500) * keys.length)]!]!, order = list.map((_, i) => i).sort((a, b) => mix(w.name.lo, a) - mix(w.name.lo, b)), own = w.people ? this.people(w) : null;
    return landmarks(w).map((mark, i) => {
      const side = i < list.length ? '' : `${SIDES[mix(w.name.hi, i) % SIDES.length]!} `, t = `${side}${list[order[i % list.length]!]!}`, k = mark.kind;
      const name = k === 'peak' ? `Mount ${t}` : k === 'sea' ? (mix(w.name.lo, i) & 1 ? `Sea of ${t}` : `${t} Sea`) : k === 'range' ? `${t} Hills` : k === 'fire mountain' ? `${t} Fell` : k === 'ice field' ? `${t} Ice` : k === 'island' ? `${t} Island` : `${t} ${k[0]!.toUpperCase()}${k.slice(1)}`;
      return { name, mark, own: own?.word(20 + i) ?? undefined };
    });
  }
  /** The language of a world's people: another tongue than the maps', cut by their own key. */
  people(w: World) { const k = mix(w.name.hi, w.name.lo, 77); return new Lexicon(TONGUES[k % TONGUES.length]!, k, 0.62); }
}
export const wardCorner = (s: Vec3, ward: number): Vec3 => [s[0] * 4 + ((ward - 1) >> 4), s[1] * 4 + ((ward - 1) >> 2 & 3), s[2] * 4 + ((ward - 1) & 3)];

/** Two peoples named the galaxies of a region: even numbers have words of the one, odd ones of the other. A word both could make is the first one's. */
class Speech {
  constructor(readonly tongue: number, private readonly a: Lexicon, private readonly b: Lexicon) {}
  private readonly his = (w: string) => this.a.reads(w);
  word(n: number) { return n & 1 ? this.b.word((n - 1) / 2, this.his) : this.a.word(n / 2); }
  index(w: string) { const n = this.a.index(w); if (n !== null) return 2 * n; const m = this.b.index(w, this.his); return m === null ? null : 2 * m + 1; }
  as(order: number) { return new Speech(this.tongue, this.a.as(order), this.b.as(order)); }
}
/** Names for a whole universe. */
export class Namer {
  private homes = new Map<string, Home>(); private regions: Lexicon[]; private seen = new Map<string, Speech>();
  constructor(readonly sky: Sky, readonly seed = 1, readonly imagined: Imagined = {}) { this.regions = TONGUES.map((t, i) => new Lexicon(t, mix(seed, 11, i), 1, 4, [16, 12, 14, 24])); }

  // --- regions -------------------------------------------------------------------
  /** Regions in one row, dealt out to the tongues block by block, so that each tongue has few words to make and they stay short. */
  private tongueOf(r: Vec3) { const n = Number(shellOf(r)), T = TONGUES.length; return shuffle(n % T, T, mix(this.seed, 12, Math.floor(n / T))); }
  private regionAt(t: number, i: number): Vec3 { const T = TONGUES.length; return cellOf(BigInt(i * T + shuffle(t, T, mix(this.seed, 12, i), true))); }
  /** Two tongues can make one word: the first of them keeps it. */
  private readonly keep = TONGUES.map((_, t) => (w: string) => { for (let q = 0; q < t; q++) if (this.regions[q]!.reads(w)) return true; return false; });
  /** Word of a region: no other region has it. */
  regionWord(r: Vec3): string | null {
    const t = this.tongueOf(r), n = Number(shellOf(r));
    return n > 1e9 ? null : this.regions[t]!.word(Math.floor(n / TONGUES.length), this.keep[t]);
  }
  regionOf(word: string): Vec3 | null { for (let t = 0; t < TONGUES.length; t++) { const n = this.regions[t]!.index(word, this.keep[t]); if (n !== null) return this.regionAt(t, n); } return null; }
  private regionLex(r: Vec3) {
    const k = r.join(); let v = this.seen.get(k);
    if (!v) {
      if (this.seen.size > 500) this.seen.clear();
      const T = TONGUES.length, a = this.tongueOf(r), b = (a + 1 + mix(this.seed, 16, ...r) % (T - 1)) % T;
      this.seen.set(k, v = new Speech(a, new Lexicon(TONGUES[a]!, mix(this.seed, 13, ...r)), new Lexicon(TONGUES[b]!, mix(this.seed, 17, ...r))));
    }
    return v;
  }

  // --- galaxies ------------------------------------------------------------------
  /** Tiles of a region in one row: levels 6 and 7 (one tile), 8, 9, 10, then the small haloes of 11. Dwarfs of level 12 have only a number. */
  private tileOf(at: Address): { region: Vec3; tile: Vec3; serial: number; small: boolean } {
    const tile = floor(at.cell, TILE), n = 2 ** Math.max(0, at.level - 7), region = at.level === 6 ? tile.map(v => 2 * v) as Vec3 : floor(tile, n), q = tile.map(v => wrap(v, n)), i = at.level < 7 ? 0 : (q[0]! * n + q[1]!) * n + q[2]!;
    return { region, tile, small: at.level > 10, serial: at.level === 6 ? 0 : i + [1, 2, 10, 74, 0][at.level - 7]! };
  }
  /** Word and region of a galaxy; for one that fell into another, its own word first and then its host's. */
  galaxyWords(at: Address): { words: (string | null)[]; region: Vec3 } | null {
    const { region, tile, serial, small } = this.tileOf(at), t = this.sky.hosts(at.level, tile);
    let rank = -1;
    for (let i = 0; i < t.count; i++) if (t.slot[i] === at.path[0] && at.cell.every((c, a) => t.lattice[3 * i + a] === c)) { rank = i; break; }
    if (rank < 0) return null;
    if (at.level > 11) return { words: at.path.map(() => null), region };
    const lex = this.regionLex(region), n = small ? 4 * (rank * 4096 + serial) + 3 : (m => 4 * Math.floor(m / 3) + m % 3)(rank * 586 + serial), words = [lex.word(n)];
    let key = mix(this.seed, 14, at.level, ...at.cell, at.path[0]!);
    for (const s of at.path.slice(1)) { words.unshift(lex.as(key).word(satNumber(s))); key = mix(key, s % 4294967296, Math.floor(s / 4294967296)); }
    return { words, region };
  }
  /** The galaxy of a word in a region, if there is one. Makes one tile of haloes at most. */
  galaxyOf(word: string, region: Vec3, make = true): Address | null {
    const n = this.regionLex(region).index(word);
    if (n === null) return null;
    const small = n % 4 === 3, m = small ? Math.floor(n / 4) : Math.floor(n / 4) * 3 + n % 4, wide = small ? 4096 : 586, rank = Math.floor(m / wide);
    let s = m % wide, level: number;
    if (small) level = 11; else { level = s === 0 ? 6 : s < 2 ? 7 : s < 10 ? 8 : s < 74 ? 9 : 10; s -= [0, 1, 2, 10, 74][level - 6]!; }
    if (rank > 2000) return null;
    const w = 2 ** Math.max(0, level - 7);
    if (level === 6 && region.some(v => v & 1)) return null;
    const tile = level === 6 ? region.map(v => v / 2) as Vec3 : [region[0] * w + Math.floor(s / w / w), region[1] * w + Math.floor(s / w) % w, region[2] * w + s % w] as Vec3;
    if (!make && !this.sky.holds(level, tile)) return null;
    const t = this.sky.hosts(level, tile);
    return rank < t.count ? { level, cell: [t.lattice[3 * rank]!, t.lattice[3 * rank + 1]!, t.lattice[3 * rank + 2]!], path: [t.slot[rank]!] } : null;
  }
  /** One that fell into a galaxy, by its word there. */
  satelliteOf(word: string, host: Address): Address | null {
    const { region } = this.tileOf(host);
    let key = mix(this.seed, 14, host.level, ...host.cell, host.path[0]!);
    for (const s of host.path.slice(1)) key = mix(key, s % 4294967296, Math.floor(s / 4294967296));
    const n = this.regionLex(region).as(key).index(word);
    if (n === null) return null;
    const at = { ...host, path: [...host.path, satSlot(n)] };
    try { this.sky.recordNow(at, ETA_NOW); return at; } catch { return null; }
  }
  /** Galaxy ready to be asked; null if there is none. The last few are kept. */
  home(at: Address): Home | null {
    const k = `${at.level}/${at.cell}/${at.path}`, old = this.homes.get(k);
    if (old) return old;
    let g: Galaxy;
    try { g = this.sky.recordNow(at, ETA_NOW).galaxy; } catch { return null; }
    // half of all galaxies speak like their region, the rest have a tongue of their own
    const h = mix(g.name.hi, g.name.lo, 15), tongue = h & 1 ? this.tongueOf(this.tileOf(at).region) : (h >>> 1) % TONGUES.length, made = new Home(at, g, tongue, this.imagined);
    if (this.homes.size > 40) this.homes.delete(this.homes.keys().next().value!);
    this.homes.set(k, made);
    return made;
  }

  // --- any object ------------------------------------------------------------------
  /** Name of anything, or null where it has only its number. Null too if there is nothing there. */
  name(w: Where): Named | null {
    const g = this.galaxyWords(w.galaxy);
    if (!g) return null;
    const outer = [...g.words, this.regionWord(g.region)], chain = (own: string | null, ...mid: (string | null)[]): Named | null => own ? { name: own, full: [own, ...mid, ...outer].map(v => v ?? '?').join(', ') } : null;
    if (!w.inner) {
      if (!g.words[0]) return null;
      const name = w.as === 'cluster' ? `${g.words[0]} Cluster` : w.as === 'hole' ? `Heart of ${g.words[0]}` : g.words[0];
      return { name, full: [name, ...outer.slice(1)].map(v => v ?? '?').join(', ') };
    }
    const home = this.home(w.galaxy);
    if (!home) return null;
    const { sector, ward } = home.placeOf(w.inner), f = w.inner.family;
    if (f === 'globular cluster') { const n = home.starWord(w.inner); return chain(n && `Old ${n}`); }
    if (!isStar(f)) { const c = sector; for (const [n, i] of home.sights(c)) if (i.family === f && i.index === w.inner.index) return chain(n, home.sectorWord(c)); return null; }
    const t = home.contents.thing(w.inner);
    if (!t) return null;
    const star = home.starWord(w.inner), mid = f === 'great star' ? [] : [`${home.sectorWord(sector) ?? '?'}${ward ? ` ${ward}` : ''}`], b = w.body;
    if (!b || (b.planet === undefined && b.place === undefined && !b.point)) {
      const n = chain(star, ...mid);
      if (!n) return null;
      if (b?.star && b.star > 1) { const tail = ` ${'ABC'[b.star - 1] ?? b.star}`; return home.system(t).suns.length >= b.star ? { name: n.name + tail, full: n.full.replace(star!, star + tail) } : null; }
      return this.owned(n, home, t, -1);
    }
    if (b.planet === undefined) return null;
    const s = home.system(t), world = s.worlds[b.planet], names = world && home.worldNames(t, s)[b.planet];
    if (!world || !names) return null;
    const body = b.moon ? world.moons[b.moon - 1] : world;
    if (!body) return null;
    if (b.ring !== undefined) return world.rings && !b.moon ? chain(`Rings of ${names.name}`, star, ...mid) : null;
    const up = b.moon ? [names.name, star] : [star], own = b.moon ? names.moons[b.moon - 1]! : names.name;
    if (b.place) { const l = home.landmarkNames(body)[b.place - 1]; const n = l ? chain(l.name, own, ...up, ...mid) : null; if (n && l!.own) n.own = l!.own; return n; }
    if (b.point) { const n = chain(own, ...up, ...mid)!; return { name: `A place on ${own}`, full: `A place on ${n.full}` }; }
    return this.owned(chain(own, ...up, ...mid)!, home, t, b.planet, b.moon);
  }
  /** Adds what its own people call it. */
  private owned(n: Named, home: Home, t: Thing, planet: number, moon?: number): Named {
    if (!this.imagined.people) return n;
    const s = home.system(t), i = s.worlds.findIndex((w, q) => w.people && (planet < 0 || q === planet));
    const w = i < 0 ? undefined : home.people(s.worlds[i]!).word(planet < 0 ? 0 : moon ? 1 + moon : 1);
    return w ? { ...n, own: w } : n;
  }
}
/** A satellite's slot as a small number: its rung, mass bin and place there (pack.ts). */
const satNumber = (s: number) => { const lane = Math.floor(s / 4096) - 4096; return (s % 4096) * 1024 + (lane >> 6) * 16 + (lane & 63); };
const satSlot = (n: number) => { const q = Math.floor(n / 1024), m = n % 1024; return (4096 + 64 * (m >> 4) + (m & 15)) * 4096 + q; };
export { child, why };
