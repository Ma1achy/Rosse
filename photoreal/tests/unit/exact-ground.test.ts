/** The deciding ground by its three makers, TypeScript, WebAssembly and the plain rules of relief.ts, and blocks made ahead. The Rust crate checks the same sums natively (cargo run --release). */
import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { cases, probe, KINDS } from '../../tools/objects/exact-ground/probe';
import { one } from '../../tools/objects/exact-ground/run';
import { Ahead, type BlocksJob, type BlocksMade, type Port } from '../../src/photometric/body/land/ahead';
import { blocks } from '../../src/photometric/body/land/blocks';
import { Core } from '../../src/photometric/body/land/core';
import { onFace } from '../../src/photometric/body/land/cube';
import { Footing } from '../../src/photometric/body/land/footing';
import { noise, slope, value, Wave } from '../../src/photometric/body/land/noise';
import { firm, sheet, world } from '../../src/photometric/body/land/relief';

const text = readFileSync(new URL('../../tools/objects/exact-ground/cases.txt', import.meta.url), 'utf8'), wasm = readFileSync(new URL('../../src/photometric/body/land/ground.wasm', import.meta.url)), all = cases(text);
const same = (a: ArrayLike<number>, b: ArrayLike<number>) => { let off = Math.abs(a.length - b.length); for (let i = 0; i < a.length; i++) if (!Object.is(a[i], b[i])) off++; return off; };

it.each(all.map((c, n) => [c.name, n] as const))('%s: every sum, by TypeScript and by WebAssembly', async (_, n) => {
  for (let k = 0; k < KINDS.length; k++) for (const w of [undefined, wasm]) expect((await one(text, n, k, w, 7919)).sum).toBe(all[n]!.sums[k]);
});

it('gives the same sum in another order of reading, and after other ground', () => {
  const c = all[0]!, f = new Footing(firm(c.land, c.radiusM));
  for (const k of [5, 3, 1, 0]) expect(probe(f, c.radiusM, k, c.steep, 104729)).toBe(c.sums[k]);
});

it('makes the blocks that the plain rules make', () => {
  let off = 0;
  for (const c of all) {
    const w = world(c.land, c.radiusM), f = new Footing(w), m = f.blocksAcross;
    const names = [...c.steep.slice(0, 6), ...Array.from({ length: 12 }, (_, n) => [n % 6, Math.floor(n * 0.61803 % 1 * m), Math.floor(n * 0.75488 % 1 * m)] as const), [0, 0, 0] as const, [3, m - 1, m - 1] as const];
    for (const [face, a, b] of names) off += same(f.block(face, a, b), sheet(w, face, f.level, 8 * a, 8 * b, 9, 9).h);
  }
  expect(off).toBe(0);
});

it('keeps the corners of a cell of noise without changing it', () => {
  const w = new Wave(-77);
  for (let n = 0; n < 5000; n++) {
    const x = n * 0.0173 - 40, y = 3 - n * 0.0031, z = n * 0.11 - 200, a = noise(x, y, z, -77);
    expect([w.at(x, y, z, true), w.gx, w.gy, w.gz, value(x, y, z, -77)]).toEqual([a, ...slope, a]);
  }
});

it('holds every height of a cell and of a block within its bounds', () => {
  const c = all[1]!, f = new Footing(firm(c.land, c.radiusM));
  for (const [face, a, b] of c.steep) for (let n = 0; n < 300; n++) {
    const at = (k: number, x: number) => (8 * k + x) * 2 / f.across - 1, d = onFace(face, at(a, n * 0.61803 % 1 * 8), at(b, n * 0.75488 % 1 * 8)), h = f.at(d).height, q = f.cell(d);
    for (const { low, high } of [f.bound(q.face, q.i, q.j), f.boundBlock(face, a, b)]) { expect(h).toBeGreaterThanOrEqual(low); expect(h).toBeLessThanOrEqual(high); }
  }
});

it('takes blocks made ahead, by either maker, late and past the edge of a face, and gives the same ground', async () => {
  const c = all[0]!, w = firm(c.land, c.radiusM), core = await Core.from(wasm), plain = new Footing(w);
  for (const make of [blocks(), blocks(core)]) {
    const f = new Footing(w), port: Port = { onmessage: null, terminate() {}, postMessage(job: BlocksJob) { const data: BlocksMade = make(structuredClone(job)); setTimeout(() => port.onmessage?.({ data }), 0); } }, ahead = new Ahead(f, w, port);
    // At the edge between two faces: ground of both is wanted.
    const start = onFace(0, 1 - 3 / f.across, 0.31);
    ahead.near(start, 30);
    while (!ahead.idle) await new Promise(r => setTimeout(r, 1));
    expect(f.wanted(start, 30)).toEqual([]);
    expect(f.maker.made).toBe(0);
    for (let n = 0; n < 400; n++) { const d = onFace(0, 1 + (n - 200) * 0.1 / f.across, 0.31 + (n % 37 - 18) * 0.9 / f.across); expect(f.at(d)).toEqual(plain.at(d)); }
    expect(f.maker.made).toBe(0);
  }
});
