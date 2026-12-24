// The address of anything, packed into whole numbers and back. One file with no imports but
// types, so that other work which must store a place (codes in pictures, links) can use it as it is.
//
// A mixed-radix number: small fields first, and the one field without a limit (a lattice cell)
// last, where its length costs nothing. Cells are counted in shells round the origin, so what
// is near has a short number and there is no edge.
import type { Address, Vec3 } from '../universe/interface';

/** Things inside a galaxy, by family. The numbers are part of every catalogue number: add at the end, never renumber. */
export const FAMILIES = ['great star', 'blue giant', 'giant', 'white star', 'yellow-white star', 'sunlike star', 'red dwarf', 'brown dwarf', 'black hole', 'neutron star', 'white dwarf', 'open cluster', 'globular cluster', 'glowing nebula', 'planetary nebula', 'supernova remnant', 'dark nebula'] as const;
export type Family = typeof FAMILIES[number];
const FAMILY_ROOM = 24;
/** A thing in a galaxy: cell of its family's own lattice, counted from the galaxy's centre on the disc's axes, and its number there. */
export interface Inner { family: Family; cell: Vec3; index: number }
/** A body of a star system, or a place on one. `star`: 1 for the first; planet 0 is `b`. `point`: a square on the body's cube map. */
export interface Body { star?: number; planet?: number; moon?: number; ring?: number; place?: number; point?: { face: number; depth: number; x: number; y: number } }
/** Any object. `as`: the cluster of galaxies round a galaxy, or the black hole at its centre, which share its address. */
export interface Where { galaxy: Address; as?: 'cluster' | 'hole'; inner?: Inner; body?: Body }

export class Packer {
  private n = 0n; private m = 1n;
  put(v: number, radix: number) { if (!(Number.isInteger(v) && v >= 0 && v < radix)) throw new RangeError(`${v} is not under ${radix}`); this.n += BigInt(v) * this.m; this.m *= BigInt(radix); return this; }
  /** Any whole number, in pieces of `chunk` values: small ones cost least. */
  vary(v: number, chunk: number) { if (!Number.isSafeInteger(v) || v < 0) throw new RangeError(`${v} cannot be packed`); while (v >= chunk) { this.put(v % chunk + chunk, 2 * chunk); v = Math.floor(v / chunk) - 1; } return this.put(v, 2 * chunk); }
  top(v: bigint) { return this.n + v * this.m; }
}
export class Unpacker {
  constructor(private n: bigint) {}
  get(radix: number) { const r = BigInt(radix), v = Number(this.n % r); this.n /= r; return v; }
  vary(chunk: number) { let v = 0, m = 1; for (let i = 0; i < 40; i++) { const d = this.get(2 * chunk); v += (d % chunk + (i ? 1 : 0)) * m; if (d < chunk) { if (!Number.isSafeInteger(v)) break; return v; } m *= chunk; } throw new RangeError('Not a packed number'); }
  rest() { return this.n; }
}

const cube = (r: bigint) => r <= 0n ? 0n : (2n * r - 1n) ** 3n;
/** Cells of a cubic lattice in one row: the origin is 0, then shell by shell outwards. */
export function shellOf(c: readonly number[]): bigint {
  const [x, y, z] = c as Vec3, r = Math.max(Math.abs(x), Math.abs(y), Math.abs(z)), R = BigInt(r), w = 2n * R + 1n, u = w - 2n;
  if (!Number.isSafeInteger(r)) throw new RangeError('No such cell');
  if (!r) return 0n;
  const n = cube(R), side = (v: number) => v > 0 ? 1n : 0n;
  if (Math.abs(x) === r) return n + side(x) * w * w + BigInt(y + r) * w + BigInt(z + r);
  if (Math.abs(y) === r) return n + 2n * w * w + side(y) * u * w + BigInt(x + r - 1) * w + BigInt(z + r);
  return n + 2n * w * w + 2n * u * w + side(z) * u * u + BigInt(x + r - 1) * u + BigInt(y + r - 1);
}
export function cellOf(n: bigint): Vec3 {
  if (n < 0n || n > 1n << 156n) throw new RangeError('No such cell');
  if (!n) return [0, 0, 0];
  let R = BigInt(Math.max(1, Math.floor((Math.cbrt(Number(n)) + 1) / 2)));
  while (cube(R) > n) R--;
  while (cube(R + 1n) <= n) R++;
  const r = Number(R), w = 2n * R + 1n, u = w - 2n, end = (s: bigint) => s ? r : -r;
  let k = n - cube(R);
  if (k < 2n * w * w) return [end(k / (w * w)), Number(k / w % w) - r, Number(k % w) - r];
  k -= 2n * w * w;
  if (k < 2n * u * w) return [Number(k / w % u) - r + 1, end(k / (u * w)), Number(k % w) - r];
  k -= 2n * u * w;
  return [Number(k / u % u) - r + 1, Number(k % u) - r + 1, end(k / (u * u))];
}

