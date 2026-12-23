// Rays over the nested tiles. Broad shape and relief come from the tiles; the material is asked again at every hit, at the pixel's own size, so nothing is ever a stretched or blurred picture.
import { COST, bit, hash, mix, n2, n3, sat, smooth } from './lib.ts';
import { type RGB, type Sky, type SkyKind, type Water, skyAt, waterTable, wx } from './light.ts';
import { type Out, Place, QR, type Shape, type Tiles, blank, levelOf, read, readQ, reset } from './tiles.ts';
import { type Bricks, leap } from '../rock-look/bricks.ts';
import { type Face, facet, ggxV, glossE, look, matteAll, reflect, returns, rougher, schlick, widen, T as TAB } from '../rock-look/law.ts';
import { type CellStore, RAYS, REC, SIDE, arriving, claim, halfDir, mapDir, levelFor, lightFrom, nameOf, near, GRAIN, setWidth } from '../rock-look/cells.ts';
export interface Cam { x: number; y: number; /** height above the ground, m */ up: number; /** degrees, 0 looks along +x, 90 along +y */ yaw: number; pitch: number; fov: number }
export interface Land extends Shape {
  R?: number; sky: SkyKind; sun: [number, number]; cam: Cam; c0?: number; K?: number; exposure?: number;
  /** Overhanging bodies and holes: given the clearance g of the open ground, the clearance with them. Within `tall` m above the ground. */ solid?(x: number, y: number, z: number, g: number, fp: number): number; tall?: number;
  water?: Water & { /** set when all the water stands at one height */ flat?: number; level(x: number, y: number): number; wave?: number; /** m */ wind?: [number, number] };
  steam?: Steam;
  W?: number; H?: number; /** camera of a clip, t 0..1 */ path?(t: number): Cam;
  /** Extra light in a direction: planets in the sky. */ backdrop?(x: number, y: number, z: number, o: Float64Array): void; own?(q: Place, o: Float64Array): void;
}
/** A cloud in a box. dens gives 1/m; it is asked once for each cell of a grid, with the sun's way through it, and the finest rolls are added along the ray. */
export interface Steam { dens(x: number, y: number, z: number, fp: number): number; /** middle and half width, m */ x: number; y: number; half: number; z0: number; top: number; far: number; near?: number; steps?: number; fine?: number; wind?: [number, number]; n?: number }
export interface Fog { n: number; m: number; d: Float32Array; s: Float32Array }
export const fogGrid = (s: Steam): Fog => { const n = s.n ?? 128, m = Math.max(16, Math.round(n * (s.top - s.z0) / (2 * s.half) / 8) * 8), f = () => new Float32Array(new SharedArrayBuffer(4 * n * n * m)); return { n, m, d: f(), s: f() }; };
export function fogSlab(s: Steam, F: Fog, k: number): void { const { n, m } = F, c = 2 * s.half / n, h = (s.top - s.z0) / m; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const e = Math.min(i, j, n - 1 - i, n - 1 - j) / (0.1 * n); F.d[(k * n + j) * n + i] = s.dens(s.x - s.half + (i + 0.5) * c, s.y - s.half + (j + 0.5) * c, s.z0 + (k + 0.5) * h, c) * smooth(0, 1, e); } }
export function fogAt(s: Steam, F: Fog, A: Float32Array, x: number, y: number, z: number): number { const { n, m } = F, u = (x - s.x + s.half) / (2 * s.half) * n - 0.5, v = (y - s.y + s.half) / (2 * s.half) * n - 0.5; let w = (z - s.z0) / (s.top - s.z0) * m - 0.5; if (u < 0 || v < 0 || u >= n - 1 || v >= n - 1 || w >= m - 1 || w < -1.5) return A === F.s ? 1 : 0; if (w < 0) w = 0; const i = u | 0, j = v | 0, k = w | 0, a = u - i, b = v - j, g = w - k, o = (k * n + j) * n + i, p = n * n, q = (A[o]! * (1 - a) + A[o + 1]! * a) * (1 - b) + (A[o + n]! * (1 - a) + A[o + n + 1]! * a) * b, r = (A[o + p]! * (1 - a) + A[o + p + 1]! * a) * (1 - b) + (A[o + p + n]! * (1 - a) + A[o + p + n + 1]! * a) * b; return q + (r - q) * g; }
export function fogSun(s: Steam, F: Fog, k: number, D: readonly number[]): void { const { n, m } = F, c = 2 * s.half / n, h = (s.top - s.z0) / m; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = s.x - s.half + (i + 0.5) * c, y = s.y - s.half + (j + 0.5) * c, z = s.z0 + (k + 0.5) * h, L = Math.min((s.top - z) / Math.max(D[2]!, 0.05), 2 * s.half), e = L / 20; let q = 0; for (let t = 0.5 * e; t < L; t += e) q += fogAt(s, F, F.d, x + D[0]! * t, y + D[1]! * t, z + D[2]! * t); F.s[(k * n + j) * n + i] = Math.exp(-q * e); } }
export const BIG = 1e12;
export class Renderer {
  L: Land; T: Tiles; S: Sky; px: number; inv: number; Q: Place; s: Out = blank(); t: Out = blank(); C: CellStore | undefined; /** stored distances, for lands with bodies */ V: Bricks | undefined; private clear = (x: number, y: number, z: number, fp: number): number => { const k = levelOf(this.T, x, y); return k < this.T.K ? this.gap(k, x, y, z, fp) : 1; }; frame = 0; /** times no cell was found */ miss = 0; /** samples that were not numbers, and the first of them */ bad = 0; fault = ''; eye: number[]; f: number[]; r: number[]; u: number[]; W: number; H: number; wt?: { T: Float64Array; S: Float64Array }; far: number; tall: number; rnd = 0; seq = 0; F: Fog | undefined;
  constructor(L: Land, T: Tiles, S: Sky, W: number, H: number, F?: Fog, C?: CellStore, V?: Bricks) {
    this.C = C; this.V = L.solid ? V : undefined; setWidth(W);
    this.F = F; this.L = L; this.T = T; this.S = S; this.W = W; this.H = H; const c = L.cam, y = c.yaw * Math.PI / 180, p = c.pitch * Math.PI / 180, tan = Math.tan(c.fov * Math.PI / 360); this.px = 2 * tan / W; this.inv = 1 / (2 * (L.R ?? 6371e3)); this.Q = new Place(T);
    this.f = [Math.cos(p) * Math.cos(y), Math.cos(p) * Math.sin(y), Math.sin(p)]; this.r = [Math.sin(y), -Math.cos(y), 0]; this.u = [-Math.sin(p) * Math.cos(y), -Math.sin(p) * Math.sin(y), Math.cos(p)]; this.eye = [c.x, c.y, read(T, T.H, levelOf(T, c.x, c.y), c.x, c.y) + c.up];
    if (L.water) { this.wt = waterTable(L.water); this.eye[2] = Math.max(this.eye[2]!, L.water.level(c.x, c.y) + c.up); } this.far = T.c0 * 2 ** (T.K - 1) * T.n; this.tall = L.tall ?? 0;
  }
  /** Start the numbers of one sample. */
  seed(a: number, b: number, c: number): void { this.rnd = hash(a, b, c); this.seq = 0; }
  /** 0..1, each draw independent of the last: a step by a constant would put every pair of draws, so every direction, on one curve. */
  rand(): number { return (hash(this.rnd, ++this.seq, 77) >>> 0) / 4294967296; }
  gap(k: number, x: number, y: number, z: number, fp: number): number { const g = z - read(this.T, this.T.H, k, x, y); return this.L.solid && (g < this.tall || this.L.roof) ? this.L.solid(x, y, z, g, fp) : g; }
  /** Distance to the ground, or -1. cone: how wide the ray grows per metre; a wide ray takes bodies by their outline. least: it never looks finer than this, m. */
  march(o: number[], dx: number, dy: number, dz: number, t0: number, tmax: number, dry = true, cone = this.px, least = 0): number {
    const T = this.T, WL = dry ? undefined : T.W, bodies = !!this.L.solid, stop = least ? 0.12 : 0.1; this.hitW = false; const n = T.n, tall = this.tall, inv = this.inv; let t = t0, tp = t0, k = 0, gp = -1; COST.rays++;
    for (let i = 0; i < 1500; i++) {
      COST.steps++; const x = o[0]! + dx * t, y = o[1]! + dy * t, z = o[2]! + dz * t + t * t * inv; k = levelOf(T, x, y, 0); if (k >= T.K || t > tmax) return -1; const c = T.c[k]!, U = (x - T.cx[k]!) / c + n / 2, V = (y - T.cy[k]!) / c + n / 2; let b = 64, i0 = U / 64 | 0, j0 = V / 64 | 0, m = T.M64[k]![j0 * (n >> 6) + i0]! + tall;
      if (z <= m) { b = 8; i0 = U / 8 | 0; j0 = V / 8 | 0; m = T.M8[k]![j0 * (n >> 3) + i0]! + tall; }
      if (z > m) { const ex = dx > 1e-9 ? ((i0 + 1) * b - U) * c / dx : dx < -1e-9 ? (i0 * b - U) * c / dx : 1e9, ey = dy > 1e-9 ? ((j0 + 1) * b - V) * c / dy : dy < -1e-9 ? (j0 * b - V) * c / dy : 1e9, sl = dz + 2 * t * inv, ez = sl < -1e-9 ? (z - m) / -sl : 1e9; tp = t; t += Math.max(Math.min(ex, ey, ez), 0) + 0.02 * c + t * 1e-7; continue; }
      const fp = Math.max(cone * t, least); if (this.V && !WL) { const s = leap(this.V, x, y, z, fp, this.clear); if (s > 0) { tp = t; gp = -1; t += s; continue; } } const g = this.gap(k, x, y, z, fp); if (WL) { const l = WL[k]![Math.round(V) * n + Math.round(U)]!; if (l > -1e8 && z < l && g > z - l) { const s = -(dz + 2 * t * inv); if (s > 1e-6 && (l - z) / s <= t - tp + 0.02 * c) { this.hitW = true; return Math.max(tp, t - (l - z) / s); } } }
      if (bodies && i && g >= 0 && g < stop * fp && g < gp) return t;                        // well inside the width of the ray, and closing
      if (g < 0) { if (tp === t) return t; let lo = tp, hi = t, gl = gp > 0 ? gp : -g, gh = g; for (let q = 0; q < 7 && hi - lo > 0.05 * fp; q++) { const f = Math.min(0.9, Math.max(0.1, gl / (gl - gh))), w = q < 5 ? lo + (hi - lo) * f : (lo + hi) / 2, X = o[0]! + dx * w, Y = o[1]! + dy * w, v = this.gap(k, X, Y, o[2]! + dz * w + w * w * inv, fp); if (v < 0) { hi = w; gh = v; gl *= 0.6; } else { lo = w; gl = v; gh *= 0.6; if (v < 0.08 * fp) return w; } } return hi; }
      gp = g; tp = t; t += bodies ? Math.max(g, (least ? 1 : 0.6) * fp, tall ? 0.55 * c : 0) : Math.min(Math.max(0.5 * g, 0.55 * c), 5 * c);
    } return t;
  }
  private D = new Float64Array(3); /** did the last ray end on water */ private hitW = false;
  /** Distance to ground or water, whichever comes first, or -1. hitW says which. */
  reach(o: number[], dx: number, dy: number, dz: number, tb = 0): number {
    const w = this.L.water; let t = this.march(o, dx, dy, dz, tb, this.far, false), wet = this.hitW;
    if (w && w.flat !== undefined && dz < 0.02) { // first crossing of a level water face
      const lim = t < 0 ? 1e5 : t + 1e-3, h = o[2]! - w.flat; let q = -h / dz; for (let i = 0; i < 3; i++) q = (h + q * q * this.inv) / -dz;
      if (h > 0 && dz < 0 && q > tb && q < lim) { const x = o[0]! + dx * q, y = o[1]! + dy * q, l = w.level(x, y), k = levelOf(this.T, x, y); if (l > -1e8 && !(k < this.T.K && read(this.T, this.T.H, k, x, y) > l - 1e-4) && !(this.L.solid && k < this.T.K && this.gap(k, x, y, l, this.px * q) < 0)) { t = q; wet = true; } }
    } this.hitW = wet; return t;
  }
  /** Light coming back along a ray. keep: where soft matte light is put aside. */
  trace(o: number[], dx: number, dy: number, dz: number, out: Float64Array, depth: number, tb = 0, disc = true, keep?: Keep): number {
    const t = this.reach(o, dx, dy, dz, tb), wet = this.hitW; if (keep) keep.a.fill(0); if (t < 0) { this.air(dx, dy, dz, out, disc); if (dz < 0 && depth) out[0] = out[1] = out[2] = 0; return BIG; }
    const p = [o[0]! + dx * t, o[1]! + dy * t, o[2]! + dz * t + t * t * this.inv], fp = Math.max(this.px * t * (depth ? 3 : 1), 1e-6); if (wet) this.pool(p, dx, dy, dz, fp, t, out, depth); else this.ground(p, dx, dy, dz, fp, t, out, depth, keep);
    // haze: light of the low sky in this direction comes in as the ground's goes out
    const b = this.S.beta; if (b[1]! > 0 && t > 50) { const Hh = this.S.hazeH, zz = dz * t / Hh, path = t * Math.exp(-Math.max(0, o[2]! - this.eye[2]! + this.L.cam.up) / Hh) * (Math.abs(zz) > 1e-4 ? (1 - Math.exp(-zz)) / zz : 1); skyAt(this.S, dx, dy, Math.max(dz, 0.03), this.D); for (let i = 0; i < 3; i++) { const T = Math.exp(-b[i]! * path); out[i] = out[i]! * T + this.D[i]! * (1 - T); if (keep) keep.a[i]! *= T; } }
    return t;
  }
  air(dx: number, dy: number, dz: number, out: Float64Array, disc = true): void { const S = this.S; skyAt(S, dx, dy, Math.max(dz, 0), out); if (S.stars) { const s = 420, a = Math.atan2(dy, dx) * s * 0.9, b = Math.asin(dz) * s, h = hash(Math.floor(a), Math.floor(b), 77), m = bit(h, 0); if (m > 0.985) { const u = a - Math.floor(a) - 0.5, v = b - Math.floor(b) - 0.5, e = 0.06 * ((m - 0.985) / 0.015) ** 6 * Math.exp(-(u * u + v * v) * 26), c = bit(h, 10); out[0]! += e * (1.1 - 0.3 * c); out[1]! += e; out[2]! += e * (0.8 + 0.5 * c); } }
    this.L.backdrop?.(dx, dy, dz, out); if (disc) for (const s of S.suns) if (dx * s.dir[0]! + dy * s.dir[1]! + dz * s.dir[2]! > Math.cos(s.size)) for (let i = 0; i < 3; i++) out[i]! += s.light[i]! / (Math.PI * s.size * s.size); }
  /** Share of a sun seen from p. Two opposite points of its disc are asked; only where they disagree, in half-shadow, six more. */
  seen(p: readonly number[], s: Sky['suns'][number], t0: number): number { const a = this.rand(), r = Math.sqrt(this.rand()), u = this.sunny(p, s, t0, this.px, 0, a, r), v = this.sunny(p, s, t0, this.px, 0, a + 0.5, r); if ((u > 0) === (v > 0)) return 0.5 * (u + v); let n = u + v; for (let k = 0; k < 6; k++) n += this.sunny(p, s, t0, this.px, 0, a + 0.25 + k * 0.381966, Math.sqrt((k + this.rand()) / 6)); return n / 8; }
  /** Share of a sun seen from p: one ray to a point on its disc. */
  sunny(p: readonly number[], s: Sky['suns'][number], t0: number, cone = this.px, least = 0, turn = this.rand(), out = Math.sqrt(this.rand())): number {
    const D = s.dir, a = 6.2831853 * turn, r = s.size * out, l = Math.hypot(D[0]!, D[1]!) || 1, ux = -D[1]! / l, uy = D[0]! / l, u = r * Math.cos(a), v = r * Math.sin(a);
    const dx = D[0]! + ux * u - D[2]! * D[0]! / l * v, dy = D[1]! + uy * u - D[2]! * D[1]! / l * v, dz = D[2]! + l * v; if (dz <= 0.001) return 0;
    let q = this.march(p as number[], dx, dy, dz, t0, this.far, true, cone, least) < 0 ? 1 : 0; if (q && this.L.steam) q = fogAt(this.L.steam, this.F!, this.F!.s, p[0]!, p[1]!, p[2]!); return q;
  }
  /** Ask the ground what it is at p: facings, colour, roughness, and a point just outside from which rays may start. `plain`: broad facts only, for light that has bounced. */
  face(p: readonly number[], dx: number, dy: number, dz: number, fp: number, t: number, F: Point, plain: boolean, depth: number): void {
    const L = this.L, T = this.T, Q = this.Q, s = this.s, o = this.t, k = Math.min(levelOf(T, p[0]!, p[1]!), T.K - 1), c = T.c[k]!, e = Math.max(0.7 * fp, 2e-5); let nx: number, ny: number, nz: number, body = false;
    if (L.solid) { const g = p[2]! - read(T, T.H, k, p[0]!, p[1]!); body = g > 0.6 * c + 2 * fp || L.solid(p[0]!, p[1]!, p[2]!, g, fp) < g - 1e-4 || g < -0.6 * c - 2 * fp; }
    if (body) {
      const S = (x: number, y: number, z: number) => L.solid!(x, y, z, z - read(T, T.H, k, x, y), fp), E = Math.max(e, 0.004 * Math.min(1, t)), g0 = S(p[0]!, p[1]!, p[2]!);
      nx = S(p[0]! + E, p[1]!, p[2]!) - g0; ny = S(p[0]!, p[1]! + E, p[2]!) - g0; nz = S(p[0]!, p[1]!, p[2]! + E) - g0; const l = Math.hypot(nx, ny, nz); if (l > 0) { nx /= l; ny /= l; nz /= l; } else { nx = -dx; ny = -dy; nz = -dz; }   // no slope at all: a place held off by a safe distance; it faces the ray
      F.g[0] = nx; F.g[1] = ny; F.g[2] = nz;
      Q.set(p[0]!, p[1]!, fp, k); Q.solid = true; Q.x = p[0]!; Q.y = p[1]!; Q.z = Q.at = p[2]!; Q.up = nz; Q.gx = -nx / Math.max(nz, 0.05); Q.gy = -ny / Math.max(nz, 0.05); Q.slope = Math.min(12, Math.hypot(nx, ny) / Math.max(nz, 0.05)); Q.k = Math.sqrt(1 + Q.slope ** 2); Q.nx = nx; Q.ny = ny; Q.nz = nz;
      COST.matter++; L.matter(Q, reset(s)); if (!plain) { const h0 = s.h, d = (a: number, b: number, z: number) => { Q.x = p[0]! + a; Q.y = p[1]! + b; Q.z = Q.at = p[2]! + z; COST.matter++; L.matter(Q, reset(o)); return (o.h - h0) / e; }, hx = d(e, 0, 0), hy = d(0, e, 0), hz = d(0, 0, e), q = hx * nx + hy * ny + hz * nz; nx -= hx - q * nx; ny -= hy - q * ny; nz -= hz - q * nz; }
    } else {
      Q.set(p[0]!, p[1]!, fp, k); const steep = Q.slope > 1; let X = p[0]!, Y = p[1]!, Z = p[2]!; F.g[0] = -Q.gx / Q.k; F.g[1] = -Q.gy / Q.k; F.g[2] = 1 / Q.k; Q.nx = F.g[0]!; Q.ny = F.g[1]!; Q.nz = F.g[2]!;
      if (steep && !depth && !plain) { // walls: walk the last stretch against the material itself, asked in space
        const G = (w: number) => { X = p[0]! + dx * w; Y = p[1]! + dy * w; Z = p[2]! + dz * w; readQ(T, T.B, k, X, Y); Q.x = X; Q.y = Y; Q.z = Q.at = Z; COST.matter++; L.matter(Q, reset(s)); return (Z - QR.h) / Q.k - s.h; }; const r = Math.min(2.5 * c * Q.k, 0.04 * t); let w = -r, g = 0; for (let i = 0; i < 9; i++) { g = G(w); if (g < 0.4 * fp) break; w += Math.min(0.8 * g, r); if (w > r) { w = 0; break; } } X = p[0]! + dx * w; Y = p[1]! + dy * w; Z = p[2]! + dz * w; }
      const z = steep ? Z : Q.z; readQ(T, T.H, k, X, Y); Q.cut = Math.hypot(QR.x, QR.y); Q.at = Z; Q.x = X; Q.y = Y; Q.z = z; COST.matter++; L.matter(Q, reset(s)); const h0 = s.h, d = (a: number, b: number, u: number) => { Q.x = X + a; Q.y = Y + b; Q.z = z + u; COST.matter++; L.matter(Q, reset(o)); return (o.h - h0) / e; };
      if (plain) { nx = -QR.x; ny = -QR.y; nz = 1; }
      else if (steep) { const l = Q.k, mx = -Q.gx / l, my = -Q.gy / l, mz = 1 / l, hx = d(e, 0, 0), hy = d(0, e, 0), hz = d(0, 0, e), q = hx * mx + hy * my + hz * mz; nx = mx - hx + q * mx; ny = my - hy + q * my; nz = mz - hz + q * mz; }
      else { const hx = d(e, 0, Q.gx * e), hy = d(0, e, Q.gy * e); nx = -Q.gx - hx * Q.k; ny = -Q.gy - hy * Q.k; nz = 1; }
    }
    { const l = 1 / Math.hypot(nx, ny, nz); nx *= l; ny *= l; nz *= l; const v = nx * dx + ny * dy + nz * dz; if (v > -0.02) { nx -= (v + 0.02) * dx; ny -= (v + 0.02) * dy; nz -= (v + 0.02) * dz; const q = 1 / Math.hypot(nx, ny, nz); nx *= q; ny *= q; nz *= q; } }
    F.n[0] = nx; F.n[1] = ny; F.n[2] = nz; const lift = Math.max((body ? 0.2 : 0.8) * c, 0.7 * fp); let lx = nx, ly = ny; if (!body) { readQ(T, T.H, k, p[0]!, p[1]!); const l = 1.3 / Math.sqrt(1 + QR.x * QR.x + QR.y * QR.y); lx = -QR.x * l; ly = -QR.y * l; } else { lx = F.g[0]!; ly = F.g[1]!; }
    F.p[0] = p[0]! + lx * lift; F.p[1] = p[1]! + ly * lift; F.p[2] = body ? p[2]! + F.g[2]! * lift : Math.max(p[2]!, read(T, T.H, k, F.p[0]!, F.p[1]!)) + Math.max(nz, 0.3) * lift * 0.6; F.lift = lift;
    // the record as the law wants it: lost relief widens the gloss and roughens the matte part; pores close when wet
    const w = s.wet, wetter = (v: number) => mix(v, v / (1.777 * (1 - v) + v), w); if (LOOK.grey) { F.rho[0] = F.rho[1] = F.rho[2] = GREY; } else { F.rho[0] = wetter(s.r) * (1 - s.metal); F.rho[1] = wetter(s.g) * (1 - s.metal); F.rho[2] = wetter(s.b) * (1 - s.metal); }
    F.f0[0] = mix(s.f0, s.r, s.metal); F.f0[1] = mix(s.f0, s.g, s.metal); F.f0[2] = mix(s.f0, s.b, s.metal); F.a = Math.max(0.02, widen(s.a, s.lost)); F.r = rougher(sat(s.a), s.lost); F.wet = w; for (let i = 0; i < 3; i++) F.glow[i] = s.day > 0 ? (this.S.amb[i]! + 0.5 * this.S.sun[i]! * this.S.sunDir[2]) / Math.PI * 0.5 * Math.exp(-(CLEAR[i]! + 0.15) * s.day) : 0; F.soft = s.soft; F.open = s.open; F.lost = s.lost;
  }
  // ---- soft light
  /** Light sent out by the ground at p, per sr, from the cache; false when no cell is near. */
  sent(p: readonly number[], n: readonly number[], fp: number, out: Float64Array): boolean { const C = this.C!, i = near(C, p[0]!, p[1]!, p[2]!, n[0]!, n[1]!, n[2]!, levelFor(fp, this.rand() - 0.5)); if (i < 0) { out[0] = out[1] = out[2] = 0; this.miss++; return false; } out[0] = C.out[i * 3]!; out[1] = C.out[i * 3 + 1]!; out[2] = C.out[i * 3 + 2]!; return true; }
  /** The cell to ask for far light, picked with a little scatter so that borders between cells melt. */
  cellFor(F: Point, fp: number): number { for (let q = 0; q < 3; q++) { const i = this.tryCell(F, fp); if (i >= 0) return i; } const g = F.g; return near(this.C!, F.p[0]!, F.p[1]!, F.p[2]!, g[0]!, g[1]!, g[2]!, levelFor(fp), true); }
  private tryCell(F: Point, fp: number, spread = 1): number { const j = this.rand() - 0.5, l = levelFor(fp, j), s = 2 ** l, u = (this.rand() - 0.5) * s * spread, v = (this.rand() - 0.5) * s * spread, w = (this.rand() - 0.5) * s * spread, g = F.g, q = u * g[0]! + v * g[1]! + w * g[2]!; return near(this.C!, F.p[0]! + u - q * g[0]!, F.p[1]! + v - q * g[1]!, F.p[2]! + w - q * g[2]!, g[0]!, g[1]!, g[2]!, l, true); }
  /** Soft light from direction d at a point: a short ray for what is near, the cell's own light by direction for what is further. all: give the light from every direction on the pixel's own facing instead; the one short ray then only corrects that sum for what stands near, so it stays quiet where nothing does. */
  soft(F: Point, cell: number, d: Float64Array, fp: number, out: Float64Array, all = false): void {
    if (all && cell >= 0) { arriving(this.C!, cell, F.n, out); { const e = this.H3; let n = 1; for (let k = 0; k < 3; k++) { const c = this.tryCell(F, fp, 2.2); if (c < 0) continue; arriving(this.C!, c, F.n, e); n++; for (let i = 0; i < 3; i++) out[i]! += e[i]!; } for (let i = 0; i < 3; i++) out[i]! /= n; } this.G3[0] = out[0]!; this.G3[1] = out[1]!; this.G3[2] = out[2]!; }
    const s = 2 ** levelFor(fp), t = this.march(F.p as unknown as number[], d[0]!, d[1]!, d[2]!, 0.4 * F.lift, s); 
    if (t >= 0 && t < s) { const q = [F.p[0]! + d[0]! * t, F.p[1]! + d[1]! * t, F.p[2]! + d[2]! * t], n = this.broad(q, fp); if (n[0]! * d[0]! + n[1]! * d[1]! + n[2]! * d[2]! < 0.2 && this.sent(q, n, fp, out)) { if (all && cell >= 0) { lightFrom(this.C!, cell, d[0]!, d[1]!, d[2]!, this.H3); for (let i = 0; i < 3; i++) out[i] = this.G3[i]! + out[i]! - this.H3[i]!; } return; } if (all && cell >= 0) { for (let i = 0; i < 3; i++) out[i] = this.G3[i]!; return; } } if (all && cell >= 0) return;
    if (cell >= 0) lightFrom(this.C!, cell, d[0]!, d[1]!, d[2]!, out); else { this.miss++; const u = (0.5 + 0.5 * F.n[2]!) / Math.PI; for (let i = 0; i < 3; i++) out[i] = this.S.amb[i]! * u; }   // only for places no first look found, such as the bed under water: the open sky above them
  }
  private B = new Float64Array(3); private G3 = new Float64Array(3); private H3 = new Float64Array(3);
  /** Broad facing of the ground at a point. */
  broad(p: readonly number[], fp: number): Float64Array {
    const L = this.L, T = this.T, k = Math.min(levelOf(T, p[0]!, p[1]!), T.K - 1), c = T.c[k]!, o = this.B; if (L.solid) { const g = p[2]! - read(T, T.H, k, p[0]!, p[1]!); if (g > 0.6 * c + 2 * fp || L.solid(p[0]!, p[1]!, p[2]!, g, fp) < g - 1e-4 || g < -0.6 * c - 2 * fp) { const e = Math.max(fp, 0.004), S = (x: number, y: number, z: number) => L.solid!(x, y, z, z - read(T, T.H, k, x, y), fp), h = S(p[0]!, p[1]!, p[2]!); o[0] = S(p[0]! + e, p[1]!, p[2]!) - h; o[1] = S(p[0]!, p[1]! + e, p[2]!) - h; o[2] = S(p[0]!, p[1]!, p[2]! + e) - h; const l = 1 / (Math.hypot(o[0]!, o[1]!, o[2]!) || 1); o[0]! *= l; o[1]! *= l; o[2]! *= l; return o; } }
    readQ(T, T.B, k, p[0]!, p[1]!); const l = 1 / Math.sqrt(1 + QR.x * QR.x + QR.y * QR.y); o[0] = -QR.x * l; o[1] = -QR.y * l; o[2] = l; return o;
  }
  // ---- filling the cache. Every worker calls these with its own share of the work; draw.ts puts a barrier between them.
  private F1 = point();
  /** Write a candidate: where, facing, colour and the sunlight there. */
  private record(p: readonly number[], d: readonly number[], fp: number, t: number, R: Float32Array, o: number, wide = fp): void {
    const F = this.F1, u = this.U, whole = this.H3; /* pores hold back soft light, never the sun */ this.face(p, d[0]!, d[1]!, d[2]!, fp, t, F, true, 1); R[o] = F.p[0]!; R[o + 1] = F.p[1]!; R[o + 2] = F.p[2]!; for (let i = 0; i < 3; i++) { R[o + 3 + i] = F.g[i]!; const v = whole[i] = returns(F.rho[i]!, F.r, F.f0[i]!, F.a); R[o + 6 + i] = v * F.open / (1 - v * (1 - F.open)); u[i] = 0; }
    for (const s of this.S.suns) { const m = F.n[0]! * s.dir[0]! + F.n[1]! * s.dir[1]! + F.n[2]! * s.dir[2]!; if (m > 0 && this.sunny(F.p as unknown as number[], s, 0.4 * F.lift, 3 * this.px, fp)) for (let i = 0; i < 3; i++) u[i]! += m * s.light[i]!; } for (let i = 0; i < 3; i++) R[o + 9 + i] = u[i]! * whole[i]! / Math.max(R[o + 6 + i]!, 1e-4) + (F.glow[i]! > 0 ? F.glow[i]! * Math.PI / Math.max(R[o + 6 + i]!, 0.02) : 0); R[o + 12] = wide;
  }
  private U = new Float64Array(3);
  /** Candidates of picture row j of a thin first look: the ground seen, and the ground mirrored in water. */
  first(j: number, step: number, R: Float32Array): void {
    const w = Math.ceil(this.W / step), d = new Float64Array(3); for (let i = 0; i < w; i++) for (let q = 0, o = this.eye, dx = 0, dy = 0, dz = 0, t0 = 0; q < 2; q++) {
      const id = (j * w + i) * 2 + q, at = id * REC; R[at + 12] = 0; this.seed(id, 5, 17); if (q === 0) { this.ray((i + 0.5) * step, (j + 0.5) * step, d); dx = d[0]!; dy = d[1]!; dz = d[2]!; }
      const t = this.reach(o, dx, dy, dz, t0); if (t < 0) break; const p = [o[0]! + dx * t, o[1]! + dy * t, o[2]! + dz * t + t * t * this.inv], fp = Math.max(this.px * (t + t0), 1e-6); if (!this.hitW) { this.record(p, [dx, dy, dz], fp, t, R, at); const F = this.F1; if (q || F.a > 0.55) break; const n = F.g, v = 2 * (dx * n[0]! + dy * n[1]! + dz * n[2]!); o = [F.p[0]!, F.p[1]!, F.p[2]!]; dx -= v * n[0]!; dy -= v * n[1]!; dz -= v * n[2]!; t0 = 0.4 * F.lift; continue; } if (q) break;
      R[at + 12] = 0; o = [p[0]!, p[1]!, p[2]! + 0.002 + 0.2 * fp]; dz = Math.abs(dz) + 1e-3; t0 = 0.01; } }
  ray(u: number, v: number, d: Float64Array): void { const a = (u - this.W / 2) * this.px, b = (this.H / 2 - v) * this.px, x = this.f[0]! + this.r[0]! * a + this.u[0]! * b, y = this.f[1]! + this.r[1]! * a + this.u[1]! * b, z = this.f[2]! + this.r[2]! * a + this.u[2]! * b, l = 1 / Math.hypot(x, y, z); d[0] = x * l; d[1] = y * l; d[2] = z * l; }
  /** Name the cells of candidate `id`, at two levels, so that a place where the level changes has both. */
  file(id: number, R: Float32Array, gen: number): void { const o = id * REC, fp = R[o + 12]!; if (fp <= 0) return; const l = levelFor(fp, -0.25); for (let q = 0; q < 2; q++) claim(this.C!, nameOf(R[o]!, R[o + 1]!, R[o + 2]!, R[o + 3]!, R[o + 4]!, R[o + 5]!, l + q), id, gen, R, o); }
  /** Rays of one cell. They start half a cell away: what is nearer is met by the short ray of each pixel, so every size counts once. A ray that meets the sky keeps its light in LT; one that meets ground writes a candidate (gen 0) or the cell found there (gen 1). */
  spread(slot: number, gen: number, i0: number, n: number, R: Float32Array | undefined, P: Float32Array, HIT: Int32Array, LT: Float32Array): void {
    const C = this.C!, o = Math.imul(slot, 7), d = this.D3, q = this.V3, id = Atomics.load(C.own, slot), a = id * REC, A = C.at; for (let i = 0; i < 6; i++) A[o + i] = P[a + i]!; const fp = A[o + 6] = P[a + 12]!, turn = 6.283 * bit(C.key[slot]!, 5), p = [A[o]!, A[o + 1]!, A[o + 2]!], t0 = 0.5 * GRAIN.cell * fp; this.seed(C.key[slot]!, 11, 5);
    for (let i = 0; i < n; i++) { if (gen) halfDir(i, n, turn, A[o + 3]!, A[o + 4]!, A[o + 5]!, d); else { const h = hash(i, C.key[slot]!, 3); mapDir((i % SIDE + bit(h, 0)) / SIDE, ((i / SIDE | 0) + bit(h, 10)) / SIDE, A[o + 3]!, A[o + 4]!, A[o + 5]!, d); } const at = i0 + i; if (R) R[at * REC + 12] = 0; const t = this.march(p, d[0]!, d[1]!, d[2]!, t0, this.far, true, WIDE, 0.1 * GRAIN.cell * fp); if (t < 0) { this.air(d[0]!, d[1]!, Math.max(d[2]!, 0), q, false); if (d[2]! < 0) { q[0] = q[1] = q[2] = 0; } LT[at * 3] = q[0]!; LT[at * 3 + 1] = q[1]!; LT[at * 3 + 2] = q[2]!; HIT[at] = -1; continue; }
      const h = [p[0]! + d[0]! * t, p[1]! + d[1]! * t, p[2]! + d[2]! * t], fine = Math.max(fp, t * WIDE), f = Math.max(fp, FAR * t / GRAIN.cell);   // cells met from afar are as wide as a tenth of the way
      LT[at * 3] = LT[at * 3 + 1] = LT[at * 3 + 2] = 0; if (R) { this.record(h, [d[0]!, d[1]!, d[2]!], fine, t, R, at * REC, f); HIT[at] = -3; const k = at * REC + 6; for (let c = 0; c < 3; c++) LT[at * 3 + c] = R[k + c]! * R[k + 3 + c]! / Math.PI; } else { const g = this.broad(h, fine); HIT[at] = near(C, h[0]! + g[0]! * 0.7 * fine, h[1]! + g[1]! * 0.7 * fine, h[2]! + g[2]! * 0.7 * fine, g[0]!, g[1]!, g[2]!, levelFor(f)); } } }
  private D3 = new Float64Array(3); private V3 = new Float64Array(3);
  /** Where the rays that wrote candidates ended, once every cell has a name. */
  settle(at: number, R: Float32Array, HIT: Int32Array): void { if (HIT[at] !== -3) return; const o = at * REC; HIT[at] = near(this.C!, R[o]!, R[o + 1]!, R[o + 2]!, R[o + 3]!, R[o + 4]!, R[o + 5]!, levelFor(R[o + 12]!)); }
  /** One bounce: light sent out = colour x (sun + what the rays bring). last: also keep the light by direction. R: the rays know the sunlight where they landed, and take only softer light from the cell there: a wide cell's mean sunlight is mostly that of its sunny side, which a point deep in a crack cannot see. */
  bounce(slot: number, i0: number, n: number, HIT: Int32Array, LT: Float32Array, last: boolean, R: boolean): void {
    const C = this.C!, o = slot * 7, c = Math.max(1, C.sum[o + 6]!) * 4096, p = R ? C.page[slot]! * RAYS * 3 : 0; let e0 = 0, e1 = 0, e2 = 0, w = 0;
    for (let i = 0; i < n; i++) { const at = i0 + i, h = HIT[at]!, z = R ? COSINE[i]! : (i + 0.5) / n; let r = LT[at * 3]!, q = LT[at * 3 + 1]!, b = LT[at * 3 + 2]!; if (h >= 0) { const G = R ? C.soft : C.out; r += G[h * 3]!; q += G[h * 3 + 1]!; b += G[h * 3 + 2]!; } else if (h === -2) this.miss++; if (R) { const v = hash(i, C.key[slot]!, 3), k = 1 / z * (1 - Math.max(Math.abs((i % SIDE + bit(v, 0)) / SIDE * 2 - 1), Math.abs(((i / SIDE | 0) + bit(v, 10)) / SIDE * 2 - 1)) ** 2); r *= k; q *= k; b *= k; } w += z; e0 += r * z; e1 += q * z; e2 += b * z; if (last && R) { C.map[p + i * 3] = r; C.map[p + i * 3 + 1] = q; C.map[p + i * 3 + 2] = b; } }
    const E = [e0 / w, e1 / w, e2 / w]; for (let k = 0; k < 3; k++) { const rho = C.sum[o + k]! / c, e = rho * E[k]!; C.next[slot * 3 + k] = rho / Math.PI * C.sum[o + 3 + k]! / c + e; C.soft2[slot * 3 + k] = e; }
  }
  // ---- light leaving the ground towards the eye
  private P: Point[] = [point(), point(), point(), point(), point(), point(), point(), point()];
  /** Ground light: every sun with its shadow, soft light from sky and ground, gloss with its reflection. Soft matte light goes to `keep` when it is given, so that it can be smoothed before colour is laid on. */
  ground(p: number[], dx: number, dy: number, dz: number, fp: number, t: number, out: Float64Array, depth: number, keep?: Keep): void {
    const S = this.S, F = this.P[Math.min(depth, 7)]!; this.face(p, dx, dy, dz, fp, t, F, false, depth); out[0] = out[1] = out[2] = 0;
    if (LOOK.flat) { for (let i = 0; i < 3; i++) out[i] = F.rho[i]! * (S.amb[i]! + 0.6 * lumOf(S.sun)) / Math.PI; return; }
    const n = F.n, o = [-dx, -dy, -dz], mo = Math.max(0.02, n[0]! * o[0]! + n[1]! * o[1]! + n[2]! * o[2]!), m = new Float64Array(3), g = new Float64Array(3), film = F.wet, coat = film > 0.02;
    for (let i = 0; i < 3; i++) out[i] = F.glow[i]!;                  // daylight that came through
    // suns. Light that spreads inside (snow, ice, salt) comes round the edge of the lit side a little
    for (const s of S.suns) { const ml = n[0]! * s.dir[0]! + n[1]! * s.dir[1]! + n[2]! * s.dir[2]!, wrap = 0.22 * F.soft; if (ml <= -wrap || s.dir[2]! <= 0) continue; const seen = this.seen(F.p as unknown as number[], s, 0.4 * F.lift); if (!seen) continue;
      const k = (ml + wrap) / (1 + wrap); if (ml > 0.001) { reflect(F, n as unknown as number[], s.dir, o, m, g); const q = k / ml, dim = 1 - film; for (let i = 0; i < 3; i++) out[i]! += s.light[i]! * seen * (m[i]! * q + Math.min(g[i]!, 60) * dim); } else for (let i = 0; i < 3; i++) out[i]! += s.light[i]! * seen * F.rho[i]! / Math.PI * k;
      if (coat) { this.level(F, FILM); reflect(FILM.face, FILM.n, s.dir, o, m, g); for (let i = 0; i < 3; i++) out[i]! += s.light[i]! * seen * Math.min(g[i]!, 60) * film; } }
    // soft light: one direction over the cosine. Small pores hold back sky and bounced light only, and a pale pore lights itself
    const d = this.dirs[Math.min(depth, 7)]!, q = this.light[Math.min(depth, 7)]!; this.cosine(n, d); const cell = this.C && !LOOK.truth ? this.cellFor(F, fp) : -1, turn = LOOK.truth && depth > 0 ? (this.rand() < 0.75 ? 1 : 2) : 0; if (turn === 2) q[0] = q[1] = q[2] = 0; else if (LOOK.truth) { if (depth < LOOK.depth) this.trace(F.p as unknown as number[], d[0]!, d[1]!, d[2]!, q, depth + 1, 0.4 * F.lift, false); else q[0] = q[1] = q[2] = 0; } else this.soft(F, cell, d, fp, q, true);
    for (let i = 0; i < 3; i++) { const rho = F.rho[i]!, a = (turn === 1 ? 4 / 3 : 1) * F.open / (1 - rho * (1 - F.open)), A = matteAll(rho, F.r, F.f0[i]!, F.a, mo) * a; if (keep) { keep.a[i] = A; keep.e[i] = q[i]!; } else out[i]! += A * Math.max(0, q[i]!); }
    if (keep) { keep.ok = cell >= 0 || LOOK.truth; keep.n[0] = F.g[0]!; keep.n[1] = F.g[1]!; keep.n[2] = F.g[2]!; }
    // gloss of the face, then of the film over it. The eye of a rough face sees a wide patch: no ray is worth sending
    if (turn !== 1) { const by = turn ? 4 : 1; this.shine(F, F, n, o, mo, (1 - film) * by, cell, fp, t, out, depth); if (coat) { this.level(F, FILM); this.shine(F, FILM.face, FILM.n, o, Math.max(0.02, FILM.n[0]! * o[0]! + FILM.n[1]! * o[1]! + FILM.n[2]! * o[2]!), film * by, cell, fp, t, out, depth); } }
    if (this.L.own) { const Q = this.Q; Q.x = p[0]!; Q.y = p[1]!; Q.z = p[2]!; this.L.own(Q, out); }
  }
  private dirs = Array.from({ length: 8 }, () => new Float64Array(3)); private light = Array.from({ length: 8 }, () => new Float64Array(3));
  private cosine(n: Float64Array, d: Float64Array): void { const z = 2 * this.rand() - 1, a = 6.2831853 * this.rand(), r = Math.sqrt(1 - z * z); let x = n[0]! + r * Math.cos(a), y = n[1]! + r * Math.sin(a), w = n[2]! + z; const l = 1 / (Math.hypot(x, y, w) || 1); x *= l; y *= l; w *= l; d[0] = x; d[1] = y; d[2] = w; }
  /** The face of a film of water on ground: flatter than the ground under it. */
  private level(F: Point, o: typeof FILM): void { const m = 0.55, x = F.n[0]! * (1 - m) + F.g[0]! * m, y = F.n[1]! * (1 - m) + F.g[1]! * m, z = F.n[2]! * (1 - m) + F.g[2]! * m, l = 1 / Math.hypot(x, y, z); o.n[0] = x * l; o.n[1] = y * l; o.n[2] = z * l; o.face.a = widen(0.04 + 0.12 * (1 - F.wet), 0.35 * F.lost); }
  /** Reflection of everything but the suns: one call, whatever answers. Sharp faces see the ground itself; rougher ones see its cached light; the sky closes the chain. */
  private shine(F: Point, G: Face, n: ArrayLike<number>, o: readonly number[], mo: number, share: number, cell: number, fp: number, t: number, out: Float64Array, depth: number): void {
    if (share < 0.01) return; const a = G.a, e = glossE(Math.max(G.f0[0]!, G.f0[1]!, G.f0[2]!), a, mo) * share; if (e < 0.003) return; const f = this.V3, q = this.light2[Math.min(depth, 7)]!;
    // frame on n, sample a facet the eye sees
    const nx = n[0]!, ny = n[1]!, nz = n[2]!, s = nz >= 0 ? 1 : -1, k = -1 / (s + nz), b = nx * ny * k, ax = 1 + s * nx * nx * k, ay = s * b, az = -s * nx, bx = b, by = s + ny * ny * k, bz = -ny, vx = o[0]! * ax + o[1]! * ay + o[2]! * az, vy = o[0]! * bx + o[1]! * by + o[2]! * bz;
    facet(vx, vy, mo, a, this.rand(), this.rand(), f); const vh = vx * f[0]! + vy * f[1]! + mo * f[2]!, lx = 2 * vh * f[0]! - vx, ly = 2 * vh * f[1]! - vy, lz = 2 * vh * f[2]! - mo; if (lz <= 0) return; const d = new Float64Array([lx * ax + ly * bx + lz * nx, lx * ay + ly * by + lz * ny, lx * az + ly * bz + lz * nz]), a2 = a * a, w = 2 * lz * ggxV(lz, mo, a) * (mo + Math.sqrt(a2 + (1 - a2) * mo * mo)) * share, back = d[0]! * F.g[0]! + d[1]! * F.g[1]! + d[2]! * F.g[2]!;
    if (back < 0.01) { const m = 0.02 - back; for (let i = 0; i < 3; i++) d[i]! += m * F.g[i]!; }                // a leaning small face cannot look into its own ground
    if (LOOK.truth) { if (depth < LOOK.depth) this.trace(F.p as unknown as number[], d[0]!, d[1]!, d[2]!, q, depth + 1, 0.4 * F.lift, false); else q.fill(0); }
    else if (a < 0.55 && depth < 3) { const far = this.reach(F.p as unknown as number[], d[0]!, d[1]!, d[2]!, 0.4 * F.lift); if (far < 0) this.air(d[0]!, d[1]!, Math.max(d[2]!, 0.001), q, false); else { const h = [F.p[0]! + d[0]! * far, F.p[1]! + d[1]! * far, F.p[2]! + d[2]! * far], wide = fp + far * (this.px + a * a * 0.7); if (this.hitW) this.pool(h, d[0]!, d[1]!, d[2]!, wide, t + far, q, depth + 1); else if (a < 0.2 && depth < 2) this.ground(h, d[0]!, d[1]!, d[2]!, wide, t + far, q, depth + 1); else { const g = this.broad(h, wide); if (!this.sent([h[0]! + g[0]! * 0.5 * wide, h[1]! + g[1]! * 0.5 * wide, h[2]! + g[2]! * 0.5 * wide], g, wide, q)) this.ground(h, d[0]!, d[1]!, d[2]!, wide, t + far, q, depth + 1); } this.haze(d, far, h[2]!, q); } }
    else this.soft(F, cell, d, fp, q);
    look(mo, a); const E = TAB.A + TAB.B, op = F.open; for (let i = 0; i < 3; i++) { const f0 = G.f0[i]!, one = f0 * TAB.A + TAB.B, up = one > 1e-6 ? glossE(f0, a, mo) / one : 1; out[i]! += Math.min(Math.max(0, q[i]!), 40) * w * schlick(f0, vh) * up * op; } void E;
  }
  private light2 = Array.from({ length: 8 }, () => new Float64Array(3));
  haze(d: ArrayLike<number>, t: number, z1: number, q: Float64Array): void { const b = this.S.beta; if (b[1]! <= 0 || t < 50) return; const Hh = this.S.hazeH, zz = d[2]! * t / Hh, path = t * Math.exp(-Math.max(0, z1 - d[2]! * t - this.eye[2]! + this.L.cam.up) / Hh) * (Math.abs(zz) > 1e-4 ? (1 - Math.exp(-zz)) / zz : 1); skyAt(this.S, d[0]!, d[1]!, Math.max(d[2]!, 0.03), this.D); for (let i = 0; i < 3; i++) { const T = Math.exp(-b[i]! * path); q[i] = q[i]! * T + this.D[i]! * (1 - T); } }
  /** A water face: mirror, and light that goes in, is taken colour by colour, meets the bed and comes back. */
  pool(p: number[], dx: number, dy: number, dz: number, fp: number, t: number, out: Float64Array, depth: number): void {
    const L = this.L, w = L.water!, S = this.S, D = S.sunDir, wv = w.wave ?? 0.001; let sx = 0, sy = 0, vr = 0; for (let l = 0.9, k = 0, a = wv; k < 6; k++, l *= 0.52, a *= 0.62) { const s = a / l * 6.28; if (l < 2.5 * fp) { vr += s * s * 0.5; continue; } const q = smooth(2.5, 4, l / fp), x = p[0]! / l + k * 5.1, y = p[1]! / l * 0.7; sx += q * s * 0.3 * n2(x, y, 901 + k); sy += q * s * 0.3 * n2(x + 31, y, 951 + k); }
    // waves too small to draw make the mirror wide: the suns' glitter comes from the shared law, and the sky from several slopes at once
    const l = 1 / Math.hypot(sx, sy, 1), nx = -sx * l, ny = -sy * l, nz = l, c = Math.max(-(dx * nx + dy * ny + dz * nz), 0.01), wide = Math.sqrt(0.18 * vr), F0 = 0.0203, F = F0 + (1 - F0) * (1 - c) ** 5 / (1 + 6 * wide), R = new Float64Array(3), G = new Float64Array(3), M = new Float64Array(3), N: [number, number, number] = [nx, ny, nz], o = [-dx, -dy, -dz], up = [p[0]!, p[1]!, p[2]! + 0.002 + 0.2 * fp];
    let rx = dx + 2 * c * nx, ry = dy + 2 * c * ny, rz = Math.abs(dz + 2 * c * nz) + 1e-3; const many = wide > 0.02 ? 6 : 1; let open = true;
    if (depth < 2) { const far = this.march(up, rx, ry, rz, 0.01, this.far); if (far >= 0) { open = false; const h = [up[0]! + rx * far, up[1]! + ry * far, up[2]! + rz * far]; this.ground(h, rx, ry, rz, fp + far * (this.px + 0.5 * wide), t + far, R, depth + 1); this.haze([rx, ry, rz], far, h[2]!, R); } }
    if (open) for (let k = 0; k < many; k++) { const a = 6.2831853 * (k + this.rand()) / many, q = wide * Math.sqrt(-Math.log(1 - (k + 0.5) / many * 0.98)), X = nx + (many > 1 ? q * Math.cos(a) : 0), Y = ny + (many > 1 ? q * Math.sin(a) : 0), m = 1 / Math.hypot(X, Y, nz), C = Math.max(-(dx * X + dy * Y + dz * nz) * m, 0.01), e = [dx + 2 * C * X * m, dy + 2 * C * Y * m, Math.abs(dz + 2 * C * nz * m) + 1e-3], w = 1 / Math.hypot(e[0]!, e[1]!, e[2]!); this.air(e[0]! * w, e[1]! * w, e[2]! * w, G, false); for (let i = 0; i < 3; i++) R[i]! += G[i]! / many; }
    const shine = [0, 0, 0]; for (const s of S.suns) { SEA.a = Math.max(0.02, 1.41 * wide, s.size); reflect(SEA, N, s.dir, o, M, G); if (G[1]! > 1e-4 && s.dir[2]! > 0 && this.sunny(up, s, 0.01)) for (let i = 0; i < 3; i++) shine[i]! += Math.min(G[i]!, 200) * s.light[i]!; }
    // into the water
    const e = 1 / 1.333, q = Math.sqrt(1 - e * e * (1 - c * c)), ux = e * dx + (e * c - q) * nx, uy = e * dy + (e * c - q) * ny, uz = Math.min(e * dz + (e * c - q) * nz, -0.05), T = this.T; let s = 0, sp = 0, hit = false; for (let i = 0; i < 90; i++) { const x = p[0]! + ux * s, y = p[1]! + uy * s, z = p[2]! + uz * s, k = Math.min(levelOf(T, x, y), T.K - 1), g = z - read(T, T.H, k, x, y), cc = T.c[k]!; if (g < 0) { hit = true; break; } if (s > 59) break; sp = s; s += Math.max(0.5 * g, 0.5 * cc); } if (hit) for (let i = 0; i < 8; i++) { const m = (s + sp) / 2, x = p[0]! + ux * m, y = p[1]! + uy * m; if (p[2]! + uz * m < read(T, T.H, Math.min(levelOf(T, x, y), T.K - 1), x, y)) s = m; else sp = m; }
    const B = [p[0]! + ux * s, p[1]! + uy * s, p[2]! + uz * s], deep = -uz * s, B3 = new Float64Array(3), sinW = Math.sqrt(1 - (1 - D[2] * D[2]) * e * e), path = s + deep / Math.max(sinW, 0.3), TT = this.wt!.T, SS = this.wt!.S;
    if (hit) { this.ground(B, ux, uy, uz, fp * 1.2, t, B3, depth + 1); if (deep > 0.02) { const m = Math.max(0.12, 0.5 * deep), v = Math.abs(n2(B[0]! / m, B[1]! / m, 71) + 0.5 * n2(B[0]! / m * 2.1, B[1]! / m * 2.1, 72)), ca = 1 + (Math.exp(-v * 5) * 2.6 - 0.62) * sat(deep * 3) * sat(8 / (deep + 4)) * 0.45; for (let i = 0; i < 3; i++) B3[i]! *= ca; } }
    const u = wx(path), i = u | 0, a = u - i, v = wx(s), j = v | 0, b = v - j, E3 = [S.amb[0]!, S.amb[1]!, S.amb[2]!]; for (const q of S.suns) { if (q.dir[2]! <= 0) continue; const l = this.sunny([p[0]!, p[1]!, p[2]! + 0.01], q, T.c0 * 1.6) * 0.96 * q.dir[2]!; for (let h = 0; h < 3; h++) E3[h]! += l * q.light[h]!; } for (let h = 0; h < 3; h++) { const Tw = TT[i * 3 + h]! * (1 - a) + TT[i * 3 + 3 + h]! * a, Sw = SS[j * 3 + h]! * (1 - b) + SS[j * 3 + 3 + h]! * b, E = E3[h]!; out[h] = F * R[h]! + shine[h]! + (1 - F) * (hit ? B3[h]! * Tw * 0.9 : 0) + (1 - F) * 0.54 * Sw * E / Math.PI; }
  }
  /** Steam between the eye and t: scatters sun and sky, hides what is behind. */
  vapour(dx: number, dy: number, dz: number, t: number, out: Float64Array): void {
    const s = this.L.steam!, S = this.S, D = S.sunDir, o = this.eye, F = this.F!; let t0 = s.near ?? 0.3, t1 = Math.min(t, s.far); for (const [p, w, lo, hi] of [[o[0]!, dx, s.x - s.half, s.x + s.half], [o[1]!, dy, s.y - s.half, s.y + s.half], [o[2]!, dz, s.z0 - 1, s.top]] as const) { const a = (lo - p) / (w || 1e-12), b = (hi - p) / (w || 1e-12); t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); } if (t1 <= t0) return; const n = s.steps ?? 56, c = dx * D[0] + dy * D[1] + dz * D[2], hg = (g: number) => (1 - g * g) / (4 * Math.PI * (1 + g * g - 2 * g * c) ** 1.5), ph = 0.65 * hg(0.75) + 0.35 * hg(-0.05); let T = 1, r = 0, g = 0, b = 0; const j = this.rand();
    for (let i = 0; i < n; i++) { const a = (i + j) / n, t = t0 + (t1 - t0) * a ** 1.5, dt = (t1 - t0) * 1.5 * Math.sqrt(a) / n, x = o[0]! + dx * t, y = o[1]! + dy * t, z = o[2]! + dz * t, d0 = fogAt(s, F, F.d, x, y, z); if (d0 < 1e-5) continue; const l = (s.fine ?? 0.02) * s.half, d = d0 * Math.max(0, 1 + 0.55 * n3(x / l, y / l, z / l, 61) + 0.35 * n3(x / l * 2.3, y / l * 2.3, z / l * 2.3, 62)), sun = fogAt(s, F, F.s, x, y, z), k = T * (1 - Math.exp(-d * dt)), m = ph * (sun + 0.25 * Math.sqrt(sun)) + 0.03; r += k * (S.sun[0] * m + S.amb[0] / 12.57 * 1.5); g += k * (S.sun[1] * m + S.amb[1] / 12.57 * 1.5); b += k * (S.sun[2] * m + S.amb[2] / 12.57 * 1.5); T *= Math.exp(-d * dt); if (T < 0.01) break; }
    out[0] = out[0]! * T + r; out[1] = out[1]! * T + g; out[2] = out[2]! * T + b;
  }
  /** One row of the picture. img: everything but soft matte light; A: its colour; E: the light itself, to be smoothed; G: facing and distance, to know where to stop smoothing. */
  row(j: number, spp: number, B: Buffers): void {
    const o = new Float64Array(3), d = new Float64Array(3), W = this.W, m = Math.ceil(Math.sqrt(spp)), K: Keep = { a: new Float64Array(3), e: new Float64Array(3), n: new Float64Array(3), ok: true };
    for (let i = 0; i < W; i++) { const k = (j * W + i) * 3, s = new Float64Array(12); let dist = 0, seen = 0, told = 0;
      for (let q = 0; q < spp; q++) { this.seed(hash(i, j, 991 + q), this.frame, 3); this.ray(i + ((q % m) + this.rand()) / m, j + (((q / m) | 0) + this.rand()) / Math.ceil(spp / m), d); const t = this.trace(this.eye, d[0]!, d[1]!, d[2]!, o, 0, 0, true, K);
        if (this.L.steam) { const v = this.V3; for (let c = 0; c < 3; c++) { v[c] = o[c]! + K.a[c]! * K.e[c]!; K.a[c] = 0; } this.vapour(d[0]!, d[1]!, d[2]!, t, v); o[0] = v[0]!; o[1] = v[1]!; o[2] = v[2]!; }
        if (!Number.isFinite(o[0]! + o[1]! + o[2]! + K.a[0]! + K.a[1]! + K.a[2]! + K.e[0]! + K.e[1]! + K.e[2]!)) { this.bad++; if (!this.fault) { const F = this.P[0]!; this.fault = JSON.stringify({ i, j, t, out: [...o].map(String), a: [...K.a].map(String), e: [...K.e].map(String), n: [...F.n], g: [...F.g], rho: [...F.rho], f0: [...F.f0], gloss: F.a, r: F.r, open: F.open, solid: this.Q.solid }); } K.a.fill(0); continue; }   // left out, and told: see `bad` in the report
        const top = Math.max(o[0]!, o[1]!, o[2]!), c = top > 12 ? 12 / top : 1, u = K.a[0]! + K.a[1]! + K.a[2]!; for (let h = 0; h < 3; h++) { s[h]! += o[h]! * c; s[3 + h]! += K.a[h]!; if (u > 0) { if (K.ok) s[6 + h]! += Math.min(K.e[h]!, 12); s[9 + h]! += K.n[h]!; } } if (u > 0) { seen++; if (K.ok) told++; dist += t; } }
      for (let h = 0; h < 3; h++) { B.img[k + h] = s[h]! / spp; B.A[k + h] = s[3 + h]! / spp; B.E[k + h] = told ? s[6 + h]! / told : 0; } { const l = 1 / (Math.hypot(s[9]!, s[10]!, s[11]!) || 1); for (let h = 0; h < 3; h++) B.N[k + h] = s[9 + h]! * l; } B.Z[j * W + i] = seen ? dist / seen : -1; B.T[j * W + i] = told / spp; } }
}
/** What the law and the rays need to know of a place. p: where rays may start; n: facing with all relief; g: broad facing. */
export interface Point extends Face { p: Float64Array; n: Float64Array; g: Float64Array; rho: Float64Array; f0: Float64Array; /** light that comes through from behind, per sr */ glow: Float64Array; lift: number; wet: number; soft: number; open: number; lost: number }
export const point = (): Point => ({ p: new Float64Array(3), n: new Float64Array(3), g: new Float64Array(3), rho: new Float64Array(3), f0: new Float64Array(3), glow: new Float64Array(3), r: 1, a: 1, lift: 0, wet: 0, soft: 0, open: 1, lost: 0 });
export interface Keep { a: Float64Array; e: Float64Array; n: Float64Array; /** was there an answer? where not, neighbours fill in */ ok: boolean }
export interface Buffers { img: Float32Array; A: Float32Array; E: Float32Array; N: Float32Array; Z: Float32Array; /** share of samples that got an answer for soft light */ T: Float32Array }
/** Test looks. grey: one plain reflectance, light only. flat: colour only. truth: every bounce traced, no cache. */
export const LOOK = { grey: false, flat: false, truth: false, /** meetings a traced path may have */ depth: 6 }; const GREY = 0.35;
/** What a metre of clear ice takes from red, green and blue light, 1/m: close to water's (PRIOR, Warren and Brandt). */
const CLEAR = [0.36, 0.075, 0.03];
const SEA: Face = { rho: [0, 0, 0], r: 0, f0: [0.0203, 0.0203, 0.0203], a: 0.02 };
const FILM = { n: [0, 0, 1], face: { rho: [0, 0, 0], r: 0, f0: [0.02, 0.02, 0.02], a: 0.05 } as Face }, lumOf = (c: readonly number[]) => 0.2126 * c[0]! + 0.7152 * c[1]! + 0.0722 * c[2]!;
/** Mean height of each texel over the cell's level. A ray counts by its own height, not the texel's: the sky is brightest low down, where the difference tells. */
const COSINE = Float64Array.from({ length: RAYS }, (_, i) => { const d = new Float64Array(3); mapDir((i % SIDE + 0.5) / SIDE, ((i / SIDE | 0) + 0.5) / SIDE, 0, 0, 1, d); return d[2]!; });
/** How wide a bounced ray grows per metre; it stands for an eighth of a radian. */
const WIDE = 0.02;
/** Width of a cell met by a bounced ray, over the length of the ray. */
const FAR = 0.16;
/** Smooth the soft light over neighbours that face the same way at the same distance (Dammertz and others 2010, holes growing 1, 2, 4). */
export function smoothLight(B: Buffers, W: number, H: number, passes = Math.max(1, Math.round(4 + Math.log2(W / 1600)))): void {
  let a = B.E, b = new Float32Array(a.length), s = B.T, t = new Float32Array(s.length); const K = [0.375, 0.25, 0.0625];
  for (let q = 0; q < passes; q++) { const h = 1 << q; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = j * W + i, z = B.Z[o]!; if (z < 0) continue; const nx = B.N[o * 3]!, ny = B.N[o * 3 + 1]!, nz = B.N[o * 3 + 2]!; let w = 0, r = 0, g = 0, l = 0;
    for (let v = -2; v < 3; v++) { const J = j + v * h; if (J < 0 || J >= H) continue; for (let u = -2; u < 3; u++) { const I = i + u * h; if (I < 0 || I >= W) continue; const p = J * W + I, Z = B.Z[p]!; if (Z < 0 || s[p]! <= 0) continue; const c = nx * B.N[p * 3]! + ny * B.N[p * 3 + 1]! + nz * B.N[p * 3 + 2]!; if (c < 0.8 && p !== o) continue; const dz = Math.abs(Z - z) / z, e = K[Math.abs(u)]! * K[Math.abs(v)]! * (p === o ? 1 : (c * c) ** 8) * Math.exp(-dz * 60 / (1 + h * 0.5)) * s[p]!; w += e; r += e * a[p * 3]!; g += e * a[p * 3 + 1]!; l += e * a[p * 3 + 2]!; } }
    if (w > 0) { b[o * 3] = r / w; b[o * 3 + 1] = g / w; b[o * 3 + 2] = l / w; t[o] = 1; } else t[o] = 0; } [a, b] = [b, a]; [s, t] = [t, s]; }
  for (let i = 0; i < B.img.length; i++) B.img[i]! += B.A[i]! * Math.max(0, a[i]!);
}
/** Buffers of a picture, shared by workers. */
export const makeBuffers = (W: number, H: number): Buffers => { const f = (n: number) => new Float32Array(new SharedArrayBuffer(4 * n * W * H)); return { img: f(3), A: f(3), E: f(3), N: f(3), Z: f(1), T: f(1) }; };
