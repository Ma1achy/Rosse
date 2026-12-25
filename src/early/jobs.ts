/** Work of the first light, for the engine's one queue (engine/jobs.ts). A piece of the sky is a minute's work; what is made is kept between visits. */
import type { JobSource } from '../engine/jobs';
import { BEND_RINGS, EARLY_MAKER, RINGS, bakePart, clusterPart, deflection, project, skyPiece, type Slab, type Triple } from './core';
import { PATCH, patchWay, ringAngle, spinOf } from './sky';

export interface PieceAsk { seed: number; from: Triple; row: number; col: number }
export interface PatchAsk { seed: number; from: Triple; axis: Triple; x: number; y: number }
export interface BakeAsk { seed: number; slab: Slab; i: number; j: number }
/** Points of one piece of the whole sky, and of one of the patch and of the slab. */
export const PIECE = { rows: 128, cols: 256 } as const, PART = { w: 120, h: 108 } as const, BAKED = 48;
const waysOf = (rows: number, cols: number, row0: number, col0: number) => {
  const d = new Float64Array(3 * rows * cols);
  for (let r = 0, o = 0; r < rows; r++) for (let c = 0; c < cols; c++, o += 3) {
    // over a pole a row goes on on the other side
    const q = row0 + r, over = q < 0 || q >= RINGS, th = ringAngle(q < 0 ? -1 - q : q >= RINGS ? 2 * RINGS - 1 - q : q, RINGS), p = Math.PI * (col0 + c) / RINGS + (over ? Math.PI : 0), s = Math.sin(th);
    d[o] = s * Math.cos(p); d[o + 1] = s * Math.sin(p); d[o + 2] = Math.cos(th);
  }
  return d;
};
const EDGE = 3;
export const EARLY: JobSource = { id: 'early', jobs: {
  /** dT/T of rows x cols points, before the matter in front bends it. */
  sky: { estimateMs: 90000, keep: EARLY_MAKER, run: (a: PieceAsk) => ({ v: skyPiece(a.row, PIECE.rows, a.col, PIECE.cols, a.seed, a.from, null) }) },
  /** Q and U of the same points, from the shared field's bands to 5. */
  spin: { estimateMs: 90000, keep: EARLY_MAKER, run: (a: PieceAsk) => {
    const rows = PIECE.rows + 2 * EDGE, cols = PIECE.cols + 2 * EDGE;
    return { v: spinOf(project('polarisation', waysOf(rows, cols, a.row - EDGE, a.col - EDGE), 0, 5, a.seed, a.from), rows, cols, a.row - EDGE, EDGE) };
  } },
  /** Slopes of the potential that bends the light, whole sky. */
  bend: { estimateMs: 120000, keep: EARLY_MAKER, run: (a: { seed: number; from: Triple }) => {
    const n = BEND_RINGS, d = new Float64Array(6 * n * n);
    for (let r = 0, o = 0; r < n; r++) for (let c = 0; c < 2 * n; c++, o += 3) { const th = ringAngle(r, n), p = Math.PI * c / n; d[o] = Math.sin(th) * Math.cos(p); d[o + 1] = Math.sin(th) * Math.sin(p); d[o + 2] = Math.cos(th); }
    return { v: deflection(project('bending', d, 0, 3, a.seed, a.from), n) };
  } },
  /** The deep patch: temperature and the potential of polarisation, every scale from the shared field, nothing at random. */
  patch: { estimateMs: 120000, keep: EARLY_MAKER, run: (a: PatchAsk) => {
    const d = new Float64Array(3 * PART.w * PART.h);
    for (let y = 0, o = 0; y < PART.h; y++) for (let x = 0; x < PART.w; x++, o += 3) d.set(patchWay(a.axis, a.x + x, a.y + y), o);
    return { t: project('temperature', d, 0, PATCH.top, a.seed, a.from), e: project('polarisation', d, 0, PATCH.top, a.seed, a.from) };
  } },
  bake: { estimateMs: 60000, keep: EARLY_MAKER, run: (a: BakeAsk) => ({ v: bakePart(a.slab, a.seed, a.i, Math.min(a.i + BAKED, slabSize(a.slab)[0]), a.j, Math.min(a.j + BAKED, slabSize(a.slab)[1])) }) },
  cluster: { estimateMs: 60000, keep: EARLY_MAKER, run: (a: { row: number; rows: number }) => ({ v: clusterPart(a.row, a.rows) }) },
} };
export const slabSize = (s: Slab): [number, number] => [Math.floor(2 * s.half[0] / s.du) + 1, Math.floor(2 * s.half[1] / s.du) + 1];
