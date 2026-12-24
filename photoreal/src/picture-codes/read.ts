/** Reads the hidden mark: finds the tile's grid, straightens the picture onto it, folds all tiles into one and decodes. */
import { fft2 } from './fft.ts';
import { cleanAll, power, search, type Guess } from './find.ts';
import { planes, resizePlanes, type Clean, type Planes } from './planes.ts';
import { layout, PILOT_GAIN, PILOTS, shape, SPACE, TILE, RMIN, RMAX, type LayerName } from './tile.ts';
import { decodeLayer, type Layers } from './words.ts';

/** From tile coordinates (one tile = 1) to pixels: x = (a u + b v + c) / (g u + h v + 1), y = (d u + e v + f) / (same). */
export type Map8 = [number, number, number, number, number, number, number, number];
export interface Found extends Partial<Layers> { core: Uint8Array; map: Map8; /** Pixels of the picture given, along one tile. */ period: number; turn: number; mirror: boolean; /** Agreement of the pilots, in noise units. */ sure: number }

interface Block { u: number; v: number; re: Float32Array[]; im: Float32Array[] }
const HANN = Float32Array.from({ length: TILE }, (_, i) => Math.sin(Math.PI * (i + .5) / TILE) ** 2);
const place = (m: Map8, u: number, v: number): [number, number] => { const w = m[6] * u + m[7] * v + 1; return [(m[0] * u + m[1] * v + m[2]) / w, (m[3] * u + m[4] * v + m[5]) / w]; };
function inverse(m: Map8, x: number, y: number): [number, number] {
  const a = m[0] - x * m[6], b = m[1] - x * m[7], c = x - m[2], d = m[3] - y * m[6], e = m[4] - y * m[7], f = y - m[5], q = a * e - b * d;
  return [(c * e - b * f) / q, (a * f - c * d) / q];
}

/** The clean planes read off along the map in overlapping windows of one tile, and their waves. */
function blocks(p: Planes, parts: Clean[], m: Map8): Block[] {
  let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
  for (const [x, y] of [[0, 0], [p.w, 0], [0, p.h], [p.w, p.h]] as const) {
    const [u, v] = inverse(m, x, y); u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v);
  }
  const out: Block[] = [];
  if (!((u1 - u0) * (v1 - v0) < 900)) return out;
  for (let v = Math.floor(v0 * 2 - 1) / 2; v < v1; v += .5) for (let u = Math.floor(u0 * 2 - 1) / 2; u < u1; u += .5) {
    const grids = parts.map(() => new Float32Array(TILE * TILE)); let n = 0;
    for (let j = 0; j < TILE; j++) for (let i = 0; i < TILE; i++) {
      const uu = u + i / TILE, vv = v + j / TILE, w = m[6] * uu + m[7] * vv + 1;
      const x = (m[0] * uu + m[1] * vv + m[2]) / w - .5, y = (m[3] * uu + m[4] * vv + m[5]) / w - .5;
      if (!(x >= 0 && y >= 0 && x < p.w - 1 && y < p.h - 1)) continue;
      const a = x | 0, b = y | 0, fx = x - a, fy = y - b, o = b * p.w + a, h = HANN[i]! * HANN[j]!; n++;
      for (let k = 0; k < parts.length; k++) {
        const s = parts[k]!.data;
        grids[k]![j * TILE + i] = h * ((s[o]! * (1 - fx) + s[o + 1]! * fx) * (1 - fy) + (s[o + p.w]! * (1 - fx) + s[o + p.w + 1]! * fx) * fy);
      }
    }
    if (n < TILE * TILE * .04) continue;
    const re: Float32Array[] = [], im: Float32Array[] = [];
    for (let k = 0; k < parts.length; k += 2) {
      const r = grids[k]!, q = grids[k + 1] ?? new Float32Array(TILE * TILE); fft2(r, q, TILE, -1);
      const a = new Float32Array(TILE * TILE), b = new Float32Array(a.length), c = new Float32Array(a.length), d = new Float32Array(a.length);
      for (let l = 0; l <= RMAX; l++) for (let kk = -RMAX; kk <= RMAX; kk++) {
        const s = l * TILE + (kk & TILE - 1), t = (-l & TILE - 1) * TILE + (-kk & TILE - 1);
        a[s] = (r[s]! + r[t]!) / 2; b[s] = (q[s]! - q[t]!) / 2; c[s] = (q[s]! + q[t]!) / 2; d[s] = (r[t]! - r[s]!) / 2;
      }
      re.push(a, c); im.push(b, d);
    }
    // Windows start on half tiles: an odd number of half tiles turns the odd waves by half a turn.
    const ou = Math.round(u * 2) & 1, ov = Math.round(v * 2) & 1;
    if (ou || ov) for (const s of [...re, ...im]) for (let l = 0; l <= RMAX; l++) for (let kk = -RMAX; kk <= RMAX; kk++) if (ou * kk + ov * l & 1) s[l * TILE + (kk & TILE - 1)]! *= -1;
    out.push({ u: u + .5, v: v + .5, re: re.slice(0, parts.length), im: im.slice(0, parts.length) });
  }
  return out;
}

