// Rock with sides: a body cut by beds and by two sets of joints into blocks, each block there or gone.
// A smooth outline says how far the rock reaches; a block stands if its middle lies inside. Ledges, corners, overhangs and gaps then follow by themselves,
// as they do in a quarry or a cliff. The same cut (which block, which bed, how far to the joint) is what the skin asks, so shape and pattern agree.
// Laws: joints stop at beds and are spaced in proportion to bed thickness (search summaries: joint-spacing statistics papers and USGS reports); soft beds stand back; some joints run through several beds.
import { bit, hash, hash3, n3, smooth } from '../land-kinds/lib.ts';

export interface Cut {
  seed: number; /** mean bed thickness, m; for rock without beds, the spacing of its flat-lying joints */ bed: number; /** how uneven beds are, 0 even .. 1 */ uneven: number;
  /** joint spacing over bed thickness, for the two sets */ wide: number; long: number; /** direction of the first set, radians, and the angle between the sets */ way: number; angle: number;
  /** slope of the beds, rise over run, and its direction */ dip: number; dipWay: number;
  /** how far soft beds stand back, m */ back: number; /** how unevenly blocks have gone, m */ ragged: number; /** joint opening, m */ open: number; /** corners worn round to this radius, m */ worn: number; /** roughness of the break at 1 m, m */ rough: number;
  /** signed distance to the smooth outline, m, negative inside; about right is enough */ outline(x: number, y: number, z: number): number;
}
/** What the last question found: the block nearest to the point. */
export const HIT = { id: 0, bed: 0, hard: 0, /** 0..1 up through the bed */ up: 0, /** m to the nearest joint or parting */ edge: 9, /** thickness of the bed, m */ thick: 1 };
const M = 1 << 15;
interface Frame { ax: number; ay: number; az: number; bx: number; by: number; bz: number; cx: number; cy: number; cz: number; keys: Float64Array; on: Int8Array }
const frames = new WeakMap<Cut, Frame>();
function frame(C: Cut): Frame { let f = frames.get(C); if (!f) { const l = 1 / Math.sqrt(1 + C.dip * C.dip), dx = -C.dip * Math.cos(C.dipWay) * l, dy = -C.dip * Math.sin(C.dipWay) * l, dz = l, w = (a: number) => { const x = Math.cos(a), y = Math.sin(a), q = x * dx + y * dy, X = x - q * dx, Y = y - q * dy, Z = -q * dz, m = 1 / Math.hypot(X, Y, Z); return [X * m, Y * m, Z * m] as const; }, a = w(C.way), b = w(C.way + C.angle); f = { ax: a[0], ay: a[1], az: a[2], bx: b[0], by: b[1], bz: b[2], cx: dx, cy: dy, cz: dz, keys: new Float64Array(M).fill(NaN), on: new Int8Array(M) }; frames.set(C, f); } return f; }
/** Border number i of a row: even spacing pushed about. */
const line = (i: number, s: number, j: number) => i + j * (bit(hash(i, 3, s), 0) - 0.5);
/** Which stretch of the row holds u. */
const stretch = (u: number, s: number, j: number) => { const i = Math.floor(u); return u < line(i, s, j) ? i - 1 : u >= line(i + 1, s, j) ? i + 1 : i; };
/** Joints of bed k run on from the bed below or above in two cases of three, so lines go through several beds before they shift. */
const rowSeed = (C: Cut, k: number, set: number) => hash((k + set * 7) >> (bit(hash(k >> 2, set, C.seed), 0) < 0.6 ? 2 : 0), set, C.seed + 1);
export const hardness = (C: Cut, k: number) => bit(hash(k, 11, C.seed), 10);
/** Signed distance to the blocks, m. fp: pixel size; where a block is only a few pixels wide the smooth outline takes over. */
export function blocks(C: Cut, x: number, y: number, z: number, fp: number): number {
  const O = C.outline(x, y, z), L = C.bed, reach = 1.1 * L * Math.max(C.wide, C.long, 1) + C.back + C.ragged; HIT.edge = 9; if (O > reach) return O - 0.75 * reach; if (O < -reach) return Math.max(O, -L);
  const far = smooth(0.20, 0.45, fp / L); if (far >= 1) return O;
  const F = frame(C), s = C.seed, w = 0.05 * L, q = 0.23 / L, wx = w * n3(x * q, y * q, z * q, s + 91), wy = w * n3(x * q + 7, y * q, z * q, s + 92), X = x + wx, Y = y + wy, Z = z + 0.7 * w * n3(x * q * 0.6, y * q * 0.6, z * q + 5, s + 93);
  const a = X * F.ax + Y * F.ay + Z * F.az, b = X * F.bx + Y * F.by + Z * F.bz, c = X * F.cx + Y * F.cy + Z * F.cz, U = C.uneven * 0.9, k0 = stretch(c / L, s + 2, U), ca = Math.cos(C.angle), sn = Math.sin(C.angle);
  let best = 9e9, inside = false; const wearing = C.worn, half = 0.5 * C.open;
  const cMid = c / L - 0.5 * (line(k0, s + 2, U) + line(k0 + 1, s + 2, U)), kStep = cMid > 0 ? 1 : -1;
  for (let kk = 0; kk < 2; kk++) { const k = k0 + kk * kStep, lo = line(k, s + 2, U) * L, hi = line(k + 1, s + 2, U) * L, T = hi - lo, hard = hardness(C, k), La = C.wide * (0.45 * L + 0.55 * T), sa = rowSeed(C, k, 1), oa = bit(sa, 0), i0 = stretch(a / La + oa, sa, 0.75);
    const aMid = a / La + oa - 0.5 * (line(i0, sa, 0.75) + line(i0 + 1, sa, 0.75)), iStep = aMid > 0 ? 1 : -1;
    for (let ii = 0; ii < 2; ii++) { const i = i0 + ii * iStep, a0 = (line(i, sa, 0.75) - oa) * La, a1 = (line(i + 1, sa, 0.75) - oa) * La, Lb = C.long * (0.45 * L + 0.55 * T), sb = hash(rowSeed(C, k, 2), bit(hash(i, k, s), 0) < 0.45 ? i : 0, 5), ob = bit(sb, 0), j0 = stretch(b / Lb + ob, sb, 0.75);
      const bMid = b / Lb + ob - 0.5 * (line(j0, sb, 0.75) + line(j0 + 1, sb, 0.75)), jStep = bMid > 0 ? 1 : -1;
      for (let jj = 0; jj < 2; jj++) { const j = j0 + jj * jStep, b0 = (line(j, sb, 0.75) - ob) * Lb, b1 = (line(j + 1, sb, 0.75) - ob) * Lb, id = hash3(i, j, k, s + 9), slot = id & (M - 1), key = (i * 1048576 + j) * 4096 + k; let on: number;
        if (F.keys[slot] === key) on = F.on[slot]!; else { // the middle of the block, back in the world
          const A = 0.5 * (a0 + a1), B = 0.5 * (b0 + b1), D = 0.5 * (lo + hi), p = (A - B * ca) / (sn * sn), r = (B - A * ca) / (sn * sn), mx = p * F.ax + r * F.bx + D * F.cx, my = p * F.ay + r * F.by + D * F.cy, mz = p * F.az + r * F.bz + D * F.cz;
          const o = C.outline(mx, my, mz) + C.back * (1 - hard) + C.ragged * (bit(id, 0) - 0.35), under = C.outline(mx, my, mz - T); on = o < 0 && (under < 0.25 * L || bit(id, 10) < 0.3) ? 1 : 0; F.keys[slot] = key; F.on[slot] = on; }
        // box in the frame of the joints; corners rounded
        const u = Math.max(a0 - a, a - a1) + half, v = Math.max(b0 - b, b - b1) + half, t = Math.max(lo - c, c - hi) + half * 0.6, soft = wearing * (1.5 - hard); if (kk + ii + jj === 0) { HIT.id = id; HIT.bed = k; HIT.hard = hard; HIT.up = (c - lo) / T; HIT.thick = T; HIT.edge = -Math.max(u, v, t); inside = !!on; }
        if (!on) continue; const P = u + soft, Q = v + soft, R = t + soft, d = Math.hypot(Math.max(P, 0), Math.max(Q, 0), Math.max(R, 0)) + Math.min(Math.max(P, Q, R), 0) - soft; if (d < best) { best = d; if (kk + ii + jj && !inside) { HIT.id = id; HIT.bed = k; HIT.hard = hard; HIT.up = Math.min(1, Math.max(0, (c - lo) / T)); HIT.thick = T; } } } } }
  let d = Math.min(best, Math.max(O + 0.6 * reach, 0.22 * L)); const A = C.rough; if (d < 4 * A + 0.05 * L) { let l = 0.5 * Math.min(1, L), am = A * l ** 0.8; for (let q2 = 0; q2 < 4 && l > 3 * fp; q2++, l *= 0.45, am *= 0.53) d += am * n3(x / l + q2 * 5, y / l, z / l, s + 60 + q2); }
  return far > 0 ? d + (O - d) * far : d * 0.8;
}

