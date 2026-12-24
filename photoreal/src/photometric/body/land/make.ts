/**
 * Pages of ground made from their coarser page (body/make.wgsl): what each page's maker is told, and the state of the first pages, which
 * the rules of the whole world give (relief.ts, and later the geology). A page is a pure function of its name, the land and its coarser page.
 */
import * as exact from './exact';
import { CELLS, direction, nodeAt, texelM } from './cube';
import { REACH, density, exposure, gather, lifetime, lostCraterSlope, production, secondaries, transition, wear, type Crater } from './craters';
import { NOISE_G2, clamp, noise, shown, smooth } from './noise';
import { DRY, FIELDS, M, drawn, macro, sheet, wind, world, type Land, type World } from './relief';
import type { V3 } from '../light';

/** Nodes across a state, and those before the page's first. */
export const ACROSS = CELLS + 8, MARGIN = 4, UNIT = 65536;
/** The finest level the rules of the whole world make from nothing: texels of some 300 m or more. Wider craters have shapes of their own. */
export const wholeLevel = (radiusM: number) => Math.max(2, Math.floor(exact.log2(texelM(radiusM, 0) / 300)));

type Triple = [number, number, number];
export interface Band { cell: Triple; seed: number; rest: Triple; inv: number; rms: number; weight: number; ridge: number; pad: number }
export interface Octave { cell: Triple; seed: number; rest: Triple; size: number; cells: Triple; number: number; d: number; mean: number; slope: number; life: number; fade: number; pad0: number; pad1: number; pad2: number }
export interface MakeJob {
  at: Triple; radius: number; axis: number; way: number; u: number; v: number; step: number; texel: number; quarter: [number, number]; node: [number, number]; parent: number; slot: number;
  ridges: number; octaves: number; wet: [number, number]; scale: number; wear: number; least: number; seed: number; ridge_rest: number; fine_rest: number; above: number; pad1: number; name: [number, number, number, number]; wind: Triple; pad2: number;
  waves: number; folds: number; wide: number; pad4: number; band: Band[]; octave: Octave[]; craters_rest: number[][]; lie: number[][]; cause: number[][];
  /** Craters the card cannot list by itself: words of make.wgsl's craters, CRATER each. Not part of the card's record. */
  thrown: Uint32Array<ArrayBuffer>;
}
const f = Math.fround;
/** Share of a wave as long as a coarse texel that cubic weights lose, falling with the square of its length: set so that the rms slope agrees with the full rules at the levels that have fine relief only. */
const SMOOTHED = 1.1;
const none: Band = { cell: [0, 0, 0], seed: 0, rest: [0, 0, 0], inv: 0, rms: 0, weight: 0, ridge: 0, pad: 0 };
/** The ladders of relief.ts sheet(): wavelength of the widest, its step, rms of the widest, falling as l^0.8, narrowest; seed and offsets of the octaves. */
const LADDERS = [
  { l0: 48000, by: 0.49, rms: 700, least: 40, seed: 100, seeds: 57, off: [0.7, 0.3, 0] as const, ridge: 1, lost: 0.45 },
  { l0: 40, by: 0.5, rms: 0.5, least: 0.01, seed: 130, seeds: 131, off: [0.37, 0.71, 0.13] as const, ridge: 0, lost: 1 },
];
const split = (x: number): [number, number] => { const w = Math.floor(x); return [w, f(x - w)]; };

