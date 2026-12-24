/**
 * What a picture carries, and its bits. Three layers: `core` (world, seed, place, direction, time), `view` (lens, light, exposure,
 * look, settings) and `edits` (journey, then changes to objects). Lists are cut at whole entries when they do not fit, and say so.
 * Everything read here comes from a stranger: every number has a range, every list a longest length, and what is left over must be zero.
 */
import { BadRecord, BitReader, BitWriter, crc } from './bits.ts';
import { ROOM } from './tile.ts';
import { coreCheck, type Layers } from './words.ts';
import { EDITS, SETTINGS, type Kind } from './registry.ts';

export type Vec3 = [number, number, number];
export const FORMAT = 1;
/** Lattice cell of a galaxy's halo, then its slot, satellites, star and body (src/universe/interface.ts). */
export interface Address { level: number; cell: Vec3; path: number[] }
export interface Spot {
  /** The thing whose frame the place is given in; null: the universe itself. */
  at: Address | null;
  /** Whole cells of the universe frame; zeros in every other frame. */
  cell: Vec3;
  /** In the frame's own unit. */
  offset: Vec3;
}
export type Value = number | boolean;
export interface Change { at: Address; hide?: boolean; set: Record<string, Value> }
export interface Journey { law: 'burn' | 'warp' | 'path'; start: bigint; from: Address; to: Address; /** m/s^2 */ push: number }
export interface View {
  /** Size of the whole picture as taken. */ width: number; height: number;
  /** Angle of view from top to bottom, radians. */ fov: number;
  /** Stops. */ exposure: number;
  /** Wavelengths of the red, green and blue channel, micrometres. */ waves: Vec3;
  /** Numbers in the engine's lists of looks and cameras; those lists only ever grow. */ look: number; device: number;
  /** Metres above the ground under the camera, where there is one. */ height0?: number;
  /** Light delay: none, seen from the camera, or seen from home. */ delay: 'none' | 'camera' | 'home';
  /** Clock on board, seconds. */ aboard?: number;
  settings: Record<string, Value>;
}
export interface PictureRecord {
  /** Version of the rules that make the world, 0 to 1023. */ world: number;
  seed: bigint;
  spot: Spot;
  /** Unit quaternion x, y, z, w in the axes of the spot's frame. */ direction: [number, number, number, number];
  /** Moment of src/universe/clock.ts. */ time: bigint;
  /** Distance to the nearest thing in view, in the frame's unit: sets how finely the place is written. */ near: number;
  view: View; journey?: Journey; edits: Change[];
}
/** What came out of a picture. */
export interface ReadRecord {
  world: number; seed: bigint; spot: Spot; direction: [number, number, number, number]; time: bigint;
  /** Angle of view to about 1 %, there even when `view` is lost. */ roughFov: number;
  /** The place was too long for the mark and is given more coarsely than a quarter of a pixel. */ coarse: boolean;
  view: View | null; journey: Journey | null; edits: Change[];
  /** Entries the marker had to leave out, or null when that layer was lost. */ left: { settings: number | null; edits: number | null };
}

