// Draws named views with worker threads: node draw.ts name[,name] [--scale 0.25] [--spp 1] [--out dir] [--threads 4]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { mkdirSync, writeFileSync } from 'node:fs';
import { Scene, STATS, strip, type View } from './render.ts';
import { SHEETS, type Sheet } from './sheets.ts';
import { writePng } from './png.ts';
import { ahead, needed } from '../planet-land/ahead.ts';
import { landOf } from './height.ts';
import { type V3, len, unit } from './core.ts';

const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
function prepareView(name: string, scale: number, spp: number): { v: View; s: Sheet } {
  const s = SHEETS[name]; if (!s) throw new Error('no view ' + name); const v = s.view(); v.width = Math.round(v.width * scale); v.height = Math.round(v.height * scale); if (spp) v.spp = spp; return { v, s };
}
/** Film-like curve on linear light: toe, long shoulder. Display only. */
export function tone(rgb: Float32Array, exposure: number): Uint8Array {
  const out = new Uint8Array(rgb.length);
  for (let i = 0; i < rgb.length; i += 3) {
    let r = rgb[i]! * exposure, g = rgb[i + 1]! * exposure, b = rgb[i + 2]! * exposure; const lo = Math.min(r, g, b); if (lo < 0) { const y = Math.max(0.2126 * r + 0.7152 * g + 0.0722 * b, 0), k = y / (y - lo + 1e-30); r = y + (r - y) * k; g = y + (g - y) * k; b = y + (b - y) * k; }
    [r, g, b].forEach((x, j) => { x *= 0.72; const y = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), s = y <= 0.0031308 ? 12.92 * y : 1.055 * Math.min(y, 1) ** (1 / 2.4) - 0.055; out[i + j] = Math.max(0, Math.min(255, Math.round(255 * s + (((i * 7919) >> 3) % 256) / 256 - 0.5))); });
  }
  return out;
}
/** Light scattered in the lens and eye: a share of every pixel spread over wide wings (close to r^-2), sum kept. Linear light. */
export function glare(rgb: Float32Array, W: number, H: number, share = 0.045): Float32Array {
  const levels = Math.max(2, Math.floor(Math.log2(Math.min(W, H))) - 2), pyr: { a: Float32Array; w: number; h: number }[] = [{ a: rgb, w: W, h: H }];
  for (let l = 1; l <= levels; l++) {
    const { a, w, h } = pyr[l - 1]!, p = (w + 1) >> 1, q = (h + 1) >> 1, b = new Float32Array(p * q * 3);
    for (let y = 0; y < q; y++) for (let x = 0; x < p; x++) for (let c = 0; c < 3; c++) { let s = 0, k = 0; for (let j = -1; j <= 2; j++) for (let i = -1; i <= 2; i++) { const X = Math.min(w - 1, Math.max(0, 2 * x + i)), Y = Math.min(h - 1, Math.max(0, 2 * y + j)), g = (i === 0 || i === 1 ? 3 : 1) * (j === 0 || j === 1 ? 3 : 1); s += g * a[(Y * w + X) * 3 + c]!; k += g; } b[(y * p + x) * 3 + c] = s / k; }
    pyr.push({ a: b, w: p, h: q });
  }
  // back up level by level, so that every step smooths the last
  let acc = pyr[levels]!.a;
  for (let l = levels - 1; l >= 0; l--) {
    const { a, w, h } = pyr[l]!, up = pyr[l + 1]!, o = new Float32Array(w * h * 3);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const X = Math.min(up.w - 1.001, Math.max(0, (x + 0.5) / 2 - 0.5)), Y = Math.min(up.h - 1.001, Math.max(0, (y + 0.5) / 2 - 0.5)), i = X | 0, j = Y | 0, u = X - i, v = Y - j; for (let c = 0; c < 3; c++) { const g = (acc[(j * up.w + i) * 3 + c]! * (1 - u) + acc[(j * up.w + i + 1) * 3 + c]! * u) * (1 - v) + (acc[((j + 1) * up.w + i) * 3 + c]! * (1 - u) + acc[((j + 1) * up.w + i + 1) * 3 + c]! * u) * v; o[(y * w + x) * 3 + c] = l ? g + a[(y * w + x) * 3 + c]! : g * share / levels + a[(y * w + x) * 3 + c]! * (1 - share); } }
    acc = o;
  }
  const out = acc;
  return out;
}
if (isMainThread && process.argv[1]?.endsWith('draw.ts')) {
  const dir = arg('out', 'out'), k = +arg('scale', '1'), spp = +arg('spp', '0'), th = +arg('threads', '4'); mkdirSync(dir, { recursive: true });
  for (const name of process.argv[2]!.split(',')) {
    const t0 = performance.now(), { v, s } = prepareView(name, k, spp); let maps = 0; if (v.world.kind === 'earth') { const g = Math.max(0, landOf(v.world).globe.height(unit(v.eye) as V3)), keys = needed(v.world.R, { ...v, detail: v.detail ?? 1 }, [0, 0.5 * g, g, 1.5 * g, 2.2 * g, 3 * g].filter(h => v.world.R + h < len(v.eye))); maps = await ahead(v.world.kind, keys, th); console.log(name, keys.length, 'maps', maps.toFixed(0), 's'); }
    const n = (v.um ?? new Array(10)).length, W = v.width, H = v.height, all = new Float32Array(W * H * n), step = Math.max(8, Math.ceil(W / 24)); const lane: number[][] = Array.from({ length: th }, () => []); for (let x = 0; x < W; x += step) lane[Math.min(th - 1, Math.floor(x / W * th))]!.push(x); const st = { steps: 0, rays: 0, shadow: 0, hits: 0, pages: 0 } as Record<string, number>; let M: Float64Array | null = null;
    await Promise.all(Array.from({ length: th }, (_, me) => new Promise<void>((ok, bad) => {
      const w = new Worker(new URL(import.meta.url), { workerData: { name, k, spp } });
      // each worker starts in its own part of the picture, so that few pages are made twice, and helps out when done
      const give = () => { let q = me; for (let i = 0; i < th; i++) { const k = (me + i) % th; if (lane[k]!.length > (i ? lane[q]!.length : -1)) q = k; if (!i && lane[me]!.length) break; } const x = q === me ? lane[q]!.shift() : lane[q]!.pop(); if (x !== undefined) w.postMessage([x, Math.min(W, x + step)]); else w.postMessage(null); };
      w.on('message', m => { if (m.x0 !== undefined) { const d = m.data as Float32Array; for (let x = m.x0; x < m.x1; x++) for (let y = 0; y < H; y++) for (let i = 0; i < n; i++) all[(y * W + x) * n + i] = d[((x - m.x0) * H + y) * n + i]!; } if (m.stats) { for (const q in m.stats) st[q]! += m.stats[q]; M = m.M; ok(); void w.terminate(); } else give(); }); w.on('error', bad);
    })));
    const rgb = new Float32Array(W * H * 3); if (s.colour) s.colour(all, n, rgb); else for (let p = 0; p < W * H; p++) for (let j = 0; j < 3; j++) { let z = 0; for (let i = 0; i < n; i++) z += M![j * n + i]! * all[p * n + i]!; rgb[p * 3 + j] = z; }
    let ex = s.exposure ?? 0; if (!ex) { const y = new Float32Array(W * H); for (let p = 0; p < W * H; p++) y[p] = 0.2126 * rgb[p * 3]! + 0.7152 * rgb[p * 3 + 1]! + 0.0722 * rgb[p * 3 + 2]!; const u = y.filter(x => x > 0).sort(); ex = 0.6 / (u[Math.floor(u.length * (s.pct ?? 0.95))]! + 1e-30); }
    writePng(`${dir}/${name}.png`, W, H, tone(s.colour ? rgb : glare(rgb, W, H), ex)); if (arg('linear', '') === '1') writeFileSync(`${dir}/${name}.f32`, Buffer.from(rgb.buffer));
    console.log(JSON.stringify({ name, s: +((performance.now() - t0) / 1000).toFixed(1), exposure: +ex.toExponential(2), stepsPerRay: +(st.steps! / st.rays!).toFixed(1), shadowPerHit: +(st.shadow! / (st.hits! || 1)).toFixed(1), pages: st.pages }));
  }
} else if (!isMainThread && workerData?.name) {
  const { v } = prepareView(workerData.name, workerData.k, workerData.spp), sc = new Scene(v); parentPort!.postMessage({ ready: 1 });
  parentPort!.on('message', m => { if (!m) { parentPort!.postMessage({ stats: { ...STATS, pages: sc.surf.baked }, M: sc.M }); return; } const [x0, x1] = m as [number, number], d = new Float32Array((x1 - x0) * v.height * sc.n); strip(sc, x0, x1, d); parentPort!.postMessage({ x0, x1, data: d }); });
}