/** What all pages of a level share, worked out once. */
interface Rules {
  texel: number; waves: { l: number; seed: number; off: Triple; inv: number; rms: number; weight: number; ridge: number }[];
  octaves: { D: number; S: number; reach: number; seed: number; number: number; mean: number; slope: number; life: number; fade: number }[];
  rests: [number, number]; craters: number[][]; above: number; wide: number; ridges: number;
}
const ruled = new WeakMap<World, Rules[]>();
function rulesOf(w: World, level: number): Rules {
  const all = ruled.get(w) ?? ruled.set(w, []).get(w)!;
  if (all[level]) return all[level]!;
  const R = w.radiusM, texel = texelM(R, level), waves: Rules['waves'] = [], octaves: Rules['octaves'] = [], rests: [number, number] = [0, 0], oldest = exposure(w.oldestGyr);
  LADDERS.forEach((q, kind) => {
    for (let o = 0, l = q.l0, a = q.rms; l >= q.least; o++, l *= q.by, a *= exact.pow(2, -0.8)) {
      const now = shown(l, texel), one = { l, seed: w.seed + q.seed + o * q.seeds, off: q.off.map(x => x * o) as Triple, inv: f(1 / l), rms: f(a), ridge: q.ridge };
      rests[kind]! += (1 - now * now) * NOISE_G2 * exact.sq(a / l) * q.lost;
      // A crest is as sharp as a fortieth of its wave: on finer texels it is smooth, and inherited.
      if (q.ridge) { if (now > 0 && texel > q.least / 80) waves.push({ ...one, weight: f(now) }); continue; }
      // What the coarser page showed of this wave, less what reading between its nodes takes from it.
      const weight = now - shown(l, 2 * texel) * (1 - SMOOTHED * exact.sq(2 * texel / l));
      if (weight >= 0.02) waves.push({ ...one, weight: f(weight) });
    }
  });
  for (let m = 17; exact.two(m) > texel; m--) {
    const D = exact.two(m), mean0 = density(D, oldest, w.law);
    if (D < w.law.dmin || D > R || mean0 <= 0) continue;
    const S = Math.min(6 * D, R / 2), long = lifetime(D * 1.35, w.law);
    octaves.push({ D, S, reach: 53 * texel + REACH * D + S / 2, seed: w.seed + 901 + (m + 1) * 7919, number: m + 1, mean: f(mean0 * S * S), slope: f(exact.log2(production(D / 1000, w.law.mars) / production(2 * D / 1000, w.law.mars))), life: f(Math.min(oldest, long)), fade: f(Math.min(0.7 * 8.38e-4, 0.06 * long)) });
  }
  const rest = Array.from({ length: 256 }, (_, k) => f(k ? lostCraterSlope(texel, 1e-6 * exact.pow(2, 21 * k / 255), w.law) : 0));
  return all[level] = { texel, waves, octaves, rests, craters: Array.from({ length: 64 }, (_, k) => rest.slice(4 * k, 4 * k + 4)), above: f(above(w, texel)), wide: waves.filter(b => b.ridge && b.l > 80 * texel).length, ridges: waves.filter(b => b.ridge).length };
}

