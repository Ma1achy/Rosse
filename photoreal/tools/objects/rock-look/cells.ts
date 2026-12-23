// The light cache: cells of the world, found by hashing, each holding the light that arrives there by direction and the light its ground sends out.
// A cell is a cube of the world about 24 pixels wide, for one of six facings. It is filled once and stays: nothing depends on the screen, so nothing pops.
// All workers fill it together. Whatever order they run in, the result is the same: claims are settled by the lowest candidate number, and sums are whole numbers.
import { hash3 } from '../land-kinds/lib.ts';

const f32 = (n: number) => new Float32Array(new SharedArrayBuffer(4 * n)), i32 = (n: number) => new Int32Array(new SharedArrayBuffer(4 * n));
/** Pixels to a cell's side. */
export const PIXELS = 24;
/** Numbers kept for each candidate point: place 3, broad normal 3, reflectance 3, sunlight arriving 3, pixel size. */
export const REC = 13;
export interface CellStore {
  cap: number; /** 31-bit name of the cell in each slot, 0 empty */ key: Int32Array; /** lowest candidate that named it */ own: Int32Array; gen: Int32Array;
  /** sums over candidates, in 1/4096: reflectance 3, sunlight 3, count */ sum: Int32Array;
  /** where its rays start */ at: Float32Array; /** light sent out, per sr; two buffers for the bounces */ out: Float32Array; next: Float32Array;
  /** nine numbers a channel: light arriving by direction */ sh: Float32Array;
  /** slots in use, by generation */ list: Int32Array; n: Int32Array;
}
export const makeCells = (bits: number): CellStore => { const cap = 1 << bits; return { cap, key: i32(cap), own: i32(cap).fill(0x7fffffff), gen: i32(cap), sum: i32(cap * 7), at: f32(cap * 7), out: f32(cap * 3), next: f32(cap * 3), sh: f32(cap * 27), list: i32(cap * 2), n: i32(4) }; };
/** Bytes a cell takes. */
export const CELL_BYTES = 4 * (3 + 7 + 7 + 6 + 27);

/** Level of the cells for a pixel size fp; j in -0.5..0.5 spreads the change from one level to the next. */
export const levelFor = (fp: number, j = 0) => Math.round(Math.log2(PIXELS * fp) + j);
const facing = (x: number, y: number, z: number) => { const a = Math.abs(x), b = Math.abs(y), c = Math.abs(z); return a > b && a > c ? (x > 0 ? 0 : 1) : b > c ? (y > 0 ? 2 : 3) : z > 0 ? 4 : 5; };
export function nameOf(x: number, y: number, z: number, nx: number, ny: number, nz: number, level: number): number {
  const s = 2 ** -level; return (hash3(Math.floor(x * s), Math.floor(y * s), Math.floor(z * s), (level + 40) * 8 + facing(nx, ny, nz)) & 0x7fffffff) || 1;
}
const slotOf = (name: number, cap: number) => (Math.imul(name, 0x9e3779b1) >>> 7) & (cap - 1);
export function find(C: CellStore, name: number): number { for (let i = slotOf(name, C.cap), q = 0; q < 64; q++, i = (i + 1) & (C.cap - 1)) { const k = Atomics.load(C.key, i); if (k === name) return i; if (k === 0) return -1; } return -1; }
/** Name a cell for candidate `id`. Returns its slot, or -1 when the store is full there. */
export function claim(C: CellStore, name: number, id: number, gen: number, rec: Float32Array, o: number): number {
  for (let i = slotOf(name, C.cap), q = 0; q < 64; q++, i = (i + 1) & (C.cap - 1)) {
    const k = Atomics.compareExchange(C.key, i, 0, name); if (k !== 0 && k !== name) continue;
    if (k === 0) { Atomics.store(C.gen, i, gen); C.list[gen * C.cap + Atomics.add(C.n, gen, 1)] = i; }
    if (Atomics.load(C.gen, i) < gen) return i;                       // a cell seen earlier keeps its own numbers
    for (let w = Atomics.load(C.own, i); id < w;) { const r = Atomics.compareExchange(C.own, i, w, id); if (r === w) break; w = r; }
    if (Atomics.load(C.sum, i * 7 + 6) < 4000) { for (let c = 0; c < 6; c++) Atomics.add(C.sum, i * 7 + c, Math.round(Math.min(16, rec[o + 6 + c]!) * 4096)); Atomics.add(C.sum, i * 7 + 6, 1); }
    return i;
  } return -1;
}
/** Best cell for a point: its own, else a coarser one, else one facing up (or down). -1: none. */
export function near(C: CellStore, x: number, y: number, z: number, nx: number, ny: number, nz: number, level: number): number {
  let i = find(C, nameOf(x, y, z, nx, ny, nz, level)); if (i >= 0) return i;
  // a point on the border of two facings may be filed under the other one: ask with the second strongest axis
  const a = Math.abs(nx), b = Math.abs(ny), c = Math.abs(nz), m = Math.max(a, b, c), X = a === m ? 0 : nx, Y = b === m ? 0 : ny, Z = c === m ? 0 : nz;
  for (let l = level; l <= level + 4; l++) { i = find(C, nameOf(x, y, z, nx, ny, nz, l)); if (i >= 0) return i; i = find(C, nameOf(x, y, z, X, Y, Z, l)); if (i >= 0) return i; }
  for (let l = level - 1; l > level - 3; l--) { i = find(C, nameOf(x, y, z, nx, ny, nz, l)); if (i >= 0) return i; } return -1;
}

