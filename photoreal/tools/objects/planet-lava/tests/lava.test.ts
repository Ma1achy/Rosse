import { test } from 'node:test';
import assert from 'node:assert/strict';
import { BASALT, cool, crustOf, emissivity, glow, glowTable, skinT } from '../thermal.ts';
import { SIGMA, planck } from '../../planet-surfaces/materials.ts';
import { type LakeMap, type LakeSpec, solveLake } from '../lake.ts';
import { erupt, newLand } from '../land.ts';
import { BLOCK, LN, blockMax, grid, ground, irradiance, join } from '../trace.ts';
import { shared } from '../fast.ts';
import { wide } from '../scene-globe.ts';
import { glare } from '../develop.ts';
import { clots } from '../fountain.ts';
const near = (a: number, b: number, rel: number) => assert.ok(Math.abs(a - b) <= rel * Math.abs(b), `${a} is not ${b} within ${rel}`);
const c = cool();

test('cooling: the solved skin meets the field law 303 - 140 log10(h) C at one hour', () => near(skinT(c, 3600), 576, 0.01));
test('cooling: without melting heat and at first, skin falls as 2 q sqrt(t / pi k rho c)', () => { const m = { ...BASALT, latent: 0 }, d = cool(m), t = 0.01, q = emissivity(1443) * SIGMA * (1443 ** 4 - 295 ** 4) + 50 * 1148; near(1443 - skinT(d, t), 2 * q * Math.sqrt(t / (Math.PI * m.k * m.rho * m.c)), 0.05); });
test('cooling: crust grows close to the root of time once formed', () => { const p = Math.log(crustOf(c, 36000) / crustOf(c, 3600)) / Math.log(10); assert.ok(p > 0.48 && p < 0.60, String(p)); });
test('light: table gives Planck radiance in infrared bands', () => { const g = glowTable([4.8], 60), o = [0, 0, 0]; glow(g, 902.5, o); near(o[0]!, 0.95 * planck(4.8, 902.5), 1e-3); });
test('light: hotter melt is brighter and less red', () => { const g = glowTable(), a = [0, 0, 0], b = [0, 0, 0]; glow(g, 1100, a); glow(g, 1440, b); assert.ok(b[0]! > 20 * a[0]! && b[1]! / b[0]! > a[1]! / a[0]!); });

const spec: LakeSpec = { seed: 7, size: 120, n: 128, speed: 0.35, plates: 8, dt: 0.5, time: 120, shots: [120] };
const run = () => { let r!: LakeMap; solveLake(spec, (_, m) => { r = m; }); return r; }; const A = run();
test('lake: same spec, same map', () => { const B = run(); assert.deepEqual(A.age, B.age); assert.deepEqual(A.id, B.id); });
test('lake: every wet cell carries crust of positive age, dry cells none', () => { for (let q = 0; q < A.id.length; q++) { if (A.shore[q]! > 0) assert.ok(A.id[q]! >= 0 && A.age[q]! > 0); else assert.ok(A.id[q]! < 0); } });
test('lake: renewal is of order speed over size', () => { let y = 0, w = 0; for (let q = 0; q < A.id.length; q++) if (A.id[q]! >= 0) { w++; if (A.age[q]! < 60) y++; } assert.ok(y / w > 0.05 && y / w < 0.7, String(y / w)); });
test('lake: plates carry their pattern rigidly (neighbours in a plate stay one cell apart in its frame)', () => { const h = A.size / A.n; let bad = 0, k = 0; for (let j = 0; j < A.n; j++) for (let i = 1; i < A.n; i++) { const q = j * A.n + i; if (A.id[q]! >= 0 && A.id[q] === A.id[q - 1]) { k++; if (Math.abs(Math.hypot(A.pu[q]! - A.pu[q - 1]!, A.pv[q]! - A.pv[q - 1]!) - h) > 1e-3) bad++; } } assert.ok(k > 1000); assert.equal(bad, 0); });

test('land: an eruption keeps its volume', () => { const L = newLand(128, 256, (_, y) => -0.03 * y), V = 3000; erupt(L, { x: 0, y: -80, volume: V, hold: 1.5, id: 0 }, 20); let s = 0; for (let q = 0; q < L.thick.length; q++) s += L.thick[q]! * 4; near(s, V, 0.02); });   // slope gentle enough that nothing leaves the map
test('land: thinner on steeper ground (yield stress over slope)', () => { const th = (k: number) => { const L = newLand(128, 256, (_, y) => -k * y); erupt(L, { x: 0, y: -100, volume: 3000, hold: 1.5, id: 0 }, 20); let s = 0, n = 0; for (let q = 0; q < L.id.length; q++) if (L.id[q] === 0) { s += L.thick[q]!; n++; } return s / n; }; assert.ok(th(0.3) < 0.8 * th(0.05)); });

test('light from a lake: a wide disc of patches gives pi L sin2', () => {
  const R = 50, z = 40, n = 40, s = 2 * R / n, L: number[] = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + 0.5) * s - R, y = (j + 0.5) * s - R; if (Math.hypot(x, y) < R) L.push(x, y, 0, 0, 0, 1, s * s, s * s, s * s, s * s); }
  const g = grid(8, 400, shared(64)), o = [0, 0, 0] as unknown as Float32Array; irradiance([g], Float32Array.from(L), 0, 0, z, 0, 0, -1, 0.5, 0, o); near(o[0]!, Math.PI * R * R / (R * R + z * z), 0.03); assert.equal(LN, 10); });
test('wide star: whole-planet mean of the light is a quarter within 3 % (the strip sum is 2.2 % high for a star 48 degrees wide)', () => { for (const s of [0.001, 0.42]) { let e = 0; const n = 4000; for (let i = 0; i < n; i++) e += wide(-1 + 2 * (i + 0.5) / n, s) / n; near(e, 0.25, 0.03); } });
test('glare moves light but keeps its sum', () => { const W = 200, H = 120, rgb = new Float32Array(W * H * 3); for (let k = 0; k < 3; k++) rgb[(60 * W + 100) * 3 + k] = 1000; const g = glare({ W, H, rgb }, 0.1, 0.5); let s = 0; for (let q = 0; q < rgb.length; q += 3) s += g.rgb[q]!; near(s, 1000, 0.03); const peak = g.rgb[(60 * W + 100) * 3]!; assert.ok(peak >= 900 && peak < 1000, String(peak)); });
test('fountain: no clot rises above its throw height', () => { const D = clots([{ x: 0, y: 0, z: 0, height: 50, share: 1, tilt: [0, 0] }], 4000, 1, c, glowTable()); assert.ok(D.length > 10000); let top = 0; for (let q = 0; q < D.length; q += 10) top = Math.max(top, D[q + 2]!); assert.ok(top < 50 * 1.35 && top > 25, String(top)); });
test('joined maps: stored maxima cover the blended ground everywhere', () => { const n = 64, a = { ...grid(n, 64, shared(n * n)), blend: 0.2 }, b = grid(n, 640, shared(n * n).fill(30)); blockMax(a); blockMax(b); const gs = join([a, b]); for (let k = 0; k < 4000; k++) { const x = -31.9 + 63.8 * ((k * 0.618034) % 1), y = -31.9 + 63.8 * ((k * 0.754877) % 1), q = Math.min(a.b - 1, (x + 32) / BLOCK | 0), r = Math.min(a.b - 1, (y + 32) / BLOCK | 0); assert.ok(ground(gs, x, y) <= a.max[r * a.b + q]! + 1.6, `${x} ${y}`); } });
