/**
 * The planet's part of a picture: its own light, and how much of what lies behind gets through, per pixel.
 *   node ground.ts JOB.json...   writes <out>.gnd.f32 (rgb, transmittance rgb, distance m), in units of the home star's light on the planet.
 * Needs nothing but planet-surfaces, so it runs in plain Node with worker threads. The sky is never drawn here.
 */
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { type V3, Rand, cross, dot, len, mad, noise, smooth, unit } from '../planet-surfaces/core.ts';
import { Scene, type View } from '../planet-surfaces/render.ts';
import { CHANNELS } from '../planet-surfaces/height.ts';
import { STORE, bake, type Page, type Surface } from '../planet-surfaces/pages.ts';
import { prepare, type World } from '../planet-surfaces/worlds.ts';

export interface GroundJob { out: string; world: World; eye: V3; fwd: V3; up: V3; fov: number; size: [number, number]; spp: number; sun: V3; time: number; night: number; clouds: boolean; clear: V3; airglow: number; extra: { dir: V3; radius: number; lux: number; T: number }[] }
const N = 7, HZ = new Float64Array(32), HT = new Float64Array(32);
/** Bands of the transmittance: the nearest of the ten wavelengths to 0.627, 0.533 and 0.434 micron. */
const PICK = [[7, 8], [4, 5], [1, 1]] as const;

