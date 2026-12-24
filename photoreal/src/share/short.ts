// The short code: an object and a rounded view of it, to be read aloud, typed or printed.
//
// 32 letters without I, L, O and U, capitals or small alike. Each word of at most 26 letters gets five check
// letters of a Reed-Solomon code, so any five wrong letters in a word are noticed; nothing is ever guessed
// or mended. Longer addresses are dealt out to two words in turn, each with its own checks.
import type { Name } from '../universe/interface';
import { frameOf, readAddress, writeAddress, type ObjectAddress } from './address';
import { BitReader, BitWriter, Damaged, need } from './bits';
import { HOME_SEED, type Opened, WORLD } from './record';
import { GF32, checks, isWhole } from './rs';

export const LETTERS32 = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
const CHECKS = 5, WORD = 26;
export const SHORT_FOVS = [60, 30, 90, 10] as const;
export type ShortView =
  /** Looking at the middle of the object from `radii` of its radii, over this place on it (degrees, its own axes). */
  | { kind: 'round'; radii: number; lat: number; lon: number }
  /** Standing on a body: place (about a kilometre on an Earth), height (km), and where one looks. */
  | { kind: 'ground'; lat: number; lon: number; height: number; heading: number; pitch: number };
export interface ShortPlace { world: number; seed: Name; at: ObjectAddress; view: ShortView; fov: number; /** Hours of the universe's clock from its zero. */ hours: number }

const wrap = (x: number, n: number) => ((Math.round(x) % n) + n) % n;
const lat = (v: number, bits: number) => Math.round((Math.max(-90, Math.min(90, v)) + 90) / 180 * (2 ** bits - 1));
const unlat = (r: BitReader, bits: number) => r.uint(bits) / (2 ** bits - 1) * 180 - 90;
const lon = (v: number, bits: number) => wrap(v / 360 * 2 ** bits, 2 ** bits);
const unlon = (r: BitReader, bits: number) => { const d = r.uint(bits) / 2 ** bits * 360; return d >= 180 ? d - 360 : d; };
/** Distances in steps of a quarter of a doubling, from 1.05 radii; heights from 1 m in steps of a third of a doubling. */
const steps = (v: number, from: number, per: number, top: number) => Math.max(0, Math.min(top, Math.round(per * Math.log2(v / from))));

export function shortBits(p: ShortPlace): { data: Uint8Array; bits: number } {
  const w = new BitWriter().vary(p.world, 3), home = p.seed.hi === HOME_SEED.hi && p.seed.lo === HOME_SEED.lo;
  w.bit(!home);
  if (!home) { const s = (BigInt(p.seed.hi >>> 0) << 32n) | BigInt(p.seed.lo >>> 0), n = Math.max(1, Math.ceil(s.toString(2).length / 8)); w.uint(n - 1, 3).uint(s, 8 * n); }
  if (frameOf(p.at) === 'universe') throw new RangeError('A short code needs an object');
  writeAddress(w, p.at);
  w.uint(SHORT_FOVS.reduce((b, f, i) => Math.abs(Math.log(f / p.fov)) < Math.abs(Math.log(SHORT_FOVS[b]! / p.fov)) ? i : b, 0), 2);
  const h = Math.round(p.hours);
  w.bit(h !== 0);
  if (h) w.bit(h < 0).vary(Math.abs(h), 6);
  const v = p.view;
  w.bit(v.kind === 'ground');
  if (v.kind === 'round') w.uint(steps(v.radii, 1.05, 4, 63), 6).uint(lat(v.lat, 5), 5).uint(lon(v.lon, 6), 6);
  else w.uint(lat(v.lat, 14), 14).uint(lon(v.lon, 15), 15).uint(steps(v.height * 1e3, 1, 3, 63), 6).uint(lon(v.heading, 5), 5).uint(lat(v.pitch, 4), 4);
  return { data: w.bytes(), bits: w.bits };
}
export function readShortBits(data: Uint8Array): Opened & { short: ShortPlace } {
  const r = new BitReader(data), world = r.vary(3, 0xffffff);
  let seed: Name = { ...HOME_SEED };
  if (r.bit()) { const n = r.uint(3) + 1, s = r.big(8 * n); need(n === 1 || s >> BigInt(8 * n - 8) > 0n, 'seed not in its shortest form'); seed = { hi: Number(s >> 32n), lo: Number(s & 0xffffffffn) }; need(s !== 1n, 'seed not in its shortest form'); }
  const at = readAddress(r);
  need(frameOf(at) !== 'universe', 'no object');
  const fov = SHORT_FOVS[r.uint(2)]!;
  let hours = 0;
  if (r.bit()) { const neg = r.bit(); hours = r.vary(6, 1e13); need(hours > 0, 'time not in its shortest form'); if (neg) hours = -hours; }
  const view: ShortView = r.bit()
    ? { kind: 'ground', lat: unlat(r, 14), lon: unlon(r, 15), height: 2 ** (r.uint(6) / 3) / 1e3, heading: unlon(r, 5), pitch: unlat(r, 4) }
    : { kind: 'round', radii: 1.05 * 2 ** (r.uint(6) / 4), lat: unlat(r, 5), lon: unlon(r, 6) };
  while (r.left) need(!r.bit(), 'more data than expected');
  const short = { world, seed, at, view, fov, hours };
  return { short, record: { world, seed, fov, place: { at, offset: [0, 0, 0] }, turn: [0, 0, 0, 1], time: { seconds: BigInt(hours) * 3600n } },
    notes: world === WORLD ? [] : [{ key: 'other-world', say: 'Made in another version of the universe: the place may have changed.' }] };
}

