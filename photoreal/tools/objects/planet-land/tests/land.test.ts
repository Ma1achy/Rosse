import test from 'node:test';
import assert from 'node:assert/strict';
import { dexp, dexp2, dlog2, dpow, dsin1 } from '../det.ts';
import { M, Solver, regular } from '../solve.ts';
import { distance, envelope } from '../shape.ts';
import { blur, spline } from '../land.ts';
import { column, bedAt, CYCLE, fold } from '../beds.ts';
import { COVER, lattice } from '../rocks.ts';
import { gullies } from '../detail.ts';
import { len, noise, type V3 } from '../../planet-surfaces/core.ts';

const near = (a: number, b: number, e: number, m = '') => assert.ok(Math.abs(a - b) <= e, `${m} ${a} against ${b}`);
function strip(n: number, dx: number, U: number, G = 0) {            // a long slope one cell wide in effect: walls on both sides
  const W = n, H = 3, N = W * H, fix = new Uint8Array(N).fill(2), f = { h: new Float64Array(N), U: new Float32Array(N).fill(U), K: new Float32Array(N).fill(1), run: new Float32Array(N).fill(dx * dx), kappa: null, limit: new Float32Array(N).fill(1e9), fix };
  for (let x = 1; x < n - 1; x++) fix[W + x] = 0; fix[W + 1] = 1; const s = new Solver(regular(W, H, (a, b) => Math.hypot(a, b) * dx), f, 1, G); s.roof = 1e12; return { f, s, W };
}
test('powers from plain arithmetic match the library', () => { for (const x of [1e-9, 0.3, 1, 1.5, 7, 1e5, 3e12]) { near(dlog2(x), Math.log2(x), 1e-9 * (1 + Math.abs(Math.log2(x)))); near(dpow(x, 0.45) / x ** 0.45, 1, 1e-8); } for (const x of [-20, -0.4, 0, 0.7, 13]) { near(dexp(x) / Math.exp(x), 1, 1e-8); near(dexp2(x) / 2 ** x, 1, 1e-9); near(dsin1(x), Math.sin(2 * Math.PI * x), 1e-8); } });
test('a lone river reaches the balance profile U = K A^m S', () => {
  const dx = 100, n = 60, U = 40, { f, s, W } = strip(n, dx, U); for (let k = 0; k < 400; k++) { s.route(); s.gather(null, null); s.erode(5, 1); }
  for (const x of [5, 20, 50]) { const i = W + x, S = (f.h[i]! - f.h[i - 1]!) / dx; near(S * s.A[i]! ** M / U, 1, 1e-3, 'steepness'); }
  let z = 0; for (let x = 2; x < n - 1; x++) z += U * (dx * dx * (n - 1 - x)) ** -M * dx; near(f.h[W + n - 2]!, z, z * 0.01, 'height by integral');
});
test('deposition steepens a river by 1 + G at balance', () => { const { f, s, W } = strip(40, 100, 30, 0.7); for (let k = 0; k < 400; k++) { s.route(); s.gather(null, null); s.erode(5, 1); } const i = W + 20; near((f.h[i]! - f.h[i - 1]!) / 100 * s.A[i]! ** M / 30, 1.7, 2e-3); });
test('all water leaves through the outlets, and no cell drains uphill', () => {
  const W = 80, N = W * W, fix = new Uint8Array(N), h = new Float64Array(N); for (let i = 0; i < N; i++) { const x = i % W, y = (i / W) | 0; h[i] = 200 + 60 * noise(x / 9, y / 9, 0.5, 3); if (!x || !y || x === W - 1 || y === W - 1) fix[i] = 2; } for (const p of [W + 7, 40 * W + 1, 78 * W + 50]) { fix[p] = 1; h[p] = 0; }
  const f = { h, U: new Float32Array(N).fill(50), K: new Float32Array(N).fill(1), run: new Float32Array(N).fill(2500), kappa: new Float32Array(N).fill(3000), limit: new Float32Array(N).fill(0.8), fix }, s = new Solver(regular(W, W, (a, b) => Math.hypot(a, b) * 50), f, 2);
  for (let k = 0; k < 25; k++) { s.creep(0.5); s.route(); s.gather(null, null); s.erode(1); } let out = 0, land = 0; for (let i = 0; i < N; i++) { if (fix[i] === 1) out += s.A[i]!; if (!fix[i]) land++; } near(out / 2500, land + 3, 1e-6 * land);
  assert.equal(s.count, land + 3); for (let i = 0; i < N; i++) if (!fix[i]) assert.ok(s.fill[i]! >= s.fill[s.rec[i]!]!, 'down');
 
});
test('the same inputs give the same map, bit for bit', () => { const make = () => { const { f, s } = strip(50, 80, 60, 0.4); for (let k = 0; k < 30; k++) { s.route(); s.gather(null, null); s.erode(2); } return f.h; }; assert.deepEqual(make(), make()); });
test('lower envelope and distance are exact', () => {
  const W = 23, H = 17, z = new Float64Array(W * H).fill(1e16), on: [number, number, number][] = [[3, 4, 10], [15, 9, 2], [20, 2, -5], [8, 16, 0]]; for (const [x, y, v] of on) z[y * W + x] = v; const e = envelope(z, W, H, 0.3, 2, 3), d = distance(i => z[i]! < 1e15, W, H, 2, 3);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let a = 1e30, b = 1e30; for (const [X, Y, v] of on) { const q = ((x - X) * 2) ** 2 + ((y - Y) * 3) ** 2; a = Math.min(a, v + 0.3 * q); b = Math.min(b, Math.sqrt(q)); } near(e[y * W + x]!, a, 1e-9); near(d[y * W + x]!, b, 1e-9); }
});
test('blur keeps a constant and the spline keeps a plane', () => { const a = new Float64Array(400).fill(7), b = blur(a, 20, 3); for (const v of b) near(v, 7, 1e-12); const p = Float64Array.from({ length: 400 }, (_, i) => 2 * (i % 20) - 3 * Math.floor(i / 20)); near(spline(p, 20, 7.3, 9.8), 2 * 7.3 - 3 * 9.8, 1e-9); });
test('beds fill the column, repeat, and are continuous across a cut', () => { const c = column(21); let z = 0; for (const b of c.beds) { near(b.top - b.thick, z, 1e-9); z = b.top; } near(z, CYCLE, 1e-9); assert.equal(bedAt(c, -5), bedAt(c, CYCLE - 5)); const p: V3 = [6.3e6, 1e5, 2e5], q: V3 = [6.3e6, 1e5 + 1, 2e5]; near(fold(p, 3e4, 1, 21), fold(q, 3e4 + 1, 1, 21), 1.5); });
test('stones cover the share of ground the counts ask for', () => { const R = 3.39e6, D = 0.5, k = COVER.mars!, q = 1.79 + 0.152 / k, want = k * (Math.exp(-q * D / 2) - Math.exp(-q * D)), u: V3 = [0.3 * R, 0.5 * R, Math.sqrt(1 - 0.34) * R]; let s = 0; lattice('mars', R, 4, D, u, 90, b => { if (len([b.p[0] - u[0], b.p[1] - u[1], b.p[2] - u[2]]) < 80) s += Math.PI * b.r * b.r; }); near(s / (Math.PI * 6400) / want, 1, 0.25); });
test('gullies vanish on level ground and lie down the slope', () => { const p: V3 = [1e5, 2e5, 3e5], n: V3 = [0, 0, 1]; assert.equal(gullies(p, n, [0, 0, 0], 200, 1, 2, 5, 1), 0); let along = 0, across = 0; for (let i = 0; i < 400; i++) { const a: V3 = [i * 7.7, i * 3.1, 0], g: V3 = [0.8, 0, 0], h = (x: number, y: number) => gullies([a[0] + x, a[1] + y, 0], n, g, 60, 1, 40, 5, 1); along += (h(3, 0) - h(-3, 0)) ** 2; across += (h(0, 3) - h(0, -3)) ** 2; } assert.ok(across > 6 * along, `${across / along}`); });
test('neighbouring maps meet: no wall where two of them, or two of their parents, join', async () => {
  const { Land } = await import('../land.ts'), { earthSource } = await import('../sources.ts'), { WORLDS } = await import('../../planet-surfaces/worlds.ts'), land = new Land(earthSource(WORLDS.earth), 96);
  // sector 1, on the join of two level 3 maps, over hills: steps across it are no larger than steps beside it
  const R = land.s.R, step = 900 / R; for (const v of [-0.31, -0.33]) { let worst = 0, sum = 0, k = 0; for (let i = -200; i < 200; i++) { const a = land.field(3, 1, 0.25 + i * step, v), b = land.field(3, 1, 0.25 + (i + 1) * step, v), d = Math.abs(a - b); worst = Math.max(worst, d); sum += d; k++; } assert.ok(worst < 900 * 0.6, `${worst}`); assert.ok(worst < 14 * sum / k + 30, `${worst} beside ${sum / k}`); }
});
test('a large river of a coarse map is there in the finer map below it', async () => {
  const { Land, SIDE, APRON, CORE } = await import('../land.ts'), { earthSource } = await import('../sources.ts'), { WORLDS } = await import('../../planet-surfaces/worlds.ts'), land = new Land(earthSource(WORLDS.earth), 96), P = land.map(3, 1, 6, 4);
  // the four 64 x 64 blocks away from the rim with the most water; at least three must keep it (parents may disagree at their joins)
  const best: { a: number; i: number; j: number }[] = []; for (let j = 1; j < 7; j++) for (let i = 1; i < 7; i++) { let a = 0; for (let y = 8; y < 56; y++) for (let x = 8; x < 56; x++) { const c = (APRON + j * 64 + y) * SIDE + APRON + i * 64 + x; if (P.h[c]! > 5) a = Math.max(a, P.A[c]!); } best.push({ a, i, j }); } best.sort((p, q) => q.a - p.a);
  let kept = 0; for (const b of best.slice(0, 4)) { const m = land.map(6, 1, P.i * 8 + b.i, P.j * 8 + b.j); let a = 0; for (let y = APRON; y < APRON + CORE; y++) for (let x = APRON; x < APRON + CORE; x++) a = Math.max(a, m.A[y * SIDE + x]!); if (a > 0.5 * b.a) kept++; } assert.ok(kept >= 3, `${kept} of 4`);
});
test('no ice stands on the sea floor', async () => {
  const { Land, SIDE, APRON } = await import('../land.ts'), { earthSource } = await import('../sources.ts'), { WORLDS } = await import('../../planet-surfaces/worlds.ts'), land = new Land(earthSource(WORLDS.earth), 96);
  let m = null; for (let j = 0; j < 8 && !m; j++) for (let i = 0; i < 8 && !m; i++) { const P = land.map(3, 1, i, j); for (let b = 0; b < 64 && !m; b++) { let s = 0; for (let y = 4; y < 64; y += 8) for (let x = 4; x < 64; x += 8) s += +(P.h[(APRON + (b >> 3) * 64 + y) * SIDE + APRON + (b & 7) * 64 + x]! < -20); if (s > 20 && s < 44) m = land.map(6, 1, i * 8 + (b & 7), j * 8 + (b >> 3)); } }
  let sea = 0, ice = 0; for (let c = 0; c < SIDE * SIDE; c++) if (m!.h[c]! < -5) { sea++; if (m!.ice[c]! > 1) ice++; } assert.ok(sea > 0.1 * SIDE * SIDE, `${sea}`); assert.ok(ice < 0.02 * sea, `${ice} of ${sea}`);
});
