/**
 * The star ladder: every star of the smooth population, at one place for every observer.
 *
 * One rung per half magnitude of absolute G. A rung's stars live in cells of the galaxy's own octree lattice, at the
 * level where a cell near the solar circle holds a few of them, so a star's address is rung, cell and rank. An observer
 * walks each rung only as far as its stars stay above the flux limit; what falls below that limit, or fades across it,
 * is left in the smooth light the march draws (`unresolved`). Stars and smooth light come from the same density and the
 * same luminosity function (scene/star-counts.ts), so their sum does not depend on the limit or on the observer.
 *
 * Why the renderer's camera starfield is not used here: its levels follow the camera (stellarLevels), so a star seen
 * from one place is not in the catalogue of another. See docs/objects/one-world.md, section 3.
 */
import { hash4, Rand } from '../planet-surfaces/core';
import { LF_M0, LF_DM, LF_N, LF_TOP, starCountTables } from '../../../src/photometric/scene/star-counts';
import { CLIPMAP_CELL } from '../../../src/photometric/generated/config';
import { density, type Galaxy, type V3 } from './galaxy';

const solarG = 4.67;                                                    // star-counts.ts
export const lumOf = (M: number) => 1e-6 * 10 ** (0.4 * (solarG - M));  // 1e6 Lsun
export const magOf = (lum: number) => solarG - 2.5 * Math.log10(lum * 1e6);
const lerp = (t: Float64Array, M: number) => { const x = Math.min(LF_N - 1.0001, Math.max(0, (M - LF_M0) / LF_DM)), i = Math.floor(x); return t[i]! + (x - i) * (t[i + 1]! - t[i]!); };

export const STEP = 0.5;
export const RUNGS = Math.round((LF_M0 + (LF_N - 1) * LF_DM - LF_TOP) / STEP);
export interface Rung { M: number; lum: number; level: number; size: number; perDensity: number }
/** Stars wanted in a cell where the light is 0.045 Lsun / pc^3 (the solar circle of this record). */
const PER_CELL = 6;
export function rungs(g: Galaxy): Rung[] {
  const m0 = lumOf(0);                                                  // the tables count stars per unit light of one M = 0 star
  return Array.from({ length: RUNGS }, (_, k) => {
    const M = LF_TOP + (k + 0.5) * STEP, n = lerp(starCountTables.brighter, M + STEP / 2) - lerp(starCountTables.brighter, M - STEP / 2);
    const light = lerp(starCountTables.light, M + STEP / 2) - lerp(starCountTables.light, M - STEP / 2);
    const perDensity = g.lightPerDensity / m0 * n;                      // stars per scene unit cubed at density 1
    const near = 0.045e-6 * g.pc ** 3 / g.lightPerDensity * perDensity, want = Math.cbrt(PER_CELL / near);
    const level = Math.max(1, Math.round(1 + Math.log2(CLIPMAP_CELL / want)));
    return { M, lum: light / n * m0, level, size: CLIPMAP_CELL * 2 ** (1 - level), perDensity };
  });
}
/** A star is drawn at weight 0 at the flux limit and at 1 from FADE times it. */
export const FADE = 2;
export const shownAt = (over: number) => { const t = Math.min(1, Math.max(0, Math.log(over) / Math.log(FADE))); return t * t * (3 - 2 * t); };

/** Share of the smooth population's light not drawn as stars, against x = limit x distance^2 (1e6 Lsun). */
export function unresolved(rs: Rung[], x: number): number {
  let left = 0, all = 0; for (const r of rs) { const w = r.lum * r.perDensity; all += w; left += w * (1 - shownAt(r.lum / Math.max(x, 1e-300))); }
  return left / all;
}

export interface Star { at: V3; lum: number; M: number; T: number; id: string }
const DENS_MAX = 4.2;
/** Colour temperature. Main sequence below M = 3.5; above it giants, or hot young stars in star-forming places (PRIOR relation). */
const MS: [number, number][] = [[-2.5, 21000], [-1, 16000], [0, 11500], [1, 9500], [2, 8300], [3, 7000], [4, 6150], [4.67, 5770], [5.5, 5300], [6.5, 4800], [8, 4000], [10, 3450], [12, 3150], [14, 2900], [16.5, 2500]];
export function msT(M: number) { let i = 1; while (i < MS.length - 1 && MS[i]![0] < M) i++; const [a, b] = [MS[i - 1]!, MS[i]!], f = Math.min(1, Math.max(0, (M - a[0]) / (b[0] - a[0]))); return a[1] * (b[1] / a[1]) ** f; }
function temperature(M: number, young: number, u: number, v: number) {
  const giants = M > 3.5 ? 0 : M < 0 ? 0.92 - 0.75 * young : 0.55 - 0.35 * young;
  if (u < giants) return (M < -1 ? 3700 : M < 0.4 ? 4250 : M < 1.4 ? 4750 : 5050) * (0.94 + 0.14 * v);
  return msT(M) * (0.95 + 0.1 * v);
}

