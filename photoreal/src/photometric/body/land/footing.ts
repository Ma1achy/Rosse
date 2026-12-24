/**
 * The ground that decides: where a foot goes, which way a path runs, what stands where. Heights at one fixed width of cell from the full rules,
 * in doubles and by + - * / and roots alone (exact.ts), so every machine has the same bits. The drawn page may differ by its finer relief and
 * the graphics card's rounding; it only lifts what is drawn into place, and decides nothing (docs/clock.md 10).
 * How to use it, and what must stay true: docs/objects/exact-ground.md.
 */
import { CELLS, direction, faceOf, nodeAt, texelM } from './cube';
import * as exact from './exact';
import { BLOCK, Maker, NODES } from './maker';
import type { Firm } from './relief';
import type { V3 } from '../light';

/** Width of its cells, m, in the middle of a face: the nearest halving of the face. */
const CELL_M = 1, KEEP = 4096;
/** Room for a block's number along a face in its name: 2^25, enough for spheres of 100 000 km. */
const ROOM = 33554432;

/** A square of ground: the face, its number along u and v, and where in it a place lies, 0 to 1 each way. */
export interface Cell { face: number; i: number; j: number; p: number; q: number }
export interface Bound { low: number; high: number }
export interface BlockName { face: number; a: number; b: number }

