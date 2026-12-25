import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { openState, packState, Weather } from '../../src/weather/core';
import type { V3 } from '../../src/land-makers/planet-surfaces/core';
import { FIELDS, WORLDS, macro, prepare } from '../../src/land-makers/planet-surfaces/worlds';

it('runs', async () => {
  const W = 1152, H = W / 2, w = prepare(WORLDS.earth), o = new Float64Array(FIELDS), land = new Float32Array(W * H * 6), t0 = performance.now();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const la = Math.PI / 2 - Math.PI * (y + 0.5) / H, lo = 2 * Math.PI * (x + 0.5) / W - Math.PI; macro(w, [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)] as V3, o); land.set([o[0]!, o[1]!, o[2]!, o[3]!, o[5]!, o[7]!], (y * W + x) * 6); }
  console.log('LAND', Math.round(performance.now() - t0), 'ms, sea', (land.filter((_, i) => i % 6 === 0).filter(h => h < 0).length / W / H).toFixed(3));
  const g = new Weather().climate(land, [0, 0, 0, 0, 0], 1, 192, 38); let state: Float32Array | null = null, said = 0; while (!state) { const s = g.next(); if (s.done) state = s.value; else if (s.value > said + 0.1) { said = s.value; console.log('DONE', said.toFixed(2), Math.round((performance.now() - t0) / 1e3), 's'); } }
  expect(state.every(Number.isFinite)).toBe(true); const packed = await packState(state), back = await openState(packed); expect(Buffer.from(back.buffer).equals(Buffer.from(state.buffer, state.byteOffset, state.byteLength))).toBe(true); writeFileSync('out/storm-earth-state.bin', Buffer.from(packed)); console.log('STATE', state.length, 'numbers', packed.byteLength, 'bytes');
}, 6900000);