/** Surface pages kept on disk, one file each: a page is a pure function of the world and its address, so every worker, run and view shares them. */
export const PAGES = { made: 0, loaded: 0 };
function keepPages(surf: Surface, dir: string): void {
  mkdirSync(dir, { recursive: true }); const n = STORE * STORE, size = n * (1 + CHANNELS);
  surf.page = (f, level, i, j): Page => {
    const key = (j * 33554432 + i) * 6 + f; if (key === surf.lastKey && level === surf.lastLevel) return surf.last!;
    const memo = surf.memo[level] ??= new Map<number, Page>(); let p = memo.get(key);
    if (!p) {
      const file = `${dir}/${level}_${f}_${i}_${j}`;
      try { const b = readFileSync(file), a = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + 40)), q = new Float32Array(b.buffer.slice(b.byteOffset + 40, b.byteOffset + 40 + 4 * size)); p = { h: q.subarray(0, n), c: q.subarray(n), hi: a[0]!, lo: a[1]!, step: a[2]!, u0: a[3]!, v0: a[4]! }; PAGES.loaded++; }
      catch { p = bake(surf.w, f, level, i, j); PAGES.made++; surf.baked++; const q = new Float32Array(size); q.set(p.h); q.set(p.c, n); const t = `${file}.${process.pid}.${Math.random()}`; writeFileSync(t, Buffer.concat([Buffer.from(Float64Array.of(p.hi, p.lo, p.step, p.u0, p.v0).buffer), Buffer.from(q.buffer)])); renameSync(t, file); }
      if (memo.size >= surf.limit) memo.clear(); memo.set(key, p);
    }
    surf.lastLevel = level; surf.last = p; surf.lastKey = key; return p;
  };
}
class Planet extends Scene {
  job: GroundJob;
  constructor(j: GroundJob) {
    super({ world: prepare(j.world), eye: j.eye, fwd: j.fwd, up: j.up, fov: j.fov, sun: j.sun, width: j.size[0], height: j.size[1], spp: j.spp, time: j.time, seed: 1, clouds: j.clouds, stars: true, night: j.night, detail: 1.1, extra: j.extra } as View);
    this.job = j; if (process.env.PAGES) keepPages(this.surf, `${process.env.PAGES}/${j.world.seed}_${Math.round(j.world.R)}`);
  }
  /** Nothing is painted behind the planet: the galaxy is. */
  behind(): void { /* composed later */ }
  /** The night of the journey is a clear one within 250 km of the site; the weather elsewhere is the planet's. */
  cloud(d: V3, fp: number): number { const a = Math.acos(Math.min(1, dot(d, this.job.clear))) * this.w.R; if (a > 2.2e6) return super.cloud(d, fp);
    // cloud thins toward the site by losing its faintest parts first, along a ragged edge
    const e = a + 3.2e5 * noise(d[0] * 13, d[1] * 13, d[2] * 13, 71) + 1.3e5 * noise(d[0] * 37, d[1] * 37, d[2] * 37, 72); if (a < 1e5) return 0; return Math.max(0, super.cloud(d, fp) - 5 * (1 - smooth(1.5e5, 1.5e6, e)) ** 2) * smooth(1e5, 2.5e5, a); }
  through(o: V3, d: V3, alpha: number, T: V3): void {
    T[0] = T[1] = T[2] = 1; if (this.air) { this.air.segment(o, d, 0, 1e12, this.v.sun, HZ, HT, 28, false); for (let b = 0; b < 3; b++) T[b] = (HT[PICK[b]![0]]! + HT[PICK[b]![1]]!) / 2; }
    if (!this.v.clouds) return; const R = this.w.R + 4500, b = dot(o, d), c = dot(o, o) - R * R, q = b * b - c; if (q <= 0) return; const s = Math.sqrt(q);
    for (const t of [-b - s, -b + s]) if (t > 0) { const p = mad(o, d, t), u = unit(p), tau = this.cloud(u, alpha * t), v = Math.exp(-tau * 1.2 / Math.max(Math.abs(dot(u, d)), 0.25)); T[0] *= v; T[1] *= v; T[2] *= v; }
  }
}
/** Airglow: a thin layer at 92 km, brighter toward the horizon as the path through it grows (van Rhijn). */
function glow(R: number, o: V3, d: V3, t: number): number {
  let s = 0; const steps = 3; for (let i = 0; i < steps; i++) { const r = R + 87e3 + 5e3 * i, b = dot(o, d), c = dot(o, o) - r * r, q = b * b - c; if (q <= 0) { continue; } const sq = Math.sqrt(q), path = r / Math.sqrt(Math.max(r * r - (dot(o, o) - b * b), r * 60)); for (const x of [-b - sq, -b + sq]) if (x > 0 && (t < 0 || x < t)) s += path / steps; }
  return s;
}
function strip(p: Planet, x0: number, x1: number, out: Float32Array): void {
  const v = p.v, W = v.width, H = v.height, n = p.n, f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2) / (H / 2), g = Math.max(1, Math.round(Math.sqrt(v.spp))), one = new Float64Array(32), T: V3 = [1, 1, 1], far = len(v.eye) - p.w.R, top = p.w.R + 110e3;
  for (let x = x0; x < x1; x++) for (let y = 0; y < H; y++) {
    const rnd = new Rand((x * 7919) ^ (y * 104729) ^ v.seed), o = ((x - x0) * H + y) * N;
    for (let s = 0; s < g * g; s++) {
      const a = (x + (s % g + 0.3 + 0.4 * rnd.u()) / g - W / 2) * k, b = (H / 2 - y - ((s / g | 0) + 0.3 + 0.4 * rnd.u()) / g) * k, d = unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]]), w = 1 / (g * g);
      if (far > 110e3) { const e = dot(v.eye, d), q = e * e - dot(v.eye, v.eye) + top * top; if (q <= 0 || e > 0) { out[o + 3]! += w; out[o + 4]! += w; out[o + 5]! += w; if (!s) out[o + 6] = -1; continue; } }
      const t = p.ray(v.eye, d, k, one, rnd), ag = p.air ? p.job.airglow * glow(p.w.R, v.eye, d, t) : 0; if (!s) out[o + 6] = t;
      for (let j = 0; j < 3; j++) { let z = 0; for (let i = 0; i < n; i++) z += p.M[j * n + i]! * one[i]!; out[o + j]! += w * (Math.max(z, 0) + ag * [0.88, 1.06, 0.84][j]!); }
      if (t < 0) { p.through(v.eye, d, k, T); for (let j = 0; j < 3; j++) out[o + 3 + j]! += w * T[j]!; }
    }
  }
}
if (isMainThread && process.argv[1]?.endsWith('ground.ts')) {
  const files = process.argv.slice(2), jobs = files.map(f => JSON.parse(readFileSync(f, 'utf8')) as GroundJob), th = 4;
  const all = jobs.map(j => new Float32Array(j.size[0] * j.size[1] * N)), queue: [number, number, number][] = [], t0 = performance.now();
  jobs.forEach((j, i) => { const s = Math.max(8, Math.ceil(j.size[0] / 32)); for (let x = 0; x < j.size[0]; x += s) queue.push([i, x, Math.min(j.size[0], x + s)]); });
  await Promise.all(Array.from({ length: th }, () => new Promise<void>((ok, bad) => {
    const w = new Worker(new URL(import.meta.url), { workerData: { files } }), give = () => { const q = queue.shift(); if (q) w.postMessage(q); else { void w.terminate(); ok(); } };
    w.on('message', m => { if (m.data) { const [W, H] = jobs[m.i]!.size, d = m.data as Float32Array, A = all[m.i]!; for (let x = m.x0; x < m.x1; x++) for (let y = 0; y < H; y++) for (let c = 0; c < N; c++) A[(y * W + x) * N + c] = d[((x - m.x0) * H + y) * N + c]!; } give(); }); w.on('error', bad);
  })));
  jobs.forEach((j, i) => writeFileSync(`${j.out}.gnd.f32`, Buffer.from(all[i]!.buffer))); console.log(`${jobs.length} ground pictures, ${((performance.now() - t0) / 1000).toFixed(1)} s`);
} else if (!isMainThread && workerData?.files) {
  const jobs = (workerData.files as string[]).map(f => JSON.parse(readFileSync(f, 'utf8')) as GroundJob), shared = new Map<string, World>(); let held = -1, p: Planet | null = null;
  parentPort!.postMessage({ ready: 1 });
  parentPort!.on('message', ([i, x0, x1]: [number, number, number]) => {
    const j = jobs[i]!; if (held !== i) { const key = JSON.stringify([j.world.seed, j.world.R]); const w = shared.get(key); if (w) j.world = w; else shared.set(key, prepare(j.world)); p = new Planet(j); held = i; }
    const d = new Float32Array((x1 - x0) * j.size[1] * N); strip(p!, x0, x1, d); parentPort!.postMessage({ i, x0, x1, data: d });
  });
}
