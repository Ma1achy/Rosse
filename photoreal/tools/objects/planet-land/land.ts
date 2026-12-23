// The land maps of one planet: a globe map, then square maps eight times finer each time, on the same sectors and
// cells as the surface pages (a map of level L covers page cell (f, L, i, j)). Each finer map starts from the
// coarser ground, is fed by its rivers, and runs the same erosion law again.
import { type V3, cross, dot, fromSector, len, noise, sector, su, sv, unit, mix, smooth, sat, clamp, hash4 } from '../planet-surfaces/core.ts';
import { type World, prepare } from '../planet-surfaces/worlds.ts';
import { M, Solver, regular, type Net } from './solve.ts';
import { CYCLE, column, fold } from './beds.ts';
import { dexp } from './det.ts';

export const CORE = 512, APRON = 96, SIDE = CORE + 2 * APRON, LEVELS = [3, 6, 9, 12];
export interface Inputs { base: number; ksn: number; strain: number; along: number; run: number; T: number; crystal: number; arid: number }
/** What the land worker needs to know of a planet at a place, smooth over tens of km. */
export interface Source { w: World; R: number; seed: number; sea: boolean; gscale: number; at(d: V3, o: Inputs): void }
export interface Map2 {
  level: number; f: number; i: number; j: number; dx: number; n: number; step: number; u0: number; v0: number;   // sector coordinate of cell (0, 0)
  h: Float32Array; A: Float32Array; rec: Int32Array; U: Float32Array; water: Float32Array; soil: Float32Array; ice: Float32Array; seconds: number;
}
const BLANK = (): Inputs => ({ base: 0, ksn: 0, strain: 0, along: 0, run: 1, T: 288, crystal: 0, arid: 0 });

/** Uplift structure inside a belt: thrust sheets side by side, cut into blocks. Mean about 1. */
export function structure(p: V3, q: Inputs, seed: number, dx: number): number {
  let v = 1; const s = q.strain, on = (l: number) => smooth(1.5, 4, l / dx);
  if (s > 0.02) { const f = 1 / 1.3e5, w = q.along / 23000 + 0.8 * noise(p[0] * f, p[1] * f, p[2] * f, seed + 31), t = w - Math.floor(w); v += on(23000) * s * 0.55 * (t < 0.3 ? t / 0.3 * 2 - 1 : 1 - (t - 0.3) / 0.7 * 2); }
  for (const [l, a] of [[60000, 0.35], [17000, 0.3], [5200, 0.2]] as const) { const k = on(l); if (k > 0) v += k * a * noise(p[0] / l, p[1] / l, p[2] / l, seed + 32 + (l & 7)); }
  return Math.max(v, 0.12);
}

export interface Keep { get(k: string): Map2 | null; put(k: string, m: Map2): void; once(k: string, make: () => Float32Array[]): Float32Array[] }
export class Land {
  keep = 90; s: Source; maps = new Map<string, Map2>(); globe: Globe; log: (t: string) => void;
  store: Keep | null;
  constructor(s: Source, N = 384, log: (t: string) => void = () => {}, store: Keep | null = null) { this.s = s; this.log = log; this.store = store; this.globe = new Globe(s, N, log, store); }

  private last: Inputs = BLANK(); private at: V3 = [9, 9, 9];
  /** Inputs at a place; the last answer serves again within 400 m. */
  inputs(d: V3): Inputs { const a = this.at; if (Math.abs(a[0] - d[0]) + Math.abs(a[1] - d[1]) + Math.abs(a[2] - d[2]) > 400 / this.s.R) { this.s.at(d, this.last); this.at = [d[0], d[1], d[2]]; } return this.last; }

