// The light cache: cells of the world, found by hashing, each holding the light that arrives there by direction and the light its ground sends out.
// A cell is a cube of the world about 24 pixels wide, for one of six facings. It is filled once and stays: nothing depends on the screen, so nothing pops.
// All workers fill it together. Whatever order they run in, the result is the same: claims are settled by the lowest candidate number, and sums are whole numbers.
import { hash3 } from '../land-kinds/lib.ts';

const f32 = (n: number) => new Float32Array(new SharedArrayBuffer(4 * n)), i32 = (n: number) => new Int32Array(new SharedArrayBuffer(4 * n));
/** Pixels to a cell's side, in a picture 1600 wide. A cell has a fixed size in the eye, not in pixels, so a small test picture lights its ground as the large one does. */
export const PIXELS = 24, GRAIN = { cell: PIXELS };
export const setWidth = (W: number): void => { GRAIN.cell = PIXELS * W / 1600; };
/** Numbers kept for each candidate point: place 3, broad normal 3, reflectance 3, sunlight arriving 3, pixel size. */
export const REC = 13;
export interface CellStore {
  cap: number; /** 31-bit name of the cell in each slot, 0 empty */ key: Int32Array; /** lowest candidate that named it */ own: Int32Array; gen: Int32Array;
  /** sums over candidates, in 1/4096: reflectance 3, sunlight 3, count */ sum: Int32Array;
  /** where its rays start */ at: Float32Array; /** light sent out, per sr; two buffers for the bounces */ out: Float32Array; next: Float32Array; /** the part of it that did not come straight from a sun */ soft: Float32Array;
  /** next soft part */ soft2: Float32Array; /** light arriving by direction: SIDE x SIDE equal shares of the half sphere over the cell, for cells in sight; and which map a slot has */ map: Float32Array; page: Int32Array;
  /** slots in use, by generation */ list: Int32Array; n: Int32Array;
}
export const makeCells = (bits: number): CellStore => { const cap = 1 << bits; return { cap, key: i32(cap), own: i32(cap).fill(0x7fffffff), gen: i32(cap), sum: i32(cap * 7), at: f32(cap * 7), out: f32(cap * 3), next: f32(cap * 3), soft: f32(cap * 3), soft2: f32(cap * 3), map: f32(PAGES * RAYS * 3), page: i32(cap).fill(-1), list: i32(cap * 2), n: i32(4) }; };
/** Texels to a side of a cell's map, rays that fill it (one each), and maps kept. */
export const SIDE = 8, RAYS = SIDE * SIDE, PAGES = 65536;
/** Bytes a cell takes here, without and with its map. On a graphics card a map texel packs into 4 bytes (shared exponent). */
export const CELL_BYTES = 4 * (4 + 7 + 7 + 12), MAP_BYTES = 12 * RAYS;

/** Level of the cells for a pixel size fp; j in -0.5..0.5 spreads the change from one level to the next. */
export const levelFor = (fp: number, j = 0) => Math.round(Math.log2(GRAIN.cell * fp) + j);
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
/** Best cell for a point (with a map, if `seen`): its own, else a coarser one, else one facing up (or down). -1: none. */
export function near(C: CellStore, x: number, y: number, z: number, nx: number, ny: number, nz: number, level: number, seen = false): number {
  const get = (name: number) => { const i = find(C, name); return i >= 0 && seen && C.page[i]! < 0 ? -1 : i; }; let i = get(nameOf(x, y, z, nx, ny, nz, level)); if (i >= 0) return i;
  // a point on the border of two facings may be filed under the other one: ask with the second strongest axis
  const a = Math.abs(nx), b = Math.abs(ny), c = Math.abs(nz), m = Math.max(a, b, c), X = a === m ? 0 : nx, Y = b === m ? 0 : ny, Z = c === m ? 0 : nz;
  for (let l = level; l <= level + 4; l++) { i = get(nameOf(x, y, z, nx, ny, nz, l)); if (i >= 0) return i; i = get(nameOf(x, y, z, X, Y, Z, l)); if (i >= 0) return i; }
  for (let l = level - 1; l > level - 3; l--) { i = get(nameOf(x, y, z, nx, ny, nz, l)); if (i >= 0) return i; } return -1;
}