const RINGS = 5, ringOf = (r: number) => Math.min(RINGS - 1, Math.max(0, (r - RMIN) / (RMAX - RMIN) * RINGS | 0));
/** Noise power of one wave of one window, by plane and ring, from the data waves. */
function noise(bs: Block[], planesN: number): Float64Array[] {
  const L = layout();
  return Array.from({ length: planesN }, (_, p) => {
    const s = new Float64Array(RINGS), n = new Float64Array(RINGS);
    for (let i = 0; i < L.dataK.length; i += 3) {
      const k = L.dataK[i]!, l = L.dataL[i]!, j = l * TILE + (k & TILE - 1), r = ringOf(Math.hypot(k, l));
      for (const b of bs) { s[r]! += b.re[p]![j]! ** 2 + b.im[p]![j]! ** 2; n[r]!++; }
    }
    return s.map((v, r) => v / n[r]!);
  });
}
/** The pilots of every window, all planes joined at their best weights, turned so that a perfect fit has phase 0. */
interface Pilots { k: Float64Array; l: Float64Array; u: Float64Array; v: Float64Array; re: Float64Array; im: Float64Array; n: number; /** Expected size of the sum when only noise is there. */ noise: number }
function pilots(bs: Block[], parts: Clean[]): Pilots {
  const L = layout(), no = noise(bs, parts.length), n = bs.length, re = new Float64Array(n * PILOTS), im = new Float64Array(n * PILOTS);
  let sum = 0;
  for (let z = 0; z < PILOTS; z++) {
    const k = L.pilotK[z]!, l = L.pilotL[z]!, j = l * TILE + (k & TILE - 1), R = Math.hypot(k, l), q = L.pilotQ[z]!, c = [1, 0, -1, 0][q]!, s = [0, 1, 0, -1][q]!;
    for (let p = 0; p < parts.length; p++) {
      const v = no[p]![ringOf(R)]!; if (!(v > 0)) continue;
      const g = parts[p]!.gain * shape(R) / v; 
      bs.forEach((b, i) => { const a = b.re[p]![j]!, d = b.im[p]![j]!; re[i * PILOTS + z]! += g * (a * c + d * s); im[i * PILOTS + z]! += g * (d * c - a * s); });
      sum += n * g * g * v;
    }
  }
  return { k: Float64Array.from(L.pilotK), l: Float64Array.from(L.pilotL), u: Float64Array.from(bs, b => b.u), v: Float64Array.from(bs, b => b.v), re, im, n, noise: Math.sqrt(sum) };
}
/** Sum over windows for each pilot after a small change of the map: u -> u + D (u, v). */
function gather(P: Pilots, D: readonly number[], re: Float64Array, im: Float64Array): number {
  let all = 0;
  for (let z = 0; z < PILOTS; z++) {
    const k = P.k[z]!, l = P.l[z]!, a = -2 * Math.PI * (k * D[0]! + l * D[2]!), b = -2 * Math.PI * (k * D[1]! + l * D[3]!);
    let x = 0, y = 0;
    for (let i = 0; i < P.n; i++) {
      const f = a * P.u[i]! + b * P.v[i]!, c = Math.cos(f), s = Math.sin(f), r = P.re[i * PILOTS + z]!, q = P.im[i * PILOTS + z]!;
      x += r * c - q * s; y += r * s + q * c;
    }
    re[z] = x; im[z] = y; all += x * x + y * y;
  }
  return all;
}
/** m after u is replaced by u + D u + t (a small change on the tile side). */
function changed(m: Map8, D: readonly number[], t: readonly number[], q: readonly number[] = [0, 0]): Map8 {
  // The picture's waves lie at u' = u + D u + t + u (q . u); the new map must take u' to where the old took u.
  const A = [[m[0], m[1], m[2]], [m[3], m[4], m[5]], [m[6], m[7], 1]];
  const B = [[1 + D[0]!, D[1]!, t[0]!], [D[2]!, 1 + D[3]!, t[1]!], [-q[0]!, -q[1]!, 1]];
  // Inverse of B by cofactors, then A B^-1.
  const c = (i: number, j: number) => { const r = [0, 1, 2].filter(x => x !== j), s = [0, 1, 2].filter(x => x !== i); return ((i + j) & 1 ? -1 : 1) * (B[r[0]!]![s[0]!]! * B[r[1]!]![s[1]!]! - B[r[0]!]![s[1]!]! * B[r[1]!]![s[0]!]!); };
  const out: number[] = [];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) out.push(A[i]![0]! * c(0, j) + A[i]![1]! * c(1, j) + A[i]![2]! * c(2, j));
  return out.slice(0, 8).map(v => v / out[8]!) as Map8;
}