const LIMIT = 2 ** 53, len = (v: bigint) => v === 0n ? 0 : v.toString(2).length;
const zig = (v: bigint) => v < 0n ? -v * 2n - 1n : v * 2n, zag = (v: bigint) => v & 1n ? -(v + 1n >> 1n) : v >> 1n;
function putVar(w: BitWriter, v: bigint, size: number) { const n = len(v); w.put(n, size).put(v, n); }
function getVar(r: BitReader, size: number, most: number): bigint {
  const n = r.get(size); if (n > most) throw new BadRecord('A number is too long');
  const v = r.big(n); if (len(v) !== n) throw new BadRecord('A number is not in its shortest form');
  return v;
}
function putThree(w: BitWriter, v: readonly number[], size: number) {
  const z = v.map(x => zig(BigInt(x))), n = Math.max(...z.map(len)); w.put(n, size); for (const x of z) w.put(x, n);
}
function getThree(r: BitReader, size: number, most: number): Vec3 {
  const n = r.get(size); if (n > most) throw new BadRecord('A place is too far');
  return [0, 1, 2].map(() => Number(zag(r.big(n)))) as Vec3;
}
const finite = (x: number, what: string) => { if (!Number.isFinite(x)) throw new RangeError(`${what} is not a number`); return x; };
/** A positive number on an even scale of its logarithm. */
const putLog = (w: BitWriter, x: number, lo: number, hi: number, n: number) => {
  const t = Math.log(Math.min(hi, Math.max(lo, finite(x, 'A value'))) / lo) / Math.log(hi / lo); w.put(Math.round(t * (2 ** n - 1)), n);
};
const getLog = (r: BitReader, lo: number, hi: number, n: number) => lo * Math.exp(r.get(n) / (2 ** n - 1) * Math.log(hi / lo));
const FOV = [1e-9, Math.PI] as const;

function putAddress(w: BitWriter, a: Address) {
  if (!Number.isInteger(a.level) || a.level < 0 || a.level > 15 || a.path.length > 7) throw new RangeError('Not an address');
  w.put(a.level, 4); putThree(w, a.cell, 5); w.put(a.path.length, 3);
  // Names in a path may be -1 (no satellite).
  for (const p of a.path) { if (!Number.isInteger(p) || p < -1 || p >= LIMIT) throw new RangeError('Not an address'); putVar(w, BigInt(p + 1), 6); }
}
function getAddress(r: BitReader): Address {
  const level = r.get(4), cell = getThree(r, 5, 24), n = r.get(3);
  return { level, cell, path: Array.from({ length: n }, () => Number(getVar(r, 6, 53)) - 1) };
}
function putTime(w: BitWriter, t: bigint) {
  if (t >= 1n << 95n || t < -(1n << 95n)) throw new RangeError('Not a moment');
  let a = t < 0n ? -t : t, z = 0; while (a && !(a & 1n)) { a >>= 1n; z++; }
  w.put(t < 0n ? 1 : 0, 1).put(z, 7); putVar(w, a, 7);
}
function getTime(r: BitReader): bigint {
  const minus = r.flag(), z = r.get(7), a = getVar(r, 7, 96), t = a << BigInt(z);
  if (len(t) > 96 || a && !(a & 1n) || !a && (z || minus)) throw new BadRecord('Not a moment');
  const v = minus ? -t : t; if (v >= 1n << 95n || v < -(1n << 95n)) throw new BadRecord('Not a moment');
  return v;
}
/** Largest part left out; the other three to n bits each. */
function putTurn(w: BitWriter, q: readonly number[], fine: number) {
  const size = Math.hypot(...q); if (!(size > 0) || !Number.isFinite(size)) throw new RangeError('Not a direction');
  let big = 0; for (let i = 1; i < 4; i++) if (Math.abs(q[i]!) > Math.abs(q[big]!)) big = i;
  const s = (q[big]! < 0 ? -1 : 1) / size, step = Math.min(15, Math.max(0, Math.ceil((Math.log2(3 / fine) - 12) / 2))), n = 12 + 2 * step, top = 2 ** n - 1;
  w.put(step, 4).put(big, 2);
  for (let i = 0; i < 4; i++) if (i !== big) w.put(Math.round((q[i]! * s * Math.SQRT1_2 + .5) * top), n);
}
function getTurn(r: BitReader): [number, number, number, number] {
  const n = 12 + 2 * r.get(4), big = r.get(2), q = [0, 0, 0, 0], top = 2 ** n - 1; let sum = 0;
  for (let i = 0; i < 4; i++) if (i !== big) { q[i] = (r.get(n) / top - .5) * Math.SQRT2; sum += q[i]! ** 2; }
  if (sum > 1.0001) throw new BadRecord('Not a direction');
  q[big] = Math.sqrt(Math.max(0, 1 - sum));
  return q as [number, number, number, number];
}

