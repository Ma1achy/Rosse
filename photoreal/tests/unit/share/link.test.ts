import { describe, expect, it } from 'vitest';
import { BitReader, BitWriter, Damaged, crc32c, from10, from62, to10, to62 } from '../../../src/share/bits';
import { digitsHash, exactHash, link, readText } from '../../../src/share/link';
import { LIMIT, TooLong, pack, unpack, withoutPlace, type ShareRecord } from '../../../src/share/record';
import { LETTERS32, readShortCode, shortBits, shortCode, spaced, type ShortPlace } from '../../../src/share/short';
import { fromPicture, toPicture } from '../../../src/share/picture-record';
import { EDITED, EXAMPLES } from '../../../src/share/scenes';
import { SETTINGS } from '../../../src/share/tables';
import { GF256, checks, mend } from '../../../src/share/rs';
import { BASE, address, dice, randomRecord, type Dice } from './random';

/** Angle between two rotations. */
const apart = (a: readonly number[], b: readonly number[]) => 2 * Math.asin(Math.min(1, Math.min(Math.hypot(...a.map((x, i) => x - b[i]!)), Math.hypot(...a.map((x, i) => x + b[i]!))) / 2)) * 2;
const pixel = (r: ShareRecord) => 2 * Math.tan(r.fov * Math.PI / 360) / 2160;

describe('bits', () => {
  it('knows the published check value of CRC-32C', () => expect(crc32c(new TextEncoder().encode('123456789'))).toBe(0xe3069283));
  it('turns any bytes into letters or digits and back', () => {
    const d = dice(1);
    for (let n = 0; n < 200; n++) { const b = Uint8Array.from({ length: n }, () => d.some(0.2) ? 0 : d.below(256)); expect(from62(to62(b))).toEqual(b); expect(from10(to10(b))).toEqual(b); }
    expect(to62(new Uint8Array(32).fill(255))).toHaveLength(43);
  });
  it('refuses numbers that are not in their shortest form', () => {
    expect(() => new BitReader(new BitWriter().bit(1).uint(3, 4).bit(0).uint(0, 4).bytes()).vary()).toThrow(Damaged);
  });
});

describe('Reed-Solomon', () => it('mends up to half its checks and owns up beyond', () => {
  const d = dice(5);
  let silent = 0;
  for (let k = 0; k < 600; k++) {
    const data = Uint8Array.from({ length: 24 }, () => d.below(256)), word = Uint8Array.of(...data, ...checks(GF256, data, 24)), hurt = word.slice(), n = d.below(17);
    for (const i of [...word.keys()].sort(() => d.next() - 0.5).slice(0, n)) hurt[i]! ^= 1 + d.below(255);
    const got = mend(GF256, hurt, 24);
    if (n <= 12) { expect(got).toBe(n); expect(hurt).toEqual(word); } else if (got >= 0) silent++;
  }
  expect(silent).toBe(0);
}));

