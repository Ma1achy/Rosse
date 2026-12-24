/** The ground that decides steps and paths: the same bits in any order, and how far the drawn ground is from it. */
import { expect, it } from 'vitest';
import * as exact from '../../src/photometric/body/land/exact';
import { CELLS, direction, faceOf, texelM } from '../../src/photometric/body/land/cube';
import { Footing } from '../../src/photometric/body/land/footing';
import { unit } from '../../src/photometric/body/land/noise';
import { groundHeight, world } from '../../src/photometric/body/land/relief';
import type { V3 } from '../../src/photometric/body/light';
import { TwinMaker } from '../body/twin';

const land = { seed: 4, gravity: 3.71, oldestGyr: 3.85 }, R = 3.3895e6, w = world(land, R);
const bits = (x: number) => new BigUint64Array(new Float64Array([x]).buffer)[0]!;

it('has its own waves, arcs and powers, right to the last places', () => {
  let off = 0;
  for (let n = 1; n < 4000; n++) { const x = n * 0.00137 - 2.7, y = Math.sin(n * 1.7), p = n * 0.0371;
    off = Math.max(off, Math.abs(exact.atan2(y, x) - Math.atan2(y, x)), Math.abs(exact.tanh(x) - Math.tanh(x)), Math.abs(exact.acos(y) - Math.acos(y)), Math.abs(exact.asin(y) - Math.asin(y)), Math.abs(exact.log2(p) - Math.log2(p)), Math.abs(exact.pow(p, 1.108) / p ** 1.108 - 1)); }
  expect(off).toBeLessThan(1e-13);
});

// The places come from our own sine: with the engine's, place 29 is one bit off between arm64 and x64, and so was the sum (902dadc710c6cb65, df659ae890fdcad0) though the ground was not.
it('gives the same bits in any order, in another world object and after others have been asked', () => {
  const places = Array.from({ length: 60 }, (_, n) => unit([exact.sin(n * 2.1), exact.cos(n * 3.7), exact.sin(n * 5.3 + 1)] as V3)), a = new Footing(w), one = places.map(d => a.at(d));
  const b = new Footing(world(land, R)), two = places.slice().reverse().map(d => b.at(d)).reverse();
  one.forEach((x, n) => { expect(bits(x.height)).toBe(bits(two[n]!.height)); x.rise.forEach((v, k) => expect(bits(v)).toBe(bits(two[n]!.rise[k]!))); });
  // The same number on every machine that runs this test: change it only with the rules.
  let sum = 0n; for (const x of one) for (const v of [x.height, ...x.rise]) sum = (sum * 1099511628211n + bits(v)) & 0xffffffffffffffffn;
  expect(sum.toString(16)).toBe('1b08d83d04e0b436');
  console.log('footing', 'level', a.level, 'cells of', a.cellM.toFixed(3), 'm; sum of its bits', sum.toString(16), process.arch, process.version);
});

it('says what a read costs, and how far the drawn ground is from it', () => {
  const f = new Footing(w), full = groundHeight(w, 25), t = new TwinMaker(w), gaps: number[] = [], drawn: number[] = [], at = (u: number, v: number) => direction(0, u, v);
  let t0 = performance.now(); const N = 200;
  for (let n = 0; n < N; n++) f.at(at(-0.3 + n * 1.3e-3, 0.41 - n * 7e-4)); const cold = (performance.now() - t0) / N;
  // A walk of 100 m, a read every 10 cm.
  t0 = performance.now(); for (let n = 0; n < 1000; n++) f.at(at(0.1371 + n * 0.1 / R, -0.2713)); const walk = (performance.now() - t0) / 1000;
  t0 = performance.now(); for (let n = 0; n < 100000; n++) f.at(at(0.1371 + n % 1000 * 0.1 / R, -0.2713)); const warm = (performance.now() - t0) / 100000;
  for (let n = 0; n < 300; n++) { const d = at(-0.6 + (n * 0.61803) % 1.2, -0.6 + (n * 0.75488) % 1.2); gaps.push(full(d) - f.at(d).height); }
  // The maker's own pages at texels of 3 mm.
  for (const [u, v] of [[0.1371, -0.2713], [-0.4, 0.31]] as const) {
    const level = 25, i = Math.floor((u + 1) / 2 * 2 ** level), j = Math.floor((v + 1) / 2 * 2 ** level), h = t.heights(0, level, i, j);
    for (let y = 0; y <= 64; y += 4) for (let x = 0; x <= 64; x += 4) drawn.push(h[(y + 4) * 72 + x + 4]! - f.at(at((CELLS * i + x) / (32 * 2 ** level) - 1, (CELLS * j + y) / (32 * 2 ** level) - 1)).height);
  }
  const most = (a: number[]) => Math.max(...a.map(Math.abs)), rms = (a: number[]) => Math.sqrt(a.reduce((s, x) => s + x * x, 0) / a.length);
  console.log(`a read of new ground ${cold.toFixed(2)} ms, on a walk ${walk.toFixed(3)} ms, of known ground ${(1000 * warm).toFixed(2)} us; full rules at ${texelM(R, 25).toFixed(4)} m less this: rms ${rms(gaps).toFixed(3)} m, most ${most(gaps).toFixed(3)} m; pages of the maker less this: rms ${rms(drawn).toFixed(3)}, most ${most(drawn).toFixed(3)} m`);
  expect(faceOf(at(0.1, 0.2)).face).toBe(0);
}, 300000);
