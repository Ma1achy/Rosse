// Draws a region: rays against nested height, liquid and rock volumes, with sun, sky, bounce, haze, water and ground detail.
// One reference renderer for every landform job. Spectra, noise style and air come from planet-surfaces.
import { SPECTRA, VISIBLE, eye, sample } from '../planet-surfaces/materials.ts';
import { AIR, Air, type AirKind } from '../planet-surfaces/air.ts';
import { at as home, past } from '../terrain/edge.ts';
import { whiteCard } from '../terrain/exposure.ts';
import { type Rock, face as F0, faceMost, faceNormal, faceOut, faceTone, solidGap } from '../terrain/face.ts';
import { type Floor, floorAt, top as T0 } from '../terrain/floor.ts';
import { type Wood, leafTint, stand, canopy, tree as TR, treeGap } from '../terrain/forest.ts';
import { COVERS, DRY, type Cover, type Region, clamp, h2, mix, n2, plane, smooth } from './region.ts';

export interface View {
  name: string; eye: [number, number, number]; at: [number, number, number]; fov: number;   // x, y in m, z above the ground or water there
  sun: [number, number];                      // azimuth from north toward east, elevation; degrees
  width?: number; height?: number; spp?: number; exposure?: number; air?: string; time?: number; wind?: number;
  wb?: number;                                // share of the way the camera goes to a neutral grey card; 0.25 unless given
  brink?: boolean;                            // walk from the eye toward the target and stop where the ground falls away
  on?: Cover;                                 // stand on the nearest dry place with this cover, instead of the exact eye point
}
/** Titan's lower air: thick orange haze, the blue taken out. Depths PRIOR, thinned so that the ground shows from a few km. */
const AIRS: Record<string, AirKind> = { ...AIR, /** a hundred-thousandth of Earth's air, a thin blue haze (PRIOR) */ pluto: { top: 200e3, ray: 1.2e-10, hr: 50000, mie: 1.5e-8, hm: 50000, mieSlope: 2.5, ssa: () => 0.95, g: 0.7, ozone: 0, ground: 0.5 }, titan: { top: 300e3, ray: 5e-6, hr: 20000, mie: 1.7e-5, hm: 45000, mieSlope: 1.6, ssa: (um: number) => clamp(0.30 + 2.6 * (um - 0.4), 0.30, 0.975), g: 0.6, ozone: 0, ground: 0.12 } };
export type RGB = [number, number, number];
const EYE = eye(() => 1), NV = VISIBLE.length;
const toRgb = (f: (um: number) => number): RGB => [0, 1, 2].map(j => { let s = 0; for (let i = 0; i < NV; i++) s += EYE[j * NV + i]! * f(VISIBLE[i]!); return Math.max(s, 0.001); }) as RGB;
export const albedo = (m: keyof typeof SPECTRA, k = 1): RGB => toRgb(u => sample(SPECTRA[m], u) * k);
/** Look of the ground covers and liquids of one world. rough: height of small bumps over their length. */
export interface Mat { a: RGB; b: RGB; l: number; rough: number; stone?: number; tree?: [number, number]; gloss?: number; /** stones, plants and roughness of the shared floor on this cover */ f?: Partial<Floor> }
export interface Look { rock: Mat; cover: Record<Cover, Mat>; water: { ext: RGB; scat: RGB; siltExt: number; silt: RGB; ior: number; waves: number; swell?: number }; stones: number; /** the shared rock, ice and floor of this place */ face: Rock; iceFace: Rock; floor: Floor; /** no life here: neither grass, shrubs nor trees */ barren?: boolean; wood: Wood; shrub: RGB; pebble: RGB }
/** What lies on each cover unless a scene says otherwise: numbers for terrain/floor.ts. */
const LIES: Partial<Record<Cover, Partial<Floor>>> = { soil: { stone: 0.25, cover: 0.14, tuft: 0.12, shrubs: 0.05, rough: 0.05 }, mud: { stone: 0, cover: 0, tuft: 0, shrubs: 0, rough: 0.015 }, silt: { stone: 0.03, cover: 0.05, rough: 0.02 }, sand: { stone: 0.12, cover: 0.05, tuft: 0.02, rough: 0.03 }, gravel: { stone: 0.3, cover: 0.62, sharp: 0.05, rough: 0.05 }, debris: { stone: 2.0, cover: 0.62, sharp: 0.9, rough: 0.07 }, travertine: { stone: 0, cover: 0, tuft: 0, shrubs: 0, rough: 0.04 }, grass: { stone: 0.1, cover: 0.02, tuft: 0.9, shrubs: 0.012, rough: 0.05 }, reed: { tuft: 1, rough: 0.06 }, forest: { stone: 0.6, cover: 0.05, tuft: 0.45, shrubs: 0.2, rough: 0.06 }, ice: { stone: 0.2, cover: 0.015, tuft: 0, shrubs: 0, rough: 0.05 }, snow: { stone: 0, cover: 0, tuft: 0, shrubs: 0, rough: 0.02 }, dark: { stone: 0.3, cover: 0.3, sharp: 0.7, rough: 0.05 } };
const M = (a: RGB, b: RGB, l: number, rough: number, x: Partial<Mat> = {}): Mat => ({ a, b, l, rough, ...x });
export function earthLook(over: { rock?: Mat; cover?: Partial<Record<Cover, Mat>>; water?: Partial<Look['water']>; stones?: number; face?: Partial<Rock>; iceFace?: Partial<Rock>; floor?: Partial<Floor>; barren?: boolean; wood?: Partial<Wood>; shrub?: RGB; pebble?: RGB } = {}): Look {
  const c: Record<Cover, Mat> = {
    soil: M(albedo('soil'), albedo('soil', 0.7), 9, 0.03), mud: M(albedo('soil', 0.55), albedo('shale', 0.8), 14, 0.008, { gloss: 0.35 }), silt: M(albedo('sand', 0.62), albedo('soil', 1.3), 22, 0.008),
    sand: M(albedo('sand', 0.95), albedo('sand', 0.75), 18, 0.012), gravel: M(albedo('granite', 0.78), albedo('shale', 1.15), 11, 0.03, { stone: 0.14 }), debris: M(albedo('granite', 0.62), albedo('shale', 0.95), 16, 0.07, { stone: 0.9 }),
    travertine: M([0.66, 0.61, 0.51], [0.50, 0.375, 0.235], 6, 0.03), grass: M(albedo('grass'), albedo('dryGrass', 0.75), 35, 0.03), reed: M(albedo('dryGrass', 0.7), albedo('grass', 0.8), 12, 0.09),
    forest: M(albedo('forest', 1.15), albedo('grass', 0.62), 60, 0.05, { tree: [7.5, 13] }), ice: M(albedo('oldIce', 0.56), albedo('blueIce', 0.62), 45, 0.02, { gloss: 0.1 }), snow: M(albedo('snow', 0.89), albedo('snow', 0.83), 40, 0.012),
    frost: M(albedo('co2Ice'), albedo('snow', 0.8), 20, 0.01), dark: M(albedo('basalt', 0.8), albedo('basalt'), 20, 0.01), foam: M(albedo('foam'), albedo('foam', 0.9), 5, 0.02), ...over.cover };
  return { rock: over.rock ?? M(albedo('granite', 0.8), albedo('shale'), 40, 0.10), cover: c, face: { bed: 7, joint: 9, massive: 0.5, relief: 0.32, stain: 0.35, strike: 0.7, seed: 401, ...over.face }, iceFace: { bed: 13, joint: 8, massive: 0.95, relief: 0.26, stain: 0, strike: 1.1, seed: 402, ...over.iceFace },
    ...(over.barren ? { barren: true } : {}), floor: { stone: 0.9, cover: 0.3, sharp: 0.8, wash: 60, shrub: 0.6, shrubs: 0.1, tuft: 0.12, rough: 0.06, seed: 403, ...over.floor }, wood: { H: 14, spire: 0.55, seed: 404, ...over.wood }, shrub: over.shrub ?? [0.115, 0.118, 0.070], pebble: over.pebble ?? albedo('shale', 1.1), stones: over.stones ?? 1,
    water: { ext: [0.42, 0.075, 0.045], scat: [0.0009, 0.0042, 0.0056], siltExt: 9, silt: [0.150, 0.118, 0.070], ior: 1.333, waves: 1, ...over.water } };
}

