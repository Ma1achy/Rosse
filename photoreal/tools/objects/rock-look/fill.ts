// The passes that fill the light cache for one view, shared by any number of workers. `sync(count, f, chunk)` shares out the work and waits for all.
import type { Renderer } from '../land-kinds/render.ts';
import { type CellStore, PAGES, RAYS, REC } from './cells.ts';
const f32 = (n: number) => new Float32Array(new SharedArrayBuffer(4 * n)), i32 = (n: number) => new Int32Array(new SharedArrayBuffer(4 * n));
/** step: pixels between first looks, in a picture 1600 wide. seen, far: most new cells in one picture, in sight and met by their rays; rays: for each of them. bounces: orders of light kept. */
export const FILL = { step: 6, seen: 32768, rays: RAYS, far: 65536, farRays: 16, bounces: 5 };
export interface Work { R0: Float32Array; R1: Float32Array; H0: Int32Array; H1: Int32Array; L0: Float32Array; L1: Float32Array }
const grid = (W: number, H: number) => { const step = Math.max(1, Math.round(FILL.step * W / 1600)); return { step, w: Math.ceil(W / step), h: Math.ceil(H / step) }; };
export function makeWork(W: number, H: number): Work { const g = grid(W, H), n = FILL.seen * RAYS, m = FILL.far * FILL.farRays; return { R0: f32(g.w * g.h * 2 * REC), R1: f32(n * REC), H0: i32(n), H1: i32(m), L0: f32(n * 3), L1: f32(m * 3) }; }
export type Sync = (count: number, f: (k: number) => void, chunk?: number) => void;
export function fill(R: Renderer, C: CellStore, K: Work, W: number, H: number, sync: Sync): void {
  const { step, w, h } = grid(W, H), A = RAYS, B = FILL.farRays, sort = (g: number) => { C.list.subarray(g * C.cap, g * C.cap + C.n[g]!).sort((a, b) => C.key[a]! - C.key[b]!); };   // sorted by name, so that numbering never depends on who came first
  sync(h, j => R.first(j, step, K.R0)); sync(w * h * 2, i => R.file(i, K.R0, 0), 256);
  sync(1, () => { sort(0); const m = Math.min(C.n[0]!, FILL.seen, PAGES - C.n[2]!); for (let i = 0; i < m; i++) C.page[C.list[i]!] = C.n[2]! + i; C.n[3] = m; }); const n0 = C.n[3]!;
  sync(n0, i => R.spread(C.list[i]!, 0, i * A, A, K.R1, K.R0, K.H0, K.L0), 16); sync(n0 * A, i => { if (K.H0[i] === -3) R.file(i, K.R1, 1); }, 512); sync(1, () => sort(1)); const n1 = Math.min(C.n[1]!, FILL.far);
  sync(n1, i => R.spread(C.list[C.cap + i]!, 1, i * B, B, undefined, K.R1, K.H1, K.L1), 16); sync(n0 * A, i => R.settle(i, K.R1, K.H0), 512);
  for (let q = 0; q < FILL.bounces; q++) {
    const last = q === FILL.bounces - 1, keep = (g: number, i: number) => { const p = C.list[g * C.cap + i]! * 3; for (let c = 0; c < 3; c++) { C.out[p + c] = C.next[p + c]!; C.soft[p + c] = C.soft2[p + c]!; } };
    sync(n0, i => R.bounce(C.list[i]!, i * A, A, K.H0, K.L0, last, true), 64); sync(n1, i => R.bounce(C.list[C.cap + i]!, i * B, B, K.H1, K.L1, last, false), 64); sync(n0, i => keep(0, i), 512); sync(n1, i => keep(1, i), 512);
  }
}
/** After a picture: its cells are finished and stay as they are for the pictures after it. */
export function seal(C: CellStore): void { for (let g = 0; g < 2; g++) for (let i = 0; i < C.n[g]!; i++) C.gen[C.list[g * C.cap + i]!] = -1; C.n[2]! += C.n[3]!; C.n[0] = C.n[1] = C.n[3] = 0; }