export class Footing {
  readonly level: number; readonly cellM: number;
  /** Cells a side of a face, and blocks. */
  readonly across: number; readonly blocksAcross: number;
  readonly maker: Maker;
  private readonly blocks = new Map<number, Float64Array>();
  private last = -1; private lastBlock: Float64Array = new Float64Array(0);
  constructor(private readonly w: Firm) {
    // Whole steps only, no logarithm: the level may not hang on a last bit.
    let level = 0; while (texelM(w.radiusM, level) > CELL_M * 1.4142135623730951) level++;
    this.level = level; this.cellM = texelM(w.radiusM, level); this.across = CELLS * exact.two(level); this.blocksAcross = this.across / BLOCK;
    this.maker = new Maker(w, level);
  }
  /** Heights of the 9 x 9 nodes of one block of 8 x 8 cells, along u first, m. Each is worked out from its own place and block: the same whichever is asked for first. Not to be written to. */
  block(face: number, a: number, b: number): Float64Array {
    const key = (face * ROOM + a) * ROOM + b;
    if (key === this.last) return this.lastBlock;
    let h = this.blocks.get(key);
    if (!h) this.keep(key, h = this.maker.block(face, a, b));
    this.last = key;
    return this.lastBlock = h;
  }
  has(face: number, a: number, b: number): boolean { return this.blocks.has((face * ROOM + a) * ROOM + b); }
  /** Lays in a block made elsewhere, by a Maker or the Rust core for the same world and level. */
  put(face: number, a: number, b: number, h: Float64Array): void { if (!this.has(face, a, b)) this.keep((face * ROOM + a) * ROOM + b, h); }
  private keep(key: number, h: Float64Array): void {
    if (this.blocks.size >= KEEP) this.blocks.delete(this.blocks.keys().next().value!);
    this.blocks.set(key, h);
  }
  /** The cell under `d` (ground axes, of any length but 0). */
  cell(d: V3): Cell {
    const { face, u, v } = faceOf(d), n = this.across / 2, most = this.across - 1, x = (u + 1) * n, y = (v + 1) * n, i = Math.max(0, Math.min(Math.floor(x), most)), j = Math.max(0, Math.min(Math.floor(y), most));
    return { face, i, j, p: x - i, q: y - j };
  }
  /** Towards `d` (ground axes, of any length): height over the sphere, m, and the way the ground rises, a vector as long as the tangent of the slope. */
  at(d: V3): { height: number; rise: V3 } {
    const { face, i, j, p, q } = this.cell(d);
    const a = Math.floor(i / BLOCK), b = Math.floor(j / BLOCK), h = this.block(face, a, b), o = (j - b * BLOCK) * NODES + i - a * BLOCK, h00 = h[o]!, h10 = h[o + 1]!, h01 = h[o + NODES]!, h11 = h[o + NODES + 1]!;
    const hu = (h10 - h00) * (1 - q) + (h11 - h01) * q, hv = (h01 - h00) * (1 - p) + (h11 - h10) * p;
    // The two sides of a cell are not at right angles away from the middle of a face.
    const at = (s: number, t: number) => direction(face, nodeAt(this.level, i + s), nodeAt(this.level, j + t)), c = at(0, 0), e = at(1, 0), f = at(0, 1), R = this.w.radiusM;
    const E: V3 = [(e[0] - c[0]) * R, (e[1] - c[1]) * R, (e[2] - c[2]) * R], F: V3 = [(f[0] - c[0]) * R, (f[1] - c[1]) * R, (f[2] - c[2]) * R], ee = E[0] * E[0] + E[1] * E[1] + E[2] * E[2], ff = F[0] * F[0] + F[1] * F[1] + F[2] * F[2], ef = E[0] * F[0] + E[1] * F[1] + E[2] * F[2], D = ee * ff - ef * ef;
    const s = (hu * ff - hv * ef) / D, t = (hv * ee - hu * ef) / D;
    return { height: (h00 * (1 - p) + h10 * p) * (1 - q) + (h01 * (1 - p) + h11 * p) * q, rise: [E[0] * s + F[0] * t, E[1] * s + F[1] * t, E[2] * s + F[2] * t] };
  }
  /** No height that `at` gives inside the cell lies outside these, m: for a body that is swept through it. */
  bound(face: number, i: number, j: number): Bound {
    const a = Math.floor(i / BLOCK), b = Math.floor(j / BLOCK), h = this.block(face, a, b), o = (j - b * BLOCK) * NODES + i - a * BLOCK, h00 = h[o]!, h10 = h[o + 1]!, h01 = h[o + NODES]!, h11 = h[o + NODES + 1]!;
    // Between four corners a height is a mean of them; the margin is for its rounding, some 1e-11 m.
    return { low: Math.min(h00, h10, h01, h11) - 1e-9, high: Math.max(h00, h10, h01, h11) + 1e-9 };
  }
  /** The same over a whole block. */
  boundBlock(face: number, a: number, b: number): Bound {
    let low = Infinity, high = -Infinity;
    for (const x of this.block(face, a, b)) { if (x < low) low = x; if (x > high) high = x; }
    return { low: low - 1e-9, high: high + 1e-9 };
  }
  /** Blocks within `reachM` of the place under `d` that are not held yet, nearest first: what to ask a worker for (ahead.ts). */
  wanted(d: V3, reachM: number): BlockName[] {
    const { face, i, j } = this.cell(d), l = exact.hypot(d[0], d[1], d[2]), R = this.w.radiusM, side = BLOCK * this.cellM, n = this.blocksAcross / 2, seen = new Set<string>(), out: (BlockName & { far: number })[] = [];
    // At a corner of a face cells are a third as wide one way. Half steps, so that none is missed past an edge, where the other face counts in its own way.
    const k = Math.ceil(2 * 3.1 * reachM / side) + 2, x0 = Math.floor(i / BLOCK) + 0.25, y0 = Math.floor(j / BLOCK) + 0.25;
    for (let y = -k; y <= k; y++) for (let x = -k; x <= k; x++) {
      const e = direction(face, (x0 + x / 2) / n - 1, (y0 + y / 2) / n - 1), far = R * exact.hypot(e[0] - d[0] / l, e[1] - d[1] / l, e[2] - d[2] / l);
      if (far > reachM + side) continue;
      const c = this.cell(e), a = Math.floor(c.i / BLOCK), b = Math.floor(c.j / BLOCK), name = `${c.face}/${a}/${b}`;
      if (seen.has(name)) continue;
      seen.add(name);
      if (!this.has(c.face, a, b)) out.push({ face: c.face, a, b, far });
    }
    return out.sort((a, b) => a.far - b.far || a.face - b.face || a.a - b.a || a.b - b.b).map(({ face, a, b }) => ({ face, a, b }));
  }
}
