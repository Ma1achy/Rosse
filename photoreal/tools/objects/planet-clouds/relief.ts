// A square of real ground from planet-surfaces for fog, hill cloud and waves: node relief.ts LON LAT HALF(km) N OUT [world]
// float32: N, half, then per texel (row 0 south, equal distances about the centre): height m, slope variance, rain, river water, rock or trees.
import { writeFileSync } from 'node:fs';
import { FIELDS, WORLDS, type Kind, macro, prepare } from '../planet-surfaces/worlds.ts';
import { CHANNELS, Patch } from '../planet-surfaces/height.ts';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
const B = 40, Q = 5;
type Job = { lon: number; lat: number; half: number; N: number; kind: Kind; id: number; n: number };
const run = (j: Job) => {
  const w = prepare(WORLDS[j.kind]), R = w.R / 1000, tx = 2 * j.half / j.N, rad = Math.PI / 180, la = j.lat * rad, lo = j.lon * rad;
  const c = [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)], e = [-Math.sin(lo), Math.cos(lo), 0], n = [c[1]! * e[2]! - c[2]! * e[1]!, c[2]! * e[0]! - c[0]! * e[2]!, c[0]! * e[1]! - c[1]! * e[0]!];
  const at = (x: number, y: number): [number, number, number] => { const t = Math.hypot(x, y) / R, k = t < 1e-12 ? 1 / R : Math.sin(t) / t / R, q = Math.cos(t); return [0, 1, 2].map(a => c[a]! * q + e[a]! * x * k + n[a]! * y * k) as [number, number, number]; };
  const nb = Math.ceil(j.N / B), m = new Float64Array(FIELDS), out = { h: 0, c: new Float64Array(CHANNELS) };
  for (let q = j.id; q < nb * nb; q += j.n) {
    const bx = q % nb * B, by = Math.floor(q / nb) * B, s = new Float32Array(B * B * Q), p = (i: number) => (i + 0.5) * tx - j.half, mid = at(p(bx + B / 2), p(by + B / 2));
    const patch = new Patch(w, [mid[0] * w.R, mid[1] * w.R, mid[2] * w.R], B * tx * 760, tx * 1000);
    patch.focus([mid[0], mid[1], mid[2]], B * tx * 760);
    for (let y = 0; y < B; y++) for (let x = 0; x < B; x++) { const d = at(p(bx + x), p(by + y)); macro(w, d, m); patch.at(d, m, out); s.set([out.h, out.c[0]!, out.c[2]!, out.c[3]!, out.c[5]!], (y * B + x) * Q); }
    parentPort!.postMessage({ bx, by, s });
  }
};
if (isMainThread) {
  const [lon, lat, half, N] = process.argv.slice(2, 6).map(Number) as [number, number, number, number], a = new Float32Array(2 + N * N * Q), n = 4; a[0] = N; a[1] = half;
  await Promise.all(Array.from({ length: n }, (_, id) => new Promise<void>(ok => { const k = new Worker(new URL(import.meta.url), { workerData: { lon, lat, half, N, kind: process.argv[7] ?? 'earth', id, n } });
    k.on('message', ({ bx, by, s }) => { for (let y = 0; y < B && by + y < N; y++) for (let x = 0; x < B && bx + x < N; x++) a.set(s.subarray((y * B + x) * Q, (y * B + x + 1) * Q), 2 + ((by + y) * N + bx + x) * Q); }); k.on('exit', () => ok()); })));
  writeFileSync(process.argv[6]!, Buffer.from(a.buffer));
} else run(workerData);