  map(L: number, f: number, i: number, j: number): Map2 {
    const k = `${L}-${f}-${i}-${j}`; let m = this.maps.get(k); if (m) return m;
    m = this.store?.get(k) ?? undefined; if (!m) { m = this.make(L, f, i, j); this.store?.put(k, m); }
    if (this.maps.size >= this.keep) for (const q of this.maps.keys()) { this.maps.delete(q); break; }
    this.maps.set(k, m); return m;
  }
  private make(L: number, f: number, i: number, j: number): Map2 {
    const t0 = performance.now(), { s } = this, n = SIDE, step = 2 / (2 ** L * CORE), u0 = -1 + (i * CORE - APRON + 0.5) * step, v0 = -1 + (j * CORE - APRON + 0.5) * step, R = s.R, dx0 = step * R, sd = s.seed;
    const dir = (x: number, y: number): V3 => { let u = u0 + x * step, v = v0 + y * step; const q = u * u + v * v; if (q > 0.97) { const k = Math.sqrt(0.97 / q); u *= k; v *= k; } return fromSector(f, u, v); };
    const mid = dir(n / 2, n / 2), ex = dir(n / 2 + 1, n / 2), ey = dir(n / 2, n / 2 + 1), E: V3 = [(ex[0] - mid[0]) * R, (ex[1] - mid[1]) * R, (ex[2] - mid[2]) * R], Y: V3 = [(ey[0] - mid[0]) * R, (ey[1] - mid[1]) * R, (ey[2] - mid[2]) * R];
    const metric = (a: number, b: number) => len([E[0] * a + Y[0] * b, E[1] * a + Y[1] * b, E[2] * a + Y[2] * b]), cr = cross(E, Y), cell = len(cr), dx = Math.sqrt(cell);
    const parent = L > LEVELS[0]! ? this.map(L - 3, f, i >> 3, j >> 3) : null;
    // smooth inputs on a coarse grid
    const G = 16, m = n / G + 1, inp: Inputs[] = []; for (let b = 0; b < m; b++) for (let a = 0; a < m; a++) { const o = BLANK(); s.at(dir(a * G, b * G), o); inp.push(o); }
    const o = BLANK(), keys = Object.keys(o) as (keyof Inputs)[], read = (x: number, y: number) => { const a = Math.min(x / G, m - 1.001), b = Math.min(y / G, m - 1.001), ia = a | 0, ib = b | 0, p = a - ia, q = b - ib, A = inp[ib * m + ia]!, B = inp[ib * m + ia + 1]!, C = inp[ib * m + m + ia]!, D = inp[ib * m + m + ia + 1]!; for (const k of keys) o[k] = (A[k] * (1 - p) + B[k] * p) * (1 - q) + (C[k] * (1 - p) + D[k] * p) * q; };
    // bent coordinates into the coarser map, so its square river steps become curves
    const pdx = dx * 8, wob = (p: V3, k: number) => 0.62 * pdx * noise(p[0] / (9 * pdx), p[1] / (9 * pdx), p[2] / (9 * pdx), sd + 50 + k) + 0.4 * pdx * noise(p[0] / (3.7 * pdx), p[1] / (3.7 * pdx), p[2] / (3.7 * pdx), sd + 52 + k);
    const from = (x: number, y: number, d: V3): number => {
      const p: V3 = [d[0] * R, d[1] * R, d[2] * R], a = wob(p, 0) / dx0, b = wob(p, 1) / dx0;
      return parent ? spline(parent.h, SIDE, (u0 + (x + a) * step - parent.u0) / parent.step, (v0 + (y + b) * step - parent.v0) / parent.step) : this.globe.height(dir(x + a, y + b));
    };
    const N = n * n, h0 = new Float64Array(N), U1 = new Float32Array(N), K1 = new Float32Array(N), run1 = new Float32Array(N), kap1 = new Float32Array(N), lim1 = new Float32Array(N), fold1 = new Float32Array(N), beds1 = new Float32Array(N);
    let anyStrain = 0;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const c = y * n + x, d = dir(x, y), p: V3 = [d[0] * R, d[1] * R, d[2] * R]; read(x, y); const h = from(x, y, d);
      h0[c] = h; U1[c] = o.ksn * structure(p, o, sd, dx); anyStrain = Math.max(anyStrain, o.strain);
      const l1 = 5 * dx, l2 = 14 * dx; K1[c] = dexp(0.45 * noise(p[0] / l1, p[1] / l1, p[2] / l1, sd + 60) + 0.35 * noise(p[0] / l2, p[1] / l2, p[2] / l2, sd + 61)); run1[c] = Math.max(o.run, 0.02) * cell;
      kap1[c] = 15000 * mix(1, 0.12, o.arid) * smooth(262, 276, o.T - 0.0065 * h + 6) + 600; lim1[c] = mix(0.72, 1.05, sat(o.crystal + 0.5 * o.arid)) * (1 + 0.2 * noise(p[0] / l2, p[1] / l2, p[2] / l2, sd + 62) + 0.12 * noise(p[0] / l1, p[1] / l1, p[2] / l1, sd + 63));
      fold1[c] = fold(p, o.along, o.strain, sd); beds1[c] = 1 - o.crystal;
    }
    // rivers that enter from the coarser map
    const inflow = new Float64Array(N), load = new Float64Array(N);
    const enter = (x: number, y: number, A: number, Q: number) => { let xi = Math.round(x), yi = Math.round(y); if (xi < 3 || yi < 3 || xi > n - 4 || yi > n - 4) return; let b = -1, z = 1e30; for (let q = -5; q <= 5; q++) for (let p = -5; p <= 5; p++) { const X = xi + p, Y = yi + q; if (X < 2 || Y < 2 || X > n - 3 || Y > n - 3) continue; const v = h0[Y * n + X]!; if (v < z) { z = v; b = Y * n + X; } } if (b >= 0) { inflow[b]! += A; load[b]! += Q; } };
    if (parent) {
      const P = parent, k = P.step / step, X = (c: number) => ((P.u0 + (c % SIDE) * P.step) - u0) / step, Yy = (c: number) => ((P.v0 + ((c / SIDE) | 0) * P.step) - v0) / step, x0 = Math.floor((u0 - P.u0) / P.step) - 1, y0 = Math.floor((v0 - P.v0) / P.step) - 1, w = Math.ceil(n / k) + 3, inside = (c: number) => { const a = X(c), b = Yy(c); return a > 5 && b > 5 && a < n - 6 && b < n - 6; };
      for (let b = Math.max(1, y0); b < Math.min(SIDE - 1, y0 + w); b++) for (let a = Math.max(1, x0); a < Math.min(SIDE - 1, x0 + w); a++) { const c = b * SIDE + a, r = P.rec[c]!; if (r === c || inside(c) || !inside(r)) continue; const d = dir(X(r), Yy(r)), p: V3 = [d[0] * R, d[1] * R, d[2] * R]; enter(X(r) - wob(p, 0) / dx0, Yy(r) - wob(p, 1) / dx0, P.A[c]!, P.A[c]! * P.U[c]!); }
    } else this.globe.feed(f, u0, v0, step, n, enter);
    const col = column(sd), bedOn = smooth(200, 60, dx);
    let W = 0, h = h0, sol: Solver | null = null;
    // coarse to fine inside the map: long rivers settle on the small grids
    const plan: [number, number, number][] = parent ? [[4, 8, 1.5], [2, 6, 1], [1, L >= 12 ? 9 : 7, L >= 12 ? 0.5 : 1]] : [[4, 14, 3], [2, 8, 2], [1, 7, 1.5]];
    let last: Float64Array | null = null;
    for (const [q, it, dt] of plan) {
      const w = n / q, T = w * w, hh = new Float64Array(T), U = new Float32Array(T), K = new Float32Array(T), run = new Float32Array(T), kap = new Float32Array(T), lim = new Float32Array(T), fo = new Float32Array(T), be = new Float32Array(T), fix = new Uint8Array(T), fl = new Float64Array(T), lo = new Float64Array(T);
      for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
        const c = y * w + x; let a = 0, b = 0, e = 0, g = 0, k = 0, l = 0, z = 0, zz = 0; for (let Y2 = 0; Y2 < q; Y2++) for (let X2 = 0; X2 < q; X2++) { const t = (y * q + Y2) * n + x * q + X2; a += h0[t]!; b += U1[t]!; e += K1[t]!; g += run1[t]!; k += kap1[t]!; l += lim1[t]!; z += fold1[t]!; zz += beds1[t]!; fl[c]! += inflow[t]!; lo[c]! += load[t]!; }
        const v = 1 / (q * q); hh[c] = a * v; U[c] = b * v; K[c] = e * v; run[c] = g; kap[c] = k * v; lim[c] = l * v; fo[c] = z * v; be[c] = zz * v;
        const edge = !x || !y || x === w - 1 || y === w - 1; fix[c] = edge || (s.sea && hh[c]! <= 0) ? 1 : 0;
        if (last && !fix[c]) { const d = dir(x * q + q / 2, y * q + q / 2), l = 3 * dx * q; hh[c] = spline(last, W, (x - 0.5) / 2, (y - 0.5) / 2) + 0.1 * dx * q * noise(d[0] * R / l, d[1] * R / l, d[2] * R / l, sd + 70 + q) * Math.min(1, U[c]! / 60); if (s.sea && hh[c]! < 0.3) hh[c] = 0.3; }
        else if (!edge && !fix[c]) { const d = dir(x * q, y * q), l = 4 * dx * q; hh[c]! += 0.25 * dx * q * noise(d[0] * R / l, d[1] * R / l, d[2] * R / l, sd + 71) * Math.min(1, U[c]! / 60); if (s.sea && hh[c]! < 0.3) hh[c] = 0.3; }
      }
      const net = regular(w, w, (a, b) => metric(a, b) * q), bed = bedOn > 0 ? (c: number, z: number) => { const t = be[c]! * bedOn; if (t <= 0) return 1; let y = Math.floor(z - fo[c]!) % CYCLE; if (y < 0) y += CYCLE; const H = col.beds[col.look[y]!]!.hard; return 1 + t * (0.35 / (H * H) - 1); } : undefined;
      sol = new Solver(net, { h: hh, U, K, run, kappa: kap, limit: lim, fix, bed }, sd + q, 0.6); sol.roof = 8200 * s.gscale; if (s.sea) sol.base = 0.1;
      for (let k = 0; k < it; k++) { if (dx * q < 100) sol.creep(dt); sol.route(); sol.gather(fl, lo); sol.erode(dt, q > 1 && k < 4 ? 1 : 0.5); if (k < it - 3) sol.salt = sd + q + 97 * k; }
      if (q === 1) sol.soften(2, 12);
      last = hh; h = hh; W = w;
    }
    const S = sol!, out: Map2 = { level: L, f, i, j, dx, n, step, u0, v0, h: Float32Array.from(h), A: Float32Array.from(S.A), rec: S.rec, U: Float32Array.from(S.Q, (x, c) => x / S.A[c]!), water: new Float32Array(N), soil: new Float32Array(N), ice: new Float32Array(N), seconds: 0 };
    out.seconds = (performance.now() - t0) / 1000; this.log(`map ${L} ${f} ${i} ${j}: ${dx.toFixed(1)} m, ${out.seconds.toFixed(1)} s`); return out;
  }
}
/** Uniform cubic B-spline over cell centres: smooth, no overshoot. */
export function spline(a: Float32Array | Float64Array, n: number, x: number, y: number): number {
  x = clamp(x, 1, n - 2.001); y = clamp(y, 1, n - 2.001); const i = x | 0, j = y | 0, p = x - i, q = y - j, i0 = Math.min(i, n - 3), j0 = Math.min(j, n - 3);
  const w = (t: number, k: number) => k === 0 ? (1 - t) ** 3 / 6 : k === 1 ? (3 * t * t * t - 6 * t * t + 4) / 6 : k === 2 ? (-3 * t * t * t + 3 * t * t + 3 * t + 1) / 6 : t * t * t / 6;
  let s = 0; const a0 = w(p, 0), a1 = w(p, 1), a2 = w(p, 2), a3 = w(p, 3); for (let k = 0; k < 4; k++) { const o = (j0 + k - 1) * n + i0 - 1; s += w(q, k) * (a0 * a[o]! + a1 * a[o + 1]! + a2 * a[o + 2]! + a3 * a[o + 3]!); } return s;
}