/** A satellite's slot is 4096 (4096 + 64 k + j) + i in the census: when it fell in, how heavy, and which of those. */
const SLOT = 4096;
export function packGalaxy(a: Address): bigint {
  const [slot, ...sats] = a.path, p = new Packer().put(a.level - 6, 7).vary(slot!, 4).vary(sats.length, 2);
  for (const s of sats) { const lane = Math.floor(s / SLOT) - SLOT; if (lane < 0) throw new RangeError('Not a satellite'); p.put(lane % 64, 16).vary(Math.floor(lane / 64), 64).vary(s % SLOT, 2); }
  return p.top(shellOf(a.cell));
}
export function unpackGalaxy(n: bigint): Address {
  const u = new Unpacker(n), level = u.get(7) + 6, slot = u.vary(4), count = u.vary(2), path = [slot];
  if (count > 8) throw new RangeError('Not a galaxy');
  for (let i = 0; i < count; i++) { const j = u.get(16), k = u.vary(64), q = u.vary(2); if (k > 4096 || q >= SLOT) throw new RangeError('Not a galaxy'); path.push((SLOT + 64 * k + j) * SLOT + q); }
  return { level, cell: cellOf(u.rest()), path };
}
export function packInner(i: Inner): bigint { return new Packer().put(FAMILIES.indexOf(i.family), FAMILY_ROOM).vary(i.index, 8).top(shellOf(i.cell)); }
export function unpackInner(n: bigint): Inner {
  const u = new Unpacker(n), family = FAMILIES[u.get(FAMILY_ROOM)], index = u.vary(8);
  if (!family) throw new RangeError('No such family');
  return { family, index, cell: cellOf(u.rest()) };
}
export function packPoint(p: NonNullable<Body['point']>): bigint {
  const size = 2 ** p.depth;
  return new Packer().put(p.face, 6).put(p.depth, 32).put(p.x, size).top(BigInt(p.y));
}
export function unpackPoint(n: bigint): NonNullable<Body['point']> {
  const u = new Unpacker(n), face = u.get(6), depth = u.get(32), x = u.get(2 ** depth), y = Number(u.rest());
  if (y >= 2 ** depth) throw new RangeError('No such point');
  return { face, depth, x, y };
}