const LEAF = [1, 1, 1], DIRT: RGB = [0.17, 0.15, 0.125], BLUE: RGB = [0.40, 0.66, 0.82];
// ---- light: sun, sky and haze of the air above the region, once per view, in linear sRGB per unit starlight.
const SE = 48, SA = 32, HE = 40, HA = 24, HD = 22, HMAX = 2.2e5;
export interface Light { sun: [number, number, number]; E: RGB; sky: Float32Array; haze: Float32Array; amb: RGB }
/** Luminance set to 1 by the one exposure rule. */
export const card = (l: Light) => { const g = (c: readonly number[]) => 0.2126 * c[0]! + 0.7152 * c[1]! + 0.0722 * c[2]!; return whiteCard(g(l.E), Math.max(l.sun[2], 0), g(l.amb)); };
export function light(v: View, R: number, z: number, zg: number, part = 0, parts = 1, into?: Light): Light {
  const k = v.air ?? 'earth', kind = AIRS[k]!, um = Array.from(VISIBLE), a = new Air(kind, R, um), n = um.length, L = new Float64Array(n), T = new Float64Array(n), az = v.sun[0] / 57.29578, el = v.sun[1] / 57.29578;
  const sun: [number, number, number] = [Math.sin(az) * Math.cos(el), Math.cos(az) * Math.cos(el), Math.sin(el)], o: [number, number, number] = [0, 0, R + Math.max(z, 2)], rgb = (x: Float64Array): RGB => { const c: RGB = [0, 0, 0]; for (let j = 0; j < 3; j++) for (let i = 0; i < n; i++) c[j]! += EYE[j * n + i]! * x[i]!; return c.map(q => Math.max(q, 0)) as RGB; };
  a.sun(R + Math.max(zg, 2), sun[2], L); const E = rgb(L), sky = into?.sky ?? new Float32Array(new SharedArrayBuffer(SE * SA * 12)), haze = into?.haze ?? new Float32Array(new SharedArrayBuffer(HE * HA * HD * 24)), amb: RGB = [0, 0, 0];
  if (!into) for (let i = 0; i < SE; i++) for (let j = 0; j < SA; j++) { const s = (i / (SE - 1)) ** 2, c = Math.sqrt(1 - s * s), q = az + Math.PI * (j / (SA - 1)) ** 1.5; a.segment(o, [Math.sin(q) * c, Math.cos(q) * c, Math.max(s, 1e-3)], 0, 1e9, sun, L, T, 32); sky.set(rgb(L), (i * SA + j) * 3); }
  const cap: RGB = [0, 0, 0]; if (!into) for (let i = 0; i < 24; i++) for (let j = 0; j < 24; j++) { skyAt(sky, sun, Math.sin((j + 0.5) / 24 * 6.2832) * Math.sqrt(1 - (i + 0.5) / 24), Math.cos((j + 0.5) / 24 * 6.2832) * Math.sqrt(1 - (i + 0.5) / 24), Math.sqrt((i + 0.5) / 24), cap); for (let c = 0; c < 3; c++) amb[c]! += cap[c]! * Math.PI / 576; }
  if (into) for (let i = part; i < HE; i += parts) for (let j = 0; j < HA; j++) { const y = i / (HE - 1) * 2 - 1, s = Math.sign(y) * y * y, c = Math.sqrt(1 - s * s), q = az + Math.PI * j / (HA - 1), d: [number, number, number] = [Math.sin(q) * c, Math.cos(q) * c, s]; for (let m = 0; m < HD; m++) { const t = HMAX * (m / (HD - 1)) ** 3; if (m) a.segment(o, d, 0, t, sun, L, T, 8 + m); else { L.fill(0); T.fill(1); } const w = ((i * HA + j) * HD + m) * 6; haze.set(rgb(L), w); haze.set(rgb(T), w + 3); } }
  return { sun, E, sky, haze, amb };
}
export function skyAt(sky: Float32Array, sun: readonly number[], dx: number, dy: number, dz: number, out: RGB): void {
  const c = Math.hypot(dx, dy) * Math.hypot(sun[0]!, sun[1]!), ca = c > 1e-6 ? clamp((dx * sun[0]! + dy * sun[1]!) / c, -1, 1) : 1, y = Math.sqrt(clamp(dz, 0, 1)) * (SE - 1), x = (Math.acos(ca) / Math.PI) ** (2 / 3) * (SA - 1), i = Math.min(y | 0, SE - 2), j = Math.min(x | 0, SA - 2), p = y - i, q = x - j, o = (i * SA + j) * 3;
  for (let k = 0; k < 3; k++) out[k] = (sky[o + k]! * (1 - q) + sky[o + 3 + k]! * q) * (1 - p) + (sky[o + SA * 3 + k]! * (1 - q) + sky[o + SA * 3 + 3 + k]! * q) * p;
}

