// The text of a link and finding it again in whatever a messenger made of it.
//
//   #X nn letters   exact: two letters of length, then letters and digits
//   #C code         short
//   #N digits       the exact form for a QR code
//
// "/~" may stand for the "#": a preview service (docs/objects/share-links.md, section 8) must see the code to describe it.
// Everything stands after the #, which browsers do not send to the server.
import { Damaged, from10, from62, need, pair62, to10, to62, unpair62 } from './bits';
import { LIMIT, pack, unpack, type Opened, type PackOptions, type ShareRecord } from './record';
import { readShortCode, shortCode, type ShortPlace } from './short';

export type Found = Opened & { form: 'exact' | 'short' | 'file'; short?: ShortPlace };
export const exactHash = (rec: ShareRecord, o: PackOptions = {}): string => { const s = to62(pack(rec, { limit: LIMIT.link, ...o })); return `#X${pair62(s.length)}${s}`; };
export const digitsHash = (rec: ShareRecord, o: PackOptions = {}): string => `#N${to10(pack(rec, { limit: 1200, ...o }))}`;
export const shortHash = (p: ShortPlace): string => `#C${shortCode(p)}`;
/** The page's own address without query and hash. */
export const link = (base: string, hash: string): string => base.replace(/[?#].*$/, '') + hash;

export type Read = { ok: true; found: Found } | { ok: false; why: string; missing?: number };
const MAX_TEXT = 200_000;
const attempt = (f: () => Found): Read => { try { return { ok: true, found: f() }; } catch (e) { if (e instanceof Damaged) return { ok: false, why: e.message }; throw e; } };

/** Reads a hash, a link, a bare short code, or a whole message with a link somewhere in it. Never throws on any text. */
export function readText(text: string): Read {
  if (text.length > MAX_TEXT) return { ok: false, why: 'too long' };
  let s = text;
  if (/%(23|0A|0D|20)/i.test(s)) s = s.replace(/%23/g, '#').replace(/%(0A|0D|20)/gi, ' ');
  let why: Read = { ok: false, why: 'no place found' }, tries = 0;
  for (const m of s.matchAll(/(#|\/~)([XNC])/g)) {
    if (++tries > 8) break;
    const form = m[2], from = m.index + m[0].length, rest = s.slice(from, from + 3 * 4000);
    const got = form === 'X' ? exact(rest) : form === 'N' ? attempt(() => ({ ...unpack(from10(/^\d*/.exec(rest)![0]), LIMIT.link), form: 'exact' })) : short(/^[0-9A-Za-z-]*/.exec(rest)![0]);
    if (got.ok) return got;
    why = got;
  }
  if (!tries && s.length < 90 && /^[\s0-9A-Za-z-]+$/.test(s)) return short(s.trim());
  return why;
}
function short(code: string): Read {
  return attempt(() => { const { short, record, notes } = readShortCode(code); return { short, record, notes, form: 'short' }; });
}
function exact(rest: string): Read {
  // Line breaks, quotation marks, soft hyphens and zero-width marks fall out: none of them is in the alphabet.
  // The length says where the link ends, so a full stop or the next word of the message does no harm.
  const letters = rest.replace(/[^0-9A-Za-z]/g, '');
  if (letters.length < 2) return { ok: false, why: 'cut short' };
  const n = unpair62(letters), have = letters.slice(2, 2 + n), missing = n - have.length;
  const whole = attempt(() => { need(n >= 10, 'wrong length'); return { ...unpack(cut62(have, missing), LIMIT.link), form: 'exact' }; });
  return whole.ok || !missing ? whole : { ...whole, missing };
}
/** A cut link still gives its whole blocks, which is where the place is. */
function cut62(s: string, missing: number): Uint8Array {
  if (!missing) return from62(s);
  need(s.length >= 43, 'cut short');
  return from62(s.slice(0, s.length - s.length % 43));
}