export function makeJob(w: World, face: number, level: number, i: number, j: number, parent: number, slot: number): MakeJob {
  const r = rulesOf(w, level), { texel } = r, R = w.radiusM, axis = face >> 1, u = nodeAt(level, CELLS * i + 32), v = nodeAt(level, CELLS * j + 32), at = direction(face, u, v), B = at.map(x => x * R) as V3;
  const band = r.waves.map(({ l, seed, off, inv, rms, weight, ridge }): Band => { const p = B.map((x, k) => split(x / l + off[k]!)); return { cell: p.map(x => x[0]) as Triple, rest: p.map(x => x[1]) as Triple, seed, inv, rms, weight, ridge, pad: 0 }; });
  // As craters.ts gather() lays them out, so the same craters are where they were.
  const octave = r.octaves.map(({ D, S, reach, seed, number, mean, slope, life, fade }): Octave => { const first = B.map(x => Math.floor((x - reach) / S)) as Triple;
    return { cell: first, seed, rest: B.map((x, k) => f(x / S - first[k]!)) as Triple, size: S, cells: B.map((x, k) => Math.floor((x + reach) / S) - first[k]! + 1) as Triple, number, d: D, mean, slope, life, fade, pad0: 0, pad1: 0, pad2: 0 }; });
  if (band.length > 16 || octave.length > 16) throw Error(`a page of level ${level} has ${band.length} bands and ${octave.length} octaves`);
  const octaves = octave.length;
  while (band.length < 16) band.push(none);
  while (octave.length < 16) octave.push({ cell: [0, 0, 0], seed: 0, rest: [0, 0, 0], size: 0, cells: [0, 0, 0], number: 0, d: 0, mean: 0, slope: 0, life: 0, fade: 1, pad0: 0, pad1: 0, pad2: 0 });
  return { at: at.map(f) as Triple, radius: f(R), axis, way: face & 1 ? -1 : 1, u: f(u), v: f(v), step: f(1 / (CELLS / 2 * exact.two(level))), texel: f(texel), quarter: [i & 1, j & 1], node: [CELLS * i, CELLS * j], parent, slot,
    ridges: r.ridges, octaves, wet: w.law.wet!.map(f) as [number, number], scale: f(18000 / transition(w.law)), wear: f(wear(1, 1000, w.law)), least: w.law.dmin, seed: w.seed, ridge_rest: f(r.rests[0]), fine_rest: f(r.rests[1]), above: r.above, pad1: 0, name: [0, i, j, 0],
    wind: wind(at, w.seed).map(f) as Triple, pad2: 0, waves: r.waves.length - r.ridges, folds: 64 * texel, wide: r.wide, pad4: 0, band, octave, craters_rest: r.craters,
    ...causes(w, face, level, i, j), thrown: thrown(w, B, face, level, i, j, texel) };
}
const FEW = new Float64Array(FIELDS), told = new WeakMap<World, Map<string, readonly [number, number, number]>>();
/** What the country gives at every eighth node, worked out at the page's corners, its sides' middles and its own, and read between: neighbours share theirs. */
function causes(w: World, face: number, level: number, i: number, j: number): Pick<MakeJob, 'lie' | 'cause'> {
  const known = told.get(w) ?? told.set(w, new Map()).get(w)!;
  if (known.size > 20000) known.clear();
  const nine = Array.from({ length: 9 }, (_, k) => {
    // By its place at the coarsest level that has it: brothers and finer pages ask for the same.
    let l = level, a = 2 * i + k % 3, b = 2 * j + Math.floor(k / 3);
    while (l > 0 && a % 2 === 0 && b % 2 === 0) { a /= 2; b /= 2; l--; }
    const key = `${face}/${l}/${a}/${b}`, old = known.get(key);
    if (old) return old;
    const d = direction(face, nodeAt(l, 32 * a), nodeAt(l, 32 * b));
    macro(w, d, FEW, 0);
    const made = [beds(d, w.seed), FEW[M.relief]!, FEW[M.age]!] as const;
    known.set(key, made);
    return made;
  });
  const read = (n: 0 | 1 | 2, k: number) => { const x = (k % 9) / 4, y = Math.floor(k / 9) / 4, a = Math.min(1, Math.floor(x)), b = Math.min(1, Math.floor(y)), p = x - a, q = y - b, at = (s: number, t: number) => nine[(b + t) * 3 + a + s]![n]; return f((at(0, 0) * (1 - p) + at(1, 0) * p) * (1 - q) + (at(0, 1) * (1 - p) + at(1, 1) * p) * q); };
  return { lie: Array.from({ length: 81 }, (_, k) => [read(0, k), 0, 0, 0]), cause: Array.from({ length: 81 }, (_, k) => [read(1, k), read(2, k), 0, 0]) };
}
/** Craters dug by what a wide one threw out (craters.ts secondaries), those that reach a page: each from its coarser page's, down from level 6. */
const reached = new WeakMap<World, Map<string, Crater[]>>(), CRATER = 12;
const reaches = (s: Crater, c: V3, page: number) => exact.hypot(s.c[0] - c[0], s.c[1] - c[1], s.c[2] - c[2]) < page + REACH * s.R;
function thrownNear(w: World, face: number, level: number, i: number, j: number): Crater[] {
  const all = reached.get(w) ?? reached.set(w, new Map()).get(w)!, key = `${face}/${level}/${i}/${j}`, old = all.get(key);
  if (old) return old;
  const R = w.radiusM, page = 53 * texelM(R, level), c = direction(face, nodeAt(level, CELLS * i + 32), nodeAt(level, CELLS * j + 32)).map(x => x * R) as V3;
  let out: Crater[] = [];
  if (level > 6) out = thrownNear(w, face, level - 1, i >> 1, j >> 1).filter(s => reaches(s, c, page));
  else {
    // They lie 2 to 6 radii out.
    const wide = w.basins.filter(k => exact.hypot(k.c[0] - c[0], k.c[1] - c[1], k.c[2] - c[2]) < 6.5 * k.R + page);
    gather(c, page, R, exposure(w.oldestGyr), w.law, w.seed + 901, 8192, wide, 6.5);
    for (const k of wide) secondaries(k, w.law, R, c, page, w.law.dmin, out);
  }
  if (all.size > 8192) all.clear();
  all.set(key, out);
  return out;
}
function thrown(w: World, B: V3, face: number, level: number, i: number, j: number, texel: number): Uint32Array<ArrayBuffer> {
  const list = thrownNear(w, face, level, i, j);
  if (!list.length) return new Uint32Array(0);
  const data = new ArrayBuffer(4 * CRATER * 256), u32 = new Uint32Array(data), f32 = new Float32Array(data), page = 52 * texel;
  let n = 0;
  for (const s of list) {
    const x = s.c[0] - B[0], y = s.c[1] - B[1], z = s.c[2] - B[2], away = exact.hypot(x, y, z), D = 2 * s.R;
    if (D <= texel || n === 256) continue;
    const folded = D < 4e4 * texel && (D < 64 * texel && away < page + REACH * s.R || Math.abs(away - s.R) < page + 0.12 * s.R);
    if (!folded && away > page + 1.6 * s.R) continue;
    f32.set([x, y, z, s.R, s.n1, s.depth, s.rim, s.left, s.fill, s.complex, 0, folded ? s.fresh : -1], CRATER * n);
    u32[CRATER * n++ + 10] = s.id;
  }
  return u32.slice(0, CRATER * n);
}
/**
 * The most that pages finer than this can put on top of its ground, m: every wave at its highest (this noise stays under 3.5) on the roughest
 * ground there is, and the rims of the widest craters not drawn yet, each on the last.
 */
