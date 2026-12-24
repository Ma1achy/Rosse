// What a link, a code or a file says about a view, and its packing. No server, no name of a person,
// account or device, and no date of the real world: `time` is the universe's own clock.
//
//   byte 0        format (4 bits), then flags: place, layers follow, 0, 0
//   byte 1        length n of the core
//   n bytes       core: world version, seed, place, direction, lens, time
//   4 bytes       CRC-32C of all before it
//   layers        number, length, bytes; each may be missing or unknown
//   4 bytes       CRC-32C of everything before it, only if there are layers
//
// The core is checked alone, so a link that lost its tail still opens the right place, and says what is missing.
// photoreal/docs/objects/share-links.md gives the bits.
import type { Name, Vec3 } from '../universe/interface';
import { frameOf, readAddress, sameGalaxy, writeAddress, type ObjectAddress } from './address';
import { BitReader, BitWriter, Damaged, crc32c, need } from './bits';
import { SETTINGS } from './tables';

export const FORMAT = 1;
/** Raised when a rule changes what exists (docs/clock.md). The engine owns the number; this is today's. */
export const WORLD = 1;
export const HOME_SEED: Name = { hi: 0, lo: 1 };

export type Value = boolean | number | string;
export interface SharePlace {
  at: ObjectAddress;
  /** Whole cells of 1 Mpc, universe frame only. */ cell?: Vec3;
  /** From the frame's origin on its own axes and in its own unit (pc, kpc, AU, km). */ offset: Vec3;
  /** Height above the ground in the frame's unit, so that a ground that came out slightly different does not bury the eye. */ height?: number;
}
export interface ShareTime {
  /** Whole seconds from the universe's zero, and 2^-32 parts. Never the clock of the sender's device. */ seconds: bigint; parts?: number;
  /** World seconds a second; 1 when missing, 0 is stopped. */ rate?: number;
  /** Light delay: 0 none, 1 from the camera, 2 from home. */ delay?: 0 | 1 | 2;
}
export type Edit = { at: ObjectAddress } & ({ hide: true } | { rename: string } | { setting: number; value: Value });
export interface Journey { from: SharePlace; to: ObjectAddress; start: bigint; law: 0 | 1; /** Earth gravities. */ g: number; /** Clock on board, s. */ aboard: number }
export interface ShareRecord {
  world: number;
  seed: Name;
  /** Missing when the sender left the place out: then direction, time, journey and edits are missing too. */
  place?: SharePlace;
  /** Frame to camera, unit quaternion (x, y, z, w). */ turn?: [number, number, number, number];
  time?: ShareTime;
  /** Across the shorter side of the picture, degrees. */ fov: number;
  camera?: { device?: number; size?: [number, number]; focus?: number; aperture?: number; crop?: number };
  light?: { bands?: number | Vec3; look?: number; palette?: number; /** Stops, as set. Missing: the meter decides. */ exposure?: number };
  journey?: Journey;
  settings?: [key: number, value: Value][];
  edits?: Edit[];
}
export interface PackOptions {
  /** Distance to the nearest thing in the picture, in the offset's unit. The offset is then kept to a 32nd of a pixel there; without it, whole. */
  clearance?: number;
  /** Pixels across the shorter side that the match is judged at. */ pixels?: number;
  /** Bytes allowed: a link holds less than a file. */ limit?: number;
}
export const LIMIT = { link: 2800, file: 1 << 20, settings: 512, editsInLink: 4096, edits: 65536, text: 48 } as const;
/** Values in a picture or a link that is opened again are exactly those kept. */
export const SHARE_OF_PIXEL = 1 / 32;
const MAX_SECONDS = 1n << 62n;
const [CAMERA, LIGHT, JOURNEY, CHANGES, EDITS] = [1, 2, 3, 4, 5] as const;