function putValue(w: BitWriter, k: Kind, v: Value): boolean {
  if (k.as === 'flag') { if (typeof v !== 'boolean') return false; w.put(v ? 1 : 0, 1); return true; }
  if (typeof v !== 'number' || !Number.isFinite(v) || v < k.least || v > k.most) return false;
  if (k.as === 'whole') { if (!Number.isInteger(v)) return false; w.put(v - k.least, len(BigInt(k.most - k.least))); return true; }
  const f = new DataView(new ArrayBuffer(4)); f.setFloat32(0, v); w.put(f.getUint32(0), 32); return true;
}
function getValue(r: BitReader, k: Kind): Value {
  if (k.as === 'flag') return r.flag();
  let v: number;
  if (k.as === 'whole') v = r.get(len(BigInt(k.most - k.least))) + k.least;
  else { const f = new DataView(new ArrayBuffer(4)); f.setUint32(0, r.get(32)); v = f.getFloat32(0); }
  if (!(v >= k.least && v <= k.most)) throw new BadRecord('A value is out of range');
  return v;
}
/** Named values: a count, then number and value of each. Unknown or unfit ones are left out and counted. */
function putValues(w: BitWriter, table: readonly Kind[], set: Record<string, Value>, room: number): number {
  const parts: BitWriter[] = []; let left = 0, used = 6;
  for (const name of Object.keys(set).sort()) {
    const i = table.findIndex(k => k.path === name), one = new BitWriter().put(Math.max(0, i), 9);
    if (i < 0 || !putValue(one, table[i]!, set[name]!) || used + one.length > room || parts.length === 63) { left++; continue; }
    parts.push(one); used += one.length;
  }
  w.put(parts.length, 6); for (const p of parts) w.append(p);
  return left;
}
function getValues(r: BitReader, table: readonly Kind[]): Record<string, Value> {
  const out: Record<string, Value> = {};
  for (let n = r.get(6), last = ''; n > 0; n--) {
    const k = table[r.get(9)]; if (!k || k.path <= last) throw new BadRecord('An unknown setting');
    out[last = k.path] = getValue(r, k);
  }
  return out;
}
const LEFT = 63;                                    // more than this many are counted as this many
const end = (r: BitReader) => { while (r.left) if (r.get(Math.min(32, r.left))) throw new BadRecord('Something stands behind the end'); };

export function packCore(p: PictureRecord): Uint8Array {
  const pixel = p.view.fov / p.view.height, most = Math.max(...p.spot.offset.map(x => Math.abs(finite(x, 'The place'))));
  if (p.spot.at && p.spot.cell.some(c => c)) throw new RangeError('Only the universe has cells');
  if (!Number.isInteger(p.world) || p.world < 0 || p.world > 1023) throw new RangeError('Not a world version');
  // An error of half a step in each of three directions, seen at the nearest thing, stays under a quarter of a pixel.
  let q = Math.floor(Math.log2(Math.max(1e-30, finite(p.near, 'The distance') * pixel * .28)));
  q = Math.max(-128, q, most ? Math.ceil(Math.log2(most)) - 53 : -128);
  for (let coarse = 0; ; coarse = 1, q++) {
    if (q > 127) throw new RangeError('The place does not fit');
    const w = new BitWriter().put(FORMAT, 4).put(p.world, 10).put(coarse, 1);
    putVar(w, p.seed, 7);
    w.put(p.spot.at ? 1 : 0, 1); if (p.spot.at) putAddress(w, p.spot.at); else putThree(w, p.spot.cell, 5);
    w.put(q + 128, 8); putThree(w, p.spot.offset.map(x => Math.round(x / 2 ** q)), 6);
    putTurn(w, p.direction, pixel * .25); putTime(w, p.time); putLog(w, p.view.fov, ...FOV, 10);
    const size = ROOM.core.find(s => s * 8 >= w.length); if (size) return w.bytes(size);
  }
}
export function unpackCore(b: Uint8Array): Omit<ReadRecord, 'view' | 'journey' | 'edits' | 'left'> {
  const r = new BitReader(b);
  if (r.get(4) !== FORMAT) throw new BadRecord('Another format');
  const world = r.get(10), coarse = r.flag(), seed = getVar(r, 7, 64), at = r.flag() ? getAddress(r) : null, cell = at ? [0, 0, 0] as Vec3 : getThree(r, 5, 24);
  const q = r.get(8) - 128, offset = getThree(r, 6, 55).map(x => x * 2 ** q) as Vec3, direction = getTurn(r), time = getTime(r), roughFov = getLog(r, ...FOV, 10);
  end(r);
  return { world, coarse, seed, spot: { at, cell, offset }, direction, time, roughFov };
}
const DELAY = ['none', 'camera', 'home'] as const, LAW = ['burn', 'warp', 'path'] as const, WAVE = [1e-9, 1e8] as const;
const count = (v: number, most: number, what: string) => { if (!Number.isInteger(v) || v < 0 || v > most) throw new RangeError(what); return v; };

