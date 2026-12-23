// Draws named views: node shoot.ts name[,name] [--scale 1] [--spp 4] [--threads 4] [--out out]. Saves linear floats; develop.ts makes pictures.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { Scene, STATS, strip } from '../planet-surfaces/render.ts';
import { SHOTS } from './shots.ts';

const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
const make = (name: string, k: number, spp: number) => { const s = SHOTS[name]; if (!s) throw new Error('no shot ' + name); const v = s.view(); v.width = Math.round(v.width * k); v.height = Math.round(v.height * k); if (spp) v.spp = spp; return { s, v }; };
if (isMainThread) {
  const dir = arg('out', 'out'), k = +arg('scale', '1'), spp = +arg('spp', '0'), th = +arg('threads', '4'); mkdirSync(dir, { recursive: true });
  for (const name of process.argv[2]!.split(',')) {
    if (arg('keep', '') && existsSync(`${dir}/${name}.f32`)) continue;
    const t0 = performance.now(), { v } = make(name, k, spp), n = (v.um ?? new Array(10)).length, W = v.width, H = v.height, all = new Float32Array(W * H * n), step = Math.max(8, Math.ceil(W / 40)); let next = 0, M: number[] = []; const st: Record<string, number> = {};
    await Promise.all(Array.from({ length: th }, () => new Promise<void>((ok, bad) => {
      const w = new Worker(new URL(import.meta.url), { workerData: { name, k, spp } }), give = () => { if (next < W) { w.postMessage([next, Math.min(W, next + step)]); next += step; } else w.postMessage(null); };
      w.on('message', m => { if (m.x0 !== undefined) { const d = m.data as Float32Array; for (let x = m.x0; x < m.x1; x++) for (let y = 0; y < H; y++) for (let i = 0; i < n; i++) all[(y * W + x) * n + i] = d[((x - m.x0) * H + y) * n + i]!; } if (m.stats) { for (const q in m.stats) st[q] = (st[q] ?? 0) + m.stats[q]; M = m.M; ok(); void w.terminate(); } else give(); }); w.on('error', bad);
    })));
    writeFileSync(`${dir}/${name}.f32`, Buffer.from(all.buffer)); writeFileSync(`${dir}/${name}.json`, JSON.stringify({ name, W, H, n, um: v.um, M, seconds: (performance.now() - t0) / 1000, ...st }));
    console.log(name, `${((performance.now() - t0) / 1000).toFixed(1)} s`, `${(st.steps! / st.rays!).toFixed(1)} steps`, `${st.pages} pages`);
  }
} else {
  const { v } = make(workerData.name, workerData.k, workerData.spp), sc = new Scene(v); parentPort!.postMessage({ ready: 1 });
  parentPort!.on('message', m => { if (!m) { parentPort!.postMessage({ stats: { ...STATS, pages: sc.surf.baked }, M: Array.from(sc.M) }); return; } const [x0, x1] = m as [number, number], d = new Float32Array((x1 - x0) * v.height * sc.n); strip(sc, x0, x1, d); parentPort!.postMessage({ x0, x1, data: d }); });
}