// ---- values ----
/** Letters, digits, spaces and a few marks in any script: no address, no markup, no control or direction characters. */
export const plainText = (s: string) => [...s].length <= LIMIT.text && s === s.normalize('NFC') && s.trim() === s && /^[\p{L}\p{M}\p{N} '’_-]*$/u.test(s) && !/\p{M}{4}/u.test(s);

function writeValue(w: BitWriter, v: Value): void {
  if (typeof v === 'boolean') { w.uint(v ? 1 : 0, 3); return; }
  if (typeof v === 'string') {
    if (!plainText(v)) throw new RangeError('Text has characters that a link may not carry');
    const b = new TextEncoder().encode(v), ascii = b.every(x => x < 128);
    w.uint(6, 3).bit(!ascii).vary(b.length);
    for (const x of b) w.uint(x, ascii ? 7 : 8);
    return;
  }
  if (!Number.isFinite(v)) throw new RangeError('A setting is not a number');
  if (Number.isSafeInteger(v) && !Object.is(v, -0)) { w.uint(2, 3).bit(v < 0).vary(Math.abs(v)); return; }
  const m = /^(-?)(\d+)\.(\d+)$/.exec(String(v));
  if (m && m[3]!.length <= 16 && Number.isSafeInteger(Number(m[2]! + m[3]!)) && (m[2]! + m[3]!).length <= 9) {
    w.uint(3, 3).bit(m[1] === '-').uint(m[3]!.length - 1, 4).vary(Number(m[2]! + m[3]!));
  } else if (Math.fround(v) === v) w.uint(4, 3).f32(v);
  else w.uint(5, 3).f64(v);
}
function readValue(r: BitReader): Value {
  const kind = r.uint(3);
  switch (kind) {
    case 0: return false;
    case 1: return true;
    case 2: { const neg = r.bit(), x = r.vary(); return neg && x ? -x : x; }
    case 3: { const neg = r.bit(), places = r.uint(4) + 1, digits = String(r.vary()).padStart(places + 1, '0'); return Number(`${neg ? '-' : ''}${digits.slice(0, -places)}.${digits.slice(-places)}`); }
    case 4: return r.f32();
    case 5: return r.f64();
    case 6: {
      const width = r.bit() ? 8 : 7, n = r.vary(4, 4 * LIMIT.text), b = new Uint8Array(n);
      for (let i = 0; i < n; i++) b[i] = r.uint(width);
      let s = '';
      try { s = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(b); } catch { need(false, 'text is damaged'); }
      need(plainText(s), 'text has characters that are not allowed');
      return s;
    }
    default: throw new Damaged('unknown kind of value');
  }
}

// ---- place, direction ----
function writePlace(w: BitWriter, p: SharePlace, step?: number): void {
  writeAddress(w, p.at);
  const open = frameOf(p.at) === 'universe';
  if (open !== !!p.cell) throw new RangeError('Cells belong to the universe frame, and only there');
  if (p.cell) for (const c of p.cell) w.int(c, 16);
  if (!p.offset.every(Number.isFinite)) throw new RangeError('The place is not a number');
  const e = step && step > 0 ? Math.floor(Math.log2(step)) : NaN, whole = p.offset.map(x => Math.round(x / 2 ** e));
  const bits = whole.every(Number.isSafeInteger) ? Math.max(1, ...whole.map(x => x === 0 ? 1 : Math.floor(Math.log2(Math.abs(x))) + 2)) : 99;
  const small = e >= -128 && e < 128 && bits <= 54;
  w.bit(small);
  if (small) { w.int(e, 8).uint(bits, 6); for (const x of whole) w.int(x, bits); }
  else for (const x of p.offset) w.f64(x);
  w.bit(p.height !== undefined);
  if (p.height !== undefined) w.f32(p.height);
}
function readPlace(r: BitReader): SharePlace {
  const p: SharePlace = { at: readAddress(r), offset: [0, 0, 0] };
  if (frameOf(p.at) === 'universe') p.cell = [r.int(16), r.int(16), r.int(16)];
  if (r.bit()) {
    const e = r.int(8), bits = r.uint(6);
    need(bits > 0 && bits <= 54, 'place out of range');
    p.offset = [0, 0, 0].map(() => r.int(bits) * 2 ** e) as Vec3;
  } else p.offset = [r.f64(), r.f64(), r.f64()];
  need(p.offset.every(x => Math.abs(x) < 1e18), 'place out of range');
  if (r.bit()) p.height = r.f32();
  return p;
}
/** Smallest three: the largest part is left out and found again from length 1. */
function writeTurn(w: BitWriter, q: readonly number[], error: number): void {
  const len = Math.hypot(...q);
  if (!(len > 0.5 && len < 2)) throw new RangeError('The direction is not a rotation');
  let big = 0;
  for (let i = 1; i < 4; i++) if (Math.abs(q[i]!) > Math.abs(q[big]!)) big = i;
  // Half a step in each of three parts turns the view by at most 2 sqrt(3) / 2 steps, twice that at the edge of the range.
  const bits = Math.max(8, Math.min(50, Math.ceil(Math.log2(Math.SQRT2 * 3.5 / error))));
  const k = (Math.sign(q[big]!) || 1) / len, top = 2 ** (bits - 1) - 1;
  w.uint(bits, 6).uint(big, 2);
  for (let i = 0; i < 4; i++) if (i !== big) w.int(Math.max(-top, Math.min(top, Math.round(q[i]! * k * Math.SQRT2 * top))), bits);
}
function readTurn(r: BitReader): [number, number, number, number] {
  const bits = r.uint(6), big = r.uint(2), top = 2 ** (bits - 1) - 1;
  need(bits >= 8 && bits <= 50, 'direction out of range');
  const q = [0, 0, 0, 0] as [number, number, number, number];
  let left = 1;
  for (let i = 0; i < 4; i++) if (i !== big) { const v = r.int(bits) / top / Math.SQRT2; q[i] = v; left -= v * v; }
  need(left > 0.2, 'direction out of range');
  q[big] = Math.sqrt(left);
  return q;
}

// ---- whole record ----
const radians = (fov: number) => fov * Math.PI / 180;
export function pack(rec: ShareRecord, o: PackOptions = {}): Uint8Array {
  if (!(rec.fov > 0 && rec.fov < 180)) throw new RangeError('The lens is out of range');
  const pixel = 2 * Math.tan(radians(rec.fov) / 2) / (o.pixels ?? 2160);
  const core = new BitWriter().vary(rec.world);
  const home = rec.seed.hi === HOME_SEED.hi && rec.seed.lo === HOME_SEED.lo;
  core.bit(!home);
  if (!home) {
    const s = (BigInt(rec.seed.hi >>> 0) << 32n) | BigInt(rec.seed.lo >>> 0), n = Math.max(1, Math.ceil(s.toString(2).length / 8));
    core.uint(n - 1, 3).uint(s, 8 * n);
  }
  core.f32(rec.fov);
  if (rec.place) {
    if (!rec.turn) throw new RangeError('A place needs a direction');
    writePlace(core, rec.place, o.clearance && o.clearance * pixel * SHARE_OF_PIXEL);
    writeTurn(core, rec.turn, Math.min(pixel, 0.1) * SHARE_OF_PIXEL);
    const t = rec.time ?? { seconds: 0n };
    if (t.seconds > MAX_SECONDS || t.seconds < -MAX_SECONDS) throw new RangeError('Time is out of range');
    core.bit(t.seconds < 0n).vary(t.seconds < 0n ? -t.seconds : t.seconds, 7);
    core.bit(!!t.parts);
    if (t.parts) core.uint(t.parts, 32);
    core.bit(t.rate !== undefined && t.rate !== 1);
    if (t.rate !== undefined && t.rate !== 1) core.f32(t.rate);
    core.uint(t.delay ?? 0, 2);
  }
  const layers: [number, Uint8Array][] = [];
  const add = (id: number, fill: (w: BitWriter) => void) => { const w = new BitWriter(); fill(w); layers.push([id, w.bytes()]); };
  const maybe = <T>(w: BitWriter, v: T | undefined, put: (v: T) => void) => { w.bit(v !== undefined); if (v !== undefined) put(v); };
  const c = rec.camera, l = rec.light, j = rec.journey;
  if (c && Object.values(c).some(v => v !== undefined)) add(CAMERA, w => {
    maybe(w, c.device, v => w.vary(v)); maybe(w, c.size, v => w.uint(v[0], 16).uint(v[1], 16));
    maybe(w, c.focus, v => w.f32(v)); maybe(w, c.aperture, v => w.f32(v)); maybe(w, c.crop, v => w.f32(v));
  });
  if (l && Object.values(l).some(v => v !== undefined)) add(LIGHT, w => {
    maybe(w, l.bands, v => { w.bit(typeof v !== 'number'); if (typeof v === 'number') w.vary(v); else for (const x of v) w.f32(x); });
    maybe(w, l.look, v => w.vary(v)); maybe(w, l.palette, v => w.vary(v)); maybe(w, l.exposure, v => w.f32(v));
  });
  if (rec.place && j) add(JOURNEY, w => {
    writePlace(w, j.from); writeAddress(w, j.to);
    w.int(j.start, 64).uint(j.law, 2).f32(j.g).f64(j.aboard);
  });
  if (rec.settings?.length) add(CHANGES, w => {
    const list = [...rec.settings!].sort((a, b) => a[0] - b[0]);
    if (list.length > LIMIT.settings) throw new RangeError('Too many settings');
    w.vary(list.length);
    let last = -1;
    for (const [k, v] of list) { if (k <= last) throw new RangeError('A setting is given twice'); w.vary(k - last - 1, 3); writeValue(w, v); last = k; }
  });
  if (rec.place && rec.edits?.length) add(EDITS, w => {
    if (rec.edits!.length > LIMIT.edits) throw new RangeError('Too many edits');
    w.vary(rec.edits!.length);
    let before = rec.place!.at;
    for (const e of rec.edits!) {
      writeNear(w, e.at, before);
      if ('hide' in e) w.uint(0, 2); else if ('rename' in e) { w.uint(1, 2); writeValue(w, e.rename); } else { w.uint(2, 2).vary(e.setting); writeValue(w, e.value); }
      before = e.at;
    }
  });
  const body = core.bytes();
  if (body.length > 255) throw new RangeError('The core is too long');
  const out = [(FORMAT << 4) | (rec.place ? 8 : 0) | (layers.length ? 4 : 0), body.length, ...body];
  const seal = () => { const x = crc32c(Uint8Array.from(out)); out.push(x >>> 24, (x >>> 16) & 255, (x >>> 8) & 255, x & 255); };
  seal();
  for (const [id, b] of layers) {
    out.push(id);
    let n = b.length;
    while (n > 127) { out.push(128 | (n & 127)); n >>= 7; }
    out.push(n);
    for (const v of b) out.push(v);
  }
  if (layers.length) seal();
  if (out.length > (o.limit ?? LIMIT.file)) throw new TooLong(out.length, o.limit ?? LIMIT.file);
  return Uint8Array.from(out);
}
export class TooLong extends RangeError { constructor(readonly bytes: number, readonly limit: number) { super(`${bytes} bytes do not fit ${limit}`); } }

/** Edits usually sit close together: 0 the same object, 1 the same galaxy, 2 anywhere. */
function writeNear(w: BitWriter, a: ObjectAddress, before: ObjectAddress): void {
  if (JSON.stringify(canon(a)) === JSON.stringify(canon(before))) { w.uint(0, 2); return; }
  if (sameGalaxy(a, before) && a.inner) { w.uint(1, 2); writeAddress(w, { entry: 0, inner: a.inner, body: a.body }); return; }
  w.uint(2, 2); writeAddress(w, a);
}
const canon = (a: ObjectAddress) => [a.galaxy && [a.galaxy.level, a.galaxy.cell, a.galaxy.path], a.entry, a.as, a.inner && [a.inner.family, a.inner.cell, a.inner.index], a.body && [a.body.star, a.body.planet, a.body.moon, a.body.ring, a.body.place, a.body.point]];
function readNear(r: BitReader, before: ObjectAddress): ObjectAddress {
  const k = r.uint(2);
  need(k < 3, 'unknown kind of address');
  if (k === 0) return before;
  const a = readAddress(r);
  if (k === 2) return a;
  need(a.entry === 0 && (before.galaxy !== undefined || before.entry !== undefined), 'address without a galaxy');
  const { entry: _, ...rest } = a;
  return before.galaxy ? { galaxy: before.galaxy, ...rest } : { entry: before.entry, ...rest };
}

export interface Opened {
  record: ShareRecord;
  /** What the person should be told, as keys with a plain English line; shown as text only. */
  notes: { key: 'other-world' | 'cut-short' | 'newer-part'; say: string }[];
}
/** Throws Damaged for anything that is not a whole, checked core. */
export function unpack(b: Uint8Array, limit: number = LIMIT.file): Opened {
  need(b.length >= 7, 'cut short');
  need(b.length <= limit, 'too long');
  need(b[0]! >> 4 === FORMAT, b[0]! >> 4 > FORMAT ? 'made by a newer version' : 'not a place');
  need((b[0]! & 3) === 0, 'not a place');
  const end = 2 + b[1]!, word = (at: number) => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  need(b.length >= end + 4, 'cut short');
  need(crc32c(b, end) === word(end), 'the check does not match');
  const r = new BitReader(b.subarray(2, end)), notes: Opened['notes'] = [];
  const rec: ShareRecord = { world: r.vary(4, 0xffffff), seed: { ...HOME_SEED }, fov: 0 };
  if (r.bit()) { const n = r.uint(3) + 1, s = r.big(8 * n); rec.seed = { hi: Number(s >> 32n), lo: Number(s & 0xffffffffn) }; }
  rec.fov = r.f32();
  need(rec.fov > 0 && rec.fov < 180, 'the lens is out of range');
  if (b[0]! & 8) {
    rec.place = readPlace(r);
    rec.turn = readTurn(r);
    const neg = r.bit(), s = r.varyBig(7), t: ShareTime = { seconds: neg ? -s : s };
    need(s <= MAX_SECONDS, 'time out of range');
    if (r.bit()) t.parts = r.uint(32);
    if (r.bit()) t.rate = r.f32();
    const d = r.uint(2);
    need(d < 3, 'unknown clock');
    if (d) t.delay = d as 1 | 2;
    rec.time = t;
  }
  r.finish();
  if (rec.world !== WORLD) notes.push({ key: 'other-world', say: 'Made in another version of the universe: the place may have changed.' });
  if (!(b[0]! & 4)) { need(b.length === end + 4, 'more data than expected'); return { record: rec, notes }; }
  // From here on a fault costs the layers, never the place.
  const cut = () => { notes.push({ key: 'cut-short', say: 'The end of the link is missing: camera, light and edits were left out.' }); return { record: rec, notes }; };
  if (b.length < end + 10 || crc32c(b, b.length - 4) !== word(b.length - 4)) return cut();
  const full: ShareRecord = { ...rec };
  try {
    let at = end + 4, last = 0;
    while (at < b.length - 4) {
      const id = b[at++]!;
      let n = 0, shift = 0, v = 0;
      do { need(at < b.length - 4 && shift < 28, 'cut short'); v = b[at++]!; n += (v & 127) * 2 ** shift; shift += 7; } while (v & 128);
      need(id > last && at + n <= b.length - 4, 'layers out of order');
      last = id;
      if (!readLayer(id, new BitReader(b.subarray(at, at + n)), full)) notes.push({ key: 'newer-part', say: 'Part of it was made by a newer version and is not shown.' });
      at += n;
    }
  } catch (e) { if (e instanceof Damaged) return cut(); throw e; }
  return { record: full, notes };
}
function readLayer(id: number, r: BitReader, rec: ShareRecord): boolean {
  if (id === CAMERA) {
    const c: NonNullable<ShareRecord['camera']> = {};
    if (r.bit()) c.device = r.vary(4, 0xffff);
    if (r.bit()) { c.size = [r.uint(16), r.uint(16)]; need(c.size[0] > 0 && c.size[1] > 0, 'empty picture'); }
    if (r.bit()) c.focus = r.f32();
    if (r.bit()) c.aperture = r.f32();
    if (r.bit()) c.crop = r.f32();
    need([c.focus, c.aperture, c.crop].every(v => v === undefined || v > 0), 'the lens is out of range');
    rec.camera = c;
  } else if (id === LIGHT) {
    const l: NonNullable<ShareRecord['light']> = {};
    if (r.bit()) { l.bands = r.bit() ? [r.f32(), r.f32(), r.f32()] : r.vary(4, 0xffff); need(typeof l.bands === 'number' || l.bands.every(v => v > 0), 'wavelength out of range'); }
    if (r.bit()) l.look = r.vary(4, 0xffff);
    if (r.bit()) l.palette = r.vary(4, 0xffff);
    if (r.bit()) { l.exposure = r.f32(); need(Math.abs(l.exposure) <= 200, 'exposure out of range'); }
    rec.light = l;
  } else if (id === JOURNEY && rec.place) {
    const from = readPlace(r), to = readAddress(r), start = BigInt.asIntN(64, r.big(64)), law = r.uint(2), g = r.f32(), aboard = r.f64();
    need(law < 2 && g >= 0 && g < 1e6 && aboard >= 0 && start <= MAX_SECONDS && start >= -MAX_SECONDS, 'journey out of range');
    rec.journey = { from, to, start, law: law as 0 | 1, g, aboard };
  } else if (id === CHANGES) {
    const n = r.vary(4, LIMIT.settings);
    let k = -1;
    rec.settings = [];
    for (let i = 0; i < n; i++) { k += r.vary(3, 0xffff) + 1; rec.settings.push([k, readValue(r)]); }
  } else if (id === EDITS && rec.place) {
    const n = r.vary(4, LIMIT.edits), edits: Edit[] = [];
    let before = rec.place.at;
    for (let i = 0; i < n; i++) {
      const at = readNear(r, before), op = r.uint(2);
      need(op < 3, 'unknown edit');
      if (op === 0) edits.push({ at, hide: true });
      else if (op === 1) { const s = readValue(r); need(typeof s === 'string', 'a name is not text'); edits.push({ at, rename: s as string }); }
      else edits.push({ at, setting: r.vary(4, 0xffff), value: readValue(r) });
      before = at;
    }
    rec.edits = edits;
  } else return false;
  r.finish();
  return true;
}

/** The record without where and when: only the lens and the look are left. The seed goes too: an unusual one says which universe. */
export function withoutPlace(rec: ShareRecord): ShareRecord {
  const { world, fov, camera, light } = rec, settings = rec.settings?.filter(([k]) => SETTINGS[k]?.startsWith('view.'));
  return { world, seed: { ...HOME_SEED }, fov, camera, light, settings };
}