/** `room` in bytes; the result is never longer. */
export function packView(v: View, room: number): Uint8Array {
  const w = new BitWriter().put(count(v.width, 32767, 'width'), 15).put(count(v.height, 32767, 'height'), 15);
  putLog(w, v.fov, ...FOV, 24);
  w.put(Math.round(Math.min(63.99, Math.max(-64, finite(v.exposure, 'The exposure'))) * 512) + 32768, 16);
  for (const x of v.waves) putLog(w, x, ...WAVE, 16);
  w.put(count(v.look, 255, 'look'), 8).put(count(v.device, 255, 'device'), 8).put(DELAY.indexOf(v.delay), 2);
  w.put(v.height0 === undefined ? 0 : 1, 1); if (v.height0 !== undefined) putLog(w, v.height0, 1e-3, 1e10, 24);
  w.put(v.aboard === undefined ? 0 : 1, 1); if (v.aboard !== undefined) putVar(w, BigInt(Math.round(Math.min(1e13, Math.max(0, finite(v.aboard, 'The clock'))) * 1000)), 6);
  const list = new BitWriter(), left = putValues(list, SETTINGS, v.settings, room * 8 - w.length - 6);
  w.put(Math.min(LEFT, left), 6).append(list);
  return w.bytes();
}
function unpackView(b: Uint8Array): { view: View; left: number } {
  const r = new BitReader(b), width = r.get(15), height = r.get(15), fov = getLog(r, ...FOV, 24), exposure = (r.get(16) - 32768) / 512;
  const waves = [0, 1, 2].map(() => getLog(r, ...WAVE, 16)) as Vec3, look = r.get(8), device = r.get(8), delay = DELAY[r.get(2)];
  if (!width || !height || !delay) throw new BadRecord('Not a view');
  const height0 = r.flag() ? getLog(r, 1e-3, 1e10, 24) : undefined, aboard = r.flag() ? Number(getVar(r, 6, 54)) / 1000 : undefined, left = r.get(6), settings = getValues(r, SETTINGS);
  end(r);
  return { view: { width, height, fov, exposure, waves, look, device, delay, ...(height0 !== undefined && { height0 }), ...(aboard !== undefined && { aboard }), settings }, left };
}
export function packEdits(p: PictureRecord, room: number): Uint8Array {
  const w = new BitWriter(); let left = 0;
  if (p.journey) {
    const j = p.journey, one = new BitWriter().put(1, 1).put(LAW.indexOf(j.law), 2);
    putTime(one, j.start); putAddress(one, j.from); putAddress(one, j.to); putLog(one, j.push, 1e-6, 1e12, 16);
    if (one.length + 14 <= room * 8) w.append(one); else { w.put(0, 1); left++; }
  } else w.put(0, 1);
  const parts: BitWriter[] = []; let used = w.length + 14;
  for (const e of p.edits) {
    const one = new BitWriter(); putAddress(one, e.at); one.put(e.hide ? 1 : 0, 1);
    const lost = putValues(one, EDITS, e.set, 1e9);
    // An edit goes whole or not at all: half a change is another thing.
    if (lost || used + one.length > room * 8 || parts.length === 255) { left++; continue; }
    parts.push(one); used += one.length;
  }
  w.put(Math.min(LEFT, left), 6).put(parts.length, 8); for (const x of parts) w.append(x);
  return w.bytes();
}
function unpackEdits(b: Uint8Array): { journey: Journey | null; edits: Change[]; left: number } {
  const r = new BitReader(b); let journey: Journey | null = null;
  if (r.flag()) {
    const law = LAW[r.get(2)]; if (!law) throw new BadRecord('Not a journey');
    journey = { law, start: getTime(r), from: getAddress(r), to: getAddress(r), push: getLog(r, 1e-6, 1e12, 16) };
  }
  const left = r.get(6), edits = Array.from({ length: r.get(8) }, (): Change => { const at = getAddress(r), hide = r.flag(); return { at, ...(hide && { hide }), set: getValues(r, EDITS) }; });
  end(r);
  return { journey, edits, left };
}

