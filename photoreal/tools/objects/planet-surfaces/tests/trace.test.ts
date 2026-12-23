import test from 'node:test';
import assert from 'node:assert/strict';
import { type V3, cross, len, mad, unit } from '../core.ts';
import { Surface } from '../pages.ts';
import { Scene } from '../render.ts';
import { heading, stand } from '../views.ts';
import { WORLDS } from '../worlds.ts';

test('the ladder of maxima bounds the ground: no point of a block is higher than its number', () => {
  const s = new Surface(WORLDS.moon), R = WORLDS.moon.R, u = unit([0.4, 0.5, 0.3]), d = heading(u, 40, -5);
  for (let i = 0; i < 400; i++) { const p = mad([u[0] * R, u[1] * R, u[2] * R], d, i * 37), r = len(p), h = s.read(p, 10); let last = -1e9; for (let k = 0; k <= 6; k++) { const m = s.block(p, r, d, 10, k); assert.ok(m >= h - 1e-3 * Math.abs(h) - 1e-3); assert.ok(m >= last); last = m; assert.ok(s.span > 0); } }
});
test('both tracers meet the ground that small steps find, and need fewer reads than the first tracer, which took 55 a ray', () => {
  const v = { ...stand('moon', unit([0.4, 0.5, 0.3]), 3000, 40, -20, 50, 300, 20), width: 640, height: 400 }, sc = new Scene(v), f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2) / 200; let bad = 0, n = 0, a = 0, b = 0;
  for (let i = 0; i < 90; i++) { const x = ((i * 0.7548776662) % 1 - 0.5) * 600 * k, y = ((i * 0.569840291) % 1 - 0.5) * 380 * k, d = unit([f[0] + x * r[0] + y * up[0], f[1] + x * r[1] + y * up[1], f[2] + x * r[2] + y * up[2]]) as V3; const slow = sc.trace(v.eye, d, 0.05, 1e12, 0, k, 0.25), t0 = sc.surf.reads, fast = sc.quick(v.eye, d, 0.05, 1e12, k); b += sc.surf.reads - t0; const t1 = sc.surf.reads, walk = sc.trace(v.eye, d, 0.05, 1e12, 0, k); a += sc.surf.reads - t1; n++;
    for (const t of [walk, fast]) if ((slow > 0) !== (t > 0)) bad++; else if (slow > 0) { const p = mad(v.eye, d, slow), e = Math.abs(t - slow) * Math.max(0.05, Math.abs(d[0] * p[0] + d[1] * p[1] + d[2] * p[2]) / len(p)) / (k * slow); if (e > 1.5) bad++; } }
  console.log('page reads a ray: steps', (a / n).toFixed(1), 'ladder', (b / n).toFixed(1), 'apart', bad); assert.ok(bad <= 4, `${bad} of ${n}`); assert.ok(a / n < 42 && b / n < 45);
});
