import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { shore } from '../shore.ts';
import { eastNorth, lonlat, place, readRec } from '../record.ts';
const n = 256, T = 6, dir = mkdtempSync(join(tmpdir(), 'coast-')), rec = { land: 'earth' };
const run = (f: (x: number, y: number) => number) => { const h = new Float32Array(n * n), a = new Uint8Array(16 * n * n).fill(80), m = new Uint8Array(4 * n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) h[j * n + i] = f((i + 0.5 - n / 2) * T, (j + 0.5 - n / 2) * T); shore(rec, T, n, 0, 0, h, a, m, dir, 15); return { h, a, m }; };
test('a flat shore gets a beach and shallows that deepen seaward', () => {
  const { h, m, a } = run((x) => (x < 0 ? Math.min(-x * 0.02, 4) + 0.1 : -30)), row = 128, at = (x: number) => h[row * n + Math.round(x / T + n / 2 - 0.5)]!;
  assert.ok(at(30) > -1.8 && at(30) < 0); assert.ok(at(300) < at(100) && at(300) > -15); let last = 0; for (const x of [160, 300, 450, 600]) { assert.ok(-at(x) > last); last = -at(x); }
  assert.ok(at(-9) > 0, 'land stays land'); assert.ok(m[4 * (row * n + n / 2 + 5) + 3]! > 200, 'sandy'); assert.ok(a[16 * (row * n + n / 2 - 2) + 10]! > 110, 'pale sand at the edge');
});
test('a steep shore stays rock and drops faster', () => { const { h, m } = run((x) => (x < 0 ? Math.min(-x * 0.9, 300) + 1 : -30)), q = 128 * n + n / 2 + 8; assert.ok(m[4 * q + 3]! < 60); assert.ok(h[q]! < -2.5); assert.ok(h[128 * n + n / 2 - 6]! > 20); });
test('places keep their distance and their directions', () => { const c = lonlat(85.6, 31.87), [e, no] = eastNorth(c), R = 6.371e6, p = place(c, e, no, R, 3e5, 4e5); assert.ok(Math.abs(Math.acos(p[0] * c[0] + p[1] * c[1] + p[2] * c[2]) * R - 5e5) < 0.01); assert.ok(e[0] * c[0] + e[1] * c[1] < 1e-12 && no[2] > 0); });
test('a shot file takes in another and later lines win', () => { writeFileSync(join(dir, 'a.rec'), 'x=1\ny=2 # two\n'); writeFileSync(join(dir, 'b.rec'), 'use=a.rec\ny=3\n'); const r = readRec(join(dir, 'b.rec')); assert.equal(r.x, '1'); assert.equal(r.y, '3'); });
