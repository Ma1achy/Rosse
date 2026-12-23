import { test } from 'node:test';
import assert from 'node:assert/strict';
import { region } from '../region.ts';
import { type Path, curvature, lazy, migrate } from '../water/meander.ts';

const W = 120, run = (seed: number) => { const r = region('t', 1024, 10, seed); let cuts = 0; const p = migrate(lazy(r, 5000, 260, 1500), { W, D: 6, Cf: 0.0172, k: 5, steps: 1300, bounds: [0, 0] }, (_, __, c) => { cuts += c.length; }); return { p, cuts }; };
const length = (p: Path) => { let s = 0; for (let i = 1; i < p.n; i++) s += Math.hypot(p.x[i]! - p.x[i - 1]!, p.y[i]! - p.y[i - 1]!); return s; };
const { p, cuts } = run(11);
test('sinuosity lies in the range of real meandering rivers, 1.3 to 4', () => { const s = length(p) / Math.hypot(p.x[p.n - 1]! - p.x[0]!, p.y[p.n - 1]! - p.y[0]!); console.log('sinuosity', s.toFixed(2), 'cutoffs', cuts); assert.ok(s > 1.3 && s < 4); assert.ok(cuts > 3); });
test('tight bends have radius over width near the measured mode of 2 to 3', () => { const c = Array.from(curvature(p, W), Math.abs), apex: number[] = []; for (let i = 3; i < c.length - 3; i++) if (c[i]! > 0.1 && c[i]! >= Math.max(...c.slice(i - 3, i + 4))) apex.push(1 / c[i]!); apex.sort((a, b) => a - b); const m = apex[apex.length >> 1]!; console.log('median radius/width at bend tops', m.toFixed(2)); assert.ok(m > 1.5 && m < 4.5); });
test('one full pair of bends is 8 to 45 widths of river long', () => { const c = curvature(p, W); let n = 0, s = 0; for (let i = 1; i < c.length; i++) if (Math.abs(c[i]!) > 0.05) { const g = Math.sign(c[i]!); if (s && g !== s) n++; s = g; } const path = length(p) / (n / 2) / W; console.log('path length of one full bend pair, widths', path.toFixed(1)); assert.ok(path > 8 && path < 45); });
test('same seed, same river', () => { const q = run(11).p; assert.equal(q.n, p.n); assert.deepEqual(q.x, p.x); });
