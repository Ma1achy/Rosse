// Looks at the head of a picture file before anything unpacks it, so that a small file cannot ask for a huge picture.
import { MAX_PIXELS } from './see';
export const MAX_FILE = 60_000_000, MAX_SIDE = 16_384;
export interface Head { kind: 'png' | 'jpeg' | 'webp' | 'avif'; w: number; h: number }

export function head(b: Uint8Array): Head | null {
  const tag = (at: number) => String.fromCharCode(...b.subarray(at, at + 4)), u16 = (at: number) => (b[at] ?? 0) << 8 | (b[at + 1] ?? 0), u32 = (at: number) => u16(at) * 65536 + u16(at + 2), l24 = (at: number) => (b[at] ?? 0) | (b[at + 1] ?? 0) << 8 | (b[at + 2] ?? 0) << 16;
  if (b.length < 30) return null;
  if (u32(0) === 0x89504e47 && tag(12) === 'IHDR') return { kind: 'png', w: u32(16), h: u32(20) };
  if (tag(0) === 'RIFF' && tag(8) === 'WEBP') {
    if (tag(12) === 'VP8X') return { kind: 'webp', w: 1 + l24(24), h: 1 + l24(27) };
    if (tag(12) === 'VP8 ') return { kind: 'webp', w: (b[26]! | b[27]! << 8) & 0x3fff, h: (b[28]! | b[29]! << 8) & 0x3fff };
    if (tag(12) === 'VP8L') { const x = (b[21]! | b[22]! << 8 | b[23]! << 16 | b[24]! << 24) >>> 0; return { kind: 'webp', w: 1 + (x & 0x3fff), h: 1 + ((x >>> 14) & 0x3fff) }; }
    return null;
  }
  if (u16(0) === 0xffd8) {
    for (let at = 2, n = 0; at + 9 < b.length && n < 2000; n++) {
      if (b[at] !== 0xff) return null;
      const m = b[at + 1]!;
      if (m === 0xff) { at++; continue; }
      if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { kind: 'jpeg', w: u16(at + 7), h: u16(at + 5) };
      const len = u16(at + 2);
      if (len < 2 || m === 0xda) return null;
      at += 2 + len;
    }
    return null;
  }
  if (tag(4) === 'ftyp' && /^avi[fs]$/.test(tag(8))) {
    // The largest size named in the head: a file with several pictures is judged by its biggest.
    let w = 0, h = 0;
    for (let at = 12; at + 16 < Math.min(b.length, 65536); at++) if (tag(at) === 'ispe') { w = Math.max(w, u32(at + 8)); h = Math.max(h, u32(at + 12)); }
    return w ? { kind: 'avif', w, h } : null;
  }
  return null;
}
export function fit(b: Uint8Array): { ok: true; head: Head } | { ok: false; why: string } {
  const h = b.length <= MAX_FILE ? head(b) : null;
  if (b.length > MAX_FILE) return { ok: false, why: 'the file is too large' };
  if (!h) return { ok: false, why: 'not a PNG, JPEG, WebP or AVIF picture' };
  if (!(h.w > 0 && h.h > 0 && h.w <= MAX_SIDE && h.h <= MAX_SIDE && h.w * h.h <= MAX_PIXELS)) return { ok: false, why: 'the picture is too large' };
  return { ok: true, head: h };
}
