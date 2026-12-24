// What arrives by paste, drop or address, and only that: nothing here is sent anywhere or shown as markup.
import { Damaged } from './bits';
import { readText, type Found, type Read } from './link';
import { LIMIT, unpack } from './record';
import { readQr } from './qr-read';
import { grey } from './see';
import { readStrip } from './strip';
import type { Picture } from './print';

/** A strip or a QR code of ours in the picture. The hidden mark is asked first by its own reader (cloud/picture-codes). */
export function readPicture(p: Picture): Found | null {
  const g = grey(p.data, p.w, p.h), s = readStrip(g);
  if (s) return { ...s, form: 'short' };
  const t = readQr(g), r = t === null ? null : readText(t);
  return r?.ok ? r.found : null;
}
/** Head of our own file: "ROSSE", a zero, then the packed record. */
export const FILE_HEAD = Uint8Array.of(82, 79, 83, 83, 69, 0);
export const FILE_NAME = 'place.rosse';
export function toFile(packed: Uint8Array): Uint8Array<ArrayBuffer> { const b = new Uint8Array(FILE_HEAD.length + packed.length); b.set(FILE_HEAD); b.set(packed, FILE_HEAD.length); return b; }
export function readFile(b: Uint8Array): Read {
  if (b.length > LIMIT.file + FILE_HEAD.length) return { ok: false, why: 'too long' };
  if (!FILE_HEAD.every((v, i) => b[i] === v)) return { ok: false, why: 'not one of our files' };
  try { return { ok: true, found: { ...unpack(b.subarray(FILE_HEAD.length)), form: 'file' } }; } catch (e) { if (e instanceof Damaged) return { ok: false, why: e.message }; throw e; }
}
