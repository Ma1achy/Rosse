// Trees over a height map: spired conifers, broad crowns and low scrub, each tree its own size, shape and shade. Stands thin out by losing trees, never by a line.
import { hash4, noise, sat, smooth } from '../planet-surfaces/core.ts';
import { COST } from './face.ts';

export interface Wood { /** Full height, m. */ H: number; /** Share of conifers. */ spire: number; seed: number }
/** What stands here: h above ground (0 none), tone -0.5..0.5 of this tree, lit 0..1 from skirt to tip, kind 0 none 1 spire 2 broad 3 scrub, floor: how dark the ground between is. */
export const tree = { h: 0, tone: 0, lit: 0, kind: 0, floor: 1, seen: 0 };
/** Density with clearings of every size (area falls with size, none favoured), thinner on steep and on dry ground. d: 0..1 from the map. */
export function stand(d: number, x: number, y: number, slope: number, seed: number, fp: number): number {
  if (d <= 0.004) return 0; let v = 0; for (let l = 640, a = 0.42, k = 0; k < 6 && l > 2 * fp; k++, l *= 0.41, a *= 0.8) { COST.noise++; v += a * noise(x / l, y / l, 0.5, seed + k); }
  return sat(d * 1.12 + (0.52 * v) * (1 - Math.abs(2 * d - 1) * 0.55)) * smooth(1.5, 0.75, slope) * smooth(0, 0.12, d);
}
/** Trees at a point. dens: from stand(). Two sizes of cell: the crown layer, and young trees and scrub in the light of gaps and edges. */
export function treesAt(W: Wood, x: number, y: number, dens: number, fp: number): void {
  COST.trees++; tree.h = 0; tree.kind = 0; tree.floor = 1; tree.lit = 0; tree.tone = 0; const D = W.H * 0.42, far = smooth(0.55 * D, 1.5 * D, fp); tree.seen = 1 - far; if (dens <= 0.004) return; tree.floor = 1 - 0.6 * dens;
  if (far >= 1) { tree.kind = 2; tree.h = dens * W.H * 0.55; tree.lit = 0.6; return; }
  layer(W, x, y, D, dens * 1.05, 1, fp, W.seed); if (dens < 0.93) layer(W, x, y, D * 0.46, 0.55 * dens * (1 - 0.6 * dens) + 0.02 * smooth(0, 0.2, dens), 0.34, fp, W.seed + 9);
}
function layer(W: Wood, x: number, y: number, D: number, p: number, k: number, fp: number, seed: number): void {
  const gx = x / D, gy = y / D, i0 = Math.floor(gx), j0 = Math.floor(gy);
  for (let j = j0 - 1; j < j0 + 2; j++) for (let i = i0 - 1; i < i0 + 2; i++) {
    COST.hash++; const h = hash4(i, j, 7, seed); if ((h & 1023) / 1024 > p) continue; const g = hash4(j, i, 8, seed), z = (g & 255) / 255, cx = i + 0.5 + 0.84 * (((h >>> 10) & 1023) / 1023 - 0.5), cy = j + 0.5 + 0.84 * (((h >>> 20) & 1023) / 1023 - 0.5), X = gx - cx, Y = gy - cy, l = Math.hypot(X, Y), spire = ((g >>> 8) & 255) / 255 < W.spire, scrub = k < 1 && ((g >>> 16) & 255) / 255 < 0.6; if (l > 0.95) continue;
    const T = W.H * k * (0.5 + 0.62 * z ** 0.7), an = Math.atan2(Y, X), id = g & 1023; let t = 0, e: number, kind: number;
    if (spire && !scrub) { const R = 0.24 + 0.13 * ((g >>> 24) & 255) / 255; e = l / R; COST.noise++; if (fp < 0.12 * D) e += 0.20 * Math.sin(an * 5 + id) * Math.cos(an * 3 + id * 0.7) * e + 0.25 * noise(X * 11, Y * 11, id, seed) * e; if (e >= 1) continue;
      const q = 1 - e, wh = fp < 0.03 * T ? 0.045 * Math.sin(q * 34 + 2 * Math.sin(an * 5 + id)) * smooth(0, 0.15, q) * smooth(1, 0.7, q) : 0; t = T * (0.13 + 0.87 * q ** 0.86 + wh); kind = 1; e = 0.85 * e; }
    else { const R = scrub ? 0.42 + 0.14 * z : 0.40 + 0.24 * ((g >>> 24) & 255) / 255; let a = 0; e = 9; // a crown is several rounded masses on leaning limbs, not one dome
      for (let m = 0; m < (scrub ? 2 : 5); m++) { const am = m * 1.31 + id, rm = m ? R * 0.46 : 0, qx = X - rm * Math.cos(am), qy = Y - rm * Math.sin(am), r = R * (m ? 0.44 + 0.2 * ((g >>> (m * 3)) & 7) / 7 : 0.62); let d = Math.hypot(qx, qy) / r; if (d > 1.35) continue; if (fp < 0.1 * D) { COST.noise++; d += 0.17 * noise(gx * 7, gy * 7, m * 3.1, seed + 2); if (fp < 0.035 * D) { COST.noise++; d += 0.11 * noise(gx * 21, gy * 21, m, seed + 3); } } if (d >= 1) continue; const top = (m ? 0.62 + 0.26 * ((g >>> (m * 3 + 4)) & 7) / 7 : 0.98) * T, v = top - (scrub ? 0.7 : 0.42) * T * (1 - Math.sqrt(1 - d * d)); if (v > a) { a = v; e = d; } }
      if (a <= 0) continue; t = a; kind = scrub ? 3 : 2; }
    if (t > tree.h) { tree.h = t; tree.kind = kind; tree.tone = ((g >>> 4) & 255) / 255 - 0.5; tree.lit = sat(1.05 - e) * (0.45 + 0.55 * t / T); }
  }
}
/** Factors on a canopy colour for a tree: conifers darker and bluer, broad crowns lighter and yellower, scrub greyer; brighter toward the tip. */
export function leafTint(o: number[]): number { const a = tree.tone, l = 0.62 + 0.75 * tree.lit; const c = tree.kind === 1 ? [0.80, 0.88, 0.98] : tree.kind === 3 ? [1.55, 1.4, 1.35] : [1.18, 1.14, 0.92]; o[0] = c[0]! * l * (1 + 0.5 * a); o[1] = c[1]! * l * (1 + 0.28 * a); o[2] = c[2]! * l * (1 + 0.1 * a); return l; }