// ---- what is built once per region: height pyramids and how much sky each place sees.
export interface Prep { hi: Float32Array[]; av: Float32Array[]; open: Float32Array; ox: Float32Array; oy: Float32Array; bound: Float32Array }
export function prepare(r: Region, look: Look): Prep {
  const { n, dx } = r, bound = plane(n), h = plane(n), names = COVERS.filter(c => r.cover[c]);
  for (let i = 0; i < n * n; i++) { h[i] = r.rock[i]! + r.soil[i]! + r.ice[i]!; let b = 0.35 * dx * 0.25; for (const c of names) { const w = r.cover[c]![i]!; if (w <= 0.01) continue; const m = look.cover[c]; b = Math.max(b, m.tree ? m.tree[1] * 1.25 : 0, (m.f?.stone ?? LIES[c]?.stone ?? 0) * 0.5); } bound[i] = b; }
  // room for ledges and joints only where the ground is steep enough to have them
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, sx = h[y * n + Math.min(n - 1, x + 1)]! - h[y * n + Math.max(0, x - 1)]!, sy = h[Math.min(n - 1, y + 1) * n + x]! - h[Math.max(0, y - 1) * n + x]!, s = Math.hypot(sx, sy) / 2 / dx; bound[i] = bound[i]! + look.rock.rough * Math.min(dx * 3, 60) * (s > 0.1 ? 1 : 0.4) + (s > 0.18 ? Math.min(4, s) * faceMost((r.cover.ice?.[i] ?? 0) > 0.4 ? look.iceFace : look.face) * smooth(0.3, 0.9, s + 0.3) + 1.2 : 1.3); }
  const m0 = plane(n), m1 = new Float32Array(n * n); for (let i = 0; i < n * n; i++) m1[i] = Math.max(h[i]! + bound[i]!, r.water[i]! + 0.3);
  const m2 = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = y * n; let b = m1[o + x]!; for (let p = Math.max(0, x - 2); p <= Math.min(n - 1, x + 2); p++) { const q = m1[o + p]!; if (q > b) b = q; } m2[o + x] = b; }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let b = -1e9; for (let p = Math.max(0, y - 2); p <= Math.min(n - 1, y + 2); p++) { const q = m2[p * n + x]!; if (q > b) b = q; } m0[y * n + x] = b; }
  if (r.vol) { const v = r.vol, z = v.z0 + v.nz * v.s; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const X = (x + 0.5) * dx, Y = (y + 0.5) * dx; if (X > v.x0 - dx && Y > v.y0 - dx && X < v.x0 + v.nx * v.s + dx && Y < v.y0 + v.ny * v.s + dx) m0[y * n + x] = Math.max(m0[y * n + x]!, z); } }
  const hi = [m0], av = [h]; for (let m = n >> 1; m >= 1; m >>= 1) { const a = hi[hi.length - 1]!, c = av[av.length - 1]!, p = plane(m), q = plane(m); for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) { const o = 2 * y * 2 * m + 2 * x, e = o + 2 * m; p[y * m + x] = Math.max(a[o]!, a[o + 1]!, a[e]!, a[e + 1]!); q[y * m + x] = (c[o]! + c[o + 1]! + c[e]! + c[e + 1]!) / 4; } hi.push(p); av.push(q); }
  // horizon in 16 directions, steps growing with distance and read from the matching mean level
  const N = n >> 1, open = plane(N), ox = plane(N), oy = plane(N);
  return { hi, av, open, ox, oy, bound };
}
/** Rows y0..y1 of the open-sky maps. */
export function horizon(r: Region, p: Prep, y0: number, y1: number): void {
  const { n, dx } = r, { av, open, ox, oy } = p, N = n >> 1, D = dx * 2, NA = 16, S = Array.from({ length: NA }, (_, k) => [Math.cos((k + 0.5) / NA * 6.2831853), Math.sin((k + 0.5) / NA * 6.2831853)] as const);
  for (let y = y0; y < y1; y++) for (let x = 0; x < N; x++) { const X = (x + 0.5) * D, Y = (y + 0.5) * D, z0 = av[1]![y * N + x]!; let s = 0, u = 0, w = 0; for (let k = 0; k < NA; k++) { const ca = S[k]![0], sa = S[k]![1]; let m = 0; for (let t = D * 1.5; t < n * dx * 0.4; t *= 1.6) { const L = clamp(Math.floor(Math.log2(t * 0.3 / dx)), 1, av.length - 2), g = dx * 2 ** L, Ng = n >> L, i = clamp(Math.floor((X + ca * t) / g), 0, Ng - 1), j = clamp(Math.floor((Y + sa * t) / g), 0, Ng - 1), q = (av[L]![j * Ng + i]! - z0) / t; if (q > m) m = q; } const c2 = 1 / (1 + m * m); s += c2; u += c2 * ca; w += c2 * sa; } open[y * N + x] = s / NA; ox[y * N + x] = u / NA; oy[y * N + x] = w / NA; }
}

