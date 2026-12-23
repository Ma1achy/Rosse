// Finer land round one place: six squares, coarse to fine, read from planet-land's nested maps.   node site.ts WORLD_DIR N LON LAT OUT.site
// File: 'SITE', world radius, direction (3 doubles), count; then for each square its half width (double) and n x n of height, log2 drainage (m2), water, ice.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { writeFileSync, existsSync } from 'node:fs';
import { type V3, sector, su, sv, unit } from '../planet-surfaces/core.ts';
import { CORE, LEVELS, closure, colour, type Key } from '../planet-land/land.ts';
import { type Ground, ground, levelOf } from '../planet-land/sample.ts';
import { landOf } from './globe.ts';
export const HALF = [1.6e6, 5.2e5, 1.3e5, 4.0e4, 1.15e4, 3.0e3], SIZE = 768;
const frame = (lon: number, lat: number): [V3, V3, V3] => { const a = lon * Math.PI / 180, b = lat * Math.PI / 180, d: V3 = [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)]; return [d, [-Math.sin(a), Math.cos(a), 0], [-Math.sin(b) * Math.cos(a), -Math.sin(b) * Math.sin(a), Math.cos(b)]]; };
if (isMainThread) {
  const [, , dir, N, lon, lat, out] = process.argv, R = (await import('node:fs')).readFileSync(`${dir}/world.json`, 'utf8'), rad = JSON.parse(R).radius as number, f = frame(+lon!, +lat!), t0 = performance.now(), keys = new Map<string, Key>();
  for (const h of HALF) { const tx = 2 * h / SIZE, L = levelOf(rad, tx); if (!L) continue; for (let b = -24; b <= 24; b++) for (let a = -24; a <= 24; a++) { const x = a / 24 * h * 1.01, y = b / 24 * h * 1.01, d = unit([0, 1, 2].map(k => f[0][k]! + (f[1][k]! * x + f[2][k]! * y) / rad) as V3), F = sector(d), s = 2 ** L / 2, e = 36 / CORE; for (const p of [-e, e]) for (const q of [-e, e]) { const i = Math.floor((su + 1) * s + p), j = Math.floor((sv + 1) * s + q); if (i >= 0 && j >= 0 && i < 2 ** L && j < 2 ** L) { const k: Key = [L, F, i, j]; keys.set(k.join('-'), k); } } } }
  const all = closure([...keys.values()]), ws = Array.from({ length: 4 }, () => new Worker(new URL(import.meta.url), { workerData: { dir, N: +N!, f, rad } }).setMaxListeners(0)), ask = (w: Worker, m: unknown) => new Promise<unknown>((ok, bad) => { w.once('error', bad); w.once('message', r => { w.removeAllListeners('error'); ok(r); }); w.postMessage(m); });
  for (const L of LEVELS) for (let c = 0; c < 4; c++) { const todo = all.filter(k => k[0] === L && colour(k[2], k[3]) === c); await Promise.all(ws.map(async w => { for (let k = todo.shift(); k; k = todo.shift()) await ask(w, k); })); }
  const t1 = performance.now(), parts: Float32Array[] = HALF.map(() => new Float32Array(4 * SIZE * SIZE)), rows: [number, number][] = []; HALF.forEach((_, k) => { for (let y = 0; y < SIZE; y += 32) rows.push([k, y]); });
  await Promise.all(ws.map(async w => { for (let r = rows.shift(); r; r = rows.shift()) { const [k, y] = r, a = await ask(w, { k, y }) as Float32Array; for (let p = 0; p < 4; p++) parts[k]!.set(a.subarray(p * 32 * SIZE, (p + 1) * 32 * SIZE), p * SIZE * SIZE + y * SIZE); } }));
  for (const w of ws) await w.terminate(); const head = Buffer.alloc(48); head.write('SITE'); head.writeInt32LE(SIZE, 4); head.writeDoubleLE(rad, 8); f[0].forEach((v, i) => head.writeDoubleLE(v, 16 + 8 * i)); head.writeInt32LE(HALF.length, 40);
  writeFileSync(out!, Buffer.concat([head, ...HALF.flatMap((h, k) => { const b = Buffer.alloc(8); b.writeDoubleLE(h); return [b, Buffer.from(parts[k]!.buffer)]; })])); console.log(`${all.length} maps in ${((t1 - t0) / 1000).toFixed(0)} s, read out in ${((performance.now() - t1) / 1000).toFixed(0)} s`);
} else {
  const { dir, N, f, rad } = workerData as { dir: string; N: number; f: [V3, V3, V3]; rad: number }, { land } = landOf(dir, N), o: Ground = { h: 0, A: 0, water: 0, arm: 0, ice: 0, fresh: 0, Aw: 0, broad: 0, dx: 0, slope: 0, g: [0, 0, 0] };
  parentPort!.on('message', (m: Key | { k: number; y: number }) => {
    if (Array.isArray(m)) { if (!existsSync(`${land.store!.constructor.name}`)) void 0; land.map(...m); parentPort!.postMessage(1); return; }
    const h = HALF[m.k]!, tx = 2 * h / SIZE, a = new Float32Array(4 * 32 * SIZE), q = 32 * SIZE; for (let j = 0; j < 32; j++) for (let i = 0; i < SIZE; i++) { const x = (i + 0.5) * tx - h, y = (m.y + j + 0.5) * tx - h, d = unit([0, 1, 2].map(k => f[0][k]! + (f[1][k]! * x + f[2][k]! * y) / rad) as V3); ground(land, d, tx, o); const c = j * SIZE + i; a[c] = o.h; a[q + c] = o.A; a[2 * q + c] = o.water; a[3 * q + c] = o.ice; }
    parentPort!.postMessage(a, [a.buffer]);
  });
}
