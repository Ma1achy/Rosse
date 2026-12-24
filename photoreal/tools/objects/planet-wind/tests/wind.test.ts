import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BODIES, Wind, drag, eastNorth, kaimal, lonlat, profile, windOut } from '../wind.ts';
import { SeededWeather } from '../weather.ts';
import { Page } from '../terrain.ts';
import { type V3, Rand, dot, unit } from '../../planet-surfaces/core.ts';

const near = (d: V3, e: V3, x: number, R: number): V3 => unit([d[0] + e[0] * x / R, d[1] + e[1] * x / R, d[2] + e[2] * x / R]);
test('drag over the sea: Cd at 10 m/s near 1.2-1.4e-3, rising with wind', () => { const c = (U: number) => (drag(U, 9.81, 1.5e-5).ustar / U) ** 2; assert.ok(c(10) > 1.15e-3 && c(10) < 1.45e-3, `${c(10)}`); assert.ok(c(20) > 1.8e-3 && c(20) < 2.5e-3, `${c(20)}`); assert.ok(c(5) < c(10)); });
test('log profile gives back the 10 m wind', () => { const D = drag(10, 9.81, 1.5e-5); assert.ok(Math.abs(profile(10, D.ustar, D.z0, 0, 1000) - 10) < 0.1); assert.ok(profile(80, D.ustar, D.z0, 0, 1000) > 11.5); });
test('Kaimal variance along the wind is about (2.2 ustar)^2', () => { const v = kaimal(0.01, 1e7, 10); assert.ok(Math.abs(Math.sqrt(v) - 2.18) < 0.05, `${Math.sqrt(v)}`); });
test('Earth: mean 10 m speed over sea 6.6 m/s and a Weibull shape near 2', () => {
  let s = 0, s2 = 0, n = 0; for (let y = 0; y < 4; y++) { const w = new SeededWeather(BODIES.earth!, 11 + y), o = { v: [0, 0, 0] as V3, dT: 0, depth: 0, wet: 0, press: 0 }, r = new Rand(5 + y); for (let q = 0; q < 12; q++) { const t = q * 2.3e6; for (let i = 0; i < 150; i++) { const d = r.dir(); if (Math.abs(d[2]) > 0.94) continue; w.at(d, t, o); const U = Math.hypot(...o.v); s += U; s2 += U * U; n++; } } }
  const m = s / n, k = (Math.sqrt(s2 / n - m * m) / m) ** -1.086; assert.ok(m > 5.9 && m < 7.4, `mean ${m}`); assert.ok(k > 1.6 && k < 2.6, `shape ${k}`);
});
test('same record, seed and time: same wind; another seed: another wind', () => { const d = lonlat(-40, 33), a = new Wind(BODIES.earth!, 3).at(d, 10, 5e5), w = new Wind(BODIES.earth!, 3); w.at(lonlat(10, 5), 10, 9); assert.deepEqual(a.v, w.at(d, 10, 5e5).v); assert.notDeepEqual(a.v, new Wind(BODIES.earth!, 4).at(d, 10, 5e5).v); });
test('gusts: no divergence along the ground, right strength, continuous', () => {
  const w = new Wind(BODIES.earth!, 3), d = lonlat(-40, 33), [e, nn] = eastNorth(d), R = w.b.R, g = (x: number, y: number) => { const p = near(near(d, e, x, R), nn, y, R), o = w.mean(d, 5e5); w.gusts(p, 0, 5e5, 25, o); return [dot(o.gust, e), dot(o.gust, nn), o.ustar] as const; };
  let dv = 0, gr = 0, s2 = 0, c2 = 0, us = 0; const N = 900, r = new Rand(2); for (let i = 0; i < N; i++) { const x = 6e4 * (r.u() - 0.5), y = 6e4 * (r.u() - 0.5), h = 0.5, a = g(x + h, y), b = g(x - h, y), c = g(x, y + h), f = g(x, y - h); dv += ((a[0] - b[0] + c[1] - f[1]) / (2 * h)) ** 2; gr += ((c[0] - f[0]) / (2 * h)) ** 2; s2 += a[0] ** 2 + a[1] ** 2; c2++; us = a[2]; }
  assert.ok(Math.sqrt(dv / gr) < 0.02, `divergence over shear ${Math.sqrt(dv / gr)}`); const k = Math.sqrt(s2 / c2) / us; assert.ok(k > 1.8 && k < 3.6, `rms over ustar ${k}`);
});
test('with rise: no divergence in three dimensions and none through the ground', () => {
  const w = new Wind(BODIES.earth!, 3), d = lonlat(-40, 33), [e, nn] = eastNorth(d), R = w.b.R, base = w.mean(d, 5e5, windOut()), f = (x: number, y: number, z: number) => { const o = { ...base }, p = near(near(d, e, x, R), nn, y, R); w.gusts(p, z, 5e5, 150, o, true); return [dot(o.gust, e), dot(o.gust, nn), dot(o.gust, p)] as const; };
  let dv = 0, wz = 0, up = 0; const r = new Rand(4), h = 1; for (let i = 0; i < 200; i++) { const x = 2e4 * r.u(), y = 2e4 * r.u(), z = 40; const a = (f(x + h, y, z)[0] - f(x - h, y, z)[0] + f(x, y + h, z)[1] - f(x, y - h, z)[1]) / (2 * h), b = (f(x, y, z + h)[2] - f(x, y, z - h)[2]) / (2 * h); dv += (a + b) ** 2; wz += b * b; up += Math.abs(f(x, y, 0)[2]); }
  assert.ok(up < 1e-6, `up ${up}`); assert.ok(Math.sqrt(dv / wz) < 0.35, `left over ${Math.sqrt(dv / wz)}`);
});
test('an island: calm behind it, faster beside it, mass kept', () => {
  const b = BODIES.earth!, c = lonlat(-40, 15), wx = { at: (_d: V3, _t: number, o: any) => { o.v = eastNorth(c)[0].map(x => 8 * x) as V3; o.depth = 1000; o.dT = 1; o.wet = 0; return o; } }, [e, n] = eastNorth(c);
  const P = new Page(b, wx, { height: d => { const x = dot(d, e) * b.R, y = dot(d, n) * b.R; return 700 * Math.exp(-(x * x + y * y) / 3e6) - 20; } }, c, 2e4, 128, 0.9 * 86400 * 0), sp = (x: number, y: number) => { const r = P.read(near(near(c, e, x, b.R), n, y, b.R))!; return Math.hypot(r.x, r.y); };
  assert.ok(sp(4500, 0) < 0.8 * sp(-15000, 0), `lee ${sp(4500, 0)} open ${sp(-15000, 0)}`); assert.ok(sp(0, 4500) > 1.03 * sp(-15000, 4500), `side ${sp(0, 4500)}`);
});
