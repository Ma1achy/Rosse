import test from 'node:test';
import assert from 'node:assert/strict';
import { noise, type V3 } from '../../planet-surfaces/core.ts';
import { WORLDS } from '../../planet-surfaces/worlds.ts';
import { type Key, APRON, BLEND, CORE, Land, SIDE, before, closure, colour } from '../land.ts';
import { compare } from '../join.ts';
import { Solver, regular } from '../solve.ts';
import { earthSource } from '../sources.ts';

test('four colours: edge neighbours differ, a map waits only for earlier ones, and rests on no more than its own nine', () => {
  for (const [i, j] of [[4, 6], [5, 6], [4, 7], [5, 7], [0, 0], [63, 63]] as const) { const k: Key = [6, 1, i, j]; for (const b of before(k)) { assert.ok(colour(b[2], b[3]) < colour(i, j)); assert.equal(Math.abs(b[2] - i) + Math.abs(b[3] - j), 1); } const all = closure([k]).filter(q => q[0] === 6); assert.ok(all.length <= 9); for (const q of all) assert.ok(Math.max(Math.abs(q[2] - i), Math.abs(q[3] - j)) <= 1); }
  const order = closure([[9, 1, 45, 51]]), at = new Map(order.map((k, n) => [k.join('-'), n])); for (const k of order) for (const b of before(k)) assert.ok(at.get(b.join('-'))! < at.get(k.join('-'))!);
});
const grid = (W: number, held?: Int32Array, side?: Int32Array) => { const N = W * W, fix = new Uint8Array(N), h = new Float64Array(N); for (let i = 0; i < N; i++) { const x = i % W, y = (i / W) | 0; h[i] = 200 + 80 * noise(x / 9, y / 9, 0.5, 3); if (!x || !y || x === W - 1 || y === W - 1) fix[i] = 2; } return { h, fix, U: new Float32Array(N).fill(50), K: new Float32Array(N).fill(1), run: new Float32Array(N).fill(1), kappa: null, limit: new Float32Array(N).fill(0.8), held, side }; };
test('a neighbour\'s river that weaves out and in again keeps all its water', () => {
  // given ground on the left third; its river runs down column 18, leaves it at rows 20 to 30 for free ground, and comes back
  const W = 56, held = new Int32Array(W * W), f = grid(W, held), wide = 19, way: number[] = []; for (let y = 1; y < W - 1; y++) way.push(y * W + (y > 20 && y < 30 ? 19 : 18));
  for (let y = 1; y < W - 1; y++) for (let x = 1; x < wide; x++) { const c = y * W + x; f.fix[c] = 3; f.h[c] = 60 + (W - y) * 2 + (18 - x) * 3; held[c] = x < 18 ? c + 1 : y >= 20 && y < 29 ? c + W + 1 : c + W; } const end = (W - 2) * W + 18; f.fix[end] = 1; held[end] = end; for (let y = 19; y < 31; y++) f.h[y * W + 19] = 60 + (W - y) * 2 - 0.5;
  const s = new Solver(regular(W, W, (a, b) => Math.hypot(a, b) * 50), f, 2); s.route(); s.gather(null, null); let all = 0; for (let i = 0; i < f.h.length; i++) if (f.fix[i] !== 2) all++;
  assert.equal(s.count, all); assert.equal(s.A[end], all); for (let i = 0; i < f.h.length; i++) if (f.fix[i] === 3) assert.equal(s.rec[i], held[i]);
});
test('a main divide is not crossed, unless ground would drown behind it', () => {
  const W = 60, side = new Int32Array(W * W), f = grid(W, undefined, side); for (let i = 0; i < W * W; i++) side[i] = i % W < 30 ? 1 : 2; const out = [30 * W + 1, 30 * W + W - 2]; for (const c of out) { f.fix[c] = 1; f.h[c] = 0; }
  const s = new Solver(regular(W, W, (a, b) => Math.hypot(a, b) * 50), f, 2); for (let k = 0; k < 20; k++) { s.route(); s.gather(null, null); s.erode(1); } s.route(); s.gather(null, null); let over = 0; for (let i = 0; i < W * W; i++) if (!f.fix[i] && side[s.rec[i]!] !== side[i]) over++; assert.equal(over, 0); assert.ok(Math.abs(s.A[out[0]!]! - (29 * 58)) < 1.5);
  const g = grid(W, undefined, side); g.fix[out[0]!] = 1; g.h[out[0]!] = 0; const t = new Solver(regular(W, W, (a, b) => Math.hypot(a, b) * 50), g, 2); t.route(); t.gather(null, null); assert.equal(t.A[out[0]!], 58 * 58);      // no way out of its own: over the pass it goes
});
test('neighbours agree to the last bit across their blend, rivers too, and no step has moved into the later map', () => {
  const land = new Land(earthSource(WORLDS.earth), 96), a = land.map(3, 1, 6, 4), b = land.map(3, 1, 7, 4), r = compare(a, b, a.dx * a.dx * 300); assert.ok(r.diff.length > 500); assert.equal(Math.max(...r.diff), 0); assert.ok(r.cross > 0); assert.equal(r.lost, 0);
  // mean step across each column of the later map: the column where given ground ends is like the rest
  const step = (x: number) => { let s = 0, n = 0; for (let y = APRON; y < APRON + CORE; y++) { const c = y * SIDE + x, z = b.h[c]!; if (z > 0 && b.h[c - 1]! > 0) { s += Math.abs(z - b.h[c - 1]!); n++; } } return s / Math.max(n, 1); }; let mean = 0; for (let x = 150; x < 250; x++) mean += step(x) / 100; for (let x = APRON + 30; x < APRON + 60; x++) assert.ok(step(x) < 1.6 * mean, `${x}: ${step(x)} beside ${mean}`); void BLEND; void (0 as unknown as V3);
});
test('open sea carries no land ice', () => { const land = new Land(earthSource(WORLDS.earth), 96), m = land.map(6, 1, 11, 41); let sea = 0, ice = 0; for (let c = 0; c < m.h.length; c++) if (m.h[c]! < -5) { sea++; if (m.ice[c]! > 1) ice++; } assert.ok(sea > 5e4, `${sea}`); assert.ok(ice < 0.01 * sea, `${ice} of ${sea}`); });