const held = new WeakMap<Galaxy, Map<string, Star[]>>();
const rungsOf = new WeakMap<Galaxy, Rung[]>();
export const ladder = (g: Galaxy) => { let r = rungsOf.get(g); if (!r) rungsOf.set(g, r = rungs(g)); return r; };
/** The stars of one cell: a Poisson count at the cell's own peak density, thinned by the density at each place. */
export function cellStars(g: Galaxy, k: number, x: number, y: number, z: number): Star[] {
  let m = held.get(g); if (!m) held.set(g, m = new Map()); const key = `${k}.${x}.${y}.${z}`, was = m.get(key); if (was) return was;
  const r = ladder(g)[k]!, s = r.size, out: Star[] = [], rnd = new Rand(hash4(x, y, z, (g.seed ^ Math.imul(k + 1, 0x9e3779b1)) | 0));
  // a bound on the density in the cell from nine points, with room for arms and the vertical fall between them
  let top = 0; for (let c = 0; c < 9; c++) top = Math.max(top, density(g, c === 8 ? [(x + 0.5) * s, (y + 0.5) * s, (z + 0.5) * s] : [(x + (c & 1)) * s, (y + ((c >> 1) & 1)) * s, (z + (c >> 2)) * s]).total);
  if (z === 0 || z === -1) top = Math.max(top, density(g, [(x + 0.5) * s, (y + 0.5) * s, 0]).total);
  top = Math.min(DENS_MAX, top * (s > 0.01 ? 1.6 : 1.15));
  if (top > 1e-5) {
    const n = rnd.poisson(top * r.perDensity * s ** 3);
    for (let i = 0; i < n; i++) {
      const p: V3 = [(x + rnd.u()) * s, (y + rnd.u()) * s, (z + rnd.u()) * s], a = rnd.u(), b = rnd.u(), u = rnd.u(), v = rnd.u(), d = density(g, p); if (a * top > d.total) continue;
      const M = r.M + (b - 0.5) * STEP;
      out.push({ at: p, lum: r.lum * lumOf(M) / lumOf(r.M), M, T: temperature(M, d.young, u, v), id: `${k}.${x}.${y}.${z}.${i}` });
    }
  }
  if (m.size > 600000) m.clear(); m.set(key, out); return out;
}
/** Star by address: the same record whoever asks. */
export function starAt(g: Galaxy, id: string): Star {
  const [k, x, y, z] = id.split('.').map(Number) as [number, number, number, number, number], s = cellStars(g, k, x, y, z).find(q => q.id === id);
  if (!s) throw new Error(`no star ${id}`); return s;
}
/** Every ladder star above the flux limit (1e6 Lsun per scene unit squared) from `eye`. `keep`: a cone test (direction, half angle of the cell). */
export function starsFrom(g: Galaxy, eye: V3, limit: number, keep?: (d: V3, dist: number, half: number) => boolean, cone?: { axis: V3; half: number }): Star[] {
  const out: Star[] = [];
  ladder(g).forEach((r, k) => {
    const reach = Math.sqrt(r.lum * 10 ** (0.2 * STEP) / limit), s = r.size, half = 0.8661 * s;
    if (reach < 1e-9) return; const lo = eye.map(e => Math.floor((e - reach) / s)), hi = eye.map(e => Math.floor((e + reach) / s));
    if (cone && cone.half < 0.12) {          // a telescope: walk its axis, not the ball it looks out of
      const seen = new Set<string>(), t = Math.tan(cone.half);
      for (let d = 0; d < reach + s; d += 0.5 * s) {
        const w = Math.ceil((d * t + half) / s), m = eye.map((e, i) => Math.floor((e + cone.axis[i]! * d) / s)); if (Math.abs(m[2]! * s) > 0.55 || Math.hypot(m[0]! * s, m[1]! * s) > 5.2) break;
        for (let z = m[2]! - w; z <= m[2]! + w; z++) for (let y = m[1]! - w; y <= m[1]! + w; y++) for (let x = m[0]! - w; x <= m[0]! + w; x++) {
          const key = `${x}.${y}.${z}`; if (seen.has(key)) continue; seen.add(key); const c: V3 = [(x + 0.5) * s - eye[0], (y + 0.5) * s - eye[1], (z + 0.5) * s - eye[2]]; if (keep && !keep(c, Math.hypot(...c), half)) continue;
          for (const q of cellStars(g, k, x, y, z)) { const e2 = (q.at[0] - eye[0]) ** 2 + (q.at[1] - eye[1]) ** 2 + (q.at[2] - eye[2]) ** 2; if (q.lum > limit * e2) out.push(q); }
        }
      }
      return;
    }
    const zMax = 0.55, z0 = Math.max(lo[2]!, Math.floor(-zMax / s)), z1 = Math.min(hi[2]!, Math.floor(zMax / s));   // nothing is lost above: bulge and disc end there
    for (let z = z0; z <= z1; z++) for (let y = lo[1]!; y <= hi[1]!; y++) for (let x = lo[0]!; x <= hi[0]!; x++) {
      const c: V3 = [(x + 0.5) * s - eye[0], (y + 0.5) * s - eye[1], (z + 0.5) * s - eye[2]], d = Math.hypot(...c);
      if (d > reach + half || Math.hypot(c[0] + eye[0], c[1] + eye[1]) > 5.2 || (keep && !keep(c, d, half))) continue;
      for (const q of cellStars(g, k, x, y, z)) { const e2 = (q.at[0] - eye[0]) ** 2 + (q.at[1] - eye[1]) ** 2 + (q.at[2] - eye[2]) ** 2; if (q.lum > limit * e2) out.push(q); }
    }
  });
  return out;
}