interface Fit { map: Map8; sure: number }
/** From a guess good to about a hundredth to a map good to a small share of the shortest wave. */
function fit(p: Planes, parts: Clean[], g: Guess): Fit | null {
  const c = Math.cos(g.turn) * g.period, s = Math.sin(g.turn) * g.period, e = g.mirror ? -1 : 1;
  let map: Map8 = [c * e, -s, p.w / 2, s * e, c, p.h / 2, 0, 0];
  const P = pilots(blocks(p, parts, map), parts);
  if (!P.n) return null;
  const re = new Float64Array(PILOTS), im = new Float64Array(PILOTS);
  // Scale and turn first, on a grid as fine as the picture's extent asks, then all four freely.
  let far = .5; for (let i = 0; i < P.n; i++) far = Math.max(far, Math.hypot(P.u[i]!, P.v[i]!));
  const step = .3 / (RMAX * .8 * far), reach = Math.ceil(Math.min(.012, 1.2 / 44) / step);
  let best = -1, D = [0, 0, 0, 0];
  for (let i = -reach; i <= reach; i++) for (let j = -reach; j <= reach; j++) {
    const d = [i * step, -j * step, j * step, i * step], v = gather(P, d, re, im); if (v > best) { best = v; D = d; }
  }
  for (let h = step * .7; h > step / 12; h /= 2) for (let again = true, n = 0; again && n < 6; n++) {
    again = false;
    for (let a = 0; a < 4; a++) for (const w of [h, -h]) { const d = D.slice(); d[a]! += w; const v = gather(P, d, re, im); if (v > best) { best = v; D = d; again = true; } }
  }
  gather(P, D, re, im);
  // Shift: all places in the tile at once; the picture may also stand on its head, which turns every wave into its mirror.
  const sheet = (sign: 1 | -1) => {
    const a = new Float32Array(TILE * TILE), b = new Float32Array(TILE * TILE);
    for (let z = 0; z < PILOTS; z++) {
      const L = layout(), q = L.pilotQ[z]!, j = P.l[z]! * TILE + (P.k[z]! & TILE - 1), turn = [1, 0, -1, 0][q]!, up = [0, 1, 0, -1][q]!;
      // Raw value again, then conjugate for the other sense, then against the pilot's own phase.
      let r = re[z]! * turn - im[z]! * up, i = re[z]! * up + im[z]! * turn; if (sign < 0) i = -i;
      a[j] = r * turn + i * up; b[j] = i * turn - r * up; r = 0;
    }
    fft2(a, b, TILE, -1);
    let at = 0; for (let i = 1; i < a.length; i++) if (a[i]! > a[at]!) at = i;
    return { v: a[at]!, x: at % TILE / TILE, y: (at / TILE | 0) / TILE };
  };
  const up = sheet(1), down = sheet(-1), flip = down.v > up.v, S = flip ? down : up;
  const wrap = (x: number) => x > .5 ? x - 1 : x;
  // up.x is the shift t with value exp(2 pi i f . t). On its head: u -> -u, so the shift is taken after the turn.
  map = changed(map, D, [0, 0]);
  if (flip) map = [-map[0], -map[1], map[2], -map[3], -map[4], map[5], -map[6], -map[7]];
  map = changed(map, [0, 0, 0, 0], [wrap(S.x), wrap(S.y)]);
  return { map, sure: S.v / P.noise * Math.SQRT2 };
}
/** Gauss and Newton on all phases together: shift, scale, turn, shear and, when it helps, the lean of a photographed screen. */
function settle(p: Planes, parts: Clean[], f: Fit, rounds: number, lean: boolean): Fit & { bs: Block[] } {
  let map = f.map, bs = blocks(p, parts, map), P = pilots(bs, parts);
  const value = () => { let s = 0; for (const x of P.re) s += x; return s / P.noise * Math.SQRT2; };
  let sure = value();
  for (let round = 0; round < rounds; round++) {
    const N = lean ? 8 : 6, par = new Float64Array(N);
    for (let it = 0; it < 5; it++) {
      const H = Array.from({ length: N }, () => new Float64Array(N + 1)), J = new Float64Array(N);
      for (let i = 0; i < P.n; i++) {
        const u = P.u[i]!, v = P.v[i]!, bend = N > 6 ? par[6]! * u + par[7]! * v : 0, du = par[0]! * u + par[1]! * v + par[4]! + u * bend, dv = par[2]! * u + par[3]! * v + par[5]! + v * bend;
        for (let z = 0; z < PILOTS; z++) {
          const k = 2 * Math.PI * P.k[z]!, l = 2 * Math.PI * P.l[z]!, a = k * du + l * dv, c = Math.cos(a), s = Math.sin(a), r = P.re[i * PILOTS + z]!, q = P.im[i * PILOTS + z]!;
          const good = r * c + q * s, off = q * c - r * s;
          J[0] = k * u; J[1] = k * v; J[2] = l * u; J[3] = l * v; J[4] = k; J[5] = l; if (N > 6) { const w = k * u + l * v; J[6] = w * u; J[7] = w * v; }
          for (let x = 0; x < N; x++) { H[x]![N]! += off * J[x]!; for (let y = 0; y < N; y++) H[x]![y]! += good * J[x]! * J[y]!; }
        }
      }
      let top = 0; for (let x = 0; x < N; x++) top = Math.max(top, H[x]![x]!);
      if (!(top > 0)) break;
      for (let x = 0; x < N; x++) H[x]![x]! += Math.max(0, H[x]![x]!) * .05 + top * 1e-6;
      const d = solve(H); if (!d) break;
      let big = 0; for (let x = 0; x < N; x++) big = Math.max(big, Math.abs(d[x]!));
      const k = big > .02 ? .02 / big : 1; for (let x = 0; x < N; x++) par[x]! += k * d[x]!;
      if (big < 1e-5) break;
    }
    const next = changed(map, [par[0]!, par[1]!, par[2]!, par[3]!], [par[4]!, par[5]!], N > 6 ? [par[6]!, par[7]!] : undefined);
    const b2 = blocks(p, parts, next); if (!b2.length) break;
    const keep = P; P = pilots(b2, parts); const s2 = value();
    if (s2 > sure) { sure = s2; map = next; bs = b2; if (s2 < sure * 1.003 && round) break; } else { P = keep; break; }
  }
  return { map, sure, bs };
}
function solve(M: Float64Array[]): number[] | null {
  const n = M.length;
  for (let i = 0; i < n; i++) {
    let b = i; for (let j = i + 1; j < n; j++) if (Math.abs(M[j]![i]!) > Math.abs(M[b]![i]!)) b = j;
    if (Math.abs(M[b]![i]!) < 1e-12) return null;
    [M[i], M[b]] = [M[b]!, M[i]!];
    for (let j = 0; j < n; j++) if (j !== i) { const f = M[j]![i]! / M[i]![i]!; for (let k = i; k <= n; k++) M[j]![k]! -= f * M[i]![k]!; }
  }
  return M.map((r, i) => r[n]! / r[i]!);
}

