// Rock with sides: a body cut by beds and by two sets of joints into blocks, each block there or gone.
// A smooth outline says how far the rock reaches; a block stands if its middle lies inside. Ledges, corners, overhangs and gaps then follow by themselves,
// as they do in a quarry or a cliff. The same cut (which block, which bed, how far to the joint) is what the skin asks, so shape and pattern agree.
// Laws: joints stop at beds and are spaced in proportion to bed thickness (search summaries: joint-spacing statistics papers and USGS reports); soft beds stand back; some joints run through several beds.
import { bit, hash, hash3, n3, smooth } from '../land-kinds/lib.ts';

export interface Cut {
  seed: number; /** mean bed thickness, m; for rock without beds, the spacing of its flat-lying joints */ bed: number; /** how uneven beds are, 0 even .. 1 */ uneven: number;
  /** share of partings that are missing: 0 all beds alike in kind, 0.5 many massive ones */ massive?: number;
  /** joint spacing over bed thickness, for the two sets */ wide: number; long: number; /** direction of the first set, radians, and the angle between the sets */ way: number; angle: number;
  /** for rock without beds: upright joints come first, `bed` is their spacing, and the flat ones stop at them */ stand?: boolean;
  /** slope of the beds, rise over run, and its direction */ dip: number; dipWay: number;
  /** how far soft beds stand back, m */ back: number; /** how unevenly blocks have gone, m */ ragged: number; /** a block stands even if its middle is this far outside the outline, m; it is then trimmed to the face. For blocks much deeper than the wall is uneven */ keep?: number; /** joint opening, m */ open: number; /** corners worn round to this radius, m */ worn: number; /** roughness of the break at 1 m, m */ rough: number;
  /** signed distance to the smooth outline, m, negative inside; about right is enough */ outline(x: number, y: number, z: number): number;
}
/** What the last question found: the block nearest to the point. */
/** Set while stored distances are made: look two blocks further each way, so that the number holds over metres. */
export const ASK = { wide: false };
export const HIT = { id: 0, bed: 0, hard: 0, /** 0..1 up through the bed */ up: 0, /** m along the face to the nearest joint or parting */ edge: 9, /** thickness of the bed, m */ thick: 1 };
const M = 1 << 15;
interface Frame { ax: number; ay: number; az: number; bx: number; by: number; bz: number; cx: number; cy: number; cz: number; keys: Float64Array; on: Int8Array }
const frames = new WeakMap<Cut, Frame>();
function frame(C: Cut): Frame { let f = frames.get(C); if (!f) { const l = 1 / Math.sqrt(1 + C.dip * C.dip); let dx = -C.dip * Math.cos(C.dipWay) * l, dy = -C.dip * Math.sin(C.dipWay) * l, dz = l; const w = (a: number) => { const x = Math.cos(a), y = Math.sin(a), q = x * dx + y * dy, X = x - q * dx, Y = y - q * dy, Z = -q * dz, m = 1 / Math.hypot(X, Y, Z); return [X * m, Y * m, Z * m] as const; }, up = [0.06, 0.03, 0.9977] as const, side = [Math.cos(C.way), Math.sin(C.way), -0.06 * Math.cos(C.way) - 0.03 * Math.sin(C.way)] as const, back = [-Math.sin(C.way), Math.cos(C.way), 0.06 * Math.sin(C.way) - 0.03 * Math.cos(C.way)] as const, a = C.stand ? up : w(C.way), b = C.stand ? back : w(C.way + C.angle); if (C.stand) { dx = side[0]; dy = side[1]; dz = side[2]; } f = { ax: a[0], ay: a[1], az: a[2], bx: b[0], by: b[1], bz: b[2], cx: dx, cy: dy, cz: dz, keys: new Float64Array(M).fill(NaN), on: new Int8Array(M) }; frames.set(C, f); } return f; }
/** Border number i of a row: even spacing pushed about. */
const line = (i: number, s: number, j: number) => i + j * (bit(hash(i, 3, s), 0) - 0.5);
/** Which stretch of the row holds u. */
const stretch = (u: number, s: number, j: number) => { const i = Math.floor(u); return u < line(i, s, j) ? i - 1 : u >= line(i + 1, s, j) ? i + 1 : i; };
/** Is parting k missing? Then the beds on both sides are one: thin beds lie beside massive ones. */
const gone = (C: Cut, k: number) => C.massive !== undefined && bit(hash(k, 21, C.seed), 0) < C.massive;
const bottom = (C: Cut, k: number) => { let q = 0; while (q < 4 && gone(C, k)) { k--; q++; } return k; }, top = (C: Cut, k: number) => { k++; let q = 0; while (q < 4 && gone(C, k)) { k++; q++; } return k; };
/** Joints of bed k run on from the bed below or above in two cases of three, so lines go through several beds before they shift. */
const rowSeed = (C: Cut, k: number, set: number) => hash((k + set * 7) >> (bit(hash(k >> 2, set, C.seed), 0) < 0.6 ? 2 : 0), set, C.seed + 1);
export const hardness = (C: Cut, k: number) => bit(hash(k, 11, C.seed), 10);
/** Height of a surface broken into flat facets about l wide, each tilted its own way (slope up to `lean`), meeting in low steps (`step`, of its tilt). */
export function facets(x: number, y: number, z: number, l: number, lean: number, s: number, step = 0.7): number {
  const X = x / l, Y = y / l, Z = z / l, i0 = Math.floor(X - 0.5), j0 = Math.floor(Y - 0.5), k0 = Math.floor(Z - 0.5); let a = 1e9, b = 1e9, ha = 0, hb = 0;
  for (let q = 0; q < 8; q++) { const i = i0 + (q & 1), j = j0 + ((q >> 1) & 1), k = k0 + (q >> 2), h = hash3(i, j, k, s), u = X - i - 0.5 - 0.7 * (bit(h, 0) - 0.5), v = Y - j - 0.5 - 0.7 * (bit(h, 10) - 0.5), w = Z - k - 0.5 - 0.7 * (bit(h, 20) - 0.5), d = u * u + v * v + w * w; if (d >= b) continue; const g = hash(h, 1, s), t = ((bit(g, 0) - 0.5) * u + (bit(g, 10) - 0.5) * v + (bit(g, 20) - 0.5) * w) * 2 + step * (bit(g, 5) - 0.5); if (d < a) { b = a; hb = ha; a = d; ha = t; } else { b = d; hb = t; } }
  const e = smooth(0.0, 0.10, b - a); return l * lean * (0.5 * (ha + hb) + 0.5 * e * (ha - hb));
}
/** Signed distance to the blocks, m. fp: pixel size; where a block is only a few pixels wide the smooth outline takes over. */
export function blocks(C: Cut, x: number, y: number, z: number, fp: number): number {
  const O = C.outline(x, y, z), L = C.bed, half = 0.62 * L * Math.hypot(C.wide, C.long, 1) * (C.massive ? 1.5 : 1), reach = half + 0.6 * C.ragged + (C.keep ?? 0); HIT.edge = 9; if (O > reach + 0.25 * L) return O - reach; if (O < -reach - C.back - C.ragged) return Math.max(O, -L);   // a standing block has its middle inside the outline, so none is nearer than this
  const far = smooth(0.20, 0.45, fp / L); if (far >= 1) return O;
  const F = frame(C), s = C.seed, w = 0.05 * L, q = 0.23 / L, wx = w * n3(x * q, y * q, z * q, s + 91), wy = w * n3(x * q + 7, y * q, z * q, s + 92), X = x + wx, Y = y + wy, Z = z + 0.7 * w * n3(x * q * 0.6, y * q * 0.6, z * q + 5, s + 93);
  const a_ = X * F.ax + Y * F.ay + Z * F.az, b_ = X * F.bx + Y * F.by + Z * F.bz, c = X * F.cx + Y * F.cy + Z * F.cz, U = C.uneven * 0.9, k0 = bottom(C, stretch(c / L, s + 2, U)), k1 = top(C, k0), ca = C.stand ? 0 : Math.cos(C.angle), sn = C.stand ? 1 : Math.sin(C.angle);
  /** Where a block is cut by the face of the cliff it parts along flat planes, not along a smooth skin. */
  const part = (X: number, Y: number, Z: number) => 0.147 * C.ragged * n3(X / (3.1 * L), Y / (3.1 * L), Z / (2.2 * L), s + 95) + facets(X, Y, Z, 1.3 * L, 0.45, s + 96), parted = Math.abs(O) < reach ? part(X, Y, Z) : 0;
  let best = 9e9, inside = false, hId = 0, hBed = 0, hHard = 0, hUp = 0, hThick = 1, hEdge = 9; const wearing = C.worn, slit = 0.5 * C.open;
  const cMid = c / L - 0.5 * (line(k0, s + 2, U) + line(k1, s + 2, U));
  const wide = ASK.wide, from = wide ? -2 : 0, to = wide ? 3 : 2; for (let kk = from; kk < to; kk++) { let k = k0; if (wide) { for (let q = 0; q < kk; q++) k = top(C, k); for (let q = 0; q > kk; q--) k = bottom(C, k - 1); } else if (kk) k = cMid > 0 ? k1 : bottom(C, k0 - 1); const lo = line(k, s + 2, U) * L, hi = line(top(C, k), s + 2, U) * L, T = hi - lo, hard = hardness(C, k), La = C.wide * (0.45 * L + 0.55 * T) * (T > 2 * L ? 0.7 : 1), sa = rowSeed(C, k, 1), oa = bit(sa, 0), a = a_ + (c - 0.5 * (lo + hi)) * 0.36 * (bit(sa, 10) - 0.5), i0 = stretch(a / La + oa, sa, 0.75);
    const aMid = a / La + oa - 0.5 * (line(i0, sa, 0.75) + line(i0 + 1, sa, 0.75)), iStep = aMid > 0 ? 1 : -1;
    for (let ii = from; ii < to; ii++) { const i = wide ? i0 + ii : i0 + ii * iStep, a0 = (line(i, sa, 0.75) - oa) * La, a1 = (line(i + 1, sa, 0.75) - oa) * La, Lb = C.long * (0.45 * L + 0.55 * T), sb = hash(rowSeed(C, k, 2), bit(hash(i, k, s), 0) < 0.45 ? i : 0, 5), ob = bit(sb, 0), b = b_ + (c - 0.5 * (lo + hi)) * 0.30 * (bit(sb, 10) - 0.5) + 0.10 * (bit(sb, 20) - 0.5) * a, j0 = stretch(b / Lb + ob, sb, 0.75);
      const bMid = b / Lb + ob - 0.5 * (line(j0, sb, 0.75) + line(j0 + 1, sb, 0.75)), jStep = bMid > 0 ? 1 : -1;
      for (let jj = from; jj < to; jj++) { const j = wide ? j0 + jj : j0 + jj * jStep, b0 = (line(j, sb, 0.75) - ob) * Lb, b1 = (line(j + 1, sb, 0.75) - ob) * Lb, id = hash3(i, j, k, s + 9), slot = id & (M - 1), key = (i * 1048576 + j) * 4096 + k; let on: number;
        if (F.keys[slot] === key) on = F.on[slot]!; else { // the middle of the block, back in the world
          const A = 0.5 * (a0 + a1), B = 0.5 * (b0 + b1), D = 0.5 * (lo + hi), p = (A - B * ca) / (sn * sn), r = (B - A * ca) / (sn * sn), mx = p * F.ax + r * F.bx + D * F.cx, my = p * F.ay + r * F.by + D * F.cy, mz = p * F.az + r * F.bz + D * F.cz;
          /** How far a block with its middle here is from standing, m, negative when it stands; and the same for what the face leaves of it. */
          const gap = (x: number, y: number, z: number, h: number, own: number) => C.outline(x, y, z) + C.back * (1 - h) + C.ragged * (0.42 * n3(x / (3.1 * L), y / (3.1 * L), z / (2.2 * L), s + 95) + own) - (C.keep ?? 0),
            left = (x: number, y: number, z: number, h: number, own: number) => C.outline(x, y, z) + C.back * (1 - h) * 0.8 - own * L + part(x, y, z) - (C.keep ?? 0) + 0.15 * L;   // trimmed past its middle a block would be only a chip: it fell
          const stands = (x: number, y: number, z: number, h: number, o1: number, o2: number) => gap(x, y, z, h, o1) < 0 && left(x, y, z, h, o2) < 0;
          /** Something must hold it: the bed below, followed down four beds, or for some the rock behind. All are asked as they really are, gaps and soft beds included. */
          const held = (x: number, y: number, z: number, k: number, hard: number, n: number): boolean => { if (n === 0) return true; const kb = bottom(C, k - 1), hb = hardness(C, kb), h = 0.5 * (line(kb, s + 2, U) - line(top(C, k), s + 2, U)) * L, X = x + h * F.cx, Y = y + h * F.cy, Z = z + h * F.cz;
            if (stands(X, Y, Z, hb, 0.07, 0.05) && held(X, Y, Z, kb, hb, n - 1)) return true; if (bit(hash(id, n, 4), 10) > 0.6) return false;
            const e = 0.1 * L, o0 = C.outline(x, y, z), gx = C.outline(x + e, y, z) - o0, gy = C.outline(x, y + e, z) - o0, g = Math.hypot(gx, gy) / e, m = 0.9 * Math.min(a1 - a0, b1 - b0) / Math.max(1e-6, g * e), u = x - gx * m, v = y - gy * m; return g > 0.5 && Math.max(gap(u, v, z, hard, 0.07), left(u, v, z, hard, 0.05)) < -0.25 * L && C.outline(u, v, z + 1.5 * L) < 0 && stands(u, v, z - L, 0.5, 0.07, 0.05); };
          const there = stands(mx, my, mz, hard, 0.14 * (bit(id, 0) - 0.5), 0.05 + 0.4 * bit(id, 20) ** 2) && held(mx, my, mz, k, hard, 4);
          const on = there ? 1 : 0; F.keys[slot] = key; F.on[slot] = on; }
        // box in the frame of the joints; corners rounded
        const near = (id2: number) => slit * (bit(id2, 5) < 0.62 ? 0.12 : 0.5 + 1.6 * bit(id2, 15)), u = Math.max(a0 - a + near(hash(i, sa, 1)), a - a1 + near(hash(i + 1, sa, 1))), v = Math.max(b0 - b + near(hash(j, sb, 1)), b - b1 + near(hash(j + 1, sb, 1))), t = Math.max(lo - c, c - hi) + slit * 0.6, soft = wearing * (1.5 - hard); if (!kk && !ii && !jj) { hId = id; hBed = k; hHard = hard; hUp = (c - lo) / T; hThick = T; { const near1 = -Math.max(u, v, t), near2 = -Math.max(Math.min(u, v), Math.min(Math.max(u, v), t)); hEdge = near1 < 3 * C.rough + 0.02 ? near2 : near1; } /* on an outer face the nearest joint plane is the face itself: what counts is the next one */  inside = !!on; }
        if (!on) continue; const cut = O + C.back * (1 - hard) * 0.8 - L * (0.05 + 0.4 * bit(id, 20) ** 2) + parted, P = u + soft, Q = v + soft, R = t + soft, d = Math.hypot(Math.max(P, 0), Math.max(Q, 0), Math.max(R, 0)) + Math.min(Math.max(P, Q, R), 0) - soft, dd = Math.max(d, cut); if (dd < best) { best = dd; if ((kk || ii || jj) && !inside) { hId = id; hBed = k; hHard = hard; hUp = Math.min(1, Math.max(0, (c - lo) / T)); hThick = T; } } } } }
  HIT.id = hId; HIT.bed = hBed; HIT.hard = hHard; HIT.up = hUp; HIT.thick = hThick; HIT.edge = hEdge;   // written last: an outline may itself be a cut body
  let d = Math.min(best, Math.max(O - reach, (wide ? 1.5 : 0.3) * L * Math.min(1, C.wide, C.long)));
  // the break itself: flat facets of a few sizes, then roughness at every size below
  const A = C.rough; if (d < 5 * A + 0.05 * L) { let l = 0.45 * L; const lean = Math.min(0.1, 3 * A); for (let q2 = 0; q2 < 4 && l > 5 * fp; q2++, l *= 0.34) d += smooth(5, 12, l / fp) * facets(x, y, z, l, lean, s + 70 + q2, 0.25); l = 0.2 * Math.min(1, L); let am = 0.5 * A * l ** 0.8; for (let q2 = 0; q2 < 3 && l > 3 * fp; q2++, l *= 0.45, am *= 0.53) d += am * n3(x / l + q2 * 5, y / l, z / l, s + 60 + q2); }
  return far > 0 ? d + (O - d) * far : d * 0.8;
}