/** The same address as bytes, for files, links and pictures: seven bits a byte, low first, in the order below. */
export function toBytes(w: Where): Uint8Array {
  const b = w.body ?? {}, has = [w.inner, b.star, b.planet, b.moon, b.ring, b.place, b.point].reduce<number>((s, v, i) => s + (v === undefined ? 0 : 1 << i), 0);
  const list = [BigInt(has * 3 + (w.as === 'cluster' ? 1 : w.as === 'hole' ? 2 : 0)), packGalaxy(w.galaxy)], out: number[] = [];
  if (w.inner) list.push(packInner(w.inner));
  for (const v of [b.star, b.planet, b.moon, b.ring, b.place]) if (v !== undefined) list.push(BigInt(v));
  if (b.point) list.push(packPoint(b.point));
  for (let n of list) { while (n > 127n) { out.push(Number(n & 127n) | 128); n >>= 7n; } out.push(Number(n)); }
  return Uint8Array.from(out);
}
export function fromBytes(bytes: Uint8Array): Where {
  let o = 0;
  const next = () => { let n = 0n, s = 0n; for (;;) { const b = bytes[o++]; if (b === undefined || s > 350n) throw new RangeError('Cut short'); n |= BigInt(b & 127) << s; s += 7n; if (b < 128) return n; } };
  const small = () => { const n = next(); if (n > 0xffffffn) throw new RangeError('No such body'); return Number(n); };
  const head = small(), has = Math.floor(head / 3), w: Where = { galaxy: unpackGalaxy(next()) }, b: Body = {};
  if (has > 127) throw new RangeError('Not an address');
  if (head % 3) w.as = head % 3 === 1 ? 'cluster' : 'hole';
  if (has & 1) w.inner = unpackInner(next());
  (['star', 'planet', 'moon', 'ring', 'place'] as const).forEach((k, i) => { if (has >> (i + 1) & 1) b[k] = small(); });
  if (has >> 6 & 1) b.point = unpackPoint(next());
  if (Object.keys(b).length) w.body = b;
  if (o !== bytes.length) throw new RangeError('More than an address');
  return w;
}
/** One text for one object, for maps and sets. */
export const whereKey = (w: Where) => [w.as ?? '', w.galaxy.level, ...w.galaxy.cell, w.galaxy.path.join('.'), w.inner ? `${w.inner.family}:${w.inner.cell}:${w.inner.index}` : '', bodyText(w.body)].join('/');

/** Letters of planets: b to n. The letters after n start the other parts, so nothing can be read two ways. */
const PLANETS = 'bcdefghijklmn';
/** What follows a star's code: `s2` second star, `c` planet, `c2` its second moon, `cr` rings, `cp7` place, `cq...` point. */
export function bodyText(b?: Body): string {
  if (!b) return '';
  const p = b.planet;
  return (b.star === undefined ? '' : `s${b.star}`) + (p === undefined ? '' : p < 13 ? PLANETS[p]! : `x${p}`) + (b.moon === undefined ? '' : `${p !== undefined && p >= 13 ? 'm' : ''}${b.moon}`)
    + (b.ring === undefined ? '' : `r${b.ring || ''}`) + (b.place === undefined ? '' : `p${b.place}`) + (b.point ? `q${digits(packPoint(b.point))}` : '');
}
export function readBody(s: string): Body | null {
  const m = /^(?:s([1-9]\d?))?(?:([b-n])([1-9]\d{0,3})?|x([1-9]\d{0,2})(?:m([1-9]\d{0,3}))?)?(?:r(\d{0,2}))?(?:p([1-9]\d{0,5})|q([0-9a-z]{1,16}))?$/.exec(s);
  if (!s || !m) return null;
  const b: Body = {};
  if (m[1]) b.star = +m[1];
  if (m[2]) b.planet = PLANETS.indexOf(m[2]); else if (m[4]) b.planet = +m[4];
  if (m[3] ?? m[5]) b.moon = +(m[3] ?? m[5])!;
  if (m[6] !== undefined) b.ring = +m[6];
  if (m[7]) b.place = +m[7];
  try { if (m[8]) b.point = unpackPoint(number(m[8].toUpperCase())); } catch { return null; }
  return bodyText(b).toLowerCase() === s ? b : null;
}

/** 32 signs without I, L, O and U, which are misread or make words. */
export const SIGNS = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
export function digits(n: bigint): string { let s = ''; do { s = SIGNS[Number(n & 31n)]! + s; n >>= 5n; } while (n); return s; }
export function number(s: string): bigint { let n = 0n; for (const c of s) { const v = SIGNS.indexOf(c); if (v < 0) throw new RangeError(`No sign ${c}`); n = n << 5n | BigInt(v); } return n; }