/** Soft values of every data place from the folded tile. `known`: letters already sure, used as further pilots. */
function soft(bs: Block[], planesN: number): Float32Array {
  const L = layout(), out = new Float32Array(L.dataK.length * 2);
  for (let p = 0; p < planesN; p++) {
    const re = new Float64Array(TILE * TILE), im = new Float64Array(TILE * TILE);
    for (const b of bs) for (let l = 0; l <= RMAX; l++) for (let k = 0; k < TILE; k++) { const i = l * TILE + k; re[i]! += b.re[p]![i]!; im[i]! += b.im[p]![i]!; }
    const h = new Float64Array(RINGS), hn = new Float64Array(RINGS), s2 = new Float64Array(RINGS), n2 = new Float64Array(RINGS);
    for (let z = 0; z < PILOTS; z++) {
      const k = L.pilotK[z]!, l = L.pilotL[z]!, j = l * TILE + (k & TILE - 1), R = Math.hypot(k, l), q = L.pilotQ[z]!;
      const a = PILOT_GAIN * Math.SQRT2 * shape(R), v = q === 0 ? re[j]! : q === 1 ? im[j]! : q === 2 ? -re[j]! : -im[j]!;
      h[ringOf(R)]! += v * a; hn[ringOf(R)]! += a * a;
    }
    for (let i = 0; i < L.dataK.length; i++) { const k = L.dataK[i]!, l = L.dataL[i]!, j = l * TILE + (k & TILE - 1), r = ringOf(Math.hypot(k, l)); s2[r]! += re[j]! ** 2 + im[j]! ** 2; n2[r]! += 2; }
    const gain = h.map((v, r) => Math.max(0, hn[r]! ? v / hn[r]! : 0)), all = h.reduce((a, b) => a + b, 0) / hn.reduce((a, b) => a + b, 0);
    for (let r = 0; r < RINGS; r++) if (hn[r]! < 20) gain[r] = Math.max(0, all);
    for (let i = 0; i < out.length; i++) {
      const k = L.dataK[i >> 1]!, l = L.dataL[i >> 1]!, j = l * TILE + (k & TILE - 1), R = Math.hypot(k, l), r = ringOf(R), a = gain[r]! * shape(R), power = s2[r]! / n2[r]!;
      if (!(power > 0)) continue;
      const v = Math.max(power * .1, power - gain[r]! ** 2), y = i & 1 ? im[j]! : re[j]!, lim = a + 3 * Math.sqrt(v);
      out[i]! += 2 * a * Math.max(-lim, Math.min(lim, y)) / v;
    }
  }
  return out;
}
function letters(s: Float32Array, layer: LayerName): Float32Array {
  const places = layout()[layer], n = SPACE[layer].n, out = new Float32Array(n);
  places.forEach((p, i) => { out[i % n]! += s[p]!; });
  return out;
}

