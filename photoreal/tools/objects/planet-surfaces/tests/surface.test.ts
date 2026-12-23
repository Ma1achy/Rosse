// node --test "tests/*.test.ts"        Known limits and measured numbers. Each test says what it leans on.
import test from 'node:test';
import assert from 'node:assert/strict';
import { type V3, NOISE_G2, Rand, basis, fbm, lost, mad, ng, noise, noiseAt, normalCdf, normalQuantile, scale, sector, su, sv, fromSector, unit, len } from '../core.ts';
import * as K from '../craters.ts';
import { heightAt } from '../height.ts';
import { Rivers, toSegment } from '../network.ts';
import { SIZE, STORE, Surface, bake, levelFor } from '../pages.ts';
import { F, FIELDS, WORLDS, macro, prepare } from '../worlds.ts';

const near = (a: number, b: number, tol: number, what = '') => assert.ok(Math.abs(a - b) <= tol, `${what} ${a} is not within ${tol} of ${b}`);
const MOON = WORLDS.moon.craters!;

test('noise: unit variance, zero mean, stated slope variance, gradient matches differences', () => {
  const r = new Rand(5); let s = 0, m = 0, g = 0; const N = 300000;
  for (let i = 0; i < N; i++) { const v = noise(r.u() * 1e4, r.u() * 1e4, r.u() * 1e4, 3); s += v * v; m += v; g += ng[0] ** 2 + ng[1] ** 2; }
  near(s / N, 1, 0.02); near(m / N, 0, 0.01); near(g / N / NOISE_G2, 1, 0.03);
  const e = 1e-5; noise(3.3, 4.7, 9.1, 1); const gx = ng[0]; near((noise(3.3 + e, 4.7, 9.1, 1) - noise(3.3 - e, 4.7, 9.1, 1)) / (2 * e), gx, 1e-4);
});

test('frames: 32-bit noise is exact beside the camera when the cell travels apart from the remainder', () => {
  // 1.7 cm octave on an Earth-sized body, points up to 20 m from the camera.
  const f = Math.fround, freq = 60, o: V3 = scale(unit([0.4, -0.7, 0.59]), 6.371e6), cell = o.map(x => Math.floor(x * freq)) as V3, rem = o.map((x, i) => f(x * freq - cell[i]!)) as V3, r = new Rand(2);
  let good = 0, bad = 0;
  for (let i = 0; i < 4000; i++) {
    const d: V3 = [f(20 * (r.u() - 0.5)), f(20 * (r.u() - 0.5)), f(20 * (r.u() - 0.5))];
    const exact = (() => { const q = o.map((x, k) => x * freq + d[k]! * freq) as V3, c = q.map((_, k) => cell[k]! + Math.floor((o[k]! * freq - cell[k]!) + d[k]! * freq)) as V3; return noiseAt(c[0], c[1], c[2], ...(o.map((x, k) => (x * freq - cell[k]!) + d[k]! * freq - (c[k]! - cell[k]!)) as V3), 7); })();
    const a = rem.map((x, k) => f(x + f(d[k]! * freq))) as V3, n = a.map(Math.floor) as V3, rel = noiseAt(cell[0] + n[0], cell[1] + n[1], cell[2] + n[2], f(a[0] - n[0]), f(a[1] - n[1]), f(a[2] - n[2]), 7);
    const q = o.map((x, k) => f(f(f(x) + d[k]!) * freq)) as V3, abs = noise(q[0], q[1], q[2], 7);
    good = Math.max(good, Math.abs(rel - exact)); bad = Math.max(bad, Math.abs(abs - exact));
  }
  assert.ok(good < 2e-3, `origin-relative error ${good}`); assert.ok(bad > 0.5, `absolute error ${bad} should be ruinous`);
});

