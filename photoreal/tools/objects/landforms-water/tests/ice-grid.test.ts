import { test } from 'node:test';
import assert from 'node:assert/strict';
import { region } from '../region.ts';
import { ice } from '../water/glacier.ts';
test('ice runs on any cell size (once hung at 14 m)', { timeout: 30000 }, () => { for (const dx of [10, 14, 22, 40]) { const r = region('i', 256, dx, 3), S = 256 * dx; for (let i = 0; i < r.rock.length; i++) r.rock[i] = 2200 - (i % 256) * dx * 0.12 + Math.abs(((i / 256) | 0) * dx - S / 2) * 0.5; const g = ice(r, { ela: 2000, grad: 0.007, cap: 2, melt: 9, carve: 0, rounds: 1, now: 0 }, 2000); let h = 0; for (const v of g.H) { assert.ok(Number.isFinite(v)); h = Math.max(h, v); } assert.ok(h > 20 && h < 900, `${dx}: ${h}`); } });