export function above(w: World, texel: number): number {
  let sum = 0;
  for (const q of LADDERS) for (let l = q.l0, a = q.rms; l >= q.least; l *= q.by, a *= exact.pow(2, -0.8)) sum += (1 - shown(l, texel) * (1 - SMOOTHED * Math.min(exact.sq(texel / l), 0.25))) * a * (q.ridge ? 0.7 : 1.35 * 3.5);
  for (let D = 4 * texel; D >= w.law.dmin; D /= 2) sum += 0.045 * D;
  return sum;
}
/** How far a dry world's beds are folded up or down, m. */
const beds = (d: V3, seed: number) => 420 * noise(d[0] * 14, d[1] * 14, d[2] * 14, seed + 41) + 90 * noise(d[0] * 90, d[1] * 90, d[2] * 90, seed + 42);

const byte = (x: number) => Math.round(255 * clamp(x, 0, 1));
/** The state of a page that the rules of the whole world make: four words a node (make.wgsl state_at). */
export function firstState(w: World, face: number, level: number, i: number, j: number): Uint32Array<ArrayBuffer> {
  const R = w.radiusM, texel = texelM(R, level), s = sheet(w, face, level, CELLS * i - MARGIN, CELLS * j - MARGIN, ACROSS, ACROSS), out = new Uint32Array(4 * ACROSS * ACROSS), seed = w.seed;
  for (let k = 0; k < ACROSS * ACROSS; k++) {
    const d = direction(face, nodeAt(level, CELLS * i - MARGIN + k % ACROSS), nodeAt(level, CELLS * j - MARGIN + Math.floor(k / ACROSS))), n = (q: number, z: number) => noise(d[0] * q, d[1] * q, d[2] * q, seed + z), o = k * FIELDS, h = s.h[k]!;
    // As relief.ts matter() has them, less what the slope of the finer ground decides.
    const low = s.m[o + M.low]!, rift = s.m[o + M.rift]!, local = clamp((h - s.m[o]!) / 1200, -1, 1), blows = wind(d, seed), p = d.map(x => x * R) as V3;
    const laid = 0.5 * smooth(0.02, 0.35, rift) + 0.25 * smooth(0.5, 1.5, n(5, 43)) + 0.3 * low;
    const still = 0.75 * n(1.7, 47) + 0.45 * n(4.1, 48) + 0.45 + 0.8 * smooth(2500, 6000, h) - 0.3 * low + 0.5 * drawn(p, blows, 700e3, 0.55, texel, seed + 50, 300) + 0.6 * local, calm = still - 1.1 * exact.tanh(still / 0.4) * s.wake[k]!;
    const much = 0.1 * exact.exp(-1.9 * calm) + 0.5 * s.m[o + M.sand]! * rift + 0.6 * s.held[k]!, fresh = 0.75 * s.fresh[k]!;
    const veil = 1 + 0.22 * n(5.3, 49) + 0.12 * n(26, 73) - 0.25 * local, broken = Math.max(0.5 * s.rubble[k]!, fresh < 0.3 ? fresh / 0.6 : 0.5 + (fresh - 0.3) / 0.9), iron = 0.55 + 0.4 * n(3.3, 51) + 0.2 * n(21, 52);
    out[4 * k] = Math.round(h * UNIT) >>> 0;
    out[4 * k + 1] = Math.max(1, byte(s.m[o + M.relief]!)) | byte(exact.log2(Math.max(s.age[k]!, 1e-6) / 1e-6) / 21) << 8 | DRY.indexOf('sandstone') << 24;
    out[4 * k + 2] = (byte(laid) | byte(much / (1 + much)) << 8 | 255 << 16 | DRY.indexOf('dark sand') << 24) >>> 0;
    out[4 * k + 3] = (byte(veil / 1.5) | byte(broken) << 8 | byte(iron) << 16) >>> 0;
  }
  return out;
}
/** For the gradients of make.wgsl: as noise.ts has them. */
export const gradients = () => new Float32Array(Array.from({ length: 256 }, (_, i) => { const z = 1 - (2 * i + 1) / 256, a = i * 2.399963229728653, r = Math.sqrt(1 - z * z); return [r * exact.cos(a), r * exact.sin(a), z]; }).flat());

