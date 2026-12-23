import test from 'node:test'; import assert from 'node:assert/strict';
import { Sand, scatter, total } from '../sand.ts'; import { Fft2 } from '../fft.ts'; import { Tile, own, quilt } from '../tile.ts';
const REST = Math.tan(33.5 * Math.PI / 180), one = (n: number, dx: number, h?: Float32Array) => new Sand({ n, dx, winds: [{ to: 0, share: 1 }], ls: dx, threshold: 0.35, spell: 1, rest: REST }, h);
test('transform there and back', () => { const n = 32, f = new Fft2(n), a = Float32Array.from({ length: n * n }, (_, i) => Math.sin(i * 1.7) + i % 5), b = new Float32Array(n * n), c = a.slice(); f.run(c, b, false); f.run(c, b, true); for (let i = 0; i < a.length; i++) assert.ok(Math.abs(a[i]! - c[i]!) < 1e-4); });
test('drag over a low wave has the set strength and leads the crest', () => {
  const n = 64, dx = 4, k = 2 * Math.PI * 2 / (n * dx), h = new Float32Array(n * n), a = 0.05; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) h[y * n + x] = 5 + a * Math.cos(k * x * dx);
  const s = one(n, dx, h); s.lid(0); s.drag(0); let c = 0, q = 0; for (let x = 0; x < n; x++) { c += s.tx[x]! * Math.cos(k * x * dx) * 2 / n; q += s.tx[x]! * Math.sin(k * x * dx) * 2 / n; } const damp = Math.exp(-0.35 * (k * dx) ** 2);
  assert.ok(Math.abs(c / (a * k * damp) - 3.2) < 0.05, 'in phase ' + c); assert.ok(Math.abs(-q / (a * k * damp) - 1.4) < 0.05, 'upwind lead ' + q);
});
test('sand is kept, never negative, never steeper than rest; a train of dunes grows with gentle windward and steep lee sides', () => {
  const n = 64, dx = 8, s = one(n, dx, scatter(n, 8, 1, 3)), v = total(s.h); for (let i = 0; i < 350; i++) s.step(6); assert.ok(Math.abs(total(s.h) / v - 1) < 0.03, 'drift ' + total(s.h) / v); s.slip(40);
  let lee = 0, up = 0, nl = 0, nu = 0, hi = 0; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = y * n + x, g = (s.h[y * n + (x + 1) % n]! - s.h[o]!) / dx; assert.ok(s.h[o]! >= 0); hi = Math.max(hi, s.h[o]!); if (g < -0.05) { lee = Math.min(lee, g); nl++; } if (g > 0.02) { up += g; nu++; } }
  assert.ok(-lee <= REST * 1.06 && -lee > 0.4, 'lee ' + lee); assert.ok(up / nu > 0.04 && up / nu < 0.3, 'windward ' + up / nu); assert.ok(nu > nl * 1.5, 'windward side is the long one'); assert.ok(hi > 12);
});
test('a flat bed stays flat', () => { const s = one(32, 8, new Float32Array(1024).fill(5)); for (let i = 0; i < 50; i++) s.step(6); for (const h of s.h) assert.ok(Math.abs(h - 5) < 0.2); });
test('the quilt has weights that sum to one and no jump', () => { let last: number | null = null; const t = new Tile(Float32Array.from({ length: 64 * 64 }, (_, i) => Math.sin(2 * Math.PI * (i % 64) / 64)), 64, 1); for (let x = 0; x < 300; x += 0.05) { quilt(x, 31.3, 51, 4); let s = 0, v = 0; for (let q = 0; q < own.k; q++) { s += own.w[q]!; v += own.w[q]! * t.at(x + own.x[q]! * 64, 31.3 + own.y[q]! * 64, 0.1); } assert.ok(Math.abs(s - 1) < 1e-9); if (last !== null) assert.ok(Math.abs(v - last) < 0.06, 'jump ' + (v - last)); last = v; } });
