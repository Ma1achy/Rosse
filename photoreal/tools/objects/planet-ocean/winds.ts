// The shared wind, baked into nested square pages on the flat ground around the camera: slow wind, gusty wind, direction, surface film.
import { type V3, basis, clamp, noise, smooth, unit } from '../planet-surfaces/core.ts';
import { type WindBody, Wind, windOut } from '../planet-wind/wind.ts';
import type { Vortex } from '../planet-wind/weather.ts';
import { SeededWeather } from '../planet-wind/weather.ts';

import { type Isle, isleHeight } from './isles.ts';
import { Page } from '../planet-wind/terrain.ts';
export interface Pool { c: V3; born: number; life: number; jump: number; reach: number }
/** Where the wind comes from: the planet's record, or a set wind for a chosen sea state, always with the shared gusts on top. */
export interface WindSource { body: WindBody; seed: number; /** Set wind: speed and direction (rad from local x); left out: the planet's own weather. */ set?: { U: number; dir: number }; vortices?: Vortex[]; pools?: Pool[]; /** surface film 0..1 */ film: number; calm?: boolean; isles?: Isle[]; /** half size of the page near land, m */ near?: number }
export interface WindLevel { /** middle of the page */ cx: number; cy: number; half: number; n: number; d: Float32Array }
export interface Winds { src: WindSource; c: V3; ax: V3; ay: V3; t: number; lv: WindLevel[] }
export function planWinds(src: WindSource, c: V3, t: number, halves = [700, 6000, 60000], n = 192, mid: [number, number][] = []): Winds { const [ax, ay] = basis(unit(c)); return { src, c: unit(c), ax, ay, t, lv: halves.map((half, i) => ({ cx: mid[i]?.[0] ?? 0, cy: mid[i]?.[1] ?? 0, half, n, d: new Float32Array(new SharedArrayBuffer(4 * 6 * n * n)) })) }; }
let memo = '', W: Wind | null = null;
/** Pool task: rows of all levels, one after another. */
export function fillWinds(w: Winds, i0: number, i1: number): void {
  const s = w.src, key = JSON.stringify([s.body.name, s.seed, s.set, s.vortices, s.pools, s.calm, w.c]); if (key !== memo) { memo = key; const sw = new SeededWeather(s.body, s.seed); sw.extra = s.vortices ?? []; sw.calm = !!s.calm; W = new Wind(s.body, s.seed, s.set ? { at: (d, _t, o) => { const c = Math.cos(s.set!.dir), z = Math.sin(s.set!.dir), v: V3 = [0, 1, 2].map(i => s.set!.U * (w.ax[i]! * c + w.ay[i]! * z)) as V3, g = v[0] * d[0] + v[1] * d[1] + v[2] * d[2]; o.v = [v[0] - g * d[0], v[1] - g * d[1], v[2] - g * d[2]]; o.dT = s.body.dT; o.depth = s.body.depth; o.wet = 0; o.press = 0; return o; } } : sw); W.extraPools = s.pools ?? [];
    if (s.isles) { const R = s.body.R, D = (d: V3) => isleHeight(s.isles!, (d[0] * w.ax[0] + d[1] * w.ax[1] + d[2] * w.ax[2]) * R, (d[0] * w.ay[0] + d[1] * w.ay[1] + d[2] * w.ay[2]) * R, 600), q = s.isles[0]!, m = unit([0, 1, 2].map(i => w.c[i]! + (w.ax[i]! * q.x + w.ay[i]! * q.y) / R) as V3); W.page = new Page(s.body, W.weather, { height: D }, m, s.near ?? 9e4, 256, w.t); } }
  const o = windOut(), R = s.body.R; for (let r = i0; r < i1; r++) {
    let q = 0, j = r; while (j >= w.lv[q]!.n) { j -= w.lv[q]!.n; q++; } const L = w.lv[q]!, n = L.n, dx = 2 * L.half / n;
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) * dx - L.half + L.cx, y = (j + 0.5) * dx - L.half + L.cy, d = unit([w.c[0] + (w.ax[0] * x + w.ay[0] * y) / R, w.c[1] + (w.ax[1] * x + w.ay[1] * y) / R, w.c[2] + (w.ax[2] * x + w.ay[2] * y) / R]); W!.at(d, 10, w.t, dx, o); const p = 6 * (j * n + i), P = (v: V3, a: V3) => v[0] * a[0] + v[1] * a[1] + v[2] * a[2], ex = 0.55, m: V3 = o.mean;
      L.d[p] = Math.hypot(...m); L.d[p + 1] = Math.hypot(P(m, w.ax) + P(o.gust, w.ax), P(m, w.ay) + P(o.gust, w.ay)); L.d[p + 2] = P(m, w.ax) + ex * P(o.gust, w.ax) * 0.5; L.d[p + 3] = P(m, w.ay) + ex * P(o.gust, w.ay) * 0.5; L.d[p + 4] = film(s, x, y, L.d[p + 1]!, dx, L.d[p + 2]!, L.d[p + 3]!); L.d[p + 5] = o.pool;
    }
  }
}
/** Natural surface film: calm streaks and patches that lie smooth while the wind is light, torn away above some 6 m/s. */
function film(s: WindSource, x: number, y: number, U: number, dx: number, wx: number, wy: number): number { if (!s.film) return 0; const l = Math.hypot(wx, wy) || 1, c = wx / l, z = wy / l; void c; void z; const f = (L: number, q: number) => { if (L < 2 * dx) return 0; const c = Math.cos(0.7 + 1.3 * q), z = Math.sin(0.7 + 1.3 * q), X = (c * x - z * y) / L, Y = (z * x + c * y) / L; return noise(X + 0.8 * noise(X / 2.3, Y / 2.3, 3, 71 + q), Y + 0.8 * noise(X / 2.3, Y / 2.3, 9, 81 + q), 0.4, 60 + q); };   /* every size turned its own way, so no lattice shows */ if (dx > 90) { const big = 0.7 * f(42e3, 4) + 0.55 * f(13e3, 5) + 0.4 * f(4100, 6) + 0.25 * f(1300, 7); return s.film * smooth(0.2, 0.9, Math.abs(big) < 0.2 ? 1 - Math.abs(big) / 0.2 : big > 1.2 ? 0.7 : 0) * smooth(8, 4, U); } const v = 0.8 * f(1900, 0) + 0.6 * f(620, 1) + 0.4 * f(170, 2) + 0.25 * f(48, 3); return s.film * smooth(0.35, 0.85, Math.abs(v) < 0.22 ? 1 - Math.abs(v) / 0.22 : v > 1 ? 0.8 : 0) * smooth(6.5, 3, U); }
export const wr = { U: 0, G: 0, x: 1, y: 0, film: 0, pool: 0 };
/** Finest page that holds the place, blended into the next near its rim. */
export function readWind(w: Winds, x: number, y: number): void {
  wr.U = wr.G = wr.x = wr.y = wr.film = wr.pool = 0; let left = 1; const N = w.lv.length; for (let q = 0; q < N; q++) {
    const L = w.lv[q]!, last = q === N - 1, n = L.n, X = x - L.cx, Y = y - L.cy, e = Math.max(Math.abs(X), Math.abs(Y)) / L.half; if (e > 0.98 && !last) continue; const k = last ? left : left * smooth(0.96, 0.75, e); if (k <= 0) continue; const px = clamp((X / L.half + 1) * n / 2 - 0.5, 0, n - 1.001), py = clamp((Y / L.half + 1) * n / 2 - 0.5, 0, n - 1.001), i = px | 0, j = py | 0, a = px - i, b = py - j, o = 6 * (j * n + i), D = L.d, r = 6 * n, w0 = k * (1 - a) * (1 - b), w1 = k * a * (1 - b), w2 = k * (1 - a) * b, w3 = k * a * b;
    wr.U += D[o]! * w0 + D[o + 6]! * w1 + D[o + r]! * w2 + D[o + r + 6]! * w3; wr.G += D[o + 1]! * w0 + D[o + 7]! * w1 + D[o + r + 1]! * w2 + D[o + r + 7]! * w3; wr.x += D[o + 2]! * w0 + D[o + 8]! * w1 + D[o + r + 2]! * w2 + D[o + r + 8]! * w3; wr.y += D[o + 3]! * w0 + D[o + 9]! * w1 + D[o + r + 3]! * w2 + D[o + r + 9]! * w3; wr.film += D[o + 4]! * w0 + D[o + 10]! * w1 + D[o + r + 4]! * w2 + D[o + r + 10]! * w3; wr.pool += D[o + 5]! * w0 + D[o + 11]! * w1 + D[o + r + 5]! * w2 + D[o + r + 11]! * w3; left -= k; if (left <= 1e-3) return;
  }
}
