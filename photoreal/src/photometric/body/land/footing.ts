/**
 * The ground that decides: where a foot goes, which way a path runs, what stands where. Heights at one fixed width of cell from the full rules,
 * in doubles and by + - * / and roots alone (exact.ts), so every machine has the same bits. The drawn page may differ by its finer relief and
 * the graphics card's rounding; it only lifts what is drawn into place, and decides nothing (docs/clock.md 10).
 */
import { CELLS, direction, faceOf, nodeAt, texelM } from './cube';
import * as exact from './exact';
import { sheet, type World } from './relief';
import type { V3 } from '../light';

/** Width of its cells, m, in the middle of a face: the nearest halving of the face. */
const CELL_M = 1, BLOCK = 8, KEEP = 4096;

export class Footing {
  readonly level: number; readonly cellM: number;
  private readonly blocks = new Map<string, Float64Array>();
  constructor(private readonly w: World) {
    // Whole steps only, no logarithm: the level may not hang on a last bit.
    let level = 0; while (texelM(w.radiusM, level) > CELL_M * 1.4142135623730951) level++;
    this.level = level; this.cellM = texelM(w.radiusM, level);
  }
  /** Nodes of one block of cells, each worked out from its own place only: the same whichever is asked for first. */
  private block(face: number, a: number, b: number): Float64Array {
    const key = `${face}/${a}/${b}`, old = this.blocks.get(key);
    if (old) return old;
    const made = sheet(this.w, face, this.level, a * BLOCK, b * BLOCK, BLOCK + 1, BLOCK + 1).h;
    if (this.blocks.size >= KEEP) this.blocks.delete(this.blocks.keys().next().value!);
    this.blocks.set(key, made);
    return made;
  }
  /** Towards `d` (ground axes, of any length): height over the sphere, m, and the way the ground rises, a vector as long as the tangent of the slope. */
  at(d: V3): { height: number; rise: V3 } {
    const { face, u, v } = faceOf(d), n = CELLS / 2 * exact.two(this.level), most = 2 * n - 1, x = (u + 1) * n, y = (v + 1) * n, i = Math.max(0, Math.min(Math.floor(x), most)), j = Math.max(0, Math.min(Math.floor(y), most)), p = x - i, q = y - j;
    const a = Math.floor(i / BLOCK), b = Math.floor(j / BLOCK), h = this.block(face, a, b), o = (j - b * BLOCK) * (BLOCK + 1) + i - a * BLOCK, h00 = h[o]!, h10 = h[o + 1]!, h01 = h[o + BLOCK + 1]!, h11 = h[o + BLOCK + 2]!;
    const hu = (h10 - h00) * (1 - q) + (h11 - h01) * q, hv = (h01 - h00) * (1 - p) + (h11 - h10) * p;
    // The two sides of a cell are not at right angles away from the middle of a face.
    const at = (s: number, t: number) => direction(face, nodeAt(this.level, i + s), nodeAt(this.level, j + t)), c = at(0, 0), e = at(1, 0), f = at(0, 1), R = this.w.radiusM;
    const E: V3 = [(e[0] - c[0]) * R, (e[1] - c[1]) * R, (e[2] - c[2]) * R], F: V3 = [(f[0] - c[0]) * R, (f[1] - c[1]) * R, (f[2] - c[2]) * R], ee = E[0] * E[0] + E[1] * E[1] + E[2] * E[2], ff = F[0] * F[0] + F[1] * F[1] + F[2] * F[2], ef = E[0] * F[0] + E[1] * F[1] + E[2] * F[2], D = ee * ff - ef * ef;
    const s = (hu * ff - hv * ef) / D, t = (hv * ee - hu * ef) / D;
    return { height: (h00 * (1 - p) + h10 * p) * (1 - q) + (h01 * (1 - p) + h11 * p) * q, rise: [E[0] * s + F[0] * t, E[1] * s + F[1] * t, E[2] * s + F[2] * t] };
  }
}
