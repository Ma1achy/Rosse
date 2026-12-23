// Stored distances: how far the nearest ground or body is, kept for cubes of the world at a few sizes and filled when first asked.
// A ray in open air leaps by what is stored and asks the exact shape only near a surface. The live renderer keeps the same numbers in its bricks.
import { hash3 } from '../land-kinds/lib.ts'; import { ASK } from './blocks.ts';
/** Cube sides, m, wide first. */
const SIDES = [4, 1, 0.25, 0.0625] as const;
/** Broken faces step by a few centimetres, which a distance does not show ahead: kept off by this, m. */
const MARGIN = 0.03;
export interface Bricks { cap: number; key: Int32Array; d: Float32Array }
export const makeBricks = (bits = 21): Bricks => { const cap = 1 << bits; return { cap, key: new Int32Array(new SharedArrayBuffer(4 * cap)), d: new Float32Array(new SharedArrayBuffer(4 * cap)) }; };
/** A safe step from here, m, or 0 when a surface may be near. fp: pixel size; exact(x, y, z, fp): the clearance itself. */
export function leap(B: Bricks, x: number, y: number, z: number, fp: number, exact: (x: number, y: number, z: number, fp: number) => number): number {
  for (let l = 0; l < SIDES.length; l++) {
    const v = SIDES[l]!; if (v < 6 * fp && l) return 0; const i = Math.floor(x / v), j = Math.floor(y / v), k = Math.floor(z / v), X = (i + 0.5) * v, Y = (j + 0.5) * v, Z = (k + 0.5) * v, name = hash3(i, j, k, 41 + l) | 1; let at = (name >>> 5) & (B.cap - 1), d = NaN;
    for (let q = 0; q < 8; q++, at = (at + 1) & (B.cap - 1)) { const h = Atomics.load(B.key, at); if (h === name) { d = B.d[at]!; break; } if (h === 0) { ASK.wide = true; d = exact(X, Y, Z, 0.004 * v); ASK.wide = false; B.d[at] = d; Atomics.store(B.key, at, name); break; } }   // two workers may both fill a place: they write the same number
    if (d !== d) return 0; const s = 0.88 * d - Math.hypot(x - X, y - Y, z - Z) - MARGIN; if (s > 0.12 * v) return s; if (d < -v) return 0;
  } return 0;
}
