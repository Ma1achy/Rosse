// Draws sites with worker threads: node draw.ts name[,name] [--scale 0.25] [--spp 1] [--out out]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { mkdirSync, writeFileSync } from 'node:fs';
import { STATS, strip } from '../planet-surfaces/render.ts';
import { writePng } from '../planet-surfaces/png.ts';
import { glare } from './camera.ts';
import { print, whiteCard } from '../terrain/exposure.ts';
import { SITES } from './sites.ts';
import { SiteScene, view } from './scene.ts';
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
function open(name: string, k: number, spp: number) { const s = SITES[name]; if (!s) throw new Error('no site ' + name); const g = s.ground(), v = view(s.world, g, typeof s.cam === 'function' ? s.cam(g) : s.cam); v.width = Math.round(v.width * k); v.height = Math.round(v.height * k); if (spp) v.spp = spp; return { v, g, s }; }
if (isMainThread) {
  const dir = arg('out', 'out'), k = +arg('scale', '1'), spp = +arg('spp', '0'), th = +arg('threads', '4'); mkdirSync(dir, { recursive: true });
  for (const name of process.argv[2]!.split(',')) {
    const t0 = performance.now(), { v, s } = open(name, k, spp), t1 = performance.now(), W = v.width, H = v.height, n = 10, all = new Float32Array(W * H * 3), todo: number[] = []; for (let x = 0; x < W; x += 16) todo.push(x); const st: Record<string, number> = {}; let card = 0;
    await Promise.all(Array.from({ length: th }, () => new Promise<void>((ok, bad) => { const w = new Worker(new URL(import.meta.url), { workerData: { name, k, spp } }), give = () => { const x = todo.shift(); w.postMessage(x === undefined ? null : [x, Math.min(W, x + 16)]); };
      w.on('error', bad); w.on('message', m => { if (m.card) card = m.card; if (m.stats) { for (const q in m.stats) st[q] = (st[q] ?? 0) + m.stats[q]; ok(); void w.terminate(); return; } if (m.d) { const d = m.d as Float32Array, M = m.M as Float64Array; for (let x = m.x0; x < m.x1; x++) for (let y = 0; y < H; y++) for (let j = 0; j < 3; j++) { let z = 0; for (let i = 0; i < n; i++) z += M[j * n + i]! * d[((x - m.x0) * H + y) * n + i]!; all[(y * W + x) * 3 + j] = z; } } give(); }); })));
    const ex = (s.exposure ?? 1) / card; const raw = all.slice(); glare(raw, W, H); const png = new Uint8Array(W * H * 3); for (let i = 0; i < W * H * 3; i += 3) print(raw[i]! * ex, raw[i + 1]! * ex, raw[i + 2]! * ex, (Math.imul(i, 2654435761) >>> 24) / 256, png, i); writePng(`${dir}/${name}.png`, W, H, png); if (arg('linear', '') === '1') writeFileSync(`${dir}/${name}.f32`, Buffer.from(all.buffer));
    console.log(JSON.stringify({ name, maps: +((t1 - t0) / 1000).toFixed(1), draw: +((performance.now() - t1) / 1000).toFixed(1), steps: +(st.steps! / st.rays!).toFixed(1), shadow: +(st.shadow! / st.hits!).toFixed(1) }));
  }
} else if (workerData?.name) {
  const { v, g } = open(workerData.name, workerData.k, workerData.spp), sc = new SiteScene(v, g); parentPort!.postMessage({ ready: 1, card: sc.card() });
  parentPort!.on('message', m => { if (!m) { parentPort!.postMessage({ stats: { ...STATS } }); return; } const [x0, x1] = m as [number, number], d = new Float32Array((x1 - x0) * v.height * sc.n); strip(sc, x0, x1, d); parentPort!.postMessage({ x0, x1, d, M: sc.M }); });
}