const sized = (b: Uint8Array, n: number) => { const o = new Uint8Array(n); o.set(b); return o; };
/** The layers as the hidden mark takes them: fixed sizes, the rest left out. */
export function hiddenLayers(p: PictureRecord): Required<Layers> {
  return { core: packCore(p), view: sized(packView(p.view, ROOM.view[0]), ROOM.view[0]), edits: sized(packEdits(p, ROOM.edits[0]), ROOM.edits[0]) };
}
export function fromLayers(l: Layers): ReadRecord {
  const core = unpackCore(l.core);
  // A layer that passed its check but says nonsense was forged or is from a later format: drop that layer, keep the place.
  const soft = <T>(f: () => T): T | null => { try { return f(); } catch (e) { if (e instanceof BadRecord) return null; throw e; } };
  const v = l.view ? soft(() => unpackView(l.view!)) : null, e = l.edits ? soft(() => unpackEdits(l.edits!)) : null;
  return { ...core, view: v?.view ?? null, journey: e?.journey ?? null, edits: e?.edits ?? [], left: { settings: v?.left ?? null, edits: e?.left ?? null } };
}
/** Longest full record that is written or read. */
export const MOST_BYTES = 4096;
/** The whole record in one piece, for the transparency and the text field: sizes, layers, one check of 40 bits. */
export function packWhole(p: PictureRecord): Uint8Array {
  const core = packCore(p), view = packView(p.view, 1400), edits = packEdits(p, 2500), n = 6 + core.length + view.length + edits.length, out = new Uint8Array(n + 5), d = new DataView(out.buffer);
  d.setUint16(0, core.length); d.setUint16(2, view.length); d.setUint16(4, edits.length);
  out.set(core, 6); out.set(view, 6 + core.length); out.set(edits, 6 + core.length + view.length);
  const c = crc(out.subarray(0, n), 40, coreCheck(core)); for (let i = 0; i < 5; i++) out[n + i] = Number(c >> BigInt(8 * (4 - i)) & 255n);
  return out;
}
export function unpackWhole(b: Uint8Array): ReadRecord | null {
  if (b.length < 11 || b.length > MOST_BYTES) return null;
  const d = new DataView(b.buffer, b.byteOffset, b.length), c = d.getUint16(0), v = d.getUint16(2), e = d.getUint16(4), n = 6 + c + v + e;
  if (n + 5 !== b.length || !(ROOM.core as readonly number[]).includes(c)) return null;
  const core = b.slice(6, 6 + c), want = crc(b.subarray(0, n), 40, coreCheck(core)); let have = 0n; for (let i = 0; i < 5; i++) have = have << 8n | BigInt(b[n + i]!);
  if (want !== have) return null;
  try { return fromLayers({ core, view: b.slice(6 + c, 6 + c + v), edits: b.slice(6 + c + v, n) }); } catch (x) { if (x instanceof BadRecord) return null; throw x; }
}
