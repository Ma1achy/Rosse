import { describe, expect, it } from 'vitest';
import { Damaged, crc32c } from '../../../src/share/bits';
import { readText } from '../../../src/share/link';
import { LIMIT, pack, unpack } from '../../../src/share/record';
import { EXAMPLES } from '../../../src/share/scenes';
import { LETTERS32, readShortCode } from '../../../src/share/short';
import { dice } from './random';

describe('untrusted input', () => {
  it('finds nothing in a million random links and codes, and never throws', () => {
    const d = dice(99), all = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';
    let found = 0;
    for (let k = 0; k < 500_000; k++) {
      // Skips the letters and goes straight to the check, with a head that is as right as it can be.
      const b = new Uint8Array(20 + d.below(40)); for (let i = 0; i < b.length; i++) b[i] = d.below(256);
      b[0] = 0x18; b[1] = b.length - 6;
      try { unpack(b); found++; } catch (e) { if (!(e instanceof Damaged)) throw e; }
    }
    for (let k = 0; k < 500_000; k++) { let s = ''; for (let n = 14 + d.below(14); n > 0; n--) s += LETTERS32[d.below(32)]!; try { readShortCode(s); found++; } catch (e) { if (!(e instanceof Damaged)) throw e; } }
    expect(found).toBe(0);
    for (let k = 0; k < 3000; k++) { let s = '#' + 'XNC'[d.below(3)]; for (let n = d.below(300); n > 0; n--) s += d.some(0.9) ? all[d.below(62)]! : String.fromCharCode(d.below(65536)); expect(readText(s).ok).toBe(false); }
  });
  it('a right check does not make a wrong content safe: every reader stays inside its limits', () => {
    const d = dice(17);
    let fine = 0;
    for (let k = 0; k < 60_000; k++) {
      const src = pack(EXAMPLES[k % EXAMPLES.length]!.record), end = 2 + src[1]!, b = src.slice();
      const seal = (at: number) => { const c = crc32c(b, at); b.set([c >>> 24, (c >>> 16) & 255, (c >>> 8) & 255, c & 255], at); };
      for (let n = 1 + d.below(4); n > 0; n--) b[2 + d.below(b.length - 2)] = d.below(256);
      if (b[0]! & 4) seal(b.length - 4);
      seal(end); if (b[0]! & 4) seal(b.length - 4);
      try { const { record } = unpack(b); fine++; expect(record.place!.offset.every(Number.isFinite)).toBe(true); expect((record.edits ?? []).length).toBeLessThanOrEqual(LIMIT.edits); } catch (e) { if (!(e instanceof Damaged)) throw e; }
    }
    expect(fine).toBeGreaterThan(1000);
  });
  it('is quick on long and hostile text', () => {
    const t = performance.now();
    for (const s of ['#X'.repeat(90_000), '#C' + 'A'.repeat(190_000), '#N' + '9'.repeat(190_000), '#'.repeat(200_000), '#Xzz' + 'z'.repeat(190_000), 'x'.repeat(1e6)]) expect(readText(s).ok).toBe(false);
    expect(performance.now() - t).toBeLessThan(3000);
  });
});
