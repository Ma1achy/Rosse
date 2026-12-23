import { test } from 'node:test';
import assert from 'node:assert/strict';
import { region } from '../region.ts';
import { WaterGround, page } from '../ground.ts';
import { earthLook } from '../view.ts';
import { karst } from '../water/karst.ts';
test('shared interface: heights stay under the bound and settle as the footprint shrinks; the page adds up', () => {
  const r = region('g', 128, 6, 3), before = new Float32Array(r.rock.length).fill(235); karst(r, { spacing: 235, plateau: 235, table: 0, deepen: 90, widen: 26, steep: 5, age: () => 6 }); const g = new WaterGround(r, earthLook()); let worst = 0;
  for (let k = 0; k < 400; k++) { const x = 40 + (k * 37) % 680, y = 40 + (k * 61) % 680, a = g.height(x, y, 0.5); assert.ok(a <= g.top); worst = Math.max(worst, Math.abs(a - g.height(x, y, 0.45))); } console.log('largest step for a tenth finer footprint, m', worst.toFixed(2)); assert.ok(worst < 1.5);
  const p = page(before, r); for (let i = 0; i < before.length; i++) assert.ok(Math.abs(before[i]! + p.added[i]! - p.cut[i]! - r.rock[i]!) < 1e-2); });
test('nothing grows under foreign air', async () => { const { SCENES } = await import('../scenes.ts'); let n = 0; for (const [k, s] of Object.entries(SCENES)) if (s.views.some(v => v.air && v.air !== 'earth')) { n++; assert.ok(s.look(null as never).barren, `${k} would grow plants`); } assert.ok(n >= 4, `${n}`); });