/** Joints in space for ground whose shape comes from a map: which block holds the point, how far the nearest joint is (m), and where the point lies in its block (-0.5..0.5 each way). L: block size, m. */
export const CELL = { id: 0, e: 9, a: 0, b: 0, c: 0, near: 0 };
export function jointed(x: number, y: number, z: number, L: number, long: number, way: number, s: number): void {
  const ca = Math.cos(way), sa = Math.sin(way), w = 0.09 * L, q = 0.5 / L, X = x + w * n3(x * q, y * q, z * q, s + 1), Y = y + w * n3(x * q, y * q, z * q, s + 2), c = z / L + 0.09 * n3(x * q, y * q, z * q, s + 3), a = (X * ca + Y * sa) / L, b = (Y * (ca + 0.14 * sa) - X * (sa - 0.14 * ca)) / (L * long);
  const k = stretch(c, s, 0.7), c0 = line(k, s, 0.7), c1 = line(k + 1, s, 0.7), t = hash(k >> (bit(hash(k >> 1, 5, s), 0) < 0.6 ? 1 : 0), 1, s), A = a + bit(t, 0), i = stretch(A, t, 0.7), a0 = line(i, t, 0.7), a1 = line(i + 1, t, 0.7), r = hash(t, bit(hash(i, k, s), 0) < 0.5 ? i : 0, 5), B = b + bit(r, 0), j = stretch(B, r, 0.7), b0 = line(j, r, 0.7), b1 = line(j + 1, r, 0.7);
  const ea = Math.min(A - a0, a1 - A), eb = Math.min(B - b0, b1 - B) * long, ec = Math.min(c - c0, c1 - c); CELL.id = hash3(i, j, k, s + 9); CELL.e = Math.min(ea, eb, ec) * L; CELL.a = (A - a0) / (a1 - a0) - 0.5; CELL.b = (B - b0) / (b1 - b0) - 0.5; CELL.c = (c - c0) / (c1 - c0) - 0.5;
}
