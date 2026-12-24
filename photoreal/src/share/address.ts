// How a link names an object: the packing of src/names/pack.ts, which is taken unchanged from
// cloud/names-and-search, in bits instead of bytes, with room for presets, which have no lattice address.
import { packGalaxy, packInner, packPoint, unpackGalaxy, unpackInner, unpackPoint, type Body, type Inner, type Where } from '../names/pack';
import type { Address } from '../universe/interface';
import { BitReader, BitWriter, need } from './bits';

/** Where an object hangs. Each part is reached through the one before it. */
export interface ObjectAddress {
  /** A galaxy found by the catalogue. */ galaxy?: Address;
  /** Or an entry with a number of its own (presets, the Milky Way): see ENTRIES in tables.ts. */ entry?: number;
  /** The cluster of galaxies round it, or the black hole at its centre. */ as?: 'cluster' | 'hole';
  /** A star or nebula in it. */ inner?: Inner;
  /** Planet, moon, ring or place of that star. */ body?: Body;
}
/** A whole number after its length in bits. */
const putBig = (w: BitWriter, n: bigint) => { const bits = n ? n.toString(2).length : 0; if (bits > 160) throw new RangeError('Address out of range'); w.vary(bits, 5); for (let i = bits - 1; i >= 0; i--) w.bit(((n >> BigInt(i)) & 1n) === 1n); };
const getBig = (r: BitReader) => { const bits = r.vary(5, 160), n = r.big(bits); need(!bits || n >> BigInt(bits - 1) === 1n, 'address not in its shortest form'); return n; };
/** The packed forms are asked to come out the same again, so one object has one spelling and nonsense is refused. */
function whole<T>(n: bigint, open: (n: bigint) => T, pack: (t: T) => bigint): T {
  let t: T | undefined;
  try { t = open(n); if (pack(t) !== n) t = undefined; } catch (e) { if (!(e instanceof RangeError || e instanceof SyntaxError)) throw e; }
  need(t !== undefined, 'no such address');
  return t!;
}
const SMALL = ['star', 'planet', 'moon', 'ring', 'place'] as const;

export function writeAddress(w: BitWriter, a: ObjectAddress): void {
  if (a.galaxy && a.entry !== undefined) throw new RangeError('An address has a galaxy or an entry, not both');
  const open = !a.galaxy && a.entry === undefined;
  if (open && (a.inner || a.as) || !a.inner && a.body || a.inner && a.as) throw new RangeError('Part of the address is missing');
  w.uint(open ? 0 : a.galaxy ? 1 : 2, 2);
  if (open) return;
  if (a.galaxy) putBig(w, packGalaxy(a.galaxy)); else w.vary(a.entry!);
  w.uint(a.inner ? 1 : a.as === 'cluster' ? 2 : a.as === 'hole' ? 3 : 0, 2);
  if (!a.inner) return;
  putBig(w, packInner(a.inner));
  const b = a.body ?? {}, point = b.point !== undefined;
  w.bit(!!a.body);
  if (!a.body) return;
  for (const k of SMALL) { w.bit(b[k] !== undefined); if (b[k] !== undefined) w.vary(b[k]); }
  w.bit(point);
  if (b.point) putBig(w, packPoint(b.point));
}
export function readAddress(r: BitReader): ObjectAddress {
  const kind = r.uint(2), a: ObjectAddress = {};
  need(kind < 3, 'unknown kind of address');
  if (!kind) return a;
  if (kind === 1) a.galaxy = whole(getBig(r), unpackGalaxy, packGalaxy); else a.entry = r.vary(4, 0xffff);
  const more = r.uint(2);
  if (more > 1) a.as = more === 2 ? 'cluster' : 'hole';
  if (more !== 1) return a;
  a.inner = whole(getBig(r), unpackInner, packInner);
  if (!r.bit()) return a;
  const b: Body = {};
  for (const k of SMALL) if (r.bit()) b[k] = r.vary(4, 0xffffff);
  if (r.bit()) b.point = whole(getBig(r), unpackPoint, packPoint);
  need(Object.keys(b).length > 0, 'an empty body');
  a.body = b;
  return a;
}
/** For the names and the search of cloud/names-and-search; null for presets and open space. */
export const toWhere = ({ galaxy, as, inner, body }: ObjectAddress): Where | null => galaxy ? { galaxy, ...(as && { as }), ...(inner && { inner }), ...(body && { body }) } : null;
const has = (a: ObjectAddress) => a.galaxy !== undefined || a.entry !== undefined;
export const sameGalaxy = (a: ObjectAddress, b: ObjectAddress) => has(a) && a.entry === b.entry && (a.galaxy === b.galaxy || !!a.galaxy && !!b.galaxy && packGalaxy(a.galaxy) === packGalaxy(b.galaxy));
export type FrameName = 'universe' | 'galaxy' | 'system' | 'body';
/** The frame an address names, whose unit its offsets are in. */
export const frameOf = (a: ObjectAddress): FrameName => a.body && (a.body.planet !== undefined || a.body.moon !== undefined || a.body.star !== undefined) ? 'body' : a.inner ? 'system' : has(a) ? 'galaxy' : 'universe';
/** One text for one object, whatever order its fields were written in. */
export const addressKey = ({ galaxy: g, entry, as, inner: i, body: b }: ObjectAddress) => JSON.stringify([g && [g.level, g.cell, g.path], entry, as, i && [i.family, i.cell, i.index], b && [...SMALL.map(k => b[k]), b.point && [b.point.face, b.point.depth, b.point.x, b.point.y]]]);