test('sums of octaves: what is drawn plus what is left out is the same slope variance at every texel', () => {
  const r = new Rand(1), total = [0.5, 2, 8].map(tx => { let s = 0; const N = 6000, e = 0.02; for (let i = 0; i < N; i++) { const p: V3 = [r.u() * 1e4, r.u() * 1e4, r.u() * 1e4], h = (x: number, y: number) => { lost.v = 0; return fbm([p[0] + x, p[1] + y, p[2]], 40, 1, 0.8, tx, 9, 1); }; const a = (h(e, 0) - h(-e, 0)) / (2 * e), b = (h(0, e) - h(0, -e)) / (2 * e); s += a * a + b * b + lost.v; } return s / N; });
  near(total[1]! / total[0]!, 1, 0.06); near(total[2]! / total[0]!, 1, 0.06);
});

test('sectors: round trip, one owner each', () => { const r = new Rand(3); for (let i = 0; i < 2000; i++) { const d = r.dir(), f = sector(d), b = fromSector(f, su, sv); near(len([d[0] - b[0], d[1] - b[1], d[2] - b[2]]), 0, 1e-9); assert.ok(Math.max(Math.abs(su), Math.abs(sv)) <= Math.SQRT1_2 + 1e-12); } });
test('normal quantile inverts the normal distribution', () => { for (const p of [1e-4, 0.01, 0.3, 0.5, 0.9, 0.999]) near(normalCdf(normalQuantile(p)), p, 2e-6); });

test('craters: production is 1 at 1 km, falls with size; age and exposure invert', () => {
  near(K.production(1), 1, 1e-9); for (let D = 0.02; D < 250; D *= 1.5) assert.ok(K.production(D) > K.production(D * 1.5)); near(K.ageOf(K.exposure(3.6)), 3.6, 1e-6);
});
test('craters: wear passes through both published points (Fassett and Thomson 2014)', () => {
  const x = (D: number) => 5.5e3 * 3 / (D * D / 4); near(K.wearLeft(x(1000)), 0.52, 0.01); near(K.wearLeft(x(300)), 0.07, 0.005);
});
test('craters: fresh shapes follow depth 0.2 D when small, shallower past the gravity limit', () => {
  near(K.shape(1000, MOON).depth, 196, 5); assert.ok(K.shape(1e5, MOON).depth / 1e5 < 0.06); near(K.transition(WORLDS.mars.craters!) / 1000, 7.9, 0.3); assert.ok(K.transition(WORLDS.ice.craters!) < 4000);
});
test('craters: lattice draws the stated number and spreads it evenly', () => {
  const n1 = 0.05, R = MOON ? 1.7374e6 : 0, out: K.Crater[] = [], c: V3 = scale(unit([0.3, 0.5, 0.81]), R); K.gather(c, 1.5e5, R, n1, MOON, 77, 2048, out);
  const inside = out.filter(k => len([k.c[0] - c[0], k.c[1] - c[1], k.c[2] - c[2]]) < 1.5e5 && k.R * 2 >= 2048 && k.R * 2 < 4096).length, want = K.density(2048, n1, MOON) * Math.PI * 1.5e5 ** 2;
  assert.ok(Math.abs(inside - want) < 4 * Math.sqrt(want), `${inside} against ${want}`);
});
test('craters: crowding settles at a few per cent to 20 per cent of D^-2 (Gault 1970; full packing is 1.54)', () => {
  for (const D of [64, 256, 1024]) { let s = 0; for (let d = D; d < 1e6; d *= 2) s += K.density(d, K.exposure(4.05), MOON); const q = s * D * D; assert.ok(q > 0.04 && q < 0.2, `N D^2 = ${q} at ${D} m`); }
});
test('craters: a fresh 1 km crater put on flat ground is 0.2 deep and has a rim', () => {
  const k: K.Crater = { c: [1e6, 0, 0], R: 500, n1: 0, ...K.shape(1000, MOON), left: 1, fresh: 0, id: 1, ph: 0, size: 5 }; let lo = 0, hi = 0;
  for (let x = 0; x < 1500; x += 5) { const g: K.Ground = { h: 0, n1: 1, fresh: 0, cover: [] }; K.stamp(k, x, [0, x + 1e-6, 0], 1, g, 1); lo = Math.min(lo, g.h); hi = Math.max(hi, g.h); } near(hi - lo, 196, 8); near(hi, 38, 6);
});

