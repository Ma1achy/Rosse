import { describe, expect, it } from 'vitest';
import { exactHash, link, readText, shortHash } from '../../../src/share/link';
import { qr, type Matrix } from '../../../src/share/qr';
import { readQr } from '../../../src/share/qr-read';
import { EXAMPLES } from '../../../src/share/scenes';
import { grey, type Grey } from '../../../src/share/see';
import { readStrip, strip } from '../../../src/share/strip';
import { BASE, dice } from './random';

/** Draws a matrix turned and scaled, with noise, on a noisy ground. */
function scene(m: Matrix & { width?: number; height?: number }, o: { scale: number; turn?: number; noise?: number; ink?: number; paper?: number }, seed = 1): Grey {
  const d = dice(seed), mw = m.width ?? m.size, mh = m.height ?? m.size, w = Math.ceil(Math.hypot(mw, mh) * o.scale + 80), h = Math.ceil((o.turn ? Math.hypot(mw, mh) : mh) * o.scale + 80), v = new Uint8Array(w * h);
  const c = Math.cos(o.turn ?? 0), s = Math.sin(o.turn ?? 0), ink = o.ink ?? 20, paper = o.paper ?? 235;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let sum = 0;
    for (let k = 0; k < 4; k++) { const px = x + (k & 1) / 2 + 0.25 - w / 2, py = y + (k >> 1) / 2 + 0.25 - h / 2, i = Math.floor((px * c + py * s) / o.scale + mw / 2), j = Math.floor((-px * s + py * c) / o.scale + mh / 2); sum += i >= 0 && j >= 0 && i < mw && j < mh && m.dark[j * mw + i] ? ink : paper; }
    v[y * w + x] = Math.max(0, Math.min(255, sum / 4 + (d.next() - 0.5) * 2 * (o.noise ?? 0)));
  }
  return { w, h, v };
}
describe('QR code', () => {
  it('reads our own codes back at every turn and several sizes', () => {
    for (const [i, e] of EXAMPLES.entries()) {
      const text = link(BASE, i % 2 && e.short ? shortHash(e.short) : exactHash(e.record, { clearance: e.clearance }));
      expect(readQr(scene(qr(text), { scale: 3 + (i % 4), turn: i * 0.37, noise: 20 }, i)), e.name).toBe(text);
    }
  });
  it('reads one with bright modules on dark', () => { const t = link(BASE, shortHash(EXAMPLES[0]!.short!)); expect(readQr(scene(qr(t), { scale: 4, ink: 200, paper: 10 }))).toBe(t); });
});
describe('printed strip', () => {
  const all = EXAMPLES.filter(e => e.short);
  it('reads every example, either way up, from 2.5 pixels a dot', () => {
    for (const [i, e] of all.entries()) for (const turn of [0, Math.PI, 0.05 * i]) {
      const got = readStrip(scene(strip(e.short!), { scale: 2.5 + (i % 5) * 1.3, turn, noise: 25, ink: 180, paper: 12 }, i));
      expect(got?.short.at, `${e.name} ${turn}`).toEqual(e.short!.at);
    }
  });
  it('never gives a wrong place, however much is covered', () => {
    const d = dice(4);
    let read = 0, lost = 0;
    for (let k = 0; k < 300; k++) {
      const e = all[k % all.length]!, g = scene(strip(e.short!), { scale: 3, noise: 30, ink: 180, paper: 12 }, k), cover = d.next() * 0.6;
      const x0 = 40 + 24 + Math.floor(d.next() * 100);
      for (let y = 0; y < g.h; y++) for (let x = x0; x < Math.min(g.w - 70, x0 + cover * g.w); x++) g.v[y * g.w + x] = d.below(256);
      const got = readStrip(g);
      if (got) { read++; expect(got.short.at).toEqual(e.short!.at); } else lost++;
    }
    expect(read).toBeGreaterThan(50); expect(lost).toBeGreaterThan(50);
  });
});
it('finds nothing in noise, stripes and a sheet of targets, in bounded time', () => {
  const d = dice(8), w = 900, h = 600, fill = (f: (x: number, y: number) => number): Grey => ({ w, h, v: Uint8Array.from({ length: w * h }, (_, i) => f(i % w, Math.floor(i / w))) });
  const many = strip(all0()).dark;
  function all0() { return EXAMPLES[0]!.short!; }
  for (const g of [fill(() => d.below(256)), fill(x => x % 14 < 7 ? 0 : 255), fill(() => 0), fill((x, y) => many[(Math.floor(y / 3) % 7) * 72 + Math.floor(x / 3) % 7] && Math.floor(y / 3) % 9 < 7 && Math.floor(x / 3) % 9 < 7 ? 255 : 0)]) {
    const t = performance.now();
    expect(readStrip(g)).toBeNull(); expect(readText(readQr(g) ?? '').ok).toBe(false);
    expect(performance.now() - t).toBeLessThan(8000);
  }
  expect(() => grey(new Uint8Array(4), 1e6, 1e6)).toThrow(RangeError);
});
