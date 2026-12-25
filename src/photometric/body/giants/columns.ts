/**
 * Light of solved columns of air for every direction of star and eye: numbers of columns.py and globe.py `light` on cloud/ringed-giants, whose solver (every order of
 * scattering in a sphere of gas, cloud and dyed haze) ran once for each pair of cloud and dye at eight wavelengths. The file columns.bin holds them for each angle as
 * sums of six products, by wavelength and column on one side and place on the disc on the other; tests/unit/giants/columns.test.ts says how near they are.
 */
import { LAM } from '../rings/systems';

/** Angles between star and eye, deg. A place on the disc: ACROSS steps toward the star and DOWN away from the line to it, both by the angle of the normal. */
export const PHASES = [0, 6, 16, 30, 48, 66, 84, 102, 120, 135, 150, 162, 171, 177, 180] as const, ACROSS = 80, DOWN = 32, PLACES = ACROSS * DOWN;
interface Part { rank: number; depths: number; dyes: number; at: number; left: number[]; right: number[] }
export type Columns = Record<string, { rank: number; depths: number; dyes: number; /** by angle, wavelength, depth, dye, term */ left: Float32Array; /** by angle, term, down, across */ right: Float32Array }>;
export function readColumns(file: ArrayBuffer): Columns {
  const n = new Uint32Array(file, 0, 1)[0]!, head = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 4, n))) as Record<string, Part>, data = new Int16Array(file, 4 + n);
  return Object.fromEntries(Object.entries(head).map(([k, p]) => {
    const rows = LAM.length * p.depths * p.dyes, r = p.rank, A = PHASES.length, left = new Float32Array(A * rows * r), right = new Float32Array(A * r * PLACES); let at = p.at;
    for (let a = 0; a < A; a++) {
      for (let i = 0; i < rows * r; i++) left[a * rows * r + i] = data[at++]! / 32767 * p.left[a * r + i % r]!;
      for (let i = 0; i < r * PLACES; i++) right[a * r * PLACES + i] = data[at++]! / 32767 * p.right[a * r + Math.floor(i / PLACES)]!;
    }
    return [k, { rank: r, depths: p.depths, dyes: p.dyes, left, right }];
  }));
}
/** One tile: three channels, each a sum over LAM, for an angle and a column. Over a white face turned to the star, and over the share of its light that is `soft`. */
export function tile(c: Columns[string], channels: readonly (readonly number[])[], phase: number, column: number): Float32Array {
  const out = new Float32Array(3 * PLACES), n = c.depths * c.dyes, R = c.rank, first = phase * LAM.length * n * R, from = phase * R * PLACES;
  for (let k = 0; k < 3; k++) for (let r = 0; r < R; r++) { let m = 0; for (let l = 0; l < LAM.length; l++) m += channels[k]![l]! * c.left[first + (l * n + column) * R + r]!; if (m) for (let i = 0; i < PLACES; i++) out[3 * i + k]! += m * c.right[from + r * PLACES + i]!; }
  for (let i = 0; i < out.length; i++) out[i] = Math.max(out[i]!, 0);
  return out;
}
export const soft = (mu: number) => { const x = mu / .025; return .025 * (Math.log1p(Math.exp(-Math.abs(x))) + Math.max(x, 0)); };
/** Where star and eye put a point on the tiles: row and part, and place across and down. `star`, `eye`: cosines to its normal; `between`: cosine between them. */
export function place(star: number, eye: number, between: number): { row: number; part: number; x: number; y: number } {
  const c = Math.min(Math.max(between, -1), 1), u = (star - eye * c) / Math.sqrt(Math.max(1 - c * c, 1e-12)), v = Math.sqrt(Math.max(1 - u * u - eye * eye, 0)), a = Math.acos(c) * 180 / Math.PI; let row = 0;
  while (row < PHASES.length - 2 && PHASES[row + 1]! < a) row++;
  return { row, part: (a - PHASES[row]!) / (PHASES[row + 1]! - PHASES[row]!), x: (Math.asin(Math.min(Math.max(u, -1), 1)) / Math.PI + .5) * (ACROSS - 1), y: Math.asin(Math.min(v, 1)) / (Math.PI / 2) * (DOWN - 1) };
}
/** Light of a point from tiles by angle and column, as giant.wgsl `giant_column` reads them, times `soft`. */
export function seen(tiles: (phase: number, column: number) => Float32Array, c: Pick<Columns[string], 'depths' | 'dyes'>, cloud: number, dye: number, star: number, eye: number, between: number): [number, number, number] {
  const p = place(star, eye, between), i = Math.min(Math.floor(cloud), c.depths - 2), j = Math.min(Math.floor(dye), c.dyes - 2), x = Math.min(Math.floor(p.x), ACROSS - 2), y = Math.min(Math.floor(p.y), DOWN - 2), o: [number, number, number] = [0, 0, 0], s = soft(star);
  for (let e = 0; e < 32; e++) {
    const w = (e & 1 ? p.part : 1 - p.part) * (e & 2 ? cloud - i : 1 - cloud + i) * (e & 4 ? dye - j : 1 - dye + j) * (e & 8 ? p.y - y : 1 - p.y + y) * (e & 16 ? p.x - x : 1 - p.x + x) * s;
    if (!w) continue;
    const t = tiles(p.row + (e & 1), (i + (e >> 1 & 1)) * c.dyes + j + (e >> 2 & 1)), q = 3 * ((y + (e >> 3 & 1)) * ACROSS + x + (e >> 4 & 1));
    for (let k = 0; k < 3; k++) o[k]! += w * t[q + k]!;
  }
  return o;
}