// ---- light by direction. The half sphere is laid on a square so that equal areas stay equal (Shirley and Chiu 1997)
const D = new Float64Array(3);
/** Direction of the point (u, v) in 0..1 of the map of a cell facing n. */
export function mapDir(u: number, v: number, nx: number, ny: number, nz: number, o: Float64Array): void {
  const a = 2 * u - 1, b = 2 * v - 1; let r = 0, p = 0; if (a !== 0 || b !== 0) { if (Math.abs(a) > Math.abs(b)) { r = a; p = Math.PI / 4 * b / a; } else { r = b; p = Math.PI / 2 - Math.PI / 4 * a / b; } }
  const z = 1 - r * r, h = r * Math.sqrt(2 - r * r); turnTo(h * Math.cos(p), h * Math.sin(p), z, nx, ny, nz, o);
}
/** From the frame of n (z along n) to the world. */
function turnTo(u: number, v: number, z: number, nx: number, ny: number, nz: number, o: Float64Array): void { const s = nz >= 0 ? 1 : -1, q = -1 / (s + nz), b = nx * ny * q; o[0] = u * (1 + s * nx * nx * q) + v * b + z * nx; o[1] = u * s * b + v * (s + ny * ny * q) + z * ny; o[2] = -u * s * nx - v * ny + z * nz; }
/** Texel that holds a direction, or -1 when it points into the ground. */
export function texel(dx: number, dy: number, dz: number, nx: number, ny: number, nz: number): number {
  const z = dx * nx + dy * ny + dz * nz; if (z <= 0) return -1; const s = nz >= 0 ? 1 : -1, q = -1 / (s + nz), b = nx * ny * q, x = dx * (1 + s * nx * nx * q) + dy * s * b - dz * s * nx, y = dx * b + dy * (s + ny * ny * q) - dz * ny, r = Math.sqrt(Math.max(0, 1 - z)); let p = Math.atan2(y, x), a: number, c: number; if (p < -Math.PI / 4) p += 2 * Math.PI;
  if (p < Math.PI / 4) { a = r; c = p * a * 4 / Math.PI; } else if (p < 3 * Math.PI / 4) { c = r; a = -(p - Math.PI / 2) * c * 4 / Math.PI; } else if (p < 5 * Math.PI / 4) { a = -r; c = (p - Math.PI) * a * 4 / Math.PI; } else { c = -r; a = -(p - 1.5 * Math.PI) * c * 4 / Math.PI; }
  return Math.min(SIDE - 1, ((c + 1) * 0.5 * SIDE) | 0) * SIDE + Math.min(SIDE - 1, ((a + 1) * 0.5 * SIDE) | 0);
}
/** Middle directions of the texels in the cell's own frame, for the sum below. */
const MID = new Float64Array(RAYS * 3); for (let i = 0; i < RAYS; i++) { mapDir((i % SIDE + 0.5) / SIDE, ((i / SIDE | 0) + 0.5) / SIDE, 0, 0, 1, D); MID.set(D, i * 3); }
/** Soft light on a face turned to n, over pi, for a cell facing g. What n sees below the cell's own level is the cell's own ground. */
export function arriving(C: CellStore, slot: number, n: ArrayLike<number>, out: Float64Array): void {
  const A = C.at, o = slot * 7, gx = A[o + 3]!, gy = A[o + 4]!, gz = A[o + 5]!, p = C.page[slot]! * RAYS * 3, s = gz >= 0 ? 1 : -1, q = -1 / (s + gz), b = gx * gy * q, x = n[0]! * (1 + s * gx * gx * q) + n[1]! * s * b - n[2]! * s * gx, y = n[0]! * b + n[1]! * (s + gy * gy * q) - n[2]! * gy, z = n[0]! * gx + n[1]! * gy + n[2]! * gz, low = 0.5 * (1 - z); let e0 = 0, e1 = 0, e2 = 0, w = 0;
  for (let i = 0; i < RAYS; i++) { const c = MID[i * 3]! * x + MID[i * 3 + 1]! * y + MID[i * 3 + 2]! * z; if (c <= 0) continue; w += c; e0 += c * C.map[p + i * 3]!; e1 += c * C.map[p + i * 3 + 1]!; e2 += c * C.map[p + i * 3 + 2]!; }
  const k = w > 0 ? (1 - low) / w : 0; out[0] = e0 * k + low * C.out[slot * 3]!; out[1] = e1 * k + low * C.out[slot * 3 + 1]!; out[2] = e2 * k + low * C.out[slot * 3 + 2]!;
}
/** Light from one direction. */
export function lightFrom(C: CellStore, slot: number, dx: number, dy: number, dz: number, out: Float64Array): void { const o = slot * 7, t = texel(dx, dy, dz, C.at[o + 3]!, C.at[o + 4]!, C.at[o + 5]!); if (t < 0) { for (let c = 0; c < 3; c++) out[c] = C.out[slot * 3 + c]!; return; } const p = (C.page[slot]! * RAYS + t) * 3; for (let c = 0; c < 3; c++) out[c] = C.map[p + c]!; }
/** Direction i of n, evenly over the half sphere round (nx, ny, nz), turned by `a`. */
export function halfDir(i: number, n: number, a: number, nx: number, ny: number, nz: number, o: Float64Array): void { const z = (i + 0.5) / n, r = Math.sqrt(1 - z * z), p = i * 2.399963229728653 + a; turnTo(r * Math.cos(p), r * Math.sin(p), z, nx, ny, nz, o); }
