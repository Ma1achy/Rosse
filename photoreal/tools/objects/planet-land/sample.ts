// Reading the land maps at any place and texel size.
import { type V3, clamp, sector, smooth, su, sv } from '../planet-surfaces/core.ts';
import { APRON, CORE, LEVELS, type Land, type Map2, SIDE, bend, hidden, spline } from './land.ts';

export interface Ground { h: number; A: number; water: number; soil: number; ice: number; fresh: number; dx: number; slope: number; g: V3 }
const PL = ['h', 'A', 'water', 'soil', 'ice', 'fresh'] as const;
interface Mip { n: number; q: number; p: Float32Array[] }
const mips = new WeakMap<Map2, Mip[]>();
function mip(m: Map2, k: number): Mip {
  let a = mips.get(m); if (!a) { const A = m.A.map(x => Math.log2(Math.max(x, 1))); a = [{ n: SIDE, q: 1, p: [m.h, A, m.water, m.soil, m.ice, m.fresh] }]; mips.set(m, a); }
  while (a.length <= k) { const b = a[a.length - 1]!, n = b.n >> 1; a.push({ n, q: b.q * 2, p: b.p.map((s, z) => { const t = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = 2 * y * b.n + 2 * x; t[y * n + x] = z === 1 ? Math.max(s[o]!, s[o + 1]!, s[o + b.n]!, s[o + b.n + 1]!) : (s[o]! + s[o + 1]! + s[o + b.n]! + s[o + b.n + 1]!) / 4; } return t; }) }); }
  return a[k]!;
}
const bil = (a: Float32Array, n: number, x: number, y: number) => { x = clamp(x, 0, n - 1.001); y = clamp(y, 0, n - 1.001); const i = x | 0, j = y | 0, p = x - i, q = y - j, o = j * n + i; return (a[o]! * (1 - p) + a[o + 1]! * p) * (1 - q) + (a[o + n]! * (1 - p) + a[o + n + 1]! * p) * q; };
/** Level of map a page texel reads: the finest whose cells are no more than half as fine as needed. */
export const levelOf = (R: number, texel: number) => { const l = Math.log2(2 * R / (CORE * texel)); for (const L of LEVELS) if (l < L - 1.8) return L === LEVELS[0] ? 0 : L - 3; return LEVELS[LEVELS.length - 1]!; };
const BLEND = 18;
export function ground(land: Land, d: V3, texel: number, o: Ground): Ground {
  const R = land.s.R, L = levelOf(R, texel); o.h = o.A = o.water = o.soil = o.ice = o.fresh = 0; o.g = [0, 0, 0];
  const U = L < 12 ? land.inputs(d).ksn : 0;
  if (L === 0) { o.h = land.globe.height(d); if (o.h > 0) o.h += hidden(U, R * 1.57 / land.globe.N, 0) * smooth(0, 60, o.h); o.A = 0; o.dx = R * 1.57 / land.globe.N; o.water = o.h <= 0 ? 0 : 0; o.soil = 1; return o; }
  const f = sector(d), s = 2 ** L * CORE / 2, x0 = (su + 1) * s, y0 = (sv + 1) * s, last = LEVELS[LEVELS.length - 1]!, cell = R / s, q0: V3 = [d[0] * R, d[1] * R, d[2] * R], x = x0 + (L < last ? bend(q0, 0, cell, land.s.seed) * s / R : 0), y = y0 + (L < last ? bend(q0, 1, cell, land.s.seed) * s / R : 0), i = Math.floor(x / CORE), j = Math.floor(y / CORE), X = x - i * CORE, Y = y - j * CORE, k = Math.max(0, Math.min(3, Math.round(Math.log2(texel * s / R))));
  const side = (v: number): [number, number] => v < BLEND ? [-1, 0.5 * smooth(BLEND, -BLEND, v) * 1] : v > CORE - BLEND ? [1, smooth(CORE - BLEND, CORE + BLEND, v)] : [0, 0], [ai, aw0] = side(X), [bj, bw0] = side(Y), aw = ai < 0 ? smooth(BLEND, -BLEND, X) : aw0, bw = bj < 0 ? smooth(BLEND, -BLEND, Y) : bw0;
  for (let b = 0; b < 2; b++) for (let a = 0; a < 2; a++) {
    const w = (a ? aw : 1 - aw) * (b ? bw : 1 - bw); if (w <= 0.001) continue;
    const m = land.map(L, f, i + (a ? ai : 0), j + (b ? bj : 0)), M = mip(m, k), px = (X - (a ? ai * CORE : 0) + APRON) / M.q - 0.5, py = (Y - (b ? bj * CORE : 0) + APRON) / M.q - 0.5; o.dx = m.dx;
    o.h += w * (k ? bil(M.p[0]!, M.n, px, py) : spline(m.h, SIDE, px, py)); o.A += w * bil(M.p[1]!, M.n, px, py); o.water += w * bil(M.p[2]!, M.n, px, py); o.soil += w * bil(M.p[3]!, M.n, px, py); o.ice += w * bil(M.p[4]!, M.n, px, py); o.fresh += w * bil(M.p[5]!, M.n, px, py);
  }
  if (L < 12 && o.h > 0) o.h += hidden(U, o.dx, L) * smooth(0, 60, o.h) * (1 - Math.min(1, o.water));
  o.h += o.ice;
  // slope as a vector: from the map's own differences, one cell apart
  const m = land.map(L, f, i, j), M = mip(m, k), px = (X + APRON) / M.q - 0.5, py = (Y + APRON) / M.q - 0.5, e = Math.min(1, 1), q = m.step * M.q * 2 * e, du = (rd(M, k, m, px + e, py) - rd(M, k, m, px - e, py)) / q, dv = (rd(M, k, m, px, py + e) - rd(M, k, m, px, py - e)) / q, iu = f < 2 ? 1 : f < 4 ? 2 : 0, iv = f < 2 ? 2 : f < 4 ? 0 : 1, c = du * d[iu]! + dv * d[iv]!;
  o.g = [-c * d[0], -c * d[1], -c * d[2]]; o.g[iu]! += du; o.g[iv]! += dv; o.g[0] /= R; o.g[1] /= R; o.g[2] /= R;
  return o;
}
const rd = (M: Mip, k: number, m: Map2, x: number, y: number) => k ? bil(M.p[0]!, M.n, x, y) : spline(m.h, SIDE, x, y);
void PL;
export const CELLS = CORE;