// ---- light by direction, nine numbers (Ramamoorthi and Hanrahan 2001)
const Y = new Float64Array(9);
export function basis(x: number, y: number, z: number, o = Y): Float64Array { o[0] = 0.282095; o[1] = 0.488603 * y; o[2] = 0.488603 * z; o[3] = 0.488603 * x; o[4] = 1.092548 * x * y; o[5] = 1.092548 * y * z; o[6] = 0.315392 * (3 * z * z - 1); o[7] = 1.092548 * x * z; o[8] = 0.546274 * (x * x - y * y); return o; }
export function addLight(G: Float32Array, o: number, dx: number, dy: number, dz: number, r: number, g: number, b: number, w: number): void { const y = basis(dx, dy, dz); for (let i = 0; i < 9; i++) { const v = y[i]! * w; G[o + i]! += v * r; G[o + 9 + i]! += v * g; G[o + 18 + i]! += v * b; } }
/** Light coming from a direction, blurred by `band`: 1, 1, 1 none; the cosine's own blur gives the light on a face turned that way, over pi. */
export function lightFrom(G: Float32Array, o: number, dx: number, dy: number, dz: number, k1: number, k2: number, out: Float64Array): void { const y = basis(dx, dy, dz); for (let c = 0; c < 3; c++) { const p = o + 9 * c; out[c] = Math.max(0, G[p]! * y[0]! + k1 * (G[p + 1]! * y[1]! + G[p + 2]! * y[2]! + G[p + 3]! * y[3]!) + k2 * (G[p + 4]! * y[4]! + G[p + 5]! * y[5]! + G[p + 6]! * y[6]! + G[p + 7]! * y[7]! + G[p + 8]! * y[8]!)); } }
/** Direction i of n, evenly over the half sphere round (nx, ny, nz), turned by `a`. */
export function halfDir(i: number, n: number, a: number, nx: number, ny: number, nz: number, o: Float64Array): void {
  const z = (i + 0.5) / n, r = Math.sqrt(1 - z * z), p = i * 2.399963229728653 + a, u = r * Math.cos(p), v = r * Math.sin(p), s = nz >= 0 ? 1 : -1, q = -1 / (s + nz), b = nx * ny * q;
  o[0] = u * (1 + s * nx * nx * q) + v * b + z * nx; o[1] = u * s * b + v * (s + ny * ny * q) + z * ny; o[2] = -u * s * nx - v * ny + z * nz;
}