export const COUNT = { rays: 0, skips: 0, fine: 0, detail: 0, shadow: 0 };
export class Drawer {
  r: Region; p: Prep; k: Look; l: Light; v: View; size: number; levels: number; names: Cover[]; mats: Mat[]; cv: Float32Array[]; w = new Float64Array(16); time: number; hz: Float64Array;
  constructor(r: Region, p: Prep, k: Look, l: Light, v: View) { this.r = r; this.p = p; this.k = k; this.l = l; this.v = v; this.size = r.n * r.dx; this.levels = p.hi.length - 1; this.names = COVERS.filter(c => r.cover[c] && c !== 'foam');   // foam lies on liquid only
    this.mats = this.names.map(c => k.cover[c]); this.cv = this.names.map(c => r.cover[c]!); this.time = v.time ?? 0; this.hz = new Float64Array(6); this.iceAt = this.names.indexOf('ice'); this.F = { ...k.floor }; }
  /** Place in the map that stands for (x, y), in hx, hy: mirrored round for closed country, by the shared rule past the edge of an open one (terrain/edge.ts). */
  hx = 0; hy = 0;
  go(x: number, y: number): void { if (this.r.outside === 'edge') { past({ size: this.size, low: this.r.band?.low, high: this.r.band?.high, seed: this.r.seed }, x, y); this.hx = clamp(home.x, 0, this.size * 0.999999); this.hy = clamp(home.y, 0, this.size * 0.999999); } else { this.hx = this.fold(x); this.hy = this.fold(y); } }
  wet(x: number, y: number): number { this.go(x, y); return this.waterAt(this.hx, this.hy); }
  fold(x: number): number { const S = this.size; let q = x / (2 * S); q -= Math.floor(q); q *= 2 * S; return q < S ? q : 2 * S - q; }
  bil(a: Float32Array, x: number, y: number, n = this.r.n, dx = this.r.dx): number { x = clamp(x / dx - 0.5, 0, n - 1.001); y = clamp(y / dx - 0.5, 0, n - 1.001); const i = x | 0, j = y | 0, p = x - i, q = y - j, o = j * n + i; return (a[o]! * (1 - p) + a[o + 1]! * p) * (1 - q) + (a[o + n]! * (1 - p) + a[o + n + 1]! * p) * q; }
  /** Mapped ground: smooth spline near, mean pyramid far. x, y already folded. */
  base(x: number, y: number, fp: number): number {
    const { n, dx } = this.r, av = this.p.av; if (fp > 2 * dx) { const L = Math.min(Math.floor(Math.log2(fp / dx)), this.levels - 3); return this.bil(av[L]!, x, y, n >> L, dx * 2 ** L); }
    const a = av[0]!, X = clamp(x / dx - 0.5, 1, n - 2.001), Y = clamp(y / dx - 0.5, 1, n - 2.001), i = X | 0, j = Y | 0, p = X - i, q = Y - j, p1 = 1 - p, q1 = 1 - q, w0 = p1 * p1 * p1 / 6, w1 = (3 * p * p * p - 6 * p * p + 4) / 6, w3 = p * p * p / 6, w2 = 1 - w0 - w1 - w3, o = (j - 1) * n + i - 1;
    const R = (k: number) => a[k]! * w0 + a[k + 1]! * w1 + a[k + 2]! * w2 + a[k + 3]! * w3, v0 = q1 * q1 * q1 / 6, v1 = (3 * q * q * q - 6 * q * q + 4) / 6, v3 = q * q * q / 6;
    return R(o) * v0 + R(o + n) * v1 + R(o + 2 * n) * (1 - v0 - v1 - v3) + R(o + 3 * n) * v3;
  }
  /** Ground with everything finer than the map. Fills w (cover weights), occ (how hidden from the sky), tone (per stone or tree). */
  occ = 1; leaf = 0; wood = 0; tone = 0; stone = 0; tree = 0; steep = 0;
  ground(x: number, y: number, fp: number, ray = -1e9): number {
    this.go(x, y); const X = this.hx, Y = this.hy, { dx } = this.r, b = this.base(X, Y, fp); if (ray > b) { const n = this.r.n, e = b + this.p.bound[Math.min(n - 1, Y / dx | 0) * n + Math.min(n - 1, X / dx | 0)]!; if (ray > e) { this.wood = 0; this.steep = 0; return e; } }   // far above all detail: only the clearance is wanted
    COUNT.detail++; this.occ = 1; this.tone = 0; this.stone = 0; this.tree = 0; this.lies = 0;
    const e = Math.max(dx, fp), ec = Math.max(fp, dx), h_ = 0.6 * e, sl = Math.hypot(this.base(X + h_, Y, ec) - this.base(X - h_, Y, ec), this.base(X, Y + h_, ec) - this.base(X, Y - h_, ec)) / (2 * h_), w = this.w, F = this.F, K = this.k; this.steep = sl;
    const edge = fp < 12 ? 0.26 * smooth(12, 6, fp) * n2(x / 23, y / 23, 5) + (fp < 2.6 ? 0.2 * smooth(2.6, 1.3, fp) * n2(x / 5.3, y / 5.3, 6) : 0) + (fp < 0.45 ? 0.16 * smooth(0.45, 0.22, fp) * n2(x / 0.9, y / 0.9, 7) : 0) + (fp < 0.09 ? 0.14 * smooth(0.09, 0.045, fp) * n2(x / 0.17, y / 0.17, 8) : 0) : 0; let rest = 1, tr = 0, h = 0; F.stone = F.cover = F.sharp = F.shrubs = F.tuft = F.rough = 0;
    const lay = (f: Partial<Floor>, u: number) => { const g = K.floor; F.stone += u * (f.stone ?? g.stone); F.cover += u * (f.cover ?? g.cover); F.sharp += u * (f.sharp ?? g.sharp); F.shrubs += u * (f.shrubs ?? g.shrubs); F.tuft += u * (f.tuft ?? g.tuft); F.rough += u * (f.rough ?? g.rough); };
    // covers lie over each other in order; plants thin out, only wet and loose ground has edges, and those are ragged down to a hand's width
    for (let i = this.cv.length - 1; i >= 0; i--) { const c = this.bil(this.cv[i]!, X, Y), m = this.mats[i]!, name = this.names[i]!; if (m.tree) { tr = c > 0.004 ? stand(c, x, y, sl, K.wood.seed + 50, fp) : 0; const u = Math.min(1, tr * 1.15) * rest; w[i] = u; rest -= u; lay({ ...LIES[name], ...m.f }, u); continue; } const green = name === 'grass' || name === 'reed', soft = fp > 40 ? 0.5 : 0.3, q = c <= 0.01 ? 0 : c >= 0.99 ? 1 : green ? clamp(c * (1 + 0.22 * edge), 0, 1) : smooth(0.5 - soft, 0.5 + soft, c + 0.45 * edge), u = q * rest; w[i] = u; rest -= u; lay({ ...LIES[name], ...m.f }, u); }
    w[15] = rest; lay({}, rest); if (K.barren) F.tuft = F.shrubs = tr = 0;
    for (let l = Math.min(dx * 3, 60), k = 0; l > fp * 1.6 && l > 2; l *= 0.47, k++) { const q = smooth(1.6, 3.5, l / fp), z = n2(x / l + k * 3.7, y / l + k * 7.9, 40 + k); h += q * (0.5 * F.rough + 0.55 * rest * this.k.rock.rough * smooth(0.05, 0.7, sl + 0.12)) * l * 0.32 * (sl > 0.5 && rest > 0.4 ? 0.5 - Math.abs(z) * 0.75 : z) * (rest > 0.4 && sl > 0.6 && l < 12 ? 0.35 : 1); }
    const flat = smooth(1.0, 0.55, sl); if (flat > 0 && fp < 1.6 || !(ray > -1e8)) { floorAt(F, x, y, sl, 0, fp); h += T0.h * flat; this.lies = flat; this.occ = 1 - flat * (1 - T0.occ); }
    let st = 0; this.crack = 0; const ii = this.iceAt; if (ii >= 0 && this.bil(this.cv[ii]!, X, Y) > 0.4) { if (fp < 5) { const c = this.cracks(x, y, fp); if (c > 0) { h -= c; this.crack = c; this.occ *= Math.exp(-c / 9); } } if (fp < 8) h += 0.7 * this.streak(x, y, 60, 5, 640) * w[ii]! * smooth(8, 3, fp);
      if (fp < 0.6) { // melting ice close by: sharp hummocks, melt runnels down the flow, stones let down onto it
        const k = w[ii]! * smooth(0.6, 0.25, fp), a = n2(x / 3.1, y / 3.1, 645), b = n2(x / 0.9, y / 0.9, 646), rn = this.streak(x, y, 34, 2.6, 647), run = smooth(0.16, 0.02, Math.abs(rn)); h += k * (0.42 * (0.7 - Math.abs(a) * 1.5) + 0.13 * (0.6 - Math.abs(b) * 1.3) - 0.55 * run); this.crack = Math.max(this.crack, k * run * 3.2); st = Math.max(st, 0.10 * k * smooth(0.1, 1.0, n2(x / 13, y / 13, 648))); } }
    void st; this.wood = tr; if (tr > 0.004) { canopy(K.wood, x, y, tr, fp); if (TR.kind) { h = Math.max(h, TR.h); this.tree = TR.kind; this.tone = TR.tone; this.lies = 0; this.occ = 0.92; } else this.occ *= TR.floor; }
    return b + h;
  }
  /** Way of flow and brokenness of the ice at a folded place. */
  private at(x: number, y: number): [number, number, number] { this.go(x, y); return this.way(this.hx, this.hy); }
  private way(x: number, y: number): [number, number, number] { const a = this.bil(this.r.vx, x, y), b = this.bil(this.r.vy, x, y), l = Math.hypot(a, b); return l > 0.05 ? [a / l, b / l, this.bil(this.r.silt, x, y)] : [0, 0, 0]; }
  /** Noise drawn out along the flow: each cell keeps its own direction, neighbours are blended. */
  streak(x: number, y: number, along: number, across: number, s: number): number { const C = along * 1.5, u = x / C - 0.5, v = y / C - 0.5, i0 = Math.floor(u), j0 = Math.floor(v), a = smooth(0, 1, u - i0), b = smooth(0, 1, v - j0); let sum = 0, w2 = 0; for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const cx = (i0 + i + 0.5) * C, cy = (j0 + j + 0.5) * C, [p, q] = this.at(cx, cy); const w = (i ? a : 1 - a) * (j ? b : 1 - b), h = h2(i0 + i, j0 + j, s) & 1023; if (!p && !q) continue; sum += w * n2(((x - cx) * p + (y - cy) * q) / along + h, ((y - cy) * p - (x - cx) * q) / across + h * 0.37, s); w2 += w * w; } return w2 ? sum / Math.sqrt(w2) : 0; }
  /** Crevasses: open cracks across the flow where the ice is pulled apart; returns depth, m. 20 to 30 m deep, 30 to 90 m apart (measured on temperate ice). */
  private cracks(x: number, y: number, fp: number): number { let d = 0; for (let k = 0; k < 2; k++) { const C = k ? 26 : 58, W = k ? 1.5 : 3.6; if (fp > W * 1.6) continue; const i0 = Math.floor(x / C), j0 = Math.floor(y / C); for (let j = j0 - 1; j < j0 + 2; j++) for (let i = i0 - 1; i < i0 + 2; i++) { const h = h2(i, j, 700 + k), cx = (i + (h & 255) / 255) * C, cy = (j + ((h >>> 8) & 255) / 255) * C, [p, q, c] = this.at(cx, cy); if (c < 0.12 + 0.75 * ((h >>> 16) & 255) / 255) continue; const u = (x - cx) * p + (y - cy) * q, v = (y - cy) * p - (x - cx) * q, L = C * (0.45 + 0.5 * c), t = v / L; if (Math.abs(t) >= 1) continue; const bend = u + 0.10 * L * t * t - 0.9 * n2(v / 9, h & 63, 9), w = W * (0.35 + 0.9 * c) * (1 - t * t), e = Math.abs(bend) / w; if (e < 1) d = Math.max(d, (k ? 9 : 24) * Math.min(1, w / 2) * (1 - e ** 1.5)); } } return d; }
  crack = 0; lies = 0; F: Floor;
  waterAt(X: number, Y: number): number { const { n, dx, water: a } = this.r, x = clamp(X / dx - 0.5, 0, n - 1.001), y = clamp(Y / dx - 0.5, 0, n - 1.001), i = x | 0, j = y | 0, o = j * n + i, p = x - i, q = y - j, s = a[o]!, t = a[o + 1]!, u = a[o + n]!, w = a[o + n + 1]!; if (s < DRY / 2 || t < DRY / 2 || u < DRY / 2 || w < DRY / 2) return DRY; return (s * (1 - p) + t * p) * (1 - q) + (u * (1 - p) + w * p) * q; }
  solid(x: number, y: number, z: number): number { const v = this.r.vol; if (!v) return -1e9; const a = (x - v.x0) / v.s, b = (y - v.y0) / v.s, c = (z - v.z0) / v.s; if (a < 0 || b < 0 || c < 0 || a >= v.nx - 1 || b >= v.ny - 1 || c >= v.nz - 1) return -1e9; const i = a | 0, j = b | 0, k = c | 0, p = a - i, q = b - j, s = c - k, o = (k * v.ny + j) * v.nx + i, d = v.d, e = o + v.nx, f = o + v.nx * v.ny, g = f + v.nx; return ((d[o]! * (1 - p) + d[o + 1]! * p) * (1 - q) + (d[e]! * (1 - p) + d[e + 1]! * p) * q) * (1 - s) + ((d[f]! * (1 - p) + d[f + 1]! * p) * (1 - q) + (d[g]! * (1 - p) + d[g + 1]! * p) * q) * s; }
  rockAt(x: number, y: number, z: number, fp: number): number { const s = this.solid(x, y, z); if (s < -1e8) return s; let q = 0; for (let l = 9, k = 0; l > fp * 2 && k < 7; l *= 0.45, k++) q += l * 0.10 * n2((x + z * 0.31) / l, (y * 0.8 + z * 1.7) / l, 60 + k); return s + q * 0.6; }
  /** Which solid stands here, if any: rock where it is bare, ice where ice is. Call after ground(). */
  private solidOf(): Rock | null { if (this.steep < 0.62 || this.tree) return null; if (this.iceAt >= 0 && this.w[this.iceAt]! > 0.5) return this.k.iceFace; return this.w[15]! > 0.25 ? this.k.face : null; }
  /** Clearance over ground, with walls asked as solids. */
  over(x: number, y: number, z: number, fp: number, ray = -1e9): number { const c = z - this.ground(x, y, fp, ray), R = this.solidOf(), g = R ? solidGap(R, c, this.steep, x, y, z, fp) : c; this.trunk = false; if (this.wood > 0.004 && c > 0) { const t = treeGap(this.k.wood, x, y, c, this.wood, fp); if (t < g) { this.trunk = true; return t; } } return g; }
  trunk = false;
  /** Nearest surface from t0; what: 0 none, 1 ground, 2 water, 3 rock volume. Curved ground by its drop below the ray. */
  what = 0; iceAt = -1;
  hit(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, t0: number, t1: number, alpha: number, shadow: boolean): number {
    const { hi } = this.p, D = this.r.dx, n = this.r.n, h2_ = (1 - dz * dz) / (2 * this.r.R), S = this.size, mir = this.r.outside === 'mirror', vol = !!this.r.vol; let t = t0, L = Math.min(5, this.levels); this.what = 0; COUNT.rays++;
    let back = t0; const zAt = (q: number) => oz + dz * q + q * q * h2_;
    for (let guard = 0; guard < 4000 && t < t1; guard++) {
      const x = ox + dx * t, y = oy + dy * t, s = D * 2 ** L, ix = Math.floor(x / s), iy = Math.floor(y / s), z = zAt(t); if (dz > 0 && z > hi[this.levels]![0]!) return -1;
      const ex = dx > 0 ? ((ix + 1) * s - ox) / dx : dx < 0 ? (ix * s - ox) / dx : 1e30, ey = dy > 0 ? ((iy + 1) * s - oy) / dy : dy < 0 ? (iy * s - oy) / dy : 1e30; let te = Math.min(ex, ey, t1); if (te <= t) te = t + s * 1e-4; te += s * 1e-5;
      const m = n >> L; let cx = ix, cy = iy; if (mir) { cx = ((ix % (2 * m)) + 2 * m) % (2 * m); if (cx >= m) cx = 2 * m - 1 - cx; cy = ((iy % (2 * m)) + 2 * m) % (2 * m); if (cy >= m) cy = 2 * m - 1 - cy; } let far = -1e9; if (!mir && (ix < 0 || iy < 0 || ix >= m || iy >= m)) { this.go((ix + 0.5) * s, (iy + 0.5) * s); cx = clamp(Math.floor(this.hx / s), 0, m - 1); cy = clamp(Math.floor(this.hy / s), 0, m - 1); for (let q = Math.max(0, cy - 1); q <= Math.min(m - 1, cy + 1); q++) for (let p = Math.max(0, cx - 1); p <= Math.min(m - 1, cx + 1); p++) far = Math.max(far, hi[L]![q * m + p]!); }
      const top = Math.max(far, hi[L]![cy * m + cx]!); if (Math.min(z, zAt(te)) > top) { COUNT.skips++; back = t; t = te; if (L < this.levels - 2) L++; continue; }
      if (dz < 0 && z > top) { const tt = (z - top) / -dz * 0.98; if (tt > s * 0.02) { back = t; t = Math.min(te, t + tt); if (L > 0) L--; continue; } }
      if (L > 0 && alpha * t < s) { L--; continue; }
      let p = t, f0 = 1; while (p < te) {
        COUNT.fine++; const fp = Math.max(alpha * p, 0.002), X = ox + dx * p, Y = oy + dy * p, Z = zAt(p), g = this.over(X, Y, Z, shadow ? fp * 1.5 : fp, Z), wa = this.wet(X, Y); let c = Math.min(g, Z - wa); let rk = -1e9; if (vol) { rk = this.rockAt(X, Y, Z, fp); if (rk > -1e8) c = Math.min(c, -rk); }
        if (c < 0) {
          if (shadow) return p; let a = p > t ? Math.max(t0, p - f0) : back, b = p; for (let k = 0, m = p > t ? 7 : 7 + Math.max(0, Math.ceil(Math.log2((p - back) / Math.max(fp, 0.5)))); k < m; k++)   // first sample already under: go back to where the ray was last known clear
            { const q = (a + b) / 2, U = ox + dx * q, V = oy + dy * q, W = zAt(q), G = Math.min(this.over(U, V, W, fp), W - this.wet(U, V)); if (G < 0 || vol && this.rockAt(U, V, W, fp) > 0) b = q; else a = q; }
          const U = ox + dx * b, V = oy + dy * b, W = zAt(b), G = W - this.over(U, V, W, fp), wt = this.wet(U, V); this.what = vol && this.rockAt(U, V, W, fp) > 0 && W > Math.max(G, wt) ? 3 : wt > G ? 2 : 1; return b;
        }
        f0 = Math.min(Math.max(fp * (shadow ? 1.2 : 0.7), c * 0.42, shadow ? D * 0.04 : 0), Math.max(D * 0.5, fp * 0.7)); p += f0;
      }
      back = t; t = Math.max(te, p); if (L < this.levels - 2) L++;
    }
    void S; return -1;
  }
  haze(dx: number, dy: number, dz: number, t: number, c: RGB): void {
    const s = this.l.sun, hz = this.l.haze, y = (Math.sign(dz) * Math.sqrt(Math.abs(dz)) + 1) / 2 * (HE - 1), q = Math.hypot(dx, dy) * Math.hypot(s[0], s[1]), x = Math.acos(clamp(q > 1e-6 ? (dx * s[0] + dy * s[1]) / q : 1, -1, 1)) / Math.PI * (HA - 1), z = Math.cbrt(clamp(t / HMAX, 0, 1)) * (HD - 1), i = Math.min(y | 0, HE - 2), j = Math.min(x | 0, HA - 2), k = Math.min(z | 0, HD - 2), a = y - i, b = x - j, e = z - k, o = this.hz; o.fill(0);
    for (let m = 0; m < 8; m++) { const w = (m & 1 ? a : 1 - a) * (m & 2 ? b : 1 - b) * (m & 4 ? e : 1 - e); if (w <= 0) continue; const p = (((i + (m & 1)) * HA + j + ((m >> 1) & 1)) * HD + k + (m >> 2)) * 6; for (let u = 0; u < 6; u++) o[u]! += w * hz[p + u]!; }
    for (let u = 0; u < 3; u++) c[u] = c[u]! * o[u + 3]! + o[u]!;
  }
  bedColour(x: number, y: number, z: number, out: RGB): number { const r = this.r, b = r.beds!, P = r.bedPeriod ?? b[b.length - 1]!.top; let s = z - (r.dip ? x * r.dip[0] + y * r.dip[1] : 0) + 1.5 * n2(x / 90, y / 90, 71); s -= Math.floor(s / P) * P; let i = 0; while (i < b.length - 1 && b[i]!.top < s) i++; const f = 0.86 + 0.16 * n2(s * 0.9, 0.5 + x * 0.004, 72) + 0.08 * n2(s * 4, x * 0.01, 73); for (let k = 0; k < 3; k++) out[k] = b[i]!.rgb[k]! * f; return b[i]!.hard; }
  private al: RGB = [0, 0, 0]; private bd: RGB = [0, 0, 0]; private rf: RGB = [0, 0, 0];
  /** Colour under the liquid or in the open at a ground point already evaluated by ground(). wet 0..1 darkens. */
  paint(x: number, y: number, z: number, fp: number, wet: number, steep: number): RGB {
    const c = this.al, w = this.w; c[0] = c[1] = c[2] = 0; const tone = this.tone, spot = (l: number, s: number) => l > fp * 2 ? n2(x / l, y / l, s) : 0;
    this.crack = this.tree ? 0 : this.crack; if (this.tree) { const i = this.names.indexOf('forest'), m = this.mats[i >= 0 ? i : 0]!, q = clamp(0.38 + 0.5 * tone + 0.25 * spot(m.l, 21), 0, 1), f = 1.5 * (1 + 0.3 * this.leaf), v = TR.seen; leafTint(LEAF);    // leaves are brighter than the canopy they make: spectra are of whole canopies
      for (let k = 0; k < 3; k++) c[k] = mix(m.a[k]!, m.b[k]!, q) * LEAF[k]! * (v > 0 ? f : 1); return c; }
    const add = (m: Mat, u: number, s: number) => { const q = clamp(0.42 + 0.09 * spot(m.l, s) + 0.06 * spot(m.l * 0.21, s + 1) + 0.07 * spot(m.l * 0.05, s + 5) + 0.12 * spot(m.l * 5, s + 2), 0, 1), f = 1 + 0.06 * spot(0.5, s + 3) + 0.08 * spot(0.06, s + 4) + 0.08 * spot(0.012, s + 6); for (let k = 0; k < 3; k++) c[k]! += u * mix(m.a[k]!, m.b[k]!, q) * f; };
    for (let i = 0; i < this.cv.length; i++) if (w[i]! > 0.004) { if (this.mats[i]!.tree) { add(this.k.cover.soil, w[i]! * 0.3, 190); add(this.k.cover.grass, w[i]! * 0.55, 191); } else add(this.mats[i]!, w[i]!, 200 + i * 9); }
    if (w[15]! > 0.004) { if (this.r.beds) { this.bedColour(x, y, z, this.bd); const f = 1 + 0.08 * spot(3, 31) + 0.07 * spot(0.4, 32); for (let k = 0; k < 3; k++) c[k]! += w[15]! * this.bd[k]! * f; } else add(this.k.rock, w[15]!, 190); }
    const ii = this.iceAt; if (ii >= 0 && w[ii]! > 0.05) { // old ice: dirt in streaks along the flow, blue where it is fresh and deep
      const g = fp < 30 ? 0.6 * this.streak(x, y, 260, 16, 641) + 0.4 * this.streak(x, y, 90, 5, 642) * smooth(9, 4, fp) : 0.6 * this.streak(x, y, 420, 45, 643), f = w[ii]! * 0.42 * smooth(-0.3, 1.3, g); for (let k = 0; k < 3; k++) c[k] = c[k]! * (1 - f) + f * DIRT[k]!; }
    // what lies on open ground, and how a face is marked: the shared material
    const L = this.lies; if (L > 0.02) { const o = T0, sa = this.k.cover.sand.a, tu = this.k.cover.grass, st = L * o.stone, pl = L * o.plant, tf = L * o.tuft * (1 - o.stone), bare = L * w[15]! * 0.45 * o.sand, dk = 1 - L * 0.5 * o.crack; for (let k = 0; k < 3; k++) { let v = mix(c[k]!, sa[k]!, bare); v = mix(v, mix(tu.a[k]!, tu.b[k]!, 0.35) * 1.3 * (1 + 0.5 * o.leaf * o.plant), tf * (1 - 0.0)); v = mix(v, mix(this.k.pebble[k]!, c[k]!, 0.45) * (1 + 0.8 * o.tone), st); c[k] = mix(v, this.k.shrub[k]! * (1 + 0.7 * o.leaf), pl) * dk; } }
    const R = steep > 0.7 ? ii >= 0 && w[ii]! > 0.5 ? this.k.iceFace : w[15]! > 0.25 ? this.k.face : null : null; if (R) { const on = smooth(0.7, 1.2, steep) * (R === this.k.face ? w[15]! : w[ii]!); faceOut(R, x, y, z, Math.max(fp, 0.02)); faceTone(R, x, y, z, fp, 1 / Math.hypot(1, steep)); const ice = R === this.k.iceFace, f = 1 + on * ((ice ? 0.10 : 0.24) * F0.tone - (ice ? 0.12 : 0.42) * F0.crack - 0.55 * F0.run); for (let k = 0; k < 3; k++) c[k] = ice ? mix(c[k]!, BLUE[k]!, on * clamp(0.28 + 0.3 * F0.pale + 0.4 * F0.crack, 0, 0.8)) * f : c[k]! * f * (1 + on * 0.1 * F0.pale); }
    if (this.crack > 0.4) { const f = 1 - Math.exp(-this.crack / 5); for (let k = 0; k < 3; k++) c[k] = mix(c[k]!, BLUE[k]!, f); }
    if (wet > 0) for (let k = 0; k < 3; k++) c[k] = c[k]! * mix(1, 0.32 + 0.35 * c[k]!, wet); void steep; return c;
  }
  /** Light leaving a ground point, before haze. */
  shade(x: number, y: number, z: number, fp: number, what: number, jx: number, jy: number, seaDepth: number, out: RGB): void {
    const e = Math.max(fp * 0.9, 0.004), X = (this.go(x, y), this.hx), Y = this.hy; let nx: number, ny: number, nz = 1, steep: number, h0 = z;
    if (what === 3) { const d = Math.max(e, 0.05), q = this.rockAt(x, y, z, fp); nx = q - this.rockAt(x + d, y, z, fp); ny = q - this.rockAt(x, y + d, z, fp); nz = q - this.rockAt(x, y, z + d, fp); this.w.fill(0); this.w[15] = 1; this.occ = 1; this.tree = this.stone = 0; steep = 2; const a = clamp(-this.solid(x + 3 * nx / d, y + 3 * ny / d, z + 3 * nz / d) / 3, 0, 1); this.occ = 0.3 + 0.7 * a; }
    else { const a = this.ground(x + e, y, fp), b = this.ground(x, y + e, fp); h0 = this.ground(x, y, fp); nx = (h0 - a) / e; ny = (h0 - b) / e; steep = Math.hypot(nx, ny); if (what === 1 && !this.tree) { const g = this.over(x, y, z, fp); if (this.trunk && Math.abs(g) < 0.5 + 2 * fp) { // a crown: normal of the solid, light let through its leaves
        const q = Math.max(0.8 * fp, 0.02), kind = TR.kind, tone = TR.tone, lit = TR.lit, a = this.over(x + q, y, z, fp) - g, b = this.over(x, y + q, z, fp) - g, c = this.over(x, y, z + q, fp) - g; nx = a; ny = b; nz = c + 1e-9; this.tree = kind; this.tone = tone; this.leaf = 0; TR.kind = kind; TR.tone = tone; TR.lit = lit; TR.seen = 1; this.occ = 0.35 + 0.65 * lit; steep = 0; } } }
    if (what === 1 && !this.tree) { const R = this.solidOf(); if (R) { // walls: the solid's own gradient, in space; ledges on them stay ledges
        const q = Math.max(e, 0.03), g = this.over(x, y, z, fp), gx = this.over(x + q, y, z, fp) - g, gy = this.over(x, y + q, z, fp) - g, gz = this.over(x, y, z + q, fp) - g, l = Math.hypot(gx, gy, gz) || 1, up = gz / l; h0 = z; steep = Math.sqrt(Math.max(0, 1 - up * up)) / Math.max(up, 0.05); nx = gx / l; ny = gy / l; nz = up;
        if (up < 0.8) { const E = Math.max(this.r.dx, 3 * fp), ax = (this.base(Math.min(X + E, this.size), Y, fp) - this.base(Math.max(X - E, 0), Y, fp)) / (2 * E), ay = (this.base(X, Math.min(Y + E, this.size), fp) - this.base(X, Math.max(Y - E, 0), fp)) / (2 * E), d = 1 / Math.hypot(ax, ay, 1), t0 = smooth(0.8, 0.6, up), sx = this.r.outside === 'mirror' && Math.floor(x / this.size) & 1 ? -1 : 1, sy = this.r.outside === 'mirror' && Math.floor(y / this.size) & 1 ? -1 : 1, same = (-ax * sx * nx - ay * sy * ny + nz) * d, t = t0 * smooth(0.0, 0.45, same), N: [number, number, number] = [nx * (1 - t) - ax * sx * d * t, ny * (1 - t) - ay * sy * d * t, nz * (1 - t) + d * t]; faceNormal(R, x, y, z, fp, N, 0, t); nx = N[0]; ny = N[1]; nz = N[2]; this.ground(x, y, fp); this.occ *= 1 - 0.55 * F0.crack; } else this.ground(x, y, fp); } }
    const m = 1 / (Math.hypot(nx, ny, nz) || 1); nx *= m; ny *= m; nz *= m; const occ = this.occ, wl = this.waterAt(X, Y), wet = seaDepth > 0 ? 0.4 : wl > DRY / 2 ? smooth(0.5, 0.02, h0 - wl) : 0, c = this.paint(x, y, z, fp, wet, steep), s = this.l.sun, tree = this.tree;
    const D = this.r.dx * 2, N = this.r.n >> 1, op = this.bil(this.p.open, X, Y, N, D), bx = this.bil(this.p.ox, X, Y, N, D), by = this.bil(this.p.oy, X, Y, N, D);
    let ml = nx * s[0] + ny * s[1] + nz * s[2]; if (tree) ml = Math.max(0, 0.25 + 0.75 * ml) * 0.9; let vis = 0;
    if (ml > 0 && s[2] > 0) { const r = 0.0047, lx = s[0] + r * jx * s[1], ly = s[1] - r * jx * s[0], lz = s[2] + r * jy, o = Math.max(fp * 1.5, 0.01); COUNT.shadow++; vis = this.hit(x + nx * o, y + ny * o, z + Math.max(o, 0.5 * o), lx, ly, lz, o, 6e4, Math.max(fp / 60, 2e-4), true) < 0 ? 1 : 0; }
    const up = clamp(0.5 + 0.5 * nz + 0.5 * (nx * bx + ny * by), 0, 1.2), sky = op * up * occ, E = this.l.E, A = this.l.amb, bounce = (1 - op * up) * occ * 0.75 + 0.06 * occ, deep = seaDepth > 0 ? 1 : 0;
    for (let k = 0; k < 3; k++) { let l = E[k]! * ml * vis + A[k]! * sky + bounce * Math.min(c[k]! * 1.1 + 0.03, 0.9) * (E[k]! * Math.max(s[2], 0) * 0.55 + A[k]!); if (deep) l *= Math.exp(-this.kw[k]! * seaDepth / Math.max(0.65, s[2])); out[k] = c[k]! * l / Math.PI; }
  }
  private kw: RGB = [0, 0, 0]; private under: RGB = [0, 0, 0];
  ray(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, alpha: number, rnd: () => number, out: RGB): number {
    const t = this.hit(ox, oy, oz, dx, dy, dz, 0.02, 2.5e5, alpha, false), what = this.what; if (t < 0) { this.background(dx, dy, dz, out); this.spray(ox, oy, oz, dx, dy, dz, 1e5, out); return 1e9; }
    const x = ox + dx * t, y = oy + dy * t, z = oz + dz * t + t * t * (1 - dz * dz) / (2 * this.r.R), fp = Math.max(alpha * t, 0.002);
    if (what === 2) this.liquid(x, y, z, dx, dy, dz, fp, alpha, t, rnd, out); else this.shade(x, y, z, fp, what, rnd() * 2 - 1, rnd() * 2 - 1, 0, out);
    this.spray(ox, oy, oz, dx, dy, dz, t, out); this.haze(dx, dy, dz, t, out); return t;
  }
  /** Spray over falls and breakers: white drops thinning as a normal curve; depth along the ray in closed form, light once scattered. */
  spray(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, t: number, c: RGB): void { const M = this.r.mist; if (!M) return; for (const [x, y, z, R, k] of M) { const px = x - ox, py = y - oy, pz = (z - oz), b = px * dx + py * dy + pz * dz, q = px * px + py * py + pz * pz - b * b; if (q > 9 * R * R) continue; const erf = (v: number) => { const w = Math.abs(v), e = 1 - 1 / (1 + 0.278393 * w + 0.230389 * w * w + 0.000972 * w ** 3 + 0.078108 * w ** 4) ** 4; return v < 0 ? -e : e; }, u = 1.41421356 * R, tau = k * Math.exp(-q / (2 * R * R)) * R * 1.2533 * (erf((t - b) / u) + erf(b / u)), a = Math.exp(-tau), s = this.l.sun, m = dx * s[0] + dy * s[1] + dz * s[2], ph = 0.6 + 1.6 * Math.max(0, m) ** 6; for (let j = 0; j < 3; j++) c[j] = c[j]! * a + (1 - a) * (this.l.E[j]! * ph * 0.62 + this.l.amb[j]!) / Math.PI * 0.8; } }
  background(dx: number, dy: number, dz: number, out: RGB): void { skyAt(this.l.sky, this.l.sun, dx, dy, Math.max(dz, 0.0005), out); const s = this.l.sun, c = dx * s[0] + dy * s[1] + dz * s[2]; if (c > Math.cos(0.0047)) for (let k = 0; k < 3; k++) out[k]! += this.l.E[k]! / 6.94e-5; }
  private liquid(x: number, y: number, z: number, dx: number, dy: number, dz: number, fp: number, alpha: number, t: number, rnd: () => number, out: RGB): void {
    this.go(x, y); const X = this.hx, Y = this.hy, W = this.k.water, vx = this.bil(this.r.vx, X, Y), vy = this.bil(this.r.vy, X, Y), V = Math.hypot(vx, vy), bed = this.ground(x, y, fp), depth = Math.max(z - bed, 0.01), wi = (this.v.wind ?? 3) / 5;
    // waves: short ones carried by the current and wind; those smaller than the pixel only widen the mirror
    let sx = 0, sy = 0, lost = 0; const T = this.time, amp = W.waves * (0.018 * wi + 0.03 * Math.min(V, 3)) * smooth(0, 0.6, depth); const sw = W.swell ?? 0; for (let l = sw ? 42 : 7, k = sw ? -3 : 0; k < 8; k++, l *= 0.55) { const q = smooth(1.3, 3, l / fp), a = (k < 0 ? sw * 0.05 * smooth(0, 5, depth) : amp * (k < 2 ? 0.6 : 1) * 0.75); lost += (1 - q * q) * a * a * 1.2; if (q <= 0) continue; const u = (x - vx * T * 0.8) / l * (k < 0 ? 0.4 : 1) + k * 3.3 + T * 0.11, v = (y - vy * T * 0.8) / l + k * 1.7, d = 0.12, c = n2(u, v, 500 + k); sx += q * a * (n2(u + d, v, 500 + k) - c) / d * 0.33; sy += q * a * (n2(u, v + d, 500 + k) - c) / d * 0.33; }
    const j = Math.sqrt(lost); sx += j * (rnd() + rnd() + rnd() - 1.5) * 1.6; sy += j * (rnd() + rnd() + rnd() - 1.5) * 1.6; const m = 1 / Math.hypot(sx, sy, 1); let nx = -sx * m, ny = -sy * m, nz = m, c = -(dx * nx + dy * ny + dz * nz); if (c < 0.02) { nx = 0; ny = 0; nz = 1; c = Math.max(-dz, 0.01); }
    let rx = dx + 2 * c * nx, ry = dy + 2 * c * ny, rz = dz + 2 * c * nz; if (rz < 0.01) rz = 0.01; const F0 = ((W.ior - 1) / (W.ior + 1)) ** 2, st = Math.sqrt(Math.max(0, 1 - (1 - c * c) / (W.ior * W.ior))), rs = (c - W.ior * st) / (c + W.ior * st), rp = (W.ior * c - st) / (W.ior * c + st), F = clamp((rs * rs + rp * rp) / 2, F0 * 0.8, 1), rf = this.rf;
    const rt = this.hit(x, y, z + 0.02 + fp * 0.3, rx, ry, rz, 0.05 + fp, 2e4, Math.max(alpha * 3, 0.004), false); if (rt > 0 && this.what !== 2) { this.shade(x + rx * rt, y + ry * rt, z + rz * rt, fp + rt * 0.004, this.what, 0, 0, 0, rf); this.haze(rx, ry, rz, rt, rf); } else { skyAt(this.l.sky, this.l.sun, rx, ry, rz, rf); const s = this.l.sun, g = rx * s[0] + ry * s[1] + rz * s[2], v = 2.2e-5 + 4 * lost * 0.25; if (g > 0) { const e = Math.exp(-(1 - g) * 2 / v) / (Math.PI * v); for (let k = 0; k < 3; k++) rf[k]! += this.l.E[k]! * e * (j > 0.02 ? 0.35 : 1); } }
    const silt = this.bil(this.r.silt, X, Y) * (1 + (fp < 60 ? 0.18 * n2(x / 55 - 0.4 * vx, y / 55, 81) : 0)), path = depth / st, E = this.l.E, A = this.l.amb, sl = Math.max(this.l.sun[2], 0), kw = this.kw, u = this.under; for (let k = 0; k < 3; k++) kw[k] = W.ext[k]! + W.siltExt * silt * (k === 2 ? 1.35 : k ? 1 : 0.8);
    if (path * kw[1]! < 7) { const q = (Math.hypot(dx, dy) * depth / Math.max(st, 0.1) / W.ior); const l = Math.hypot(dx, dy) || 1, bx = x + dx / l * q * 0.8, by = y + dy / l * q * 0.8; const bz = this.ground(bx, by, fp); this.shade(bx, by, Math.min(bz, z - 0.01), fp, 1, 0, 0, depth, u); } else u[0] = u[1] = u[2] = 0;
    for (let k = 0; k < 3; k++) { const a = Math.exp(-kw[k]! * path), body = (W.scat[k]! + W.siltExt * silt * W.silt[k]! * 0.55) / kw[k]! * (E[k]! * sl * 0.92 + A[k]!) / Math.PI * 1.25; out[k] = F * Math.min(rf[k]!, 2.5) + (1 - F) * (u[k]! * a + body * (1 - a * Math.exp(-kw[k]! * depth / 0.8))); }
    const fo = this.r.cover.foam; if (fo) { const f = this.bil(fo, X, Y); if (f > 0.02) { const l = Math.max(V, 0.3), ax = vx / l, ay = vy / l, a = ((x * ax + y * ay) - V * T) / 2.6, b = (y * ax - x * ay) / 0.7, q = fp < 3 ? 0.55 * n2(a, b, 91) + 0.35 * n2(a * 2.7, b * 2.7, 92) + (fp < 0.3 ? 0.25 * n2(a * 9, b * 9, 93) : 0) : 0, g0 = smooth(0.55, 1.1, f * 1.35 + 0.42 * q) * 0.92, we = Math.max(this.r.dx, fp), wx = this.wet(x + we, y) - this.waterAt(X, Y), wy = this.wet(x, y + we) - this.waterAt(X, Y), fall = Math.max(Math.abs(wx), Math.abs(wy)) < 1e4 ? smooth(0.5, 1.6, Math.hypot(wx, wy) / we) : 0;
      // falling water: threads and curtains drawn out down the drop, moving with it
      const ac = x * -ay + y * ax, th = fall > 0 ? 0.5 * n2(ac / 5.5, z / 45 + T * 0.2, 94) + 0.4 * n2(ac / 1.7, z / 17 + T * 0.6, 95) * smooth(1.7, 0.6, fp) + 0.25 * n2(ac / 0.6, z / 7 + T, 96) * smooth(0.6, 0.2, fp) : 0, g = mix(g0, clamp(0.80 + 0.45 * th, 0.15, 1), fall), lit = mix(1, 0.72 + 0.30 * th, fall); for (let k = 0; k < 3; k++) out[k] = mix(out[k]!, lit * 0.72 * (E[k]! * sl + A[k]!) / Math.PI, g); } }
    void t;
  }
}