/** Joints in space for ground whose shape comes from a map: which block holds the point, how far the nearest joint is (m), and where the point lies in its block (-0.5..0.5 each way). L: block size, m. */
export const CELL = { id: 0, e: 9, a: 0, b: 0, c: 0, near: 0 };
export function jointed(x: number, y: number, z: number, L: number, long: number, way: number, s: number): void {
  const ca = Math.cos(way), sa = Math.sin(way), w = 0.09 * L, q = 0.5 / L, X = x + w * n3(x * q, y * q, z * q, s + 1), Y = y + w * n3(x * q, y * q, z * q, s + 2), c = z / L + 0.09 * n3(x * q, y * q, z * q, s + 3), a = (X * ca + Y * sa) / L, b = (Y * (ca + 0.14 * sa) - X * (sa - 0.14 * ca)) / (L * long);
  const k = stretch(c, s, 0.7), c0 = line(k, s, 0.7), c1 = line(k + 1, s, 0.7), t = hash(k >> (bit(hash(k >> 1, 5, s), 0) < 0.6 ? 1 : 0), 1, s), A = a + bit(t, 0), i = stretch(A, t, 0.7), a0 = line(i, t, 0.7), a1 = line(i + 1, t, 0.7), r = hash(t, bit(hash(i, k, s), 0) < 0.5 ? i : 0, 5), B = b + bit(r, 0), j = stretch(B, r, 0.7), b0 = line(j, r, 0.7), b1 = line(j + 1, r, 0.7);
  const ea = Math.min(A - a0, a1 - A), eb = Math.min(B - b0, b1 - B) * long, ec = Math.min(c - c0, c1 - c); CELL.id = hash3(i, j, k, s + 9); CELL.e = Math.min(ea, eb, ec) * L; CELL.a = (A - a0) / (a1 - a0) - 0.5; CELL.b = (B - b0) / (b1 - b0) - 0.5; CELL.c = (c - c0) / (c1 - c0) - 0.5;
}
