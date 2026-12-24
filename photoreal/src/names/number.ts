// Catalogue numbers: an address written so that a person can read it out.
//
//   UnG 3K7P M2QX-T            galaxy          UnC  the cluster of galaxies round it
//   UnS 3K7P M2QX-9R4T 6WZ-H   star in it      UnK  star cluster     UnN  nebula
//   UnS 3K7P M2QX-9R4T 6WZ-c2-V    second moon of planet c   UnH  black hole of a galaxy's centre
//
// "Un" for universe, then what it is. Galaxy, thing in it, body: parted by hyphens, each part
// whole by itself, so everything in one galaxy starts alike. Spaces only help the eye. The last
// sign checks all the others.
import { bodyText, digits, number, packGalaxy, packInner, readBody, SIGNS, unpackGalaxy, unpackInner, type Family, type Where } from './pack';

const CLASS: Partial<Record<Family, string>> = { 'open cluster': 'K', 'globular cluster': 'K', 'glowing nebula': 'N', 'planetary nebula': 'N', 'supernova remnant': 'N', 'dark nebula': 'N' };
export const classOf = (w: Where) => w.inner ? CLASS[w.inner.family] ?? 'S' : w.as === 'cluster' ? 'C' : w.as === 'hole' ? 'H' : 'G';

/** Product in the field of 32 elements. */
function times(a: number, b: number) { let p = 0; for (; b; b >>= 1) { if (b & 1) p ^= a; a <<= 1; if (a & 32) a ^= 37; } return p; }
/** Each sign times its own power of 2: any one wrong sign and any two neighbours changed round are caught for certain, the rest 31 times in 32. */
export function check(text: string): string {
  let sum = 0, w = 1;
  for (const c of text.toUpperCase()) { w = times(w, 2); const v = SIGNS.indexOf(c); sum ^= times(w, v >= 0 ? v : c === '-' ? 21 : c.charCodeAt(0) & 31); }
  return SIGNS[sum]!;
}
const groups = (s: string) => { const n = Math.max(1, Math.ceil(s.length / 4)), out: string[] = []; for (let i = 0, a = 0; i < n; i++) { const b = a + Math.ceil((s.length - a) / (n - i)); out.push(s.slice(a, b)); a = b; } return out.join(' '); };

/** `near`: the galaxy the reader is in; its code is then left out (`UnS *-9R4T 6WZ-H`). The check sign stays that of the whole number. */
export function numberOf(w: Where, near?: Where['galaxy']): string {
  const g = digits(packGalaxy(w.galaxy)), parts = [g, ...w.inner ? [digits(packInner(w.inner))] : [], ...w.body ? [bodyText(w.body)] : []], c = classOf(w), sum = check(c + parts.join('-'));
  const home = near && w.inner && digits(packGalaxy(near)) === g;
  return `Un${c} ${[home ? '*' : groups(g), ...w.inner ? [groups(parts[1]!)] : [], ...parts.slice(w.inner ? 2 : 1), sum].join('-')}`;
}

export type Read = { ok: Where; } | { wrong: string };
const tidy = (s: string) => s.toUpperCase().replace(/O/g, '0').replace(/[IL]/g, '1');
function readParts(cls: string, parts: string[], near?: Where['galaxy']): Read {
  if (parts.length < 2 || parts.some(p => !p)) return { wrong: 'Not a whole number' };
  const sum = tidy(parts[parts.length - 1]!), inside = 'SKN'.includes(cls), body = parts.length === (inside ? 4 : 3) ? parts[parts.length - 2]!.toLowerCase() : undefined;
  if (parts.length > (inside ? 4 : 2) || (inside && parts.length < 3) || (body !== undefined && cls !== 'S')) return { wrong: 'Not a whole number' };
  if (parts[0] === '*' && !near) return { wrong: 'This number leaves out its galaxy' };
  const g = parts[0] === '*' ? digits(packGalaxy(near!)) : tidy(parts[0]!), q = inside ? tidy(parts[1]!) : undefined;
  if (g.length > 60 || (q?.length ?? 0) > 60) return { wrong: 'Too long' };
  if (check(cls + [g, ...q ? [q] : [], ...body ? [body] : []].join('-')) !== sum) return { wrong: 'The last sign does not fit: a slip in typing' };
  try {
    const w: Where = { galaxy: unpackGalaxy(number(g)) };
    if (cls === 'C') w.as = 'cluster'; if (cls === 'H') w.as = 'hole';
    if (q) w.inner = unpackInner(number(q));
    if (body) { const b = readBody(body); if (!b) return { wrong: 'No such body' }; w.body = b; }
    // the one way to write it
    if (classOf(w) !== cls || digits(packGalaxy(w.galaxy)) !== g || (q && digits(packInner(w.inner!)) !== q)) return { wrong: 'No such object' };
    return { ok: w };
  } catch { return { wrong: 'No such object' }; }
}
/** Does it look like one of our numbers? */
export const isNumber = (s: string) => /^\s*un\s?[gcsknh][\s:]/i.test(s);
/** Reads a number however it was spaced. With hyphens typed as spaces it can be read in several ways: all that fit are given. */
export function readNumber(s: string, near?: Where['galaxy']): Read[] {
  const m = /^\s*un\s?([gcsknh])[\s:]+(.+?)\s*$/i.exec(s.slice(0, 200).replace(/[\u2010-\u2015\u2212_]/g, '-').replace(/[.,;]+\s*$/, ''));
  if (!m) return [{ wrong: 'Not one of our numbers' }];
  const cls = m[1]!.toUpperCase(), text = m[2]!, whole = readParts(cls, text.split('-').map(p => p.replace(/\s+/g, '')), near);
  if ('ok' in whole || text.includes('-')) return [whole];
  const bits = text.split(/\s+/), fits: Read[] = [], n = bits.length, last = bits[n - 1]!;
  if (n > 14) return [whole];
  for (let a = 1; a < n; a++) for (const tail of [0, 1]) for (const b of 'SKN'.includes(cls) ? Array.from({ length: n }, (_, i) => i) : [a]) {
    const end = n - 1 - tail;
    if (b < a || ('SKN'.includes(cls) ? b !== end || a >= end : a !== end) || end < 1) continue;
    const r = readParts(cls, [bits.slice(0, a).join(''), ...b > a ? [bits.slice(a, b).join('')] : [], ...tail ? [bits[n - 2]!] : [], last], near);
    if ('ok' in r) fits.push(r);
  }
  return fits.length ? fits : [{ wrong: whole && 'wrong' in whole ? 'Hyphens are missing or a sign is wrong' : '' }];
}
