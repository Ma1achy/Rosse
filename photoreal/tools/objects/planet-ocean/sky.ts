// Sky over the sea: clear air from ../planet-surfaces/air.ts, a simple marched cloud layer or two, baked into a dome for
// reflections, light on the sea, cloud shadows and haze. Stand-in: the sky belongs to planet-air and planet-clouds.
// Units: radiance and irradiance over the star's own irradiance; colours linear sRGB with the star as white.
import { type V3, clamp, dot, hash4, mix, noise, sat, smooth, unit } from '../planet-surfaces/core.ts';
import { AIR, Air } from '../planet-surfaces/air.ts';
import { VISIBLE, eye, planck } from '../planet-surfaces/materials.ts';
import { waterOptics } from '../planet-surfaces/sea.ts';
import { shared } from './pool.ts';

export interface CloudLayer { base: number; top: number; cover: number; /** m, size of the biggest lumps */ size: number; /** per m */ ext: number; /** 0 heaps, 1 even sheet, 2 fibres */ kind: number; seed: number; /** m drift */ dx: number; dy: number }
export interface SkyPlan { air: string; R: number; T: number; /** unit, local frame, z up */ sun: V3; radius: number; layers: CloudLayer[]; /** haze against the standard air */ haze: number; dome: Float32Array; shade: Float32Array; clear: Float32Array; hz: Float32Array; light: Float32Array; vol: Float32Array; eyeZ: number; /** reach of the haze table, m */ far: number }
AIR.titan = { top: 220e3, ray: 1.2e-6, hr: 20e3, mie: 4.5e-5, hm: 55e3, mieSlope: 1.4, ssa: um => 0.55 + 0.42 * smooth(0.4, 0.66, um), g: 0.62, ozone: 0, ground: 0.1 };   // haze depth 2.5 at 0.55 micron, dark in the blue (PRIOR)
export const DW = 1024, DH = 256, SN = 384, SH = 16000, CW = 96, CH = 64, HD = 40, HA = 24;
/** Two repeating blocks of noise, 128 a side with 8 cells: lumps, and their finer edge. */
export const VN = 128; const VOL: Float32Array = shared(2 * VN ** 3);
const wrapNoise = (x: number, y: number, z: number, c: number, s: number): number => { // gradient noise whose cells repeat after c
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = x - i, g = y - j, h = z - k, S5 = (t: number) => t * t * t * (t * (t * 6 - 15) + 10), u = S5(f), v = S5(g), w = S5(h); let r = 0; for (let q = 0; q < 8; q++) { const a = q & 1, b = q >> 1 & 1, d = q >> 2, H = hash4((i + a) % c, (j + b) % c, (k + d) % c, s), th = (H & 0xffff) / 65536 * 6.28318530718, cz = (H >>> 16) / 32768 - 1, sz = Math.sqrt(1 - cz * cz); r += (a ? u : 1 - u) * (b ? v : 1 - v) * (d ? w : 1 - w) * (sz * Math.cos(th) * (f - a) + sz * Math.sin(th) * (g - b) + cz * (h - d)); } return r * 5.24; };
/** Pool task: planes of the noise blocks. */
export function fillVol(V: Float32Array, i0: number, i1: number): void { for (let k = i0; k < i1; k++) for (let j = 0; j < VN; j++) for (let i = 0; i < VN; i++) { const n = (c: number, s: number) => wrapNoise(i / VN * c, j / VN * c, k / VN * c, c, s), o = (k * VN + j) * VN + i; V[o] = 0.62 * n(8, 1) + 0.36 * n(17, 2); V[VN ** 3 + o] = 0.21 * n(8, 3) + 0.12 * n(17, 4) + 0.07 * n(37, 5); } }
const vread = (V: Float32Array, b: number, x: number, y: number, z: number): number => { x = (x - Math.floor(x)) * VN; y = (y - Math.floor(y)) * VN; z = (z - Math.floor(z)) * VN; const i = x | 0, j = y | 0, k = z | 0, f = x - i, g = y - j, h = z - k, m = VN - 1, i0 = i & m, i1 = (i + 1) & m, j0 = (j & m) * VN, j1 = ((j + 1) & m) * VN, k0 = (k & m) * VN * VN + b, k1 = ((k + 1) & m) * VN * VN + b, L2 = (o: number) => V[o + i0]! + (V[o + i1]! - V[o + i0]!) * f, a = L2(k0 + j0), c = L2(k0 + j1), d = L2(k1 + j0), e = L2(k1 + j1), p = a + (c - a) * g; return p + (d + (e - d) * g - p) * h; };
export function planSky(o: { air?: string; R?: number; T?: number; sunEl: number; sunAz: number; layers?: CloudLayer[]; haze?: number; eyeZ?: number }): SkyPlan {
  const e = o.sunEl * Math.PI / 180, a = o.sunAz * Math.PI / 180, R = o.R ?? 6.371e6, z = o.eyeZ ?? 5; return { air: o.air ?? 'earth', R, T: o.T ?? 5778, sun: [Math.cos(e) * Math.cos(a), Math.cos(e) * Math.sin(a), Math.sin(e)], radius: 0.00465, layers: o.layers ?? [], haze: o.haze ?? 1, dome: shared(3 * DW * DH * 2), shade: shared(SN * SN), clear: shared(3 * CW * CH), hz: shared(6 * HD * HA), light: shared(16), vol: VOL, eyeZ: z, far: 1.6 * Math.sqrt(2 * R * z) + 4000 };
}
let A: Air | null = null, M: Float64Array, akey = ''; const NL = VISIBLE.length, L = new Float64Array(NL), Tr = new Float64Array(NL), V = new Float64Array(NL);
function air(s: SkyPlan): Air { const key = s.air + s.R + s.haze; if (A && akey === key) return A; akey = key; const k = AIR[s.air]!; A = new Air({ ...k, mie: k.mie * s.haze }, s.R, VISIBLE); const w = (um: number) => planck(um, s.T); M = eye(() => 1); void w; return A; }
/** Spectrum relative to the star to linear sRGB. */
const rgb = (v: Float64Array): V3 => { const o: V3 = [0, 0, 0]; for (let j = 0; j < 3; j++) for (let i = 0; i < NL; i++) o[j]! += M[j * NL + i]! * v[i]!; return o; };
/** Dome row to elevation: fine near the horizon. */ const elev = (v: number) => (v * v) * Math.PI / 2;

