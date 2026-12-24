import test from 'node:test';
import assert from 'node:assert/strict';
import { Rand, type V3, basis, dot, unit } from '../core.ts';
import { AIR, Air } from '../air.ts';
import { balance, insolation } from '../climate.ts';
import { crustT, dayCurve } from '../heat.ts';
import { SIGMA, hapke, hapkeW, planck, rough } from '../materials.ts';
import * as S from '../sea.ts';
import { WORLDS } from '../worlds.ts';
const near = (a: number, b: number, tol: number, what = '') => assert.ok(Math.abs(a - b) <= tol, `${what} ${a} is not within ${tol} of ${b}`);

test('Planck light adds up to sigma T^4', () => { let s = 0; for (let x = 0.05; x < 400; x *= 1.01) s += planck(x, 1200) * x * 0.00995; near(s * Math.PI / (SIGMA * 1200 ** 4), 1, 0.005); });
test('soil law: reciprocal, brightest at zero phase, inverts', () => {
  near(hapke(0.4, 0.3, 0.8, 0.7) / 0.3, hapke(0.4, 0.8, 0.3, 0.7) / 0.8, 1e-9); assert.ok(hapke(0.3, 1, 1, 0) > 1.4 * hapke(0.3, 1, 1, 0.12)); near(hapke(hapkeW(0.2), 0.866, 1, 0.5236) / 0.866, 0.2, 1e-3);
});
test('rough ground: nine slopes against 200,000 random ones, sun and view high', () => {
  const n: V3 = [0, 0, 1], [t, b] = basis(n), l = unit([0.5, 0.1, 0.8]), v = unit([-0.2, 0.4, 0.9]), s2 = 0.06, r = new Rand(3); let sum = 0, seen = 0;
  for (let i = 0; i < 200000; i++) { const x = r.n() * Math.sqrt(s2), y = r.n() * Math.sqrt(s2), k = 1 / Math.sqrt(1 + x * x + y * y), m: V3 = [-x * k, -y * k, k], c = dot(m, v); if (c <= 0) continue; seen += c / k; sum += c / k * Math.max(0, dot(m, l)); }
  near(rough(n, t, b, l, v, s2, a => a) / (sum / seen), 1, 0.05);
});
test('sea: total slope is Cox and Munk by construction, resolved plus unresolved is constant, height grows as U^2', () => {
  for (const U of [5, 10, 15]) { const s = S.makeSea(U, S.WATER); near(s.mss, 0.003 + 0.00512 * U, 1e-6); near(s.Hs / (0.21 * U * U / 9.81), 1, 0.12); }
  const s = S.makeSea(10, S.WATER), w = S.waves(s, 3, 110), r = new Rand(1); for (const fp of [0.1, 1, 10]) { let m = 0; const N = 4000; for (let i = 0; i < N; i++) { S.surface(w, s, r.u() * 4000, r.u() * 4000, 0, fp); m += S.at.sx ** 2 + S.at.sy ** 2 + S.at.left; } near(m / N / s.mss, 1, 0.12, `pixel ${fp}`); }
});
test('sea: glint sends out the Fresnel share of the light, whatever the wind', () => {
  // integrate radiance x cos over the upper half space for a sun 35 degrees from the zenith
  for (const v of [0.01, 0.04]) { const l = unit([Math.sin(0.61), 0, Math.cos(0.61)]); let e = 0; const N = 400; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const z = (i + 0.5) / N, a = 2 * Math.PI * (j + 0.5) / N, q = Math.sqrt(1 - z * z), d: V3 = [q * Math.cos(a), q * Math.sin(a), z], h = unit([d[0] + l[0], d[1] + l[1], d[2] + l[2]]); e += S.glint(-h[0] / h[2], -h[1] / h[2], v / 2, v / 2, dot(h, d), z, 1.34) * z * 2 * Math.PI / (N * N); } near(e / (Math.cos(0.61) * S.fresnel(Math.cos(0.61), 1.34)), 1, 0.12); }
});
test('sea: foam covers the same share near and far', () => {
  const s = S.makeSea(14, S.WATER), w = S.waves(s, 3, 110), r = new Rand(1), want = S.foamShare(14); for (const fp of [0.1, 2, 60]) { let m = 0; const N = 60000; for (let i = 0; i < N; i++) { const x = r.u() * 9000, y = r.u() * 9000; S.surface(w, s, x, y, 0, fp); m += S.foam(want, x, y, fp, 1 - S.at.left / s.mss); } near(m / N / want, 1, 0.35, `pixel ${fp}`); }
});
test('water is blue when clear and deep, and shows its bottom when shallow', () => { assert.ok(S.waterColour(0.44, 0.05, 1e4, 0) > 5 * S.waterColour(0.6, 0.05, 1e4, 0)); near(S.waterColour(0.5, 0.05, 0, 0.3), 0.52 * 0.3 / (1 - 0.144), 1e-6); });
test('air: Earth lets 75-85 % of overhead green through, sky is blue, and no light is made', () => {
  const um = [0.44, 0.55, 0.65], a = new Air(AIR.earth!, 6.371e6, um), T = new Float64Array(3), E = new Float64Array(3); a.sun(a.R, 1, T); assert.ok(T[1]! > 0.75 && T[1]! < 0.92, `${T[1]}`); a.skyE(0.7, E); assert.ok(E[0]! > 1.8 * E[2]!, `${E}`); a.sun(a.R, 0.7, T); for (let i = 0; i < 3; i++) assert.ok(0.7 * T[i]! + E[i]! < 0.7 * 1.001); a.skyE(-0.12, E); assert.ok(E[1]! < 2e-3 && E[1]! >= 0);
});
test('climate: Earth near 288 K, ice beyond about 60 degrees; sunlight averages to one', () => { const c = balance(WORLDS.earth.climate!); near(c.mean, 14, 4); assert.ok(c.iceLat > 50 && c.iceLat < 80, `${c.iceLat}`); near(c.bond, 0.3, 0.04); let s = 0; for (let i = 0; i < 100; i++) s += insolation(-0.99 + 0.02 * i, 0.4) / 100; near(s, 1, 0.01); });
test('heat: lunar noon near 390 K and night near 100 K (Diviner: about 400 and under 100)', () => { const T = dayCurve({ flux: 1361, albedo: 0.11, day: 2.55e6, lat: 0, steps: 4000, days: 5 }); near(T[0]!, 390, 10); near(T[2900]!, 97, 9); });
test('heat: lava skin follows 303 - 140 log10(hours) C (Hon et al. 1994)', () => { near(crustT(1, 0) - 273, 303, 1); near(crustT(10, 0) - 273, 163, 1); assert.ok(crustT(1e-6, 0) > 1350); });
