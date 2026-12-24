import { describe, expect, it } from 'vitest';
import { cellOf, digits, FAMILIES, fromBytes, packGalaxy, readBody, bodyText, shellOf, SIGNS, toBytes, unpackGalaxy, type Body, type Where } from '../../src/names/pack';
import { check, numberOf, readNumber } from '../../src/names/number';
import type { Vec3 } from '../../src/universe/interface';

let s = 7;
const rnd = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }, int = (n: number) => Math.floor(rnd() * n);
const cell = (r: number): Vec3 => [int(2 * r + 1) - r, int(2 * r + 1) - r, int(2 * r + 1) - r];
function any(): Where {
  const w: Where = { galaxy: { level: 6 + int(7), cell: cell(10 ** int(9)), path: [int(12), ...Array.from({ length: int(3) }, () => (4096 + 64 * int(80) + int(15)) * 4096 + int(5))] } }, t = int(8);
  if (t === 0) w.as = 'cluster'; if (t === 1) w.as = 'hole';
  if (t > 2) w.inner = { family: FAMILIES[int(FAMILIES.length)]!, cell: cell(5 ** int(6)), index: int(3) ? int(8) : int(5000) };
  if (w.inner && FAMILIES.indexOf(w.inner.family) < 11 && int(2)) {
    const b: Body = {}, k = int(5);
    if (k === 0) b.star = 1 + int(3); else { b.planet = int(16); if (k > 1 && int(2)) b.moon = 1 + int(90); if (k === 2) b.ring = 0; if (k === 3) b.place = 1 + int(400); if (k === 4) { const depth = int(25); b.point = { face: int(6), depth, x: int(2 ** depth), y: int(2 ** depth) }; } }
    w.body = b;
  }
  return w;
}
const read = (t: string, near?: Where['galaxy']) => { const r = readNumber(t, near); return r.length === 1 && 'ok' in r[0]! ? r[0].ok : null; };

describe('packing', () => {
  it('counts every cell once, nearest shells first', () => {
    const seen = new Set<bigint>();
    for (let x = -4; x <= 4; x++) for (let y = -4; y <= 4; y++) for (let z = -4; z <= 4; z++) { const n = shellOf([x, y, z]); expect(cellOf(n)).toEqual([x, y, z]); seen.add(n); }
    expect(seen.size).toBe(729); expect([...seen].every(n => n >= 0n && n < 729n)).toBe(true);
    for (let i = 0; i < 2000; i++) { const c = cell(10 ** int(15)); expect(cellOf(shellOf(c)).map(v => v + 0)).toEqual(c.map(v => v + 0)); }
  });
  it('gives any address back, as text and as bytes', () => {
    for (let i = 0; i < 20000; i++) { const w = any(), t = numberOf(w); expect(read(t), t).toEqual(w); expect(fromBytes(toBytes(w))).toEqual(w); }
  });
  it('refuses broken bytes without hanging', () => {
    for (let i = 0; i < 20000; i++) { const b = Uint8Array.from({ length: int(24) }, () => int(256)); try { const w = fromBytes(b); expect(fromBytes(toBytes(w))).toEqual(w); } catch (e) { expect(e).toBeInstanceOf(RangeError); } }
  });
  it('reads bodies one way only', () => { for (const t of ['c', 'c2', 's2', 'x14m3', 'br', 'dp12', 'e1p4']) expect(bodyText(readBody(t)!)).toBe(t); for (const t of ['', 'z', '2', 'c0', 'c02', 'pp', 'q', 'cq!']) expect(readBody(t)).toBeNull(); });
});
describe('numbers', () => {
  it('forgive case, spacing and look-alike signs', () => {
    for (let i = 0; i < 3000; i++) { const w = any(), t = numberOf(w); expect(read(t.toLowerCase().replace(/ /g, '  ').replace('  ', ' '))).toEqual(w); expect(read(t.slice(0, 4) + t.slice(4).replace(/ /g, '').replace(/-([^-]*)$/, '–$1') + '.')).toEqual(w); }
    const w: Where = { galaxy: { level: 9, cell: [1, 0, 0], path: [0] } };
    expect(read(numberOf(w).replace(/0/g, 'o').replace(/1/g, 'l'))).toEqual(w);
  });
  it('can be read with every hyphen typed as a space: the right one is among few', () => {
    let most = 0;
    for (let i = 0; i < 3000; i++) { const w = any(), r = readNumber(numberOf(w).replace(/-/g, ' ')); expect(r).toContainEqual({ ok: w }); most = Math.max(most, r.length); }
    expect(most).toBeLessThan(5);
  });
  it('catch every single slip and every swap of neighbours', () => {
    let tried = 0, body = 0;
    for (let i = 0; i < 1500; i++) {
      const w = any(), t = numberOf(w), start = 4;
      if (w.body) body++;
      for (let k = start; k < t.length; k++) {
        if (!SIGNS.includes(t[k]!.toUpperCase())) continue;
        const wrong = t.slice(0, k) + SIGNS[int(32)] + t.slice(k + 1);
        if (wrong.toUpperCase() !== t.toUpperCase()) { tried++; expect(read(wrong), `${t} ${wrong}`).toBeNull(); }
        if (SIGNS.includes(t[k + 1]?.toUpperCase() ?? '?') && t[k + 1]!.toUpperCase() !== t[k]!.toUpperCase()) { tried++; expect(read(t.slice(0, k) + t[k + 1] + t[k] + t.slice(k + 2)), t).toBeNull(); }
      }
    }
    expect(tried).toBeGreaterThan(20000); expect(body).toBeGreaterThan(100);
  });
  it('let one random line in thirty-two or fewer through', () => {
    let through = 0;
    for (let i = 0; i < 20000; i++) if (read(`UnS ${Array.from({ length: 9 }, () => SIGNS[int(32)]).join('')}-${Array.from({ length: 8 }, () => SIGNS[int(32)]).join('')}-${SIGNS[int(32)]}`)) through++;
    expect(through / 20000).toBeLessThan(1 / 32);
  });
  it('leave out the galaxy one is in, and know when it is another', () => {
    const w: Where = { galaxy: { level: 10, cell: [107, 334, 77], path: [0] }, inner: { family: 'sunlike star', cell: [900, -1200, 20], index: 1 } }, short = numberOf(w, w.galaxy);
    expect(short.length).toBeLessThan(numberOf(w).length); expect(read(short, w.galaxy)).toEqual(w); expect(read(short)).toBeNull();
    let taken = 0; for (let i = 0; i < 640; i++) if (read(short, { ...w.galaxy, cell: [i, 5, 5] })) taken++;
    expect(taken).toBeLessThan(45);
  });
  it('have the length the address needs', () => {
    expect(digits(packGalaxy({ level: 9, cell: [40, 173, 50], path: [1] })).length).toBeLessThanOrEqual(7);
    expect(digits(packGalaxy({ level: 12, cell: [112000, 90000, 4000], path: [0] })).length).toBeLessThanOrEqual(13);
    expect(unpackGalaxy(0n)).toEqual({ level: 6, cell: [0, 0, 0], path: [0] }); expect(check('G0')).toHaveLength(1);
  });
});