describe('exact links', () => {
  it('gives 3000 random views back, to a 16th of a pixel in direction and bit for bit elsewhere', () => {
    const d = dice(2);
    for (let k = 0; k < 3000; k++) {
      const r = randomRecord(d), b = pack(r), got = unpack(b);
      expect(got.notes).toEqual([]);
      expect(apart(got.record.turn!, r.turn!)).toBeLessThan(Math.min(pixel(r), 0.1) / 16);
      const { settings, turn: _, ...rest } = r, { settings: s2, turn: __, ...rest2 } = got.record;
      expect(rest2).toEqual(rest);
      expect(s2 ?? []).toEqual([...(settings ?? [])].sort((a, b) => a[0] - b[0]));
      if (b.length <= LIMIT.link) { const t = readText(link(BASE, exactHash(r))); expect(t.ok && t.found.record).toEqual(got.record); }
    }
  });
  it('keeps the place to a 32nd of a pixel at the nearest thing', () => {
    for (const e of EXAMPLES) {
      const got = unpack(pack(e.record, { clearance: e.clearance })).record;
      const off = Math.hypot(...got.place!.offset.map((x, i) => x - e.record.place!.offset[i]!));
      expect(off / e.clearance).toBeLessThan(pixel(e.record) / 32);
    }
  });
  it('survives what messengers do to text', () => {
    for (const e of EXAMPLES) {
      const url = link(BASE, exactHash(e.record, { clearance: e.clearance })), want = unpack(pack(e.record, { clearance: e.clearance })).record;
      const wrap = (n: number, by: string) => url.slice(0, 40) + url.slice(40).replace(new RegExp(`.{${n}}`, 'g'), '$&' + by);
      for (const t of [url, url + '.', url + ').', `<${url}>`, `"${url}"`, `Look at this: ${url} It is lovely!`, `${url}\nseen today`, wrap(30, '\n'), wrap(76, '\r\n> '), wrap(20, '\u200b'), wrap(25, '\u00ad'), encodeURI(wrap(30, '\n')), url.replace('#', '%23'), url + '&fbclid=IwAR0x', url.slice(url.indexOf('#'))]) {
        const got = readText(t);
        expect(got.ok && got.found.record, t).toEqual(want);
      }
    }
  });
  it('a cut link opens the right place or none, and says how much is missing', () => {
    let opened = 0;
    for (const e of EXAMPLES) {
      const url = link(BASE, exactHash(e.record)), want = unpack(pack(e.record)).record;
      for (let n = BASE.length + 4; n < url.length; n += 3) {
        const got = readText(url.slice(0, n));
        if (got.ok) { opened++; expect(got.found.record.place).toEqual(want.place); expect(got.found.record.turn).toEqual(want.turn); expect(got.found.notes[0]!.key).toBe('cut-short'); } else expect(got.missing).toBe(url.length - n);
      }
    }
    expect(opened).toBeGreaterThan(50);
  });
  it('never opens a damaged link at another place', () => {
    const d = dice(7), all = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';
    let refused = 0;
    const cases = EXAMPLES.map(e => ({ h: exactHash(e.record), place: JSON.stringify(unpack(pack(e.record)).record.place) }));
    for (let k = 0; k < 60_000; k++) {
      const c = cases[k % cases.length]!, s = [...c.h];
      for (let n = 1 + d.below(4); n > 0; n--) s[2 + d.below(s.length - 2)] = all[d.below(62)]!;
      if (d.some(0.2)) { const i = 2 + d.below(s.length - 3); [s[i], s[i + 1]] = [s[i + 1]!, s[i]!]; }
      if (d.some(0.1)) s.splice(2 + d.below(s.length - 2), 1);
      const got = readText(s.join(''));
      if (got.ok) expect(JSON.stringify(got.found.record.place)).toBe(c.place); else refused++;
    }
    expect(refused).toBeGreaterThan(20_000);
  });
  it('opens another world version with a note, and a newer part without it', () => {
    const got = unpack(pack({ ...EXAMPLES[0]!.record, world: 9 }));
    expect(got.record.world).toBe(9); expect(got.notes[0]!.key).toBe('other-world');
    const b = [...pack({ ...EXAMPLES[13]!.record, edits: undefined })].slice(0, -4).concat([77, 2, 1, 2]), c = crc32c(Uint8Array.from(b));
    const newer = unpack(Uint8Array.from([...b, c >>> 24, (c >>> 16) & 255, (c >>> 8) & 255, c & 255]));
    expect(newer.notes.map(n => n.key)).toEqual(['newer-part']); expect(newer.record.settings).toHaveLength(12);
    const format2 = pack(EXAMPLES[0]!.record); format2[0] = 0x28;
    expect(() => unpack(format2)).toThrow('newer version');
  });
  it('tells the sender when the edits do not fit, and a file holds them', () => {
    const r: ShareRecord = { ...EDITED.record, edits: Array.from({ length: 900 }, (_, i) => ({ at: EDITED.record.place!.at, setting: i, value: Math.PI * i })) };
    expect(() => exactHash(r)).toThrow(TooLong);
    expect(unpack(pack(r)).record.edits).toHaveLength(900);
  });
  it('can leave the place out, and then nothing of it is left', () => {
    for (const e of EXAMPLES) {
      const r = unpack(pack(withoutPlace(e.record))).record;
      expect(r.place ?? r.turn ?? r.time ?? r.journey ?? r.edits).toBeUndefined(); expect(r.seed).toEqual({ hi: 0, lo: 1 });
      expect((r.settings ?? []).every(([k]) => SETTINGS[k]!.startsWith('view.'))).toBe(true);
    }
  });
  it('refuses text that could be more than a name', () => {
    const at = EXAMPLES[0]!.short!.at, base = EXAMPLES[0]!.record;
    for (const s of ['<b>x</b>', 'a.example', 'https://x', 'a\u202eb', 'line\nbreak', 'x'.repeat(49), 'a\u0301\u0301\u0301\u0301\u0301', ' x', '$(x)', '`x`']) expect(() => pack({ ...base, edits: [{ at, rename: s }] }), s).toThrow(RangeError);
  });
});

