// Draws a landform page: reads the solved planes, adds relief and colour finer than the map that follow material, slope and flow.
// March, gas and light grid come from planet-lava/trace.ts; molten rock and lava relief from planet-lava/scene-land.ts.
import { W, bil, cell2, fbm, mix, n3, quad, rnd, ridge, sat, smooth } from '../planet-lava/fast.ts';
import { ropy, rubble } from '../planet-lava/scene-land.ts';
import { type Cooling, type Glow, glow, skinT } from '../planet-lava/thermal.ts';
import { type Frame, type Grid, type Hit, type Lights, type View, type Vol, blocked, ground, irradiance, march, rows, setTop } from '../planet-lava/trace.ts';
import { type Dome, galaxy, skyAt } from '../planet-lava/sky.ts';
import { stripes, sine } from '../planet-land/detail.ts';
import { MAT, NOWATER, type Patch } from './page.ts';

export interface Water { deep: number[]; clear: number[]; rough: number; /** longest ripple, m */ wave?: number }   // colour of deep water (reflectance), absorption per m, slope of ripples
export interface Look {
  /** Colour of each material, linear. */ col: Record<number, number[]>;
  /** Red oxidised tint, moss or forest, grass. */ red: number[]; tree: number[]; grass: number[]; treeH: number; snow: number[];
  /** Beds: thickness of the drawn layers in cut faces, m, and colours met in turn. */ bed: number; beds: number[][];
  /** Chance that a flow is ropy, not rubbly; size of the blocks. */ ropy: number; block: number; rocks: number; water: Water;
  /** Height of columnar joints exposed in cut lava, 0 none. */ grain?: number;
}
export const EARTHLOOK: Look = {
  col: { [MAT.soil]: [0.15, 0.115, 0.075], [MAT.lava]: [0.062, 0.058, 0.054], [MAT.ash]: [0.082, 0.077, 0.071], [MAT.scoria]: [0.075, 0.05, 0.04], [MAT.pumice]: [0.46, 0.42, 0.35], [MAT.gravel]: [0.15, 0.135, 0.115], [MAT.dome]: [0.20, 0.185, 0.17], [MAT.rock]: [0.17, 0.145, 0.12], [MAT.sinter]: [0.62, 0.59, 0.53], [MAT.mud]: [0.33, 0.30, 0.26], [MAT.sulphur]: [0.62, 0.52, 0.12], [MAT.ice]: [0.6, 0.72, 0.8], [MAT.granite]: [0.235, 0.215, 0.19], [MAT.dike]: [0.075, 0.068, 0.06], [MAT.frost]: [0.8, 0.8, 0.78], [MAT.tuff]: [0.24, 0.20, 0.155], [MAT.sand]: [0.4, 0.33, 0.23], [MAT.reef]: [0.21, 0.19, 0.13], [MAT.columns]: [0.085, 0.08, 0.073] },
  red: [0.135, 0.062, 0.042], tree: [0.030, 0.040, 0.019], grass: [0.105, 0.105, 0.052], treeH: 9, snow: [0.86, 0.88, 0.91], bed: 26, beds: [[0.15, 0.13, 0.11], [0.085, 0.078, 0.07], [0.19, 0.158, 0.122], [0.11, 0.1, 0.09], [0.16, 0.122, 0.096], [0.235, 0.21, 0.178]], ropy: 0.2, block: 1, rocks: 0.4, water: { deep: [0.008, 0.03, 0.05], clear: [0.45, 0.075, 0.035], rough: 0.05 },
};
export interface SceneArgs { key: string; p: Patch; gs: Grid[]; look: Look; dome: Dome | null; night: number; lights: Lights; vols: Vol[]; cam: Pick<View, 'eye' | 'f' | 'r' | 'u' | 'tan'>; F: Frame; seed: number; haze?: { beta: number[]; H: number }; top: number; cool?: Cooling; glow?: Glow; planetR?: number; far?: number; add?: number; t?: number; black?: boolean; clim: Clim; /** Radius around the camera kept free of trees, m. */ clear?: number; /** A world in the sky. */ disc?: Disc }
/** dir, angular radius (rad), colour of its bands, seed, and how much light it sends back to the ground (share of sunlight). */
export interface Disc { dir: number[]; r: number; cols: number[][]; seed: number; ring?: number }
/** Plants and snow past the page's edge follow the same heights as on it. */
export interface Clim { tree: number; snow: number; lush: number; /** Sea level past the page. */ sea?: number }

