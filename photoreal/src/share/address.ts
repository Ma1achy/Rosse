// The one file that says how an object's address is packed. Another job (catalogue numbers, picture
// codes) may adopt it or replace it; nothing else in src/share knows the layout.
import type { Address, Vec3 } from '../universe/interface';
import { BitReader, BitWriter, need } from './bits';

/** Where an object hangs. Each part is reached through the one before it. */
export interface ObjectAddress {
  /** A galaxy found by the catalogue: lattice level and cell, then [slot, satellite, satellite of that]. */
  galaxy?: Address;
  /** Or an entry with a number of its own (presets, the Milky Way): see ENTRIES in tables.ts. */
  entry?: number;
  /** The star system's own number in its galaxy, below 2^53. */
  star?: number;
  /** Planet, moon, moon of that. */
  body?: number[];
}
export const MAX_LEVEL = 15, MAX_SATELLITES = 3, MAX_BODIES = 3;
/** Cells of a level reach 16 Gpc each way, farther than first light. */
const cellBits = (level: number) => level + 6;

export function writeAddress(w: BitWriter, a: ObjectAddress): void {
  if (a.galaxy && a.entry !== undefined) throw new RangeError('An address has a galaxy or an entry, not both');
  if (!a.galaxy && a.entry === undefined && (a.star !== undefined || a.body?.length)) throw new RangeError('A star needs its galaxy');
  if (a.star === undefined && a.body?.length) throw new RangeError('A body needs its star');
  w.uint(a.galaxy ? 1 : a.entry !== undefined ? 2 : 0, 2);
  if (a.galaxy) {
    const { level, cell, path } = a.galaxy;
    if (!path.length || path.length > 1 + MAX_SATELLITES) throw new RangeError('Path too long');
    w.uint(level, 4);
    for (const c of cell) w.int(c, cellBits(level));
    w.vary(path[0]!, 2).uint(path.length - 1, 2);
    for (const p of path.slice(1)) w.vary(p);
  } else if (a.entry !== undefined) w.vary(a.entry);
  else return;
  w.bit(a.star !== undefined);
  if (a.star === undefined) return;
  if (!Number.isSafeInteger(a.star)) throw new RangeError('Star number out of range');
  w.vary(a.star, 7);
  const body = a.body ?? [];
  if (body.length > MAX_BODIES) throw new RangeError('Too many bodies');
  w.uint(body.length, 2);
  for (const b of body) w.vary(b);
}

export function readAddress(r: BitReader): ObjectAddress {
  const kind = r.uint(2), a: ObjectAddress = {};
  need(kind < 3, 'unknown kind of address');
  if (kind === 0) return a;
  if (kind === 1) {
    const level = r.uint(4), cell = [0, 0, 0].map(() => r.int(cellBits(level))) as Vec3, path = [r.vary(2, 0xffff)];
    for (let n = r.uint(2); n > 0; n--) path.push(r.vary(4, 0xffff));
    a.galaxy = { level, cell, path };
  } else a.entry = r.vary(4, 0xffff);
  if (r.bit()) {
    a.star = r.vary(7);
    const n = r.uint(2);
    if (n) a.body = Array.from({ length: n }, () => r.vary(4, 0xffff));
  }
  return a;
}
export const sameGalaxy = (a: ObjectAddress, b: ObjectAddress) => (a.galaxy || a.entry !== undefined) && JSON.stringify([a.galaxy, a.entry]) === JSON.stringify([b.galaxy, b.entry]);
export type FrameName = 'universe' | 'galaxy' | 'system' | 'body';
/** The frame an address names, whose unit its offsets are in. */
export const frameOf = (a: ObjectAddress): FrameName => a.body?.length ? 'body' : a.star !== undefined ? 'system' : a.galaxy || a.entry !== undefined ? 'galaxy' : 'universe';
