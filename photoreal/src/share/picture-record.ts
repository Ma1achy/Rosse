// Between a link's record and the record of cloud/picture-codes (src/picture-codes/record.ts, read at 1a6eee6b).
// The types are written out so that neither branch needs the other; when both are in, import theirs.
//
// A link does not use their packing: theirs is cut to the hidden mark's fixed sizes and takes 100 bytes or more for a view, ours 37.
import type { Vec3 } from '../universe/interface';
import { packInner, unpackInner, type Body } from '../names/pack';
import type { ObjectAddress } from './address';
import type { ShareRecord } from './record';

interface Path { level: number; cell: Vec3; path: number[] }
export interface PictureCore { world: number; seed: bigint; spot: { at: Path | null; cell: Vec3; offset: Vec3 }; direction: [number, number, number, number]; time: bigint }

/** Their path is one list of numbers. After the galaxy's own part come -1, the packed star, and its star, planet and moon numbers, -1 for none.
 *  A preset is level 0, cell (number, 0, 0), path [-1]. */
export function toPath(a: ObjectAddress): Path | null {
  if (!a.galaxy && a.entry === undefined) return null;
  if (a.as || a.body && (a.body.ring !== undefined || a.body.place !== undefined || a.body.point)) throw new RangeError('A picture holds no such address');
  const g: Path = a.galaxy ? { ...a.galaxy, path: [...a.galaxy.path] } : { level: 0, cell: [a.entry!, 0, 0], path: [-1] };
  if (!a.inner) return g;
  const n = packInner(a.inner), b = a.body;
  if (n >= 1n << 53n) throw new RangeError('The star is too far out for a picture');
  g.path.push(-1, Number(n), ...(b ? [b.star ?? -1, b.planet ?? -1, b.moon ?? -1] : []));
  if (g.path.length > 7) throw new RangeError('The path is too long for a picture');
  return g;
}
export function fromPath(p: Path | null): ObjectAddress {
  if (!p) return {};
  const preset = p.path[0] === -1, rest = preset ? p.path.slice(1) : p.path, cut = rest.indexOf(-1), own = cut < 0 ? rest : rest.slice(0, cut), a: ObjectAddress = preset ? { entry: p.cell[0] } : { galaxy: { level: p.level, cell: p.cell, path: own } };
  if (cut < 0) return a;
  a.inner = unpackInner(BigInt(rest[cut + 1]!));
  const [star, planet, moon] = rest.slice(cut + 2), b: Body = {};
  if (star !== undefined && star >= 0) b.star = star;
  if (planet !== undefined && planet >= 0) b.planet = planet;
  if (moon !== undefined && moon >= 0) b.moon = moon;
  if (Object.keys(b).length) a.body = b;
  return a;
}
export function toPicture(r: ShareRecord): PictureCore {
  if (!r.place || !r.turn) throw new RangeError('The place was left out');
  return { world: r.world, seed: BigInt(r.seed.hi >>> 0) << 32n | BigInt(r.seed.lo >>> 0), spot: { at: toPath(r.place.at), cell: r.place.cell ?? [0, 0, 0], offset: r.place.offset }, direction: r.turn, time: ((r.time?.seconds ?? 0n) << 32n) + BigInt(r.time?.parts ?? 0) };
}
/** `fov` across the shorter side, degrees: theirs is top to bottom, radians, so the caller turns it with the picture's shape. */
export function fromPicture(c: PictureCore, fov: number): ShareRecord {
  const at = fromPath(c.spot.at), parts = Number(c.time & 0xffffffffn);
  return { world: c.world, seed: { hi: Number(c.seed >> 32n), lo: Number(c.seed & 0xffffffffn) }, fov, place: { at, ...(c.spot.at ? {} : { cell: c.spot.cell }), offset: c.spot.offset }, turn: c.direction, time: { seconds: c.time >> 32n, ...(parts ? { parts } : {}) } };
}
