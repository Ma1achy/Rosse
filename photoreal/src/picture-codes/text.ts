/** The record as a line of text inside the file: PNG (tEXt), JPEG (comment) and WebP (a chunk of XMP). For files nobody has touched. */
import { chunk, join, SIGN } from './png.ts';
import { MOST_BYTES } from './record.ts';

const WORD = 'rosse-code:1:', LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
export function toText(b: Uint8Array): string {
  let s = WORD;
  for (let i = 0; i < b.length; i += 3) {
    const v = b[i]! << 16 | (b[i + 1] ?? 0) << 8 | (b[i + 2] ?? 0), n = Math.min(3, b.length - i);
    for (let k = 0; k <= n; k++) s += LETTERS[v >> 18 - 6 * k & 63];
  }
  return s + '.';
}
const ascii = (s: string) => Uint8Array.from(s, c => c.charCodeAt(0));
const tag = (f: Uint8Array, at: number, n = 4) => String.fromCharCode(...f.subarray(at, at + n));
export const textChunk = (whole: Uint8Array) => chunk('tEXt', ascii(`Rosse\0${toText(whole)}`));

/** The same file with the record in it; null when the kind of file is not known. Picture data is not touched. */
export function attach(file: Uint8Array, whole: Uint8Array): Uint8Array | null {
  if (SIGN.every((b, i) => file[i] === b)) return join([file.subarray(0, 33), textChunk(whole), file.subarray(33)]);
  if (file[0] === 0xff && file[1] === 0xd8) {
    const t = ascii(toText(whole)), n = t.length + 2;
    return join([file.subarray(0, 2), Uint8Array.from([0xff, 0xfe, n >> 8, n & 255]), t, file.subarray(2)]);
  }
  if (tag(file, 0) === 'RIFF' && tag(file, 8) === 'WEBP') {
    const xml = ascii(`<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:rosse="urn:rosse" rosse:code="${toText(whole)}"/></rdf:RDF></x:xmpmeta>`);
    const part = (name: string, d: Uint8Array) => { const o = new Uint8Array(8 + d.length + (d.length & 1)); o.set(ascii(name)); new DataView(o.buffer).setUint32(4, d.length, true); o.set(d, 8); return o; };
    const kind = tag(file, 12), v = new DataView(file.buffer, file.byteOffset); let body = file.subarray(12);
    if (kind === 'VP8X') { body = body.slice(); body[8]! |= 4; } else {
      // A plain file: give it the long header, with its size read from the picture itself.
      let w = 0, h = 0, clear = 0;
      if (kind === 'VP8 ') { w = v.getUint16(26, true) & 16383; h = v.getUint16(28, true) & 16383; }
      else if (kind === 'VP8L') { const b = v.getUint32(21, true); w = (b & 16383) + 1; h = (b >> 14 & 16383) + 1; clear = b >> 28 & 1; } else return null;
      const x = new Uint8Array(10); x[0] = 4 | clear << 4; w--; h--; x.set([w & 255, w >> 8, 0, h & 255, h >> 8, 0], 4);
      body = join([part('VP8X', x), body]);
    }
    const all = join([ascii('RIFF'), new Uint8Array(4), ascii('WEBP'), body, part('XMP ', xml)]); new DataView(all.buffer).setUint32(4, all.length - 8, true);
    return all;
  }
  return null;
}
/** Looks near both ends of any file for the line; whether it is sound is told by its check, not here. */
export function detach(file: Uint8Array): Uint8Array[] {
  const out: Uint8Array[] = [], word = ascii(WORD), most = Math.ceil(MOST_BYTES * 4 / 3) + 4;
  const look = (a: number, b: number) => {
    for (let i = Math.max(0, a); i + word.length < b && out.length < 4; i++) {
      if (file[i] !== word[0] || word.some((c, k) => file[i + k] !== c)) continue;
      const s: number[] = []; let j = i + word.length;
      for (; j < file.length && s.length <= most; j++) { const v = LETTERS.indexOf(String.fromCharCode(file[j]!)); if (v < 0) break; s.push(v); }
      if (file[j] !== 46 || s.length > most || s.length % 4 === 1) continue;
      const o = new Uint8Array(Math.floor(s.length * 3 / 4));
      s.forEach((v, k) => { const bit = k * 6, at = bit >> 3, r = bit & 7; if (at < o.length) o[at]! |= r <= 2 ? v << 2 - r : v >> r - 2; if (r > 2 && at + 1 < o.length) o[at + 1]! |= v << 10 - r & 255; });
      out.push(o); i = j;
    }
  };
  const n = 1 << 17; look(0, Math.min(file.length, n)); if (file.length > n) look(Math.max(n, file.length - n), file.length);
  return out;
}
