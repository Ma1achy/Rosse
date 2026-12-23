// Writes the land maps of a planet-surfaces world for the climate model: node land.ts WIDTH OUT [world]
// float32 longitude-latitude, north row first: height m, relief, sea-level temperature K, rain m/yr, sand, share of land.
import { writeFileSync } from 'node:fs';
import { FIELDS, WORLDS, type Kind, macro, prepare } from '../planet-surfaces/worlds.ts';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
const run = (W: number, H: number, y0: number, y1: number, kind: Kind) => {
  const w = prepare(WORLDS[kind]), o = new Float64Array(FIELDS), out = new Float32Array(W * (y1 - y0) * 6);
  for (let y = y0; y < y1; y++) for (let x = 0; x < W; x++) {
    const la = Math.PI / 2 - Math.PI * (y + 0.5) / H, lo = 2 * Math.PI * (x + 0.5) / W - Math.PI;
    macro(w, [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)], o);
    out.set([o[0]!, o[1]!, o[2]!, o[3]!, o[5]!, o[7]!], ((y - y0) * W + x) * 6);
  }
  return out;
};
if (isMainThread) {
  const W = +process.argv[2]!, H = W / 2, all = new Float32Array(W * H * 6), n = 4;
  await Promise.all(Array.from({ length: n }, (_, i) => new Promise<void>(ok => {
    const y0 = Math.floor(H * i / n), y1 = Math.floor(H * (i + 1) / n);
    new Worker(new URL(import.meta.url), { workerData: { W, H, y0, y1, kind: process.argv[4] ?? 'earth' } }).on('message', m => { all.set(m, y0 * W * 6); ok(); });
  })));
  writeFileSync(process.argv[3]!, Buffer.from(all.buffer));
} else { const d = workerData; parentPort!.postMessage(run(d.W, d.H, d.y0, d.y1, d.kind)); }
