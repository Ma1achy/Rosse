/** Makes the weather maps of the known giants with the engine's own maker and writes them as files: node giant-maps.mjs OUT ROWS kind [kind ...] (esbuild first). With FLOWS=FOLDER the flow is taken from FOLDER/kind.flow, the kept days of the old flow.py (giant-flow.py), whose numbers the solver here holds (tests/unit/giants/weather.test.ts); solving it takes a quarter of an hour. */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { FLOWS, KINDS, type KindName } from '../../src/photometric/body/giants/kinds';
import type { Run } from '../../src/photometric/body/giants/flow';
import { giantMap } from '../../src/photometric/body/giants/paint';
import { pack, quantized } from '../../src/photometric/body/giants/pack';

const [out, rows, ...kinds] = process.argv.slice(2) as [string, string, ...KindName[]];
/** Header, then the winds of the solver and the streamfunctions, as 32-bit numbers. */
function kept(file: string): Run | undefined {
  if (!process.env.FLOWS || !existsSync(file)) return undefined;
  const b = readFileSync(file), n = b.readUInt32LE(0), h = JSON.parse(b.subarray(4, 4 + n).toString()) as { ny: number; winds: number; t: number[]; births: Run['births'] }, size = 2 * h.ny * h.ny;
  const at = (i: number, count: number) => new Float32Array(b.buffer.slice(b.byteOffset + 4 + n + 4 * i, b.byteOffset + 4 + n + 4 * (i + count)));
  return { ny: h.ny, t: h.t, births: h.births, u: Float64Array.from(at(0, h.winds)), psi: h.t.map((_, k) => at(h.winds + k * size, size)) };
}
for (const k of kinds) {
  const t = performance.now(), g = giantMap(FLOWS[k](), KINDS[k], Number(rows), true, kept(`${process.env.FLOWS}/${k}.flow`)); let said = 0;
  for (;;) { const s = g.next(); if (s.done) { writeFileSync(`${out}/${k}.f32`, s.value.data); const f = await pack(quantized(s.value, KINDS[k].depths.length - 1, KINDS[k].dyes.length - 1, k === 'jupiter' ? 5 : KINDS[k].far ? 2 : 3)); writeFileSync(`${out}/${k}.map`, f); console.log(k, f.length, 'bytes', Math.round((performance.now() - t) / 1000), 's'); break; } if (s.value > said + .1) { said = s.value; console.log(k, said.toFixed(2), Math.round((performance.now() - t) / 1000), 's'); } }
}