export interface ReadOptions { /** 0: quick, 1: thorough. */ effort?: 0 | 1; progress?: (share: number) => void; /** Filled for tests and the test page. */ trace?: { guesses: (Guess & { sure?: number })[]; ms: Record<string, number> } }

/** The hidden mark of a picture, or null. Never throws on odd input. */
export function readHidden(px: Uint8ClampedArray | Uint8Array, w: number, h: number, o: ReadOptions = {}): Found | null {
  if (w < 48 || h < 48 || px.length < w * h * 4) return null;
  const full = planes(px, w, h), geo = Math.sqrt(w * h), shrink = Math.min(1, 1100 / geo), p = shrink < 1 ? resizePlanes(full, shrink) : full;
  const stages: [n: number, from: number, to: number][] = [[1024, 150, 520], [512, 80, 165], [256, 45, 88]];
  if (o.effort) stages.push([1024, 80, 165], [512, 45, 88], [1024, 500, 1000]);
  let step = 0;
  const tried = (list: Guess[]) => {
    for (const g of list) {
      // At a scale where a tile is about 180 pixels the waves are still whole and there is little to work through.
      const f = Math.min(1, 180 / g.period), q = f < 1 ? resizePlanes(p, f) : p, k = q.w / p.w, at = { ...g, period: g.period * k };
      const parts = cleanAll(q, at.period), first = fit(q, parts, at);
      if (o.trace) o.trace.guesses.push({ ...g, sure: first?.sure });
      if (!first || first.sure < 4.5) continue;
      for (const lean of [false, true]) {
        if (lean && !o.effort) break;
        const good = settle(q, parts, first, 3, lean);
        if (good.sure < 5) continue;
        const s = soft(good.bs, parts.length);
        const core = decodeLayer(letters(s, 'core'), 'core', null, 8) ?? decodeLayer(letters(s, 'core'), 'core', null, 32);
        if (!core) continue;
        const view = decodeLayer(letters(s, 'view'), 'view', core, 32), edits = decodeLayer(letters(s, 'edits'), 'edits', core, 32);
        const m = good.map, up = 1 / (k * shrink), map = m.map((v, i) => i < 6 ? v * up : v) as Map8;
        return { core, ...(view && { view }), ...(edits && { edits }), map, period: Math.sqrt(Math.abs(map[0] * map[4] - map[1] * map[3])), turn: Math.atan2(-map[1], map[4]), mirror: map[0] * map[4] - map[1] * map[3] < 0, sure: good.sure } satisfies Found;
      }
    }
    return null;
  };
  for (const [n, from, to] of stages) {
    if (from > Math.max(p.w, p.h) * 1.3) continue;
    const mid = Math.sqrt(from * to), parts = cleanAll(p, mid), S = power(p, parts, n);
    const easy = tried(search(S, n, from, to, 1, true).filter(g => g.score > 7));
    if (easy) return easy;
    const list = search(S, n, from, to, o.effort ? 6 : 4);
    o.progress?.(++step / (stages.length + 1));
    const hit = tried(list.filter(g => g.score > (o.effort ? 3.5 : 4.5)));
    if (hit) return hit;
  }
  return null;
}
export { place };