/** The whole planet on a cube of six N x N faces with equal angles. */
export class Globe {
  s: Source; N: number; h!: Float32Array; A!: Float32Array; rec!: Int32Array; U!: Float32Array; ksn!: Float32Array; seconds = 0; dirs!: Float32Array;
  constructor(s: Source, N: number, log: (t: string) => void, store: Keep | null = null) {
    this.s = s; this.N = N; const make = () => { this.build(log); return [this.h, this.A, Float32Array.from(this.rec), this.U, this.ksn, this.dirs]; }, a = store ? store.once('globe' + N, make) : make();
    this.h = a[0]!; this.A = a[1]!; this.rec = Int32Array.from(a[2]!); this.U = a[3]!; this.ksn = a[4]!; this.dirs = a[5]!;
  }
  private build(log: (t: string) => void): void {
    const { s, N } = this, t0 = performance.now(), n = 6 * N * N, R = s.R;
    this.dirs = new Float32Array(n * 3); for (let c = 0; c < n; c++) { const d = this.dir(c); this.dirs.set(d, c * 3); }
    const D = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]], table = new Int32Array(n * 8), dist = new Float32Array(n * 8);
    for (let c = 0; c < n; c++) { const x = c % N, y = ((c / N) | 0) % N, f = (c / (N * N)) | 0; for (let k = 0; k < 8; k++) { const X = x + D[k]![0]!, Y = y + D[k]![1]!; let q: number; if (X >= 0 && Y >= 0 && X < N && Y < N) q = f * N * N + Y * N + X; else { q = this.cell(this.chart(f, X, Y)); if (q === c) q = -1; } table[c * 8 + k] = q; dist[c * 8 + k] = q < 0 ? 1 : Math.max(1, R * Math.hypot(this.dirs[c * 3]! - this.dirs[q * 3]!, this.dirs[c * 3 + 1]! - this.dirs[q * 3 + 1]!, this.dirs[c * 3 + 2]! - this.dirs[q * 3 + 2]!)); } }
    const net: Net = { n, off: new Int32Array(8), table, dist: new Float32Array(8), distAt: dist, W: N };
    const h = new Float64Array(n), U = new Float32Array(n), K = new Float32Array(n).fill(1), run = new Float32Array(n), limit = new Float32Array(n).fill(0.6), fix = new Uint8Array(n), o = BLANK(), base = new Float32Array(n);
    let sea = 0; for (let c = 0; c < n; c++) {
      const d: V3 = [this.dirs[c * 3]!, this.dirs[c * 3 + 1]!, this.dirs[c * 3 + 2]!]; s.at(d, o); const p: V3 = [d[0] * R, d[1] * R, d[2] * R], area = dist[c * 8]! * dist[c * 8 + 2]!;
      base[c] = o.base; h[c] = o.base + 60 * noise(p[0] / 9e4, p[1] / 9e4, p[2] / 9e4, s.seed + 80); U[c] = o.ksn * structure(p, o, s.seed, Math.sqrt(area)); run[c] = Math.max(o.run, 0.02) * area; if (s.sea && o.base <= 0) { fix[c] = 1; h[c] = Math.min(o.base, -1); sea++; } else if (s.sea && h[c]! < 1) h[c] = 1;
    }
    if (!sea) { let b = 0; for (let c = 1; c < n; c++) if (h[c]! < h[b]!) b = c; fix[b] = 1; }        // a dry world drains to its lowest basin
    const S = new Solver(net, { h, U, K, run, kappa: null, limit, fix }, s.seed, 0.4); S.roof = 8200 * s.gscale; if (s.sea) S.base = 0.1;
    for (let k = 0; k < 22; k++) { S.route(); S.gather(null, null); S.erode(k < 12 ? 5 : 2, k < 6 ? 1 : 0.5); }
    this.h = Float32Array.from(h); this.A = Float32Array.from(S.A); this.rec = S.rec; this.U = Float32Array.from(S.Q, (x, c) => x / S.A[c]!); this.ksn = U; this.seconds = (performance.now() - t0) / 1000; log(`globe 6 x ${N}^2: ${this.seconds.toFixed(1)} s`);
  }
  chart(f: number, x: number, y: number): V3 { const u = Math.tan(((x + 0.5) / this.N * 2 - 1) * Math.PI / 4), v = Math.tan(((y + 0.5) / this.N * 2 - 1) * Math.PI / 4), w = f & 1 ? -1 : 1; return unit(f < 2 ? [w, u, v] : f < 4 ? [v, w, u] : [u, v, w]); }
  dir(c: number): V3 { const N = this.N; return this.chart((c / (N * N)) | 0, c % N, ((c / N) | 0) % N); }
  gx = 0; gy = 0;
  private place(d: V3): number { const f = sector(d), w = Math.max(Math.abs(d[0]), Math.abs(d[1]), Math.abs(d[2])); this.gx = (Math.atan(su / w) * 4 / Math.PI + 1) / 2 * this.N - 0.5; this.gy = (Math.atan(sv / w) * 4 / Math.PI + 1) / 2 * this.N - 0.5; return f; }
  cell(d: V3): number { const f = this.place(d), N = this.N; return f * N * N + clamp(Math.round(this.gy), 0, N - 1) * N + clamp(Math.round(this.gx), 0, N - 1); }
  /** Smooth height. Cells past a face edge are fetched from the next face. */
  height(d: V3, a: Float32Array = this.h): number {
    const f = this.place(d), N = this.N, x = this.gx, y = this.gy, i = Math.floor(x), j = Math.floor(y), p = x - i, q = y - j, w = (t: number) => [(1 - t) ** 3 / 6, (3 * t * t * t - 6 * t * t + 4) / 6, (-3 * t * t * t + 3 * t * t + 3 * t + 1) / 6, t * t * t / 6], wx = w(p), wy = w(q); let s = 0;
    for (let b = 0; b < 4; b++) for (let c = 0; c < 4; c++) { const X = i + c - 1, Y = j + b - 1, k = X >= 0 && Y >= 0 && X < N && Y < N ? f * N * N + Y * N + X : this.cell(this.chart(f, X, Y)); s += wx[c]! * wy[b]! * a[k]!; } return s;
  }
  feed(f: number, u0: number, v0: number, step: number, n: number, enter: (x: number, y: number, A: number, Q: number) => void): void {
    const X = (c: number): [number, number] | null => { const d: V3 = [this.dirs[c * 3]!, this.dirs[c * 3 + 1]!, this.dirs[c * 3 + 2]!], w = f < 2 ? d[0] : f < 4 ? d[1] : d[2]; if ((f & 1 ? -w : w) < 0.2) return null; const u = f < 2 ? d[1] : f < 4 ? d[2] : d[0], v = f < 2 ? d[2] : f < 4 ? d[0] : d[1]; return [(u - u0) / step, (v - v0) / step]; }, inside = (q: [number, number] | null) => !!q && q[0] > 5 && q[1] > 5 && q[0] < n - 6 && q[1] < n - 6;
    for (let c = 0; c < this.rec.length; c++) { const r = this.rec[c]!; if (r === c || this.h[c]! <= 0 && this.s.sea) continue; const q = X(r); if (!inside(q) || inside(X(c))) continue; enter(q![0], q![1], this.A[c]!, this.A[c]! * this.U[c]!); }
  }
}
void prepare; void M; void dot; void hash4;