it('goes to the record of a picture and back', () => {
  const d = dice(21);
  let kept = 0;
  for (let k = 0; k < 2000; k++) {
    const r = randomRecord(d);
    let c; try { c = toPicture(r); } catch (e) { expect(e).toBeInstanceOf(RangeError); continue; }
    kept++;
    const b = fromPicture(c, r.fov); expect(b.place!.at).toEqual(r.place!.at); expect(b.place!.offset).toEqual(r.place!.offset); expect(b.seed).toEqual(r.seed); expect(b.time!.seconds).toBe(r.time!.seconds); expect(b.time!.parts).toBe(r.time!.parts);
  }
  expect(kept).toBeGreaterThan(1200);
});

describe('short codes', () => {
  const random = (d: Dice): ShortPlace => ({ world: 1, seed: d.some(0.5) ? { hi: 0, lo: 1 } : { hi: d.below(2 ** 32), lo: d.below(2 ** 32) }, at: address(d, false), fov: 60, hours: d.some(0.5) ? 0 : d.below(1e9) - 5e8,
    view: d.some(0.5) ? { kind: 'round', radii: 1.05 * 2 ** (d.below(40) / 4), lat: d.next() * 180 - 90, lon: d.next() * 360 - 180 } : { kind: 'ground', lat: d.next() * 180 - 90, lon: d.next() * 360 - 180, height: 0.002, heading: 3, pitch: 1 } });
  it('gives the object back exactly and the view to its rounding', () => {
    const d = dice(11);
    let long = 0;
    for (let k = 0; k < 3000; k++) {
      const p = random(d);
      if (shortBits(p).bits > 260) { long++; expect(() => shortCode(p)).toThrow('too long'); continue; }
      const got = readShortCode(shortCode(p)).short;
      expect(got.at).toEqual(p.at); expect(got.seed).toEqual(p.seed); expect(got.hours).toBe(p.hours); expect(got.view.kind).toBe(p.view.kind);
      expect(Math.abs(got.view.lat - p.view.lat)).toBeLessThan(3); expect(Math.abs(((got.view.lon - p.view.lon + 540) % 360) - 180)).toBeLessThan(2.9);
    }
    expect(long).toBeLessThan(300); // a 64-bit seed, a deep level and a 53-bit star at once
  });
  it('reads it typed badly but rightly', () => {
    const p = EXAMPLES[14]!.short!, code = shortCode(p);
    for (const t of [code, code.toLowerCase(), spaced(code), spaced(code).replace(/-/g, ' '), code.replace(/0/g, 'O').replace(/1/g, 'l'), `${BASE}#C${code}.`, `https://s.example/~C${code}`, `Go to ${BASE}#C${spaced(code)}, it is fine`]) {
      const got = readText(t); expect(got.ok && got.found.short?.at, t).toEqual(p.at);
    }
  });
  it('notices every one to five wrong letters and every swap of neighbours', () => {
    const d = dice(3), codes = EXAMPLES.flatMap(e => e.short ? [shortCode(e.short)] : []);
    for (let k = 0; k < 40_000; k++) {
      const s = [...codes[k % codes.length]!], from = s.join(''), swap = d.some(0.3), i = d.below(s.length - 1);
      if (swap) [s[i], s[i + 1]] = [s[i + 1]!, s[i]!]; else for (let n = 1 + d.below(5); n > 0; n--) s[d.below(s.length)] = LETTERS32[d.below(32)]!;
      if (s.join('') !== from) expect(readText(s.join('')).ok).toBe(false);
    }
  });
});

it('measured lengths', () => {
  const rows = EXAMPLES.map(e => { const x = exactHash(e.record, { clearance: e.clearance }), s = e.short ? shortCode(e.short) : ''; return `| ${e.name}${e.made ? ' *' : ''} | ${pack(e.record, { clearance: e.clearance }).length} | ${x.length} | ${BASE.length + x.length} | ${s.length || 'none'} | ${s ? BASE.length + 2 + s.length : 'none'} | ${digitsHash(e.record, { clearance: e.clearance }).length - 2} |`; });
  if (process.env.SHARE_TABLE) console.log(['| Scene | bytes | exact, after the address | whole exact link | short code | whole short link | digits in a QR code |', '|---|---|---|---|---|---|---|', ...rows].join('\n'));
  for (const e of EXAMPLES.slice(0, 12)) expect(exactHash(e.record, { clearance: e.clearance }).length).toBeLessThan(90);
});
