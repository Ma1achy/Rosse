// Makes the land maps a view will need before it is drawn: coarse levels first, each level on all cores.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { type V3, cross, dot, len, mad, scale, sector, su, sv, unit } from '../planet-surfaces/core.ts';
import { CORE, LEVELS, closure, colour } from './land.ts';
import { levelOf } from './sample.ts';
import type { World } from '../planet-surfaces/worlds.ts';

export interface Cam { eye: V3; fwd: V3; up: V3; fov: number; width: number; height: number; detail: number }
/** Keys [L, f, i, j] seen by a camera, from rays against spheres at a few heights. */
export function needed(R: number, v: Cam, heights: number[]): [number, number, number, number][] {
  const f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2), asp = v.width / v.height, alpha = 2 * k / v.height, out = new Map<string, [number, number, number, number]>();
  const add = (p: V3, texel: number) => { const top = levelOf(R, texel), u = unit(p), F = sector(u), a = su, b = sv; for (const L of LEVELS) if (L <= top) { const s = 2 ** L / 2, x = (a + 1) * s, y = (b + 1) * s, e = (L === top ? 36 : 80) / CORE; for (const X of [x - e, x + e]) for (const Y of [y - e, y + e]) { const q: [number, number, number, number] = [L, F, Math.floor(X), Math.floor(Y)]; out.set(q.join('-'), q); } } };
  for (let y = 0; y <= 60; y++) for (let x = 0; x <= 80; x++) { const a = (x / 40 - 1) * k * asp, b = (1 - y / 30) * k, d = unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]]); for (const h of heights) { const c = dot(v.eye, v.eye) - (R + h) ** 2, q = dot(v.eye, d), D = q * q - c; if (D <= 0 || c <= 0) continue; const t = -q - Math.sqrt(D); if (t > 0) for (const q of [1, 0.5]) add(mad(v.eye, d, t), Math.max(q * alpha * t * v.detail, 0.01)); } }
  add(v.eye, len(v.eye) * 0 + 5); void scale; return closure([...out.values()]);
}
/** One colour of one level is independent work: that is what the threads share. */
export async function ahead(world: string | World, keys: [number, number, number, number][], threads = 4): Promise<number> {
  const t0 = performance.now(), ws = Array.from({ length: threads }, () => new Worker(new URL(import.meta.url), { workerData: { ahead: world } }).setMaxListeners(0));
  for (const L of LEVELS) for (let c = 0; c < 4; c++) { const todo = keys.filter(k => k[0] === L && colour(k[2], k[3]) === c); if (!todo.length) continue; await Promise.all(ws.map(w => new Promise<void>((ok, bad) => { const next = () => { const k = todo.shift(); if (k) w.postMessage(k); else { w.removeAllListeners('message'); ok(); } }; w.once('error', bad); w.on('message', next); next(); }))); }
  for (const w of ws) await w.terminate(); return (performance.now() - t0) / 1000;
}
if (!isMainThread && workerData?.ahead) {
  const { landOf } = await import('../planet-surfaces/height.ts'), { WORLDS } = await import('../planet-surfaces/worlds.ts'), q = workerData.ahead as string | World, l = landOf(typeof q === 'string' ? WORLDS[q as 'earth'] : q);
  parentPort!.on('message', (k: [number, number, number, number]) => { l.map(...k); parentPort!.postMessage(1); });
}