// ---- the job as the card reads it: make.wgsl Job, laid out by WGSL's rules

interface List { of: Kind; n: number }
type Kind = 'f' | 'i' | 'u' | List | { fields: readonly (readonly [string, Kind])[] };
const v = (of: Kind, n: number): Kind => ({ of, n });
const BAND: Kind = { fields: [['cell', v('i', 3)], ['seed', 'i'], ['rest', v('f', 3)], ['inv', 'f'], ['rms', 'f'], ['weight', 'f'], ['ridge', 'u'], ['pad', 'u']] };
const OCTAVE: Kind = { fields: [['cell', v('i', 3)], ['seed', 'i'], ['rest', v('f', 3)], ['size', 'f'], ['cells', v('u', 3)], ['number', 'i'], ['d', 'f'], ['mean', 'f'], ['slope', 'f'], ['life', 'f'], ['fade', 'f'], ['pad0', 'u'], ['pad1', 'u'], ['pad2', 'u']] };
/** Words of each field, and how many of them; arrays of more than four are arrays, others vectors. */
const JOB = { fields: [['at', v('f', 3)], ['radius', 'f'], ['axis', 'u'], ['way', 'f'], ['u', 'f'], ['v', 'f'], ['step', 'f'], ['texel', 'f'], ['quarter', v('i', 2)], ['node', v('i', 2)], ['parent', 'u'], ['slot', 'u'], ['ridges', 'u'], ['octaves', 'u'],
  ['wet', v('f', 2)], ['scale', 'f'], ['wear', 'f'], ['least', 'f'], ['seed', 'i'], ['ridge_rest', 'f'], ['fine_rest', 'f'], ['above', 'f'], ['pad1', 'f'], ['name', v('u', 4)], ['wind', v('f', 3)], ['pad2', 'f'],
  ['waves', 'u'], ['folds', 'f'], ['wide', 'u'], ['pad4', 'u'], ['band', { of: BAND, n: 16 }], ['octave', { of: OCTAVE, n: 16 }], ['craters_rest', { of: v('f', 4), n: 64 }], ['lie', { of: v('f', 4), n: 81 }], ['cause', { of: v('f', 4), n: 81 }]] as [string, Kind][] } satisfies Kind;
const up = (x: number, a: number) => Math.ceil(x / a) * a;
const isList = (k: Kind): k is List => typeof k === 'object' && 'of' in k, isVector = (k: List) => typeof k.of === 'string' && k.n <= 4;
const align = (k: Kind): number => typeof k === 'string' ? 1 : isList(k) ? isVector(k) ? k.n === 2 ? 2 : 4 : align(k.of) : Math.max(...k.fields.map(q => align(q[1])));
const words = (k: Kind): number => typeof k === 'string' ? 1 : isList(k) ? isVector(k) ? k.n : k.n * up(words(k.of), align(k.of)) : up(k.fields.reduce((a, q) => up(a, align(q[1])) + words(q[1]), 0), align(k));
export const JOB_WORDS = words(JOB);
const views = (at: ArrayBuffer) => ({ f: new Float32Array(at), i: new Int32Array(at), u: new Uint32Array(at) });
function lay(k: Kind, value: unknown, to: ReturnType<typeof views>, o: number): void {
  if (typeof k === 'string') to[k][o] = value as number;
  else if (isList(k)) { const step = isVector(k) ? 1 : up(words(k.of), align(k.of)); (value as unknown[]).forEach((x, n) => lay(k.of, x, to, o + n * step)); }
  else for (const [name, f] of k.fields) { o = up(o, align(f)); lay(f, (value as Record<string, unknown>)[name], to, o); o += words(f); }
}
export function writeJob(job: MakeJob, to: ArrayBuffer, n: number): void { lay(JOB, job, views(to), n * JOB_WORDS); }

const worlds = new WeakMap<Land, World>();
/** The rules of a sphere's land, kept with it. */
export const worldOf = (land: Land, radiusM: number): World => worlds.get(land) ?? worlds.set(land, world(land, radiusM)).get(land)!;