/** Bare letters, no marks between. */
export function shortCode(p: ShortPlace): string {
  const { data, bits } = shortBits(p), n = Math.ceil(bits / 5), sym = new Uint8Array(n);
  for (let i = 0; i < 5 * n; i++) if ((data[i >> 3] ?? 0) >> (7 - (i & 7)) & 1) sym[Math.floor(i / 5)]! |= 16 >> (i % 5);
  if (n > 2 * WORD) throw new RangeError('The address is too long for a short code');
  const words = n > WORD ? 2 : 1, out: number[] = [];
  const parts = Array.from({ length: words }, (_, k) => { const own = sym.filter((_, i) => i % words === k); return [...own, ...checks(GF32, own, CHECKS)]; });
  for (let i = 0; i < parts[0]!.length; i++) for (const p of parts) if (i < p.length) out.push(p[i]!);
  return out.map(v => LETTERS32[v]).join('');
}
/** Groups of four for print and speech. */
export const spaced = (code: string) => code.match(/.{1,4}/g)!.join('-');

export function readShortCode(text: string): ReturnType<typeof readShortBits> {
  const s = text.toUpperCase().replace(/[-\s]/g, '').replace(/O/g, '0').replace(/[IL]/g, '1');
  need(s.length > CHECKS && s.length <= 2 * (WORD + CHECKS), 'wrong length');
  const sym = [...s].map(c => LETTERS32.indexOf(c));
  need(sym.every(v => v >= 0), 'wrong letter');
  const words = s.length > WORD + CHECKS ? 2 : 1, own: number[] = [];
  const parts = Array.from({ length: words }, (_, k) => sym.filter((_, i) => i % words === k));
  for (const p of parts) need(isWhole(GF32, p, CHECKS), 'the check does not match');
  for (let i = 0; i < sym.length; i++) { const p = parts[i % words]!, j = Math.floor(i / words); if (j < p.length - CHECKS) own.push(p[j]!); }
  const data = new Uint8Array(Math.ceil(own.length * 5 / 8));
  own.forEach((v, i) => { for (let b = 0; b < 5; b++) if (v & (16 >> b)) data[(5 * i + b) >> 3]! |= 128 >> ((5 * i + b) & 7); });
  const got = readShortBits(data);
  need(shortCode(got.short) === s, 'not in its proper form');       // one place, one code: throws out most of what chance lets through
  return got;
}
export { Damaged };
