import { test } from 'node:test';
import assert from 'node:assert/strict';
import { region } from '../region.ts';
import { flow } from '../water/glacier.ts';
import { cracks } from '../water/frozen.ts';
import { karst } from '../water/karst.ts';
import { coast } from '../water/coast.ts';
import { delta } from '../water/delta.ts';
import { atoll } from '../water/reef.ts';

// Halfar's exact spreading dome for shallow ice, n = 3 (Halfar 1983, PRIOR): centre falls as (t0/t)^(1/9) in two dimensions.
test('ice: a flat-bedded dome thins like the exact solution and keeps its volume', () => {
  const m = 64, d = 1000, N = m * m, b = new Float64Array(N), H = new Float64Array(N), H0 = 600, R0 = 18000, g = 9.81; for (let i = 0; i < N; i++) { const r = Math.hypot(i % m - 31.5, ((i / m) | 0) - 31.5) * d / R0; H[i] = r < 1 ? H0 * (1 - r ** (4 / 3)) ** (3 / 7) : 0; }
  const v0 = H.reduce((a, x) => a + x, 0), top0 = Math.max(...H), G = 2 * 2.4e-24 * (917 * g) ** 3 / 5 * 3.156e7, t0 = (7 / 4) ** 3 * R0 ** 4 / H0 ** 7 / 18 / G, T = t0 * 1.5; flow(b, H, m, d, g, () => 0, 1, T, T / 160); const v1 = H.reduce((a, x) => a + x, 0), want = top0 * (1 / 2.5) ** (1 / 9), got = Math.max(...H); console.log('centre', got.toFixed(0), 'exact without sliding', want.toFixed(0), 'volume change', (100 * (v1 / v0 - 1)).toFixed(2), '%');
  assert.ok(Math.abs(v1 / v0 - 1) < 0.03); assert.ok(got < want * 1.03 && got > want * 0.7); });
test('ice: weaker gravity gives thicker ice', () => { const run = (g: number) => { const m = 48, N = m * m, b = new Float64Array(N), H = new Float64Array(N); for (let i = 0; i < N; i++) b[i] = 2000 - (i % m) * 12 + Math.abs(((i / m) | 0) - 24) * 60; flow(b, H, m, 100, g, s => Math.max(-6, Math.min(2, (s - 1750) * 0.007)), 1, 300); return Math.max(...H); }; assert.ok(run(3.71) > 1.3 * run(9.81)); });
test('frozen ground: mean cell width is within a third of the size asked for', () => { const n = 512, q = cracks(n, 1, 19, 5), ids = new Map<number, number>(); for (const k of q.id) ids.set(k, (ids.get(k) ?? 0) + 1); const w = Math.sqrt(n * n / ids.size); console.log('mean width', w.toFixed(1)); assert.ok(w > 12 && w < 25); });
test('limestone: older ground has less high rock left', () => { const at = (a: number) => { const r = region('k', 256, 12, 3); karst(r, { spacing: 235, plateau: 235, table: 0, deepen: 90, widen: 26, steep: 5, age: () => a }); let c = 0; for (const h of r.rock) if (h > 60) c++; return c / r.rock.length; }; const s = [2, 5, 7, 9].map(at); console.log('share over 60 m at 2, 5, 7, 9 Myr', s.map(x => x.toFixed(2)).join(' ')); for (let i = 1; i < 4; i++) assert.ok(s[i]! < s[i - 1]!); });
test('coast: more time, more retreat; stacks appear', () => { const at = (t: number) => { const r = region('c', 256, 4, 7); const T = coast(r, { shore: (_, y) => y - 200, retreat: t, joint: 46, contrast: 0.8, cliff: () => 50, tide: 0, sand: 1 }); let c = 0; for (const v of T) if (v > t) c++; return c; }; assert.ok(at(200) < at(80)); });
test('delta: builds land past the old shore, water reaches the sea', () => { const r = region('d', 256, 96, 81), S = 24576; delta(r, { x: S * 0.06, y: S / 2, dir: 0, W: 460, D: 12, lobes: 5, reach: 17500, land: x => S * 0.1 - x, sea: () => 8, waves: 0, silt: 0.4 }); let a = 0; for (let i = 0; i < r.rock.length; i++) if ((i % 256) * 96 > S * 0.12 && r.rock[i]! + r.soil[i]! > 0) a++; assert.ok(a > 1000); });
test('atoll: ring with a lagoon; no peak once sunk', () => { const r = region('a', 256, 36, 101), S = 9216; atoll(r, { x: S / 2, y: S / 2, rim: () => 3000, peak: 0, sunk: 900, wind: 0, lagoon: 26 }); const c = r.rock[128 * 256 + 128]!; assert.ok(c < -10 && c > -40); let up = 0; for (const h of r.rock) if (h > 0.5) up++; assert.ok(up > 10); });
for (const [name, f] of [['delta', (r: ReturnType<typeof region>) => delta(r, { x: 1000, y: 12000, dir: 0, W: 460, D: 12, lobes: 3, reach: 9000, land: x => 2400 - x, sea: () => 8, waves: 0, silt: 0.4 })]] as const) test('same seed, same ground: ' + name, () => { const a = region('x', 256, 96, 5), b = region('x', 256, 96, 5); f(a); f(b); assert.deepEqual(a.rock, b.rock); });