let vol = VOL;
/** Cloud water density 0..1 at a place, m. */
function dens(l: CloudLayer, x: number, y: number, z: number, fine: boolean): number {
  const h = (z - l.base) / (l.top - l.base); if (h <= 0 || h >= 1) return 0; x += l.dx; y += l.dy; const q = 1 / l.size, s = l.seed;
  if (l.kind === 2) { const c = 0.7 * noise(x * q * 0.35, y * q * 0.7, 0.4, s) + (fine ? 1 : 0.8) * [1, 2.1, 4.3, 9].reduce((a, f, i) => a + 0.5 * 0.72 ** i * noise(x * q * 0.45 * f + 0.6 * noise(x * q * 0.5, y * q * 0.5, 1, s + 4), y * q * 2.4 * f, 0.9 + i, s + 1 + i), 0); return sat((c - (1.6 - 2.6 * l.cover)) * 0.5) * Math.sin(Math.PI * h); }
  const e8 = q / 8, big = 0.7 * noise(x * q * 0.21, y * q * 0.21, 0.2, s + 5), prof = l.kind === 1 ? smooth(0, 0.12, h) * smooth(1, 0.5, h) : smooth(0, 0.07, h) * (1 - 0.75 * h), cut = 1.25 - 2.3 * l.cover; if ((1.9 + big - cut) * prof - (l.kind === 1 ? 0 : 0.55 * h) < 0) return 0;
  let d = (vread(vol, 0, x * e8 + 0.13 * s, y * e8, z * e8 * 1.1) + big - cut) * prof - (l.kind === 1 ? 0 : 0.55 * h);
  if (d < -0.35) return 0; if (fine) d += vread(vol, VN ** 3, x * e8 * 4.6, y * e8 * 4.6 + 0.3, z * e8 * 4.8) * (l.kind === 1 ? 0.7 : 1); d = sat(d * (l.kind === 1 ? 1.2 : 2.2)); return l.kind === 1 ? d : d * d * (3 - 2 * d);
}
const tau = (l: CloudLayer, x: number, y: number, z: number, s: V3, n: number, reach: number) => { let t = 0, p = 0; for (let i = 0; i < n; i++) { const b = reach * ((i + 1) / n) ** 1.6, m = (p + b) / 2; t += dens(l, x + s[0] * m, y + s[1] * m, z + s[2] * m, i < 2) * (b - p); p = b; } return t * l.ext; };
const hg = (c: number, g: number) => (1 - g * g) / (4 * Math.PI * (1 + g * g - 2 * g * c) ** 1.5);
const sunAt = (s: SkyPlan, z: number): V3 => { const a = air(s), r = s.R + z; a.sun(r, clamp(s.sun[2], -1, 1), V); return rgb(V); };
/** Clear sky by direction, read from the small table. */
export function clearSky(s: SkyPlan, d: V3): V3 { const el = Math.asin(clamp(d[2], 0, 1)), y = Math.min(Math.sqrt(el / (Math.PI / 2)) * (CH - 1), CH - 1.001), da = Math.acos(clamp((d[0] * s.sun[0] + d[1] * s.sun[1]) / (Math.hypot(d[0], d[1]) * Math.hypot(s.sun[0], s.sun[1]) + 1e-12), -1, 1)), x = Math.min(Math.sqrt(da / Math.PI) * (CW - 1), CW - 1.001), i = x | 0, j = y | 0, p = x - i, q = y - j, C = s.clear, o = 3 * (j * CW + i), o2 = o + 3 * CW, r: V3 = [0, 0, 0]; for (let c = 0; c < 3; c++) r[c] = (C[o + c]! * (1 - p) + C[o + 3 + c]! * p) * (1 - q) + (C[o2 + c]! * (1 - p) + C[o2 + 3 + c]! * p) * q; return r; }
/** Sky with cloud seen from height z0 at the middle of the frame. light[0..2] sun at the sea, [3..5] sky light on level water. */
export function skyRay(s: SkyPlan, z0: number, d: V3, steps: number, jit = 0.5): V3 {
  vol = s.vol; const out = clearSky(s, d); if (!s.layers.length) return out; if (d[2] < 0.0025) d = [d[0], d[1], 0.0025]; const mu = dot(d, s.sun), ph = [0, 1, 2].map(o => 0.75 * hg(mu, 0.8 * 0.5 ** o) + 0.25 * hg(mu, -0.25 * 0.5 ** o)); let T = 1; const acc: V3 = [0, 0, 0]; let wd = 0, ws = 0;
  for (const l of s.layers) {
    if (l.top <= z0) continue; const R = s.R, hit = (z: number) => { const b = (R + z0) * d[2], c = (R + z0) ** 2 - (R + z) ** 2; return -b + Math.sqrt(Math.max(b * b - c, 0)); }, t0 = Math.max(hit(Math.max(l.base, z0)), 0), t1 = Math.min(hit(l.top), t0 + 12 * (l.top - l.base) + 6 * l.size); if (t0 > 160e3) continue; const S = sunAt(s, (l.base + l.top) / 2), E = s.light, th = l.top - l.base, coarse = l.kind === 2 ? (t1 - t0) / 24 : 0; let t = t0 + jit * 20;
    for (let i = 0; i < 9 * steps && t < t1 && T > 0.01; i++) {
      const dt = coarse || Math.min(24 + 0.0045 * t, th / 7 / Math.max(d[2], 0.06)) * (96 / (steps + 32)); const x = d[0] * t, y = d[1] * t, z = z0 + d[2] * t + (d[0] * d[0] + d[1] * d[1]) * t * t / (2 * R), de = dens(l, x, y, z, true); if (de <= 0.001) { t += dt; continue; } const e = de * l.ext, a = Math.exp(-e * dt), h = (z - l.base) / (l.top - l.base), ta = tau(l, x, y, z, s.sun, 5, Math.min((l.top - z) / Math.max(s.sun[2], 0.12) + 30, 1.2 * l.size + 300)); let g = 0; for (let o = 0, k = 1; o < 3; o++, k *= 0.5) g += k * ph[o]! * Math.exp(-ta * 0.5 ** o) ; g += 0.17 / (1 + 0.09 * ta) * smooth(-0.03, 0.4, s.sun[2]);
      const up = mix(0.35, 1, h) * Math.exp(-0.25 * (1 - h) * de * l.ext * (l.top - l.base) * 0.12); for (let c = 0; c < 3; c++) acc[c]! += T * (1 - a) * (S[c]! * g + (E[3 + c]! * up * 0.9 + (E[c]! * s.sun[2] + E[3 + c]!) * 0.05) / Math.PI * 0.55); wd += T * (1 - a) * t; ws += T * (1 - a); T *= a; t += dt;
    }
  }
  const dk = s.light[8] || 1; if (ws <= 0) { const k = mix(dk, 1, smooth(0.02, 0.3, d[2])); return [out[0] * k, out[1] * k, out[2] * k]; } const D = wd / ws, fade = Math.exp(-D / (30000 / s.haze ** 0.8)), r: V3 = [0, 0, 0]; for (let c = 0; c < 3; c++) r[c] = out[c]! * T * mix(dk, 1, smooth(0.02, 0.3, d[2])) + (1 - T) * (acc[c]! / (1 - T) * fade + out[c]! * dk * (1 - fade)); return r;
}
/** Pool task 1: clear sky rows, then haze rows. */
export function fillClear(s: SkyPlan, i0: number, i1: number): void {
  const a = air(s), sh: V3 = unit([s.sun[0], s.sun[1], 0]); for (let j = i0; j < i1; j++) { if (j < CH) { const el = elev(j / (CH - 1)); for (let i = 0; i < CW; i++) { const da = Math.PI * (i / (CW - 1)) ** 2, c = Math.cos(da), q = Math.sin(da), e = Math.max(el, 0.0015), d: V3 = [Math.cos(e) * (sh[0] * c - sh[1] * q), Math.cos(e) * (sh[1] * c + sh[0] * q), Math.sin(e)]; a.segment([0, 0, s.R + 2], d, 0, 1e9, s.sun, L, Tr, 40); s.clear.set(rgb(L), 3 * (j * CW + i)); } continue; }
    // haze between the eye and the sea at a distance: S rgb, T rgb
    const h = j - CH, dist = s.far * (h / (HD - 1)) ** 2 + 0.5; for (let i = 0; i < HA; i++) { const da = Math.PI * i / (HA - 1), c = Math.cos(da), q = Math.sin(da), P: V3 = [dist * (sh[0] * c - sh[1] * q), dist * (sh[1] * c + sh[0] * q), 0], o: V3 = [0, 0, s.R + s.eyeZ], r = s.R / Math.sqrt(s.R * s.R + dist * dist), T3: V3 = [P[0] * r, P[1] * r, s.R * r], dd: V3 = [T3[0], T3[1], T3[2] - o[2]], len = Math.hypot(...dd); a.segment(o, unit(dd), 0, len, s.sun, L, Tr, 20); s.hz.set(rgb(L), 6 * (h * HA + i)); s.hz.set(rgb(Tr), 6 * (h * HA + i) + 3); } }
}
/** Haze in front of the sea at ground distance d, azimuth cosine to the sun: [S, T]. */
export const hzOut = new Float64Array(6);
export function haze(s: SkyPlan, d: number, ca: number): void { const y = Math.min(Math.sqrt(Math.max(d, 0) / s.far) * (HD - 1), HD - 1.001), x = Math.min(Math.acos(clamp(ca, -1, 1)) / Math.PI * (HA - 1), HA - 1.001), i = x | 0, j = y | 0, p = x - i, q = y - j; for (let c = 0; c < 6; c++) { const o = 6 * (j * HA + i) + c, u = o + 6 * HA; hzOut[c] = (s.hz[o]! * (1 - p) + s.hz[o + 6]! * p) * (1 - q) + (s.hz[u]! * (1 - p) + s.hz[u + 6]! * p) * q; } }
/** Light on the sea in clear air; call after fillClear. */
export function fillLight(s: SkyPlan): void { const a = air(s); a.sun(s.R + 2, s.sun[2], V, 0.0047); s.light.set(rgb(V), 0); a.skyE(s.sun[2], V); s.light.set(rgb(V), 3); }
/** Pool task 2: rows of the shadow map (from DH on, first), then dome rows. */
export function fillDome(s: SkyPlan, i0: number, i1: number): void {
  for (let j = i0; j < i1; j++) { if (j < DH) { const el = Math.max(elev((j + 0.5) / DH), 0.003), c = Math.cos(el), z = Math.sin(el); for (let i = 0; i < DW; i++) { const a = 2 * Math.PI * (i + 0.5) / DW; s.dome.set(skyRay(s, 2, [c * Math.cos(a), c * Math.sin(a), z], 36), 3 * (j * DW + i)); } continue; }
    vol = s.vol; const r = j - DH, dx = 2 * SH / SN; for (let i = 0; i < SN; i++) { const x = (i + 0.5) * dx - SH, y = (r + 0.5) * dx - SH; let t = 0; const S = s.sun, sz = Math.max(S[2], 0.05); for (const l of s.layers) { const n = 14, q = l.base / sz, w = (l.top - l.base) / sz; for (let k = 0; k < n; k++) { const m = q + w * (k + 0.5) / n; t += dens(l, x + S[0] * m, y + S[1] * m, S[2] * m, false) * l.ext * w / n; } } s.shade[r * SN + i] = Math.exp(-t * 0.75); } }
}
/** After the shadow map: how much of the sun reaches the sea on average, and with it the glow of haze under the cloud. */
/** Pool task: rows of the shadow map. */
export const fillShade = (s: SkyPlan, i0: number, i1: number): void => fillDome(s, DH + i0, DH + i1);
export function finishShade(s: SkyPlan): void { let m = 0; for (const x of s.shade) m += x; s.light[6] = m / s.shade.length; s.light[8] = 0.3 + 0.7 * s.light[6]!; }
/** Mip levels of the dome and the sky light under this very sky. */
export function finishDome(s: SkyPlan): void {
  let w = DW, h = DH, o = 0; const D = s.dome; while (h > 4) { const n = o + 3 * w * h, W2 = w >> 1, H2 = h >> 1; for (let j = 0; j < H2; j++) for (let i = 0; i < W2; i++) for (let c = 0; c < 3; c++) D[n + 3 * (j * W2 + i) + c] = 0.25 * (D[o + 3 * (2 * j * w + 2 * i) + c]! + D[o + 3 * (2 * j * w + 2 * i + 1) + c]! + D[o + 3 * ((2 * j + 1) * w + 2 * i) + c]! + D[o + 3 * ((2 * j + 1) * w + 2 * i + 1) + c]!); o = n; w = W2; h = H2; }
  const E: V3 = [0, 0, 0]; for (let j = 0; j < DH; j++) { const e0 = elev(j / DH), e1 = elev((j + 1) / DH), k = (Math.sin(e1) ** 2 - Math.sin(e0) ** 2) * Math.PI / DW; for (let i = 0; i < DW; i++) for (let c = 0; c < 3; c++) E[c]! += D[3 * (j * DW + i) + c]! * k; } s.light.set(E, 3); let m = 0; for (const x of s.shade) m += x; s.light[6] = m / s.shade.length;
}
export const dm = new Float64Array(3);
/** Dome radiance toward d (z up, z >= 0), blurred over `wid` rad. */
export function dome(s: SkyPlan, x: number, y: number, z: number, wid: number): void {
  const hor = Math.hypot(x, y), el = Math.atan2(Math.max(z, 0), hor), v = Math.sqrt(el / (Math.PI / 2)), a = Math.atan2(y, x) / (2 * Math.PI) + 1, tex = Math.max(2 * Math.PI * hor / DW, Math.PI * Math.max(v, 0.06) / DH), lod = clamp(Math.log2(Math.max(wid / tex, 1)), 0, 5), l0 = lod | 0, f = lod - l0; dm[0] = dm[1] = dm[2] = 0;
  let w = DW, h = DH, o = 0; for (let l = 0; l < l0; l++) { o += 3 * w * h; w >>= 1; h >>= 1; }
  for (let q = 0; q < 2; q++) { const k = q ? f : 1 - f; if (k > 0) { const px = a * w - 0.5, py = clamp(v * h - 0.5, 0, h - 1.001), i = Math.floor(px), j = py | 0, p = px - i, r = py - j, i0 = i % w, i1 = (i + 1) % w, D = s.dome; for (let c = 0; c < 3; c++) dm[c]! += k * ((D[o + 3 * (j * w + i0) + c]! * (1 - p) + D[o + 3 * (j * w + i1) + c]! * p) * (1 - r) + (D[o + 3 * ((j + 1) * w + i0) + c]! * (1 - p) + D[o + 3 * ((j + 1) * w + i1) + c]! * p) * r); } o += 3 * w * h; w >>= 1; h >>= 1; }
}
/** Share of the sun that gets through the cloud to a place on the sea. */
export function sunShare(s: SkyPlan, x: number, y: number): number { if (!s.layers.length) return 1; const k = SN / (2 * SH), px = (x + SH) * k - 0.5, py = (y + SH) * k - 0.5; if (px < 0 || py < 0 || px > SN - 1.001 || py > SN - 1.001) return s.light[6]!; const i = px | 0, j = py | 0, p = px - i, q = py - j, o = j * SN + i, D = s.shade; return (D[o]! * (1 - p) + D[o + 1]! * p) * (1 - q) + (D[o + SN]! * (1 - p) + D[o + SN + 1]! * p) * q; }
/** Colour of the water: diffuse reflectance rgb of deep water with pigment C mg/m3, and absorption rgb per m. */
export function waterRgb(s: SkyPlan, C: number, silt = 0): { R: V3; a: V3; bubble: V3 } {
  air(s); const r = new Float64Array(NL), a = new Float64Array(NL), b = new Float64Array(NL); for (let i = 0; i < NL; i++) { const w = waterOptics(VISIBLE[i]!, C), bb = w.bb + silt * 0.02, aa = w.a + silt * 0.05 * Math.exp(-9 * (VISIBLE[i]! - 0.44)), R = 0.33 * bb / (aa + bb), B = 0.33 * (bb + 0.12) / (aa + bb + 0.12); r[i] = 0.52 * R / (1 - 0.48 * R); b[i] = 0.52 * B / (1 - 0.48 * B); a[i] = Math.exp(-1.5 * (aa + bb)); }
  const pos = (v: V3) => v.map(x => Math.max(x, 1e-4)) as V3, T = pos(rgb(a)); return { R: pos(rgb(r)), a: T.map(x => -Math.log(Math.min(x, 0.9999)) / 1.5) as V3, bubble: pos(rgb(b)) };
}