export const Q = { mat: 0, id: -1, ash: 0, thick: 0, veg: 0, snow: 0, tint: 0, open: 1, water: NOWATER, slope: 0, gx: 0, gy: 0, h: 0, heat: 0, inside: 0, age: 1e5, dx: 0, dy: 1 };
function names(A: SceneArgs, x: number, y: number): boolean {
  const p = A.p, c = p.size / p.n, u = (x + p.size / 2) / c - 0.5, v = (y + p.size / 2) / c - 0.5; if (u < 2 || v < 2 || u > p.n - 3 || v > p.n - 3) { Q.inside = 0; Q.mat = MAT.soil; Q.id = -1; Q.ash = 0; Q.thick = 0; Q.tint = 0; Q.open = 1; Q.heat = 0; Q.water = A.clim.sea ?? NOWATER; Q.age = 1e5; return false; }
  const k = 0.85, wx = u + k * n3(x / (4.5 * c), y / (4.5 * c), 1.5) + 0.45 * k * n3(x / (1.6 * c), y / (1.6 * c), 2.5), wy = v + k * n3(x / (4.5 * c), y / (4.5 * c), 7.5) + 0.45 * k * n3(x / (1.6 * c), y / (1.6 * c), 8.5), q = Math.min(p.n - 1, Math.max(0, Math.round(wy))) * p.n + Math.min(p.n - 1, Math.max(0, Math.round(wx)));
  Q.mat = p.mat[q]!; Q.id = p.id[q]!; Q.dx = p.dx[q]!; Q.dy = p.dy[q]!; Q.age = p.age[q]!; const w = p.water[Math.round(v) * p.n + Math.round(u)]!; Q.water = w; Q.inside = sat(Math.min(u, v, p.n - 1 - u, p.n - 1 - v) / (p.n * 0.05)); return true;
}
/** Everything the map knows here. `full` also reads what only colour needs. */
export function read(A: SceneArgs, x: number, y: number, full: boolean): void {
  const p = A.p, c = p.size / p.n; Q.h = ground(A.gs, x, y); if (!names(A, x, y)) { const e = 60; Q.gx = (ground(A.gs, x + e, y) - ground(A.gs, x - e, y)) / (2 * e); Q.gy = (ground(A.gs, x, y + e) - ground(A.gs, x, y - e)) / (2 * e); Q.slope = Math.hypot(Q.gx, Q.gy); const v = fbm(x, y, 2, 900, 3, 0.6, 30); Q.veg = sat(A.clim.lush * smooth(A.clim.tree + 260, A.clim.tree - 260, Q.h + 260 * v + 400 * (Q.slope - 0.3)) * smooth(1.1, 0.55, Q.slope)); Q.snow = sat(smooth(A.clim.snow - 200, A.clim.snow + 260, Q.h + 300 * v) * smooth(1.15, 0.7, Q.slope)); return; }
  const u = (x + p.size / 2) / c - 0.5, v = (y + p.size / 2) / c - 0.5, n = p.n; Q.gx = (quad(p.h, n, n, u + 0.7, v) - quad(p.h, n, n, u - 0.7, v)) / (1.4 * c); Q.gy = (quad(p.h, n, n, u, v + 0.7) - quad(p.h, n, n, u, v - 0.7)) / (1.4 * c); Q.slope = Math.hypot(Q.gx, Q.gy); Q.ash = bil(p.ash, n, n, u, v); Q.thick = bil(p.thick, n, n, u, v); Q.veg = bil(p.veg, n, n, u, v); Q.snow = bil(p.snow, n, n, u, v);
  if (full) { Q.tint = bil(p.tint, n, n, u, v); Q.open = bil(p.open, n, n, u, v); Q.heat = bil(p.heat, n, n, u, v); }
}
/** Rills down a loose slope, branching finer; m. */
function rills(x: number, y: number, fp: number, l0: number, seed: number): number { let h = 0; const s = Q.slope; if (s < 0.08) return 0; const sx = -Q.gy / s, sy = Q.gx / s; for (let l = l0, k = 0; k < 3 && l > 2 * fp; l /= 2.6, k++) { const c = stripes([x, y, 0], [sx, sy, 0], l, seed + k * 7); h += 0.055 * l * Math.min(1, s * 1.5) * c * sat((l / fp - 2) / 2) * (k ? 0.7 : 1); } return h; }
let onStone = 0;
/** Loose stones half sunk in the ground. */
function stones(x: number, y: number, fp: number, size: number, share: number, seed: number): number { let h = 0; for (let k = 0, S = size; k < 3; k++, S *= 0.38) { if (fp > S * 0.45) continue; cell2(x / S, y / S, seed + k); if (rnd(W.id | 0, 3, seed) > share * (0.35 + 0.65 * k) * smooth(-0.35, 0.5, n3(x / (9 * S), y / (9 * S), seed))) continue; const r = 0.16 + 0.26 * rnd(W.id | 0, 1, seed), a = rnd(W.id | 0, 2, seed) * 6.28, X = W.dx * Math.cos(a) + W.dy * Math.sin(a), Y = (-W.dx * Math.sin(a) + W.dy * Math.cos(a)) * (1.1 + 0.5 * rnd(W.id | 0, 5, seed)), d = (Math.abs(X) ** 2.6 + Math.abs(Y) ** 2.6) ** (1 / 2.6) / r; if (d < 1) onStone = 1; if (d < 1) h = Math.max(h, S * r * (0.95 * Math.sqrt(1 - d * d) - 0.18 + 0.14 * n3(x / (S * 0.16), y / (S * 0.16), seed)) * sat((S / fp - 2.2) / 2)); } return h; }
/** Six-sided columns: a honeycomb with its centres pushed about, as cooling cracks leave it (mean about 6 neighbours). C: centre, distance to the wall, id. */
export const C = { x: 0, y: 0, edge: 0, id: 0 };
export function comb(x: number, y: number, d: number): void { const X = x / d, Y = y / (d * 0.866), j0 = Math.round(Y); let a = 1e9, b = 1e9, ax = 0, ay = 0, bx = 0, by = 0; for (let j = j0 - 1; j <= j0 + 1; j++) { const o = j & 1 ? 0.5 : 0, i0 = Math.round(X - o); for (let i = i0 - 1; i <= i0 + 1; i++) { const px = i + o + 0.42 * (rnd(i, j, 61) - 0.5) - X, py = (j + 0.42 * (rnd(i, j, 62) - 0.5) - Y) * 0.866, e = px * px + py * py; if (e < a) { b = a; bx = ax; by = ay; a = e; ax = px; ay = py; C.id = (i * 7919 + j * 104729) | 0; } else if (e < b) { b = e; bx = px; by = py; } } } C.x = x + ax * d; C.y = y + ay * d; C.edge = (b - a) / (2 * (Math.hypot(bx - ax, by - ay) || 1)) * d; }
/** Cut faces: hard beds stand out. Returns the change of height that turns an even slope into ledges. */
function ledges(z: number, bed: number, x: number, y: number, seed: number): number { const w = z + 0.6 * bed * n3(x / (14 * bed), y / (14 * bed), seed); let h = 0; for (const [b, a] of [[bed, 1], [bed * 0.31, 0.7]] as const) { const u = w / b, i = Math.floor(u), f = u - i, k = 0.25 + 0.6 * rnd(i, 7, seed); h += a * b * 0.62 * ((f < k ? f * 0.25 / k : 0.25 + 0.75 * (f - k) / (1 - k)) - f); } return h; }
let wet = 0, bedH = 0;
/** Share of the ground under trees: dense plants, in patches, not where the camera's clearing is. */
function wood(A: SceneArgs, x: number, y: number, fp: number): number { const f = smooth(0.45, 0.85, Q.veg + 0.45 * fbm(x, y, 7, 420, 6, 0.62, fp) - 0.1); return A.clear ? f * smooth(A.clear, A.clear * 1.6, Math.hypot(x - A.cam.eye[0]!, y - A.cam.eye[1]!)) : f; }
export function heightAt(A: SceneArgs, x: number, y: number, fp: number): number {
  read(A, x, y, false); onStone = 0; const L = A.look, m = Q.mat, base = Q.h, deep = Q.water - base; wet = 0; if (deep > 1.5) { wet = deep; bedH = base; return Q.water; }
  let h = 0; const s = Q.slope, sn = 1 - 0.85 * smooth(0.25, 0.8, Q.snow), id = Q.id;
  if (m === MAT.lava) { const k = Math.min(1, 0.25 + Q.thick / 6), sm = Math.max(0, 1 - Q.ash / 1.2); if (rnd(id, 5, 77) < L.ropy) h += k * ropy(x, y, fp, id & 63, Q.dx, Q.dy); else { h += k * L.block * rubble(x / L.block, y / L.block, fp / L.block, id & 63, 1); if (fp < 20 && Q.thick > 8) { const a = x * Q.dx + y * Q.dy; h += 0.045 * Q.thick * Math.sin(a / (2.2 * Q.thick) * 6.28 / 2.2 + 6 * n3(x / (5 * Q.thick), y / (5 * Q.thick), id & 63)) * smooth(30, 5, fp); } } h *= sm; }
  else if (m === MAT.ash || m === MAT.scoria || m === MAT.pumice) { h += (0.35 + 0.5 * s) * fbm(x, y, 3, 26, 6, 0.5, fp) * 0.6; h += rills(x, y, fp, 17, 5) * smooth(0.12, 0.45, s) * smooth(4, 8, Math.log(1 + Q.age)); if (fp < 0.6) h += stones(x, y, fp, m === MAT.pumice ? 0.7 : 1.1, L.rocks * 0.8, 11); if (fp < 0.05) h += 0.01 * fbm(x, y, 9, 0.12, 3, 0.7, fp); }
  else if (m === MAT.dome) { h += 2.2 * L.block * ridge(x / L.block, y / L.block, 5, 24, 7, 0.6, fp / L.block) + 1.2 * rubble(x / 4 / L.block, y / 4 / L.block, fp / 4 / L.block, 3, 1) * L.block; }
  else if (m === MAT.gravel || m === MAT.sand || m === MAT.mud) { h += 0.7 * fbm(x, y, 5, 30, 6, 0.5, fp) * (m === MAT.gravel ? 1 : 0.4); if (fp < 1) h += stones(x, y, fp, 1.6, m === MAT.gravel ? L.rocks : 0.05, 21); }
  else if (m === MAT.columns) { const d = L.grain ?? 0.45; if (fp > d) h += 0; else { comb(x, y, d); const e = C.edge, id = C.id, hc = ground(A.gs, C.x, C.y), st = d * (0.35 + 0.5 * rnd(id >> 6, 3, 3)), w = 1 - smooth(d * 0.5, d, fp); h += w * ((Math.floor(hc / st + rnd(id, 1, 1)) + 0.5 - rnd(id, 1, 1)) * st - base + 0.10 * d * (rnd(id, 2, 2) - 0.5) - 0.05 * d * Math.min(1, ((C.x - x) ** 2 + (C.y - y) ** 2) / (d * d * 0.2)) * (rnd(id, 4, 4) < 0.6 ? 1 : -1) - 0.12 * d * smooth(0.05 * d, 0.0, e) + 0.004 * fbm(x, y, 3, 0.07, 3, 0.6, fp)); } }
  else if (m === MAT.sulphur) h += (A.look.bed > 100 ? 1 : 0.06) * (1.3 * fbm(x, y, 5, A.look.bed > 100 ? 400 : 0.8, 6, 0.6, fp));
  else if (m === MAT.sinter) h += 0.10 * fbm(x, y, 5, 6, 6, 0.5, fp);
  else if (m === MAT.dike) { const k = smooth(0.2, 0.9, s); h += (0.6 + 5 * k) * (ridge(x, y, 5, 26, 7, 0.58, fp) - 0.5) + k * 1.1 * fbm(x, y, 8, 5, 5, 0.6, fp); }
  else if (m === MAT.granite) h += 0.8 * fbm(x, y, 5, 40, 6, 0.45, fp) + 0.5 * smooth(0.6, 1.2, s) * ridge(x, y, 2, 22, 5, 0.5, fp);
  else { h += 1.3 * (0.4 + s) * fbm(x, y, 5, 42, 7, 0.52, fp); if (fp < 0.7) h += stones(x, y, fp, 1.3, L.rocks * 0.35 * (1 - Q.veg), 31); }
  const cut = smooth(0.62, 0.95, s) * (m === MAT.ash || m === MAT.scoria || m === MAT.granite || m === MAT.lava || m === MAT.dome ? 0.25 : 1) * (m === MAT.granite || m === MAT.columns || m === MAT.dike || m === MAT.sinter || m === MAT.ice || m === MAT.frost || m === MAT.mud || m === MAT.sulphur ? 0 : 1); if (cut > 0.02 && fp < L.bed) { h += cut * (ledges(base, L.bed, x, y, 3) * smooth(L.bed * 0.6, L.bed * 0.1, fp) + 3.4 * (ridge(x, y, 5, 30, 6, 0.55, fp) - 0.45)); }
  if (Q.veg > 0.4 && fp < 5) { const f = wood(A, x, y, fp); if (f > 0.02) { const T = L.treeH; cell2(x / (0.62 * T), y / (0.62 * T), 41); h += f * T * (0.35 + 0.65 * rnd(W.id | 0, 4, 2)) * Math.sqrt(sat(1 - (W.f1 * 1.75) ** 2)) * smooth(5, 1.6, fp); if (fp < 1) h += f * 0.7 * fbm(x, y, 6, 1.6, 4, 0.6, fp); } }
  if (deep > 0) { const e = smooth(0, 1.5, deep); if (base + h * (1 - e) < Q.water) { wet = Math.max(0.02, Q.water - base - h * (1 - e)); bedH = base; return Q.water; } }
  return base + h * sn;
}
/** No detail reaches above this. */
function capAt(A: SceneArgs, x: number, y: number, fp: number): number {
  const p = A.p, c = p.size / p.n, L = A.look, g = ground(A.gs, x, y), u = (x + p.size / 2) / c - 0.5, v = (y + p.size / 2) / c - 0.5; if (u < 2 || v < 2 || u > p.n - 3 || v > p.n - 3) return Math.max(g, A.clim.sea ?? -1e9) + 3 + (fp < 5 && A.clim.lush > 0.3 && g < A.clim.tree + 700 ? L.treeH : 0);
  const q = Math.round(v) * p.n + Math.round(u), m = p.mat[q]!, w = p.water[q]!, tree = fp < 5 && p.veg[q]! > 0.2 ? L.treeH + 1 : 0, soft = m === MAT.ash || m === MAT.scoria || m === MAT.pumice || m === MAT.gravel || m === MAT.soil || m === MAT.sand || m === MAT.mud || m === MAT.sinter; let e = soft ? 1.1 : m === MAT.lava ? 3.2 * Math.max(1, L.block) + 0.05 * p.thick[q]! : m === MAT.dome ? 6 * Math.max(1, L.block) : 4; if (Math.abs(p.h[q + 1]! - p.h[q - 1]!) + Math.abs(p.h[q + p.n]! - p.h[q - p.n]!) > 0.8 * c) e += 3 + 0.4 * L.bed; if (m !== p.mat[q + 2] || m !== p.mat[q - 2] || m !== p.mat[q + 2 * p.n] || m !== p.mat[q - 2 * p.n]) e = Math.max(e, 3.5 * Math.max(1, L.block) + 0.05 * p.thick[q]!); return Math.max(g + e + tree, w);
}
/** Living mats on wet silica by water temperature, K: none above 346 (white), then yellow, orange, rust, brown-green, and dry grey below 303. */
const BIO: [number, number[]][] = [[300, [0.47, 0.43, 0.37]], [306, [0.17, 0.135, 0.075]], [314, [0.13, 0.075, 0.035]], [322, [0.25, 0.10, 0.028]], [330, [0.44, 0.17, 0.032]], [338, [0.56, 0.34, 0.06]], [344, [0.52, 0.50, 0.22]], [348, [0.66, 0.66, 0.58]]];
function bio(T: number, o: number[]): void { let i = 0; while (i < BIO.length - 2 && T > BIO[i + 1]![0]) i++; const a = BIO[i]!, b = BIO[i + 1]!, t = sat((T - a[0]) / (b[0] - a[0])); for (let k = 0; k < 3; k++) o[k] = mix(a[1][k]!, b[1][k]!, t); }
const cache = new Map<string, View>(), E = new Float64Array(3), tmp = new Float32Array(3), tm2 = new Float32Array(3); let inner = false;
/** Plain banded disc lit by the sun, for scale and light; the giants themselves belong to planet-giants. */
function planetAt(P: Disc, d: number[], S: number[], sd: number[], o: Float32Array): boolean {
  const c = d[0]! * P.dir[0]! + d[1]! * P.dir[1]! + d[2]! * P.dir[2]!; if (c < Math.cos(P.r)) return false; const ux = d[0]! - c * P.dir[0]!, uy = d[1]! - c * P.dir[1]!, uz = d[2]! - c * P.dir[2]!, k = 1 / Math.sin(P.r), m = Math.min(1, (ux * ux + uy * uy + uz * uz) * k * k), z = Math.sqrt(1 - m), n = [ux * k - P.dir[0]! * z, uy * k - P.dir[1]! * z, uz * k - P.dir[2]! * z], mu = Math.max(0, n[0]! * sd[0]! + n[1]! * sd[1]! + n[2]! * sd[2]!), lat = n[2]! * 0.93 + n[0]! * 0.36, w = lat * 7 + 0.35 * fbm(n[0]! * 3, n[1]! * 3, lat * 14, 1, 6, 0.6, 0.01), i = Math.floor(w), f = smooth(0.25, 0.75, w - i), N = P.cols.length, a = P.cols[((i * 7 + 21) % N + N) % N]!, b = P.cols[(((i + 1) * 7 + 21) % N + N) % N]!; for (let q = 0; q < 3; q++) o[q]! += S[q]! / Math.PI * mu ** 0.8 * mix(a[q]!, b[q]!, f) * smooth(0, 0.12, z); return true;
}
export function make(A: SceneArgs): View {
  const old = cache.get(A.key); if (old) return old; const { gs, lights, look: L } = A; setTop(A.top);
  const height = (x: number, y: number, fp: number) => heightAt(A, x, y, fp), S = A.dome?.sun ?? [0, 0, 0], sd = A.dome?.dir ?? [0, 0, 1], am = A.dome?.amb ?? [2.2e-4, 2.2e-4, 2.2e-4], cSize = gs[0]!.size / gs[0]!.n;
  const sky = (d: number[], o: Float32Array) => { if (A.disc && planetAt(A.disc, d, S, sd, o)) return; if (A.dome && !A.black) skyAt(A.dome, d, o); if (A.night) galaxy(d, o, A.night); };
  const lit = (h: Hit, x: number, y: number, z: number, cs: number) => { if (!(S[1]! > 0) || cs <= 0 || sd[2]! <= 0) return 0; const jx = 0.0047 * (h.r - 0.5), jy = 0.0047 * ((h.r * 57.7) % 1 - 0.5); if (blocked(gs, x, y, z + 0.25 * cSize * 0.1, sd[0]! + jx, sd[1]! + jy, sd[2]!, 3e4)) return 0; const far = Math.min(9 * cSize, 160); if (!inner) for (let r = Math.max(0.015, h.fp * 1.2) * (1 + h.r); r < far; r *= 1.55) if (z + sd[2]! * r < capAt(A, x + sd[0]! * r, y + sd[1]! * r, Math.max(h.fp, r * 0.06)) && z + 0.004 + 0.02 * h.fp + sd[2]! * r < height(x + sd[0]! * r, y + sd[1]! * r, Math.max(h.fp, r * 0.06))) return 0; return 1; };
  const shade = (h: Hit, o: Float32Array) => {
    height(h.x, h.y, h.fp); const water = wet, bed = bedH, stone = onStone; read(A, h.x, h.y, true);
    if (water > 0) { // water: mirror of sky and shore, light from inside by depth
      const w = L.water, rx = w.rough * (fbm(h.x, h.y, A.t ?? 0, w.wave ?? 4, 6, 0.75, h.fp) + (h.r - 0.5) * sat(h.fp / 2)), ry = w.rough * (fbm(h.x + 50, h.y, A.t ?? 0, w.wave ?? 4, 6, 0.75, h.fp) + ((h.r * 31.7) % 1 - 0.5) * sat(h.fp / 2)), l = 1 / Math.hypot(rx, ry, 1), nx = rx * l, ny = ry * l, nz = l, c = Math.max(0.02, -(h.dx * nx + h.dy * ny + h.dz * nz)), F = 0.02 + 0.98 * (1 - Math.min(1, c)) ** 5, X = h.dx + 2 * c * nx, Y = h.dy + 2 * c * ny, Z = Math.max(0.01, h.dz + 2 * c * nz), sun = lit(h, h.x, h.y, h.z + 0.5, 1); tmp.fill(0);
      const t = inner ? 1e9 : march(view, [h.x, h.y, h.z + 0.3], X, Y, Z, 0.004); if (t < 1e8) { inner = true; const q: Hit = { ...h, x: h.x + X * t, y: h.y + Y * t, t, fp: Math.max(h.fp, 0.004 * t), dx: X, dy: Y, dz: Z }; q.z = height(q.x, q.y, q.fp); const e = Math.max(q.fp, 1), a = (height(q.x + e, q.y, q.fp) - height(q.x - e, q.y, q.fp)) / (2 * e), b = (height(q.x, q.y + e, q.fp) - height(q.x, q.y - e, q.fp)) / (2 * e), k = 1 / Math.hypot(a, b, 1); q.nx = -a * k; q.ny = -b * k; q.nz = k; tm2.fill(0); shade(q, tm2); inner = false; for (let i = 0; i < 3; i++) tmp[i] = tm2[i]!; } else sky([X, Y, Z], tmp);
      const bc = [...L.col[Q.mat]!]; if (Q.mat === MAT.sinter && Q.heat > 280) bio(Q.heat, bc); for (let i = 0; i < 3; i++) { const T = Math.exp(-w.clear[i]! * water * (1 + 1 / Math.max(0.3, c))), al = w.deep[i]! * (1 - T) + (bc[i]! * 0.8 + 0.02) * T * (1 - w.deep[i]!); o[i]! += F * tmp[i]! + (1 - F) * al * (S[i]! * sd[2]! * sun / Math.PI * 0.95 + am[i]! * Q.open); }
      if (sun) { const hx = sd[0]! - h.dx, hy = sd[1]! - h.dy, hz = sd[2]! - h.dz, hl = Math.hypot(hx, hy, hz), nh = (nx * hx + ny * hy + nz * hz) / hl, a2 = 0.0012 + (w.rough * 0.25) ** 2, D = a2 / (Math.PI * (nh * nh * (a2 - 1) + 1) ** 2); for (let i = 0; i < 3; i++) o[i]! += F * Math.min(D, 60) / (4 * c + 0.1) * S[i]!; } void bed; return;
    }
    const m = Q.mat, s = Q.slope, fp = h.fp, tone = fbm(h.x, h.y, 5, 480, 9, 0.62, fp), fine = fbm(h.x, h.y, 15, 7, 7, 0.62, fp), v = 0.86 + 0.26 * tone + 0.36 * fine, al = [0, 0, 0], C = L.col[m]!; for (let i = 0; i < 3; i++) al[i] = C[i]!;
    const red = L.red, put = (c: number[], k: number) => { for (let i = 0; i < 3; i++) al[i] = mix(al[i]!, c[i]!, k); };
    if (m === MAT.lava) { const t = (rnd(Q.id, 9, 3) - 0.5) * 0.5; for (let i = 0; i < 3; i++) al[i]! *= 1 + t; put(red, 0.35 * smooth(0.1, 0.6, fbm(h.x, h.y, Q.id & 63, 40, 6, 0.6, fp) + 0.2 * rnd(Q.id, 2, 2)) * smooth(-1, 6, Math.log(1 + Q.age))); if (Q.ash > 0.05) put(L.col[MAT.ash]!, smooth(0.05, 0.9, Q.ash + 0.3 * fine)); }
    if (Q.tint > 0.01) put(red, sat(Q.tint * (0.9 + 0.8 * tone + 0.5 * fine)));
    const nzs = h.nz, steep = smooth(0.55, 0.95, Math.max(s, Math.sqrt(1 / (nzs * nzs) - 1) * 0.8) + 0.2 * tone) * (m === MAT.ash || m === MAT.scoria ? 0.35 : m === MAT.lava || m === MAT.dome || m === MAT.granite || m === MAT.ice || m === MAT.frost || m === MAT.sinter || m === MAT.columns || m === MAT.dike || m === MAT.mud || m === MAT.sulphur ? 0 : 1);
    if (steep > 0) { const w = h.z + 0.7 * L.bed * n3(h.x / (14 * L.bed), h.y / (14 * L.bed), 3), i0 = Math.floor(w / L.bed), b0 = Math.floor(w / (L.bed * 0.31)), B = L.beds[Math.floor(rnd(i0, 1, 5) * L.beds.length)]!, B2 = L.beds[Math.floor(rnd(b0, 2, 5) * L.beds.length)]!; const far = smooth(L.bed * 0.45, L.bed * 0.1, fp); put([0, 1, 2].map(i => mix(B[i]!, B2[i]!, 0.4 * far)), steep * 0.9); }
    if (m === MAT.granite) { // water runs down in dark living streaks; fresh scars are pale
      const sx = -Q.gy / (s + 1e-6), sy = Q.gx / (s + 1e-6), run = (h.x * sx + h.y * sy), dn = h.z, k = s > 0.15 ? 1.1 * fbm(run, dn * 0.07, 9, 60, 5, 0.65, fp) : 0, w = smooth(0.15, 0.95, k + 0.5 * tone) * smooth(0.25, 0.9, s); put([0.075, 0.072, 0.066], 0.62 * w); put([0.34, 0.31, 0.27], 0.6 * smooth(0.35, 0.8, fbm(h.x, h.y, 12, 260, 5, 0.6, fp))); put([0.12, 0.115, 0.085], 0.45 * smooth(0.35, 0.05, s)); }
    if (m === MAT.columns) { comb(h.x, h.y, L.grain ?? 0.45); const k = 0.75 + 0.55 * rnd(C.id, 8, 8); for (let i = 0; i < 3; i++) al[i]! *= k; const w = smooth(1.6, 0.2, h.z); for (let i = 0; i < 3; i++) al[i]! *= mix(1, 0.42, w); put([0.19, 0.18, 0.125], smooth(0.25, 0.7, fbm(h.x, h.y, 3, 1.4, 6, 0.65, fp) + 0.1) * smooth(1.8, 4.5, h.z) * 0.6); }
    if (m === MAT.sinter && Q.heat > 280) bio(Q.heat + 5 * fine + 4 * tone, al);
    else if (m === MAT.sinter || m === MAT.mud) { const k = smooth(0.0, 0.6, fine); put([0.45, 0.36, 0.24], 0.35 * k); }
    // plants: grass and moss low, trees where cover is dense
    if (stone && fp < 0.5) put(L.beds[1]!.map(c => c * 1.25), 0.85);
    if (Q.veg > 0.01 && !(stone && fp < 0.5)) { const g = sat(Q.veg * 1.35 + 0.35 * fine + 0.25 * tone - 0.12) * (1 - 0.8 * steep), f = wood(A, h.x, h.y, fp); put(L.grass.map((c, i) => c * (1 + 0.25 * tone + [0.25, 0.05, 0][i]! * fine)), g * 0.92); let t = 1; if (fp < 5 && f > 0) { cell2(h.x / (0.62 * L.treeH), h.y / (0.62 * L.treeH), 41); t = 0.75 + 0.5 * rnd(W.id | 0, 8, 1); } put(L.tree.map(c => c * t), f * 0.95); }
    for (let i = 0; i < 3; i++) al[i]! *= v;
    const sn = smooth(0.25, 0.62, Q.snow + 0.22 * fbm(h.x, h.y, 6, 60, 6, 0.6, fp) + 0.45 * (nzs - 0.8)); if (sn > 0) put(L.snow, sn);
    irradiance(gs, lights, h.x, h.y, h.z, h.nx, h.ny, h.nz, h.r, lights.length ? 1 : 0, E); let op = Q.open; if (!inner) { const e = Math.max(0.3, fp * 2.5); let occ = 0; for (let k = 0; k < 4; k++) { const a = (h.r + k / 4) * 6.283, r = e * (k & 1 ? 4 : 1), d = (height(h.x + Math.cos(a) * r, h.y + Math.sin(a) * r, Math.max(fp, r * 0.3)) - h.z) / r; if (d > 0.1) occ += sat(d - 0.1) * 0.25; } op *= 1 - 0.75 * Math.min(1, occ); }
    const cs = h.nx * sd[0]! + h.ny * sd[1]! + h.nz * sd[2]!; let sun = lit(h, h.x, h.y, h.z, cs); if (sun && A.vols.length) { let q = 0; for (const V of A.vols) { const st = V.dx * 3; for (let k = 0; k < 40; k++) { const r = (k + h.r) * st, X = (h.x + sd[0]! * r - V.x0) / V.dx, Y = (h.y + sd[1]! * r - V.y0) / V.dx, Z = (h.z + sd[2]! * r - V.z0) / V.dz; if (Z >= V.nz) break; if (X < 0 || Y < 0 || Z < 0 || X >= V.nx || Y >= V.ny) continue; q += V.rho[((Z | 0) * V.ny + (Y | 0)) * V.nx + (X | 0)]! * st; } } sun *= Math.max(Math.exp(-q), 0.25 * Math.exp(-0.2 * q)); }
    for (let i = 0; i < 3; i++) o[i]! += al[i]! * (S[i]! * cs * sun / Math.PI + E[i]! / Math.PI + am[i]! * op * (0.55 + 0.45 * h.nz) + (1 - Q.open) * al[i]! * S[i]! * Math.max(0, sd[2]!) * 0.35 / Math.PI);
    if (Q.heat > 500 && A.glow) { const T = Q.heat; glow(A.glow, T, o, 1); if (A.cool) void skinT; }
  };
  const view: View = { W: A.F.W, H: A.F.H, ...A.cam, gs, add: A.add ?? 11, far: A.far ?? 1.6e5, planetR: A.planetR ?? 6.4e6, height, cap: (x, y, fp) => capAt(A, x, y, fp), shade, sky, vols: A.vols, haze: A.haze }; cache.set(A.key, view); return view;
}
export function strip(A: SceneArgs, j0: number, j1: number): void { rows(make(A), A.F, j0, j1, A.seed); }
void sine;
