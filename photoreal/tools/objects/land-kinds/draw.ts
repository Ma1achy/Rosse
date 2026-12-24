// Draws lands: node draw.ts name[,name] [--scale 1] [--spp 4] [--out out] [--n 2048] [--look grey|flat|truth] [--bounces 6] [--frames 60 [--from 0 --to 60]]. One worker a core; tiles, light cache and picture are shared memory.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { resolve } from 'node:path'; import { pathToFileURL } from 'node:url';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { writePng } from '../planet-surfaces/png.ts';
import { glare } from '../landforms/camera.ts';
import { print, whiteCard } from '../terrain/exposure.ts';
import { COST } from './lib.ts'; import { sky } from './light.ts'; import { type Tiles, bake, makeTiles } from './tiles.ts'; import { type Buffers, type Cam, type Fog, LOOK, type Land, Renderer, fogGrid, fogSlab, fogSun, makeBuffers, smoothLight } from './render.ts';
import { type CellStore, makeCells } from '../rock-look/cells.ts'; import { type Bricks, makeBricks } from '../rock-look/bricks.ts'; import { type Work, fill, makeWork, seal } from '../rock-look/fill.ts';
/** The book of scenes: --book path/to/file.ts, which gives LANDS; else the lands of this folder. */
const book = isMainThread ? (process.argv.includes('--book') ? pathToFileURL(resolve(process.argv[process.argv.indexOf('--book') + 1]!)).href : new URL('./scenes.ts', import.meta.url).href) : (workerData as { book: string }).book, { LANDS } = (await import(book)) as typeof import('./scenes.ts');
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
const i32 = (n: number) => new Int32Array(new SharedArrayBuffer(4 * n));
interface Task { near: number; name: string; cam: Cam; frame: number; look: string; bounces: number; T: Tiles; ctr: Int32Array; pass: Int32Array; B: Buffers; C: CellStore; V: Bricks; K: Work; W: number; H: number; spp: number; th: number; maps?: unknown; fog?: Fog }
const lum = (c: readonly number[]) => 0.2126 * c[0]! + 0.7152 * c[1]! + 0.0722 * c[2]!;
if (isMainThread) {
  const dir = arg('out', 'out'), k = +arg('scale', '1'), th = +arg('threads', '4'), look = arg('look', ''), frames = +arg('frames', '1'); mkdirSync(dir, { recursive: true }); const names = process.argv[2] === 'all' ? Object.keys(LANDS) : process.argv[2]!.split(',');
  for (const name of names) {
    if (!LANDS[name]) { console.log('no land', name, 'of', Object.keys(LANDS).join(' ')); process.exit(1); }
    const E = LANDS[name], tm = performance.now(), maps = E.maps?.(), L: Land = E.make(maps), W = Math.round((L.W ?? 1600) * k), H = Math.round((L.H ?? 900) * k), n = +arg('n', k < 0.7 ? '1024' : '2048'), spp = +arg('spp', '4'), C = makeCells(18), K = makeWork(W, H), V = makeBricks(L.solid ? 22 : 4), S = sky(L.sky, L.sun[0], L.sun[1], L.R ?? 6371e3), mapS = performance.now() - tm;
    for (let frame = +arg('from', '0'); frame < Math.min(frames, +arg('to', '1e9')); frame++) {
      const tag = `${dir}/${name}${look ? '-' + look : ''}${frames > 1 ? '-' + String(frame).padStart(3, '0') : ''}`; if (arg('skip', '') && existsSync(tag + '.png')) continue;
      const t0 = performance.now(), c = frames > 1 && L.path ? L.path(frame / (frames - 1)) : L.cam, y = c.yaw * Math.PI / 180, px = 2 * Math.tan(c.fov * Math.PI / 360) / W;
      const low = Math.min(1.5, Math.max(0.05, Math.atan(Math.tan(c.fov * Math.PI / 360) * H / W) - c.pitch * Math.PI / 180)), nearest = c.up / Math.tan(low), c0 = L.c0 ?? Math.max(c.up / Math.sin(low) * px * 1.1, 1e-4), far = L.K ? 0 : Math.min(9e4, Math.max(2.5e4, 60 * c.up)), KL = L.K ?? Math.ceil(Math.log2(far * 2 / (c0 * n))) + 1;
      const T = makeTiles(n, Math.max(2, KL), c0, c.x, c.y, Math.cos(y), Math.sin(y), c.pitch < -50 ? 0 : 0.55, !!L.water && L.water.flat === undefined), B = makeBuffers(W, H), sum: Record<string, number> = {}; let secs: Record<string, number> = {};
      const task: Task & { book: string } = { book, near: L.solid ? 0 : nearest, name, cam: c, frame: frames > 1 ? frame : 0, look, bounces: +arg('bounces', '0'), T, ctr: i32(64), pass: i32(128), B, C, V, K, W, H, spp, th, maps, ...(L.steam ? { fog: fogGrid(L.steam) } : {}) };
      await Promise.all(Array.from({ length: th }, () => new Promise<void>(ok => { const w = new Worker(new URL(import.meta.url), { workerData: task }); w.on('error', e => { console.error(e); process.exit(1); }); w.on('message', m => { for (const q in m.cost) sum[q] = (sum[q] ?? 0) + m.cost[q]; secs = m.secs; if (m.fault) console.log('NOT A NUMBER', m.fault); ok(); void w.terminate(); }); })));
      const cells = [C.n[0]!, C.n[1]!]; seal(C);
      if (look !== 'flat' && look !== 'truth') smoothLight(B, W, H); else for (let i = 0; i < B.img.length; i++) B.img[i]! += B.A[i]! * B.E[i]!;
      const img = B.img; if (arg('linear', '')) writeFileSync(`${tag}.f32`, Buffer.from(img.buffer)); const card = whiteCard(S.suns.reduce((a, s) => a + lum(s.light) * Math.max(s.dir[2], 0) / Math.max(S.sunDir[2], 0.05), 0), S.sunDir[2], lum(S.amb)), ex = (arg('look', '') === 'flat' ? 1 : L.exposure ?? 1) / card, png = new Uint8Array(W * H * 3);
      glare(img, W, H, 0.03); for (let i = 0; i < W * H * 3; i += 3) print(img[i]! * ex, img[i + 1]! * ex, img[i + 2]! * ex, (Math.imul(i, 2654435761) >>> 24) / 256, png, i); writePng(`${tag}.png`, W, H, png);
      const s = (q: number) => +(q / 1000).toFixed(1), rays = W * H * spp; console.log(JSON.stringify({ name, frame, s: s(performance.now() - t0), maps: s(mapS), ...secs, K: T.K, c0: +c0.toPrecision(2), cells, missed: +(sum.miss! / rays).toFixed(4), bad: sum.bad, raysPx: +((sum.rays! - sum.fillRays!) / rays).toFixed(2), fillRaysPx: +(sum.fillRays! / (W * H)).toFixed(2), steps: +(sum.steps! / sum.rays!).toFixed(0), noise: +((sum.noise! - sum.bakeNoise!) / rays).toFixed(0) }));
    }
  }
} else if (workerData?.T) {
  const d = workerData as Task, L = LANDS[d.name]!.make(d.maps as never), c = d.cam, y = c.yaw * Math.PI / 180, hf = c.fov * Math.PI / 360, S = sky(L.sky, L.sun[0], L.sun[1], L.R ?? 6371e3), cone = c.pitch < -35 ? 6 : Math.tan(Math.min(1.35, hf + 0.12)); L.cam = c; LOOK.grey = d.look === 'grey'; LOOK.flat = d.look === 'flat'; LOOK.truth = d.look === 'truth'; if (d.bounces) { LOOK.depth = d.bounces; FILL.bounces = d.bounces; }
  let at = 0; const secs: Record<string, number> = {}; let t0 = performance.now(); const lap = (n: string) => { const t = performance.now(); secs[n] = +((secs[n] ?? 0) + (t - t0) / 1000).toFixed(1); t0 = t; };
  /** Share out `count` pieces of work, then wait for everyone. */
  const sync = (count: number, f: (k: number) => void, chunk = 1) => { const p = at++ * 2; for (let k; (k = Atomics.add(d.pass, p, chunk)) < count;) for (let i = k; i < Math.min(count, k + chunk); i++) f(i); Atomics.add(d.pass, p + 1, 1); Atomics.notify(d.pass, p + 1); for (let w; (w = Atomics.load(d.pass, p + 1)) < d.th;) Atomics.wait(d.pass, p + 1, w, 1000); };
  bake({ T: d.T, L, x: c.x, y: c.y, ax: Math.cos(y), ay: Math.sin(y), cone, ctr: d.ctr, workers: d.th, tall: L.tall ?? 0, near: d.near, ...(L.water ? { level: L.water.level } : {}) }); lap('bake'); const bakeNoise = COST.noise;
  const F = d.fog, s = L.steam; if (F) { sync(F.m, k => fogSlab(s!, F, k)); sync(F.m, k => fogSun(s!, F, k, S.sunDir)); }
  const R = new Renderer(L, d.T, S, d.W, d.H, F, d.C, d.V), { C, K } = d, r0 = COST.rays; R.frame = d.frame;
  if (!LOOK.flat && !LOOK.truth) fill(R, C, K, d.W, d.H, sync);
  lap('fill'); const fillRays = COST.rays - r0; R.miss = 0;
  sync(d.H, j => R.row(j, d.spp, d.B)); lap('draw'); parentPort!.postMessage({ cost: { ...COST, bakeNoise, fillRays, miss: R.miss, bad: R.bad }, secs, fault: R.fault });
}
