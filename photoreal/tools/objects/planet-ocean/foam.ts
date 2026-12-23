// Foam: born where the surface folds, then fading while it stays on its water. One stored number per place,
//   G = max over the last seconds of (-(stretch at age a) - a * RATE),
// so the picture at any time needs only a fixed short window, never the whole past; stepping frame by frame gives the same G.
// Foam lies where G passes a level chosen from G's own distribution so that the share covered is the measured one for the local wind.
import { clamp, noise, sat, smooth } from '../planet-surfaces/core.ts';
import { type Sea, lightOut, slopes } from './field.ts';
import { shared } from './pool.ts';
import { whitecaps } from './spectrum.ts';
import type { Winds } from './winds.ts';
/** Fold lost per second, in units of the rms stretch: foam from a fold half an rms past the level lives 3 to 4 s. */ export const RATE = 0.15, WINDOW = 9, STEPS = 11, BINS = 512;
export interface FoamLevel { half: number; n: number; cx: number; cy: number; G: Float32Array; cdf: Float32Array }
export interface Foam { lv: FoamLevel[]; seed: number; /** wind direction for streaks */ dir: number; on: boolean; streak: number; /** rms of the stretch, set each frame */ sg: number }
export function planFoam(seed: number, dir: number, U: number, halves: number[], ahead: [number, number], n = 512): Foam { return { seed, dir, on: U > 3.5, sg: 0.1, streak: smooth(11, 38, U), lv: halves.map(half => ({ half, n, cx: ahead[0] * half * 0.8, cy: ahead[1] * half * 0.8, G: shared(n * n), cdf: shared(BINS) })) }; }
/** Pool task: rows of all levels. first: start of a window. dt: seconds since the last call. */
export function stepFoam(a: { f: Foam; s: Sea; w: Winds; dt: number; first: boolean }, i0: number, i1: number): void {
  for (let r = i0; r < i1; r++) { let q = 0, j = r; while (j >= a.f.lv[q]!.n) { j -= a.f.lv[q]!.n; q++; } const L = a.f.lv[q]!, n = L.n, dx = 2 * L.half / n; for (let i = 0; i < n; i++) { const o = j * n + i; slopes(a.s, a.w, (i + 0.5) * dx - L.half + L.cx, (j + 0.5) * dx - L.half + L.cy, 0.8); const O = lightOut, J = (1 + O.xx) * (1 + O.yy) - O.xy * O.xy, old = a.first ? -9 : L.G[o]! - a.dt * RATE * a.f.sg; L.G[o] = Math.max(old, -J); } }
}
/** Sorts G into a table: cdf[b] = level that a share b / BINS of the places lies above. */
export function rank(f: Foam): void { for (const l of f.lv) { const s = Float32Array.from(l.G).filter((_, i) => i % 7 === 0).sort(), n = s.length; for (let b = 0; b < BINS; b++) l.cdf[b] = s[Math.max(0, Math.min(n - 1, Math.floor(n * (1 - (b + 0.5) / BINS * 0.6))))]!; } }
export const lace = (x: number, y: number, fp: number, s: number) => { // ridged, warped cells: holes with bright rims
  let v = 0, k = 0; for (const [L, w] of [[1.7, 0.5], [0.55, 0.38], [0.17, 0.3], [0.05, 0.2]] as const) { const g = smooth(1, 2.5, L / fp); if (g <= 0) break; const wx = 0.35 * noise(x / (1.4 * L), y / (1.4 * L), 1.5, s + 7), n = 1 - Math.abs(noise(x / L + wx, y / L - wx, 0.5, s + k)) * 1.25; v += w * g * n; k++; } return v; };