test('rivers: every link runs down or toward a coarser river, never in a loop; distances fall', () => {
  const w = prepare(WORLDS.earth), m = new Float64Array(FIELDS), rv = new Rivers(w.R, 5, 243e3, d => { macro(w, d, m); return m[F.h]!; }), r = new Rand(4); let links = 0;
  for (let t = 0; t < 60; t++) { const p = scale(r.dir(), w.R); for (const n of [0, 1, 2]) for (const s of rv.near(n, p, 0)) { links++; const to = unit(s.to); if (n === 0) { macro(w, to, m); assert.ok(m[F.h]! < s.v); } else assert.ok(rv.nearest(n - 1, s.to).d <= s.v + 1e-6); assert.ok(toSegment(s.p, s) < 1e-6); } }
  assert.ok(links > 200);
});

test('pages: the same point has the same height in neighbours, across sector edges, and alone', () => {
  for (const k of ['moon', 'earth', 'mars', 'ice'] as const) {
    const w = prepare(WORLDS[k]), L = 9, a = bake(w, 4, L, 300, 260), b = bake(w, 4, L, 301, 260); let e = 0; for (let y = 0; y < STORE; y++) e = Math.max(e, Math.abs(a.h[y * STORE + SIZE + 1]! - b.h[y * STORE + 1]!)); const tx = 2 * w.R / (2 ** L * SIZE);
    assert.ok(e < 0.02 * tx, `${k}: step of ${e} m between pages of ${tx} m texels`);
  }
  const w = WORLDS.moon, s = new Surface(w), r = new Rand(9); let e = 0;
  for (let i = 0; i < 12; i++) { const y = (r.u() - 0.5) * 0.9, q = Math.sqrt((1 - y * y) / 2), p = (x: number): V3 => scale(unit([q + x, y, q - x]), w.R); e = Math.max(e, Math.abs(s.read(p(1e-9), 6) - s.read(p(-1e-9), 6))); }
  assert.ok(e < 2 * w.R / (64 * 64) * 0.12, `sector edge step ${e}`);
});
test('levels: height blends without a jump as the texel changes', () => {
  const w = WORLDS.moon, s = new Surface(w), p = scale(unit([0.2, 0.3, 0.93]), w.R); let j = 0, prev = s.height(p, 400);
  for (let t = 400; t > 100; t *= 0.985) { const h = s.height(p, t); j = Math.max(j, Math.abs(h - prev) / t); prev = h; } assert.ok(j < 0.06, `jump ${j} texels`); assert.ok(levelFor(w, 100) > levelFor(w, 200));
});
test('heights repeat exactly from the seed', () => { const d = unit([0.31, -0.2, 0.9]); for (const k of ['earth', 'lava'] as const) assert.equal(heightAt(WORLDS[k], d, 50).h, heightAt(WORLDS[k], d, 50).h); });
void basis; void mad;

test('plate belts have no jumps: neighbours 200 m apart differ little anywhere', () => {
  const w = prepare(WORLDS.earth), r = new Rand(8), m = new Float64Array(FIELDS), q = new Float64Array(FIELDS); let worst = 0;
  for (let i = 0; i < 4000; i++) { const u = r.dir(), v = unit([u[0] + 3e-5 * r.n(), u[1] + 3e-5 * r.n(), u[2] + 3e-5 * r.n()]); macro(w, u, m); macro(w, v, q); worst = Math.max(worst, Math.abs(m[F.relief]! - q[F.relief]!)); } assert.ok(worst < 0.02, `${worst}`);
});