export const foamOut = { cover: 0, deep: 0, fresh: 0, /** 0.6..1.2 brightness of the froth */ tex: 1, /** light on its lumps */ lit: 1 };
/** Foam at rest place x, y for wind U over a footprint fp. cover: share of white; deep: bubbles under the surface. */
export function foam(f: Foam, x: number, y: number, U: number, fp: number): void {
  foamOut.cover = foamOut.deep = foamOut.fresh = 0; { const f1 = smooth(1.2, 0.5, fp), f2 = smooth(0.35, 0.12, fp), n = f1 > 0 ? noise(x / 0.75, y / 0.75, 0.2, 61) : 0, m = f2 > 0 ? noise(x / 0.22, y / 0.22, 0.2, 62) : 0, L0 = noise(x / 3.2, y / 3.2, 0.2, 63) * smooth(4, 1.5, fp); foamOut.tex = 0.92 + 0.13 * f1 * n + 0.12 * f2 * m + 0.12 * L0; foamOut.lit = Math.max(0.2, 1 + 0.32 * f1 * n + 0.3 * f2 * m); } if (!f.on) return; const W = whitecaps(U); if (W <= 0) return; let c = 0, left = 1, dp = 0, fr = 0; for (let q = 0; q < f.lv.length && left > 1e-3; q++) {
    const l = f.lv[q]!, tx = 2 * l.half / l.n, e = Math.max(Math.abs(x - l.cx), Math.abs(y - l.cy)) / l.half; if (e > 0.985 || (fp > 3 * tx && q < f.lv.length - 1)) continue; const k = left * smooth(0.98, 0.8, e) * (q < f.lv.length - 1 ? smooth(3, 1.5, fp / tx) : 1); left -= k; const px = clamp((x - l.cx + l.half) / tx - 0.5, 0, l.n - 1.001), py = clamp((y - l.cy + l.half) / tx - 0.5, 0, l.n - 1.001), i = px | 0, j = py | 0, p = px - i, r = py - j, o = j * l.n + i, D = l.G; let G = (D[o]! * (1 - p) + D[o + 1]! * p) * (1 - r) + (D[o + l.n]! * (1 - p) + D[o + l.n + 1]! * p) * r;
    // rows of foam along the wind in strong wind
    if (f.streak > 0) { const co = Math.cos(f.dir), si = Math.sin(f.dir), u = co * x + si * y, v = -si * x + co * y, w = 0.7 * noise(u / 210, v / 16 + 0.6 * noise(u / 90, v / 40, 2, 31), 0.3, 32) * smooth(1, 3, 16 / fp) + 0.5 * noise(u / 60, v / 4.5 + 0.5 * noise(u / 30, v / 12, 4, 33), 0.7, 34) * smooth(1, 3, 4.5 / fp) ; G += 0.8 * f.sg * f.streak * w; }
    const b = clamp(W * 0.92 / 0.6 * BINS, 0, BINS - 1.001), bi = b | 0, lev = l.cdf[bi]! + (l.cdf[bi + 1]! - l.cdf[bi]!) * (b - bi), wd = 0.32 * f.sg, x0 = (G - lev) / wd, near = smooth(0.7, 0.2, fp), a = near > 0 ? x0 + 1.9 * near * (lace(x, y, fp, f.seed & 1023) - 0.5) : x0 - 0.35, big = smooth(40, 12, Math.max(tx, 0.6 * fp)), veil = f.streak > 0 && x0 > -7 && fp < 3 ? 0.65 * f.streak * smooth(0.95, 1.25, (near > 0 ? lace(x, y, fp, 77) : 0.7) + 0.09 * (x0 + 2.5)) : 0; c += k * mix(W, Math.max(veil, mix(smooth(-0.7, 0.9, a), smooth(-0.35, 0.55, a), near)), big); dp += k * mix(W, sat(0.75 + 0.35 * x0), big); fr += k * big * sat(0.55 + 0.4 * x0); }
  if (left > 1e-3) { c += left * W; dp += left * W; } foamOut.cover = c; foamOut.deep = dp * dp; foamOut.fresh = fr;
}
/** Quick mean share of foam over some metres, for spray: no lace. */
export function foamNear(f: Foam, x: number, y: number, U: number): number { const W = whitecaps(U); if (!f.on || W <= 0) return 0; for (const l of f.lv) { const tx = 2 * l.half / l.n, px = (x - l.cx + l.half) / tx, py = (y - l.cy + l.half) / tx; if (tx < 0.15 || px < 1 || py < 1 || px > l.n - 2 || py > l.n - 2) continue; if (tx > 9) break; const i = Math.floor(px), j = Math.floor(py), b = Math.min(W * 2.5 * BINS | 0, BINS - 1), G = 0.25 * (l.G[j * l.n + i]! + l.G[j * l.n + i + 1]! + l.G[(j + 1) * l.n + i]! + l.G[(j + 1) * l.n + i + 1]!); return sat(0.5 + (G - l.cdf[b]!) / (1.5 * f.sg)); } return W; }
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
