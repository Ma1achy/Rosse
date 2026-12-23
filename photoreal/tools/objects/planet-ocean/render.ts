// The picture of the sea. Near: a mesh laid out from the eye, moved by the waves, so crests hide troughs. High up: rays meet the surface directly.
// Then every sample is lit: mirror sky over the slopes too fine to draw, sun glitter, light out of the water, foam, haze.
import { type V3, clamp, dot, hash4, noise, sat, smooth } from '../planet-surfaces/core.ts';
import { fresnel } from '../planet-surfaces/sea.ts';
import { type Sea, geoOut, geometry, lightOut, slopes } from './field.ts';
import { type Foam, foam, foamNear, foamOut, lace } from './foam.ts';
import { type SkyPlan, dm, dome, haze, hzOut, skyRay, sunShare } from './sky.ts';
import { type Beach, surf, surfOut } from './surf.ts';
import { ice, iceOut } from './ice.ts';
import { type Isle, isleHeight } from './isles.ts';
import type { Winds } from './winds.ts';

export interface Cam { z: number; f: V3; r: V3; u: V3; tan: number; W: number; H: number; /** samples a pixel side */ ss: number }
export function camera(z: number, az: number, pitch: number, fov: number, W: number, H: number, ss: number, roll = 0): Cam { const a = az * Math.PI / 180, p = pitch * Math.PI / 180, q = roll * Math.PI / 180, f: V3 = [Math.cos(p) * Math.cos(a), Math.cos(p) * Math.sin(a), Math.sin(p)], r0: V3 = [Math.sin(a), -Math.cos(a), 0], u0: V3 = [r0[1] * f[2] - r0[2] * f[1], r0[2] * f[0] - r0[0] * f[2], r0[0] * f[1] - r0[1] * f[0]], c = Math.cos(q), s = Math.sin(q); return { z, f, r: r0.map((x, i) => x * c + u0[i]! * s) as V3, u: u0.map((x, i) => x * c - r0[i]! * s) as V3, tan: Math.tan(fov * Math.PI / 360), W, H, ss }; }
/** Everything one frame needs; arrays are shared. g: per sample t, qx, qy, X, Y, Z. */
export interface Frame { cam: Cam; sea: Sea; winds: Winds; foam: Foam; sky: SkyPlan; g: Float32Array; rgb: Float32Array; water: { R: V3; a: V3; bubble: V3 }; n: number; seed: number; mesh: boolean; /** water in the air at the surface, extinction per m */ spray: number; flat?: boolean; /** 0 reference, 1 default, 2 cheap */ tier?: number; /** measuring: no air in front */ bare?: boolean; beach?: Beach; t: number; isles?: Isle[]; /** cover of pack ice */ ice?: number; /** share of cloud seen from above */ deck?: number; skyimg: Float32Array }
const F = 6;
/** Pool task: strips of sample columns, 0..cols/64. */
export function lay(fr: Frame, i0: number, i1: number): void { for (let i = i0; i < i1; i++) direct(fr, i * 64, Math.min((i + 1) * 64, fr.cam.W * fr.cam.ss)); }
function direct(fr: Frame, c0: number, c1: number): void {
  const { cam, sea, winds, sky, g } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h, R = sky.R;
  for (let j = 0; j < h; j++) for (let i = c0; i < c1; i++) {
    const o = F * (j * w + i), a = (i + 0.5 - w / 2) * px, b = (h / 2 - j - 0.5) * px, d: V3 = [0, 0, 0]; let l = 0; for (let k = 0; k < 3; k++) { d[k] = cam.f[k]! + a * cam.r[k]! + b * cam.u[k]!; l += d[k]! ** 2; } l = 1 / Math.sqrt(l); d[0] *= l; d[1] *= l; d[2] *= l; g[o] = 1e30; let Z = 0, qx = 0, qy = 0, t = 0, ok = true;
    for (let it = 0; it < 4; it++) { const B = (R + cam.z) * d[2], C = (cam.z - Z) * (2 * R + cam.z + Z), D = B * B - C; if (D < 0 || d[2] >= 0) { ok = false; break; } t = C / (-B + Math.sqrt(D)); const X = d[0] * t, Y = d[1] * t, fp = t * px * 1.5; if (it === 3) break; if (fp > 0.4 * sea.Hs || fr.flat) { qx = X; qy = Y; Z = 0; if (it) break; continue; } geometry(sea, winds, X - geoOut.x * (it ? 1 : 0), Y - geoOut.y * (it ? 1 : 0), fp); qx = X - geoOut.x; qy = Y - geoOut.y; Z = geoOut.h; }
    if (!ok) continue; g[o] = t; g[o + 1] = qx; g[o + 2] = qy; g[o + 3] = d[0] * t; g[o + 4] = d[1] * t; g[o + 5] = Z;
  }
}
/** Rows of the mesh by distance, in blocks that share a margin (sample columns) for sideways displacement. */
export interface Block { rows: Float64Array; m: number; cnt: number; V: Float32Array; clear: boolean }
const STEPS3 = [1.25, 2, 3], CAP = 160; const stepOf = (fr: Frame) => STEPS3[fr.tier ?? 0]!;
export function planMesh(fr: Frame): { rows: Float64Array; m: number; cnt: number }[] {
  const { cam, sea, sky } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h, R = sky.R, Dm = 0.75 * sea.Hs + 0.05, sp = Math.max(-cam.f[2], -0.999), He = Math.max(cam.z + 0.35 * sea.Hs, 0.3), end = Math.sqrt(2 * R * Math.max(cam.z, 0.5)) + Math.sqrt(2 * R * sea.Hs) + 50, th = Math.min(Math.asin(clamp(sp, -1, 1)) + Math.atan(cam.tan * Math.hypot(1, w / h)) + 0.02, 1.53);
  const rows: number[] = []; let d = Math.max(He / Math.tan(Math.max(th, 0.05)) - Dm, 0.12 * He); while (d < end && rows.length < 20000) { rows.push(d); d += Math.max(Math.min(px * (d * d + He * He) / He * 0.88 * stepOf(fr), 4.8 * stepOf(fr) * d * px), 1e-3); } rows.push(end);
  const out: { rows: Float64Array; m: number; cnt: number }[] = [], mar = (x: number) => 2 ** Math.ceil(Math.log2(Math.min(Dm / Math.max(x - 0.7 * Dm, 0.35 * x) / px + 3, 1.2 * w))); let i = 0; while (i < rows.length - 1) { const m = mar(rows[i]!); let j = i + 1; while (j < rows.length - 1 && j - i < CAP - 1 && mar(rows[j]!) === m) j++; out.push({ rows: Float64Array.from(rows.slice(i, j + 1)), m, cnt: Math.ceil((w + 2 * m) / stepOf(fr)) + 1 }); i = j; } return out;
}
export const MESHN = 7;
/** Tiles plus surf: place and height of the water, or of the sand where it stands higher. */
function whole(fr: Frame, x: number, y: number, fp: number): void {
  const b = fr.beach; if (!b) { geometry(fr.sea, fr.winds, x, y, fp); if (fr.ice) { ice(fr.ice, x, y, fp); geoOut.h += iceOut.h; } return; } geometry(fr.sea, fr.winds, x, y, fp); const O = surfOut; surf(b, x, y, fr.t); const c = O.calm, k = c * smooth(0, 2.5, O.depth); let h = geoOut.h * k + O.h; geoOut.x = geoOut.x * k - O.ds * Math.cos(b.out); geoOut.y = geoOut.y * k - O.ds * Math.sin(b.out); geoOut.h = Math.max(h, -O.depth);
}
/** Pool task: moves the points of some rows. V: screen x, y, 1/depth, rest x, y, and place X, Y (Z comes back from the ray). */
export function meshRows(a: { fr: Frame; b: Block }, i0: number, i1: number): void {
  const { fr, b } = a, STEP = stepOf(fr), { cam, sea, winds, sky } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h, R = sky.R, sp = Math.max(-cam.f[2], -0.999), cp = Math.hypot(cam.f[0], cam.f[1]), hx = cam.f[0] / cp, hy = cam.f[1] / cp, He = Math.max(cam.z + 0.35 * sea.Hs, 0.3), V = b.V;
  for (let r = i0; r < i1; r++) { const dist = b.rows[r]!, th = He / dist, fp = Math.max(dist * px * 1.2, 0.004); for (let k = 0; k < b.cnt; k++) {
    const uc = (k * STEP - b.m - w / 2) * px, K = Math.sqrt(1 + uc * uc * cp * cp), ph = Math.atan(uc * cp) + Math.asin(clamp(uc * th * sp / K, -1, 1)), c = Math.cos(ph), s = Math.sin(ph), x = dist * (hx * c + hy * s), y = dist * (hy * c - hx * s), o = MESHN * (r * b.cnt + k);
    if (fr.flat || (sea.Hs < 0.3 * dist * px && !fr.beach && !fr.ice)) { geoOut.h = geoOut.x = geoOut.y = 0; } else whole(fr, x, y, fp);
    const X = x + geoOut.x, Y = y + geoOut.y, z = geoOut.h - (X * X + Y * Y) / (2 * R) - cam.z, D = X * cam.f[0] + Y * cam.f[1] + z * cam.f[2]; V[o] = D > 0.05 ? w / 2 + (X * cam.r[0] + Y * cam.r[1] + z * cam.r[2]) / D / px : NaN; V[o + 1] = h / 2 - (X * cam.u[0] + Y * cam.u[1] + z * cam.u[2]) / D / px; V[o + 2] = 1 / D; V[o + 3] = x; V[o + 4] = y; V[o + 5] = X; V[o + 6] = Y; } }
}
/** Pool task: fills triangles of the block into strips of 64 sample columns. */
export function meshFill(a: { fr: Frame; b: Block }, i0: number, i1: number): void {
  const { fr, b } = a, STEP = stepOf(fr), { cam, g } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, st = MESHN * b.cnt; for (let q = i0; q < i1; q++) { const c0 = q * 64, c1 = Math.min(c0 + 64, w); if (b.clear) for (let j = 0; j < h; j++) for (let i = c0; i < c1; i++) g[F * (j * w + i)] = 1e30;
    const k0 = Math.max(0, Math.floor(c0 / STEP) - 1), k1 = Math.min(b.cnt - 1, Math.ceil((c1 + 2 * b.m) / STEP) + 1); for (let r = 0; r < b.rows.length - 1; r++) for (let k = k0; k < k1; k++) { const o = r * st + MESHN * k, x0 = b.V[o]!, x1 = b.V[o + MESHN]!, x2 = b.V[o + st]!, x3 = b.V[o + st + MESHN]!; if ((x0 < c0 && x1 < c0 && x2 < c0 && x3 < c0) || (x0 > c1 && x1 > c1 && x2 > c1 && x3 > c1)) continue; tri(g, w, h, c0, c1, b.V, o, o + MESHN, o + st); tri(g, w, h, c0, c1, b.V, o + MESHN, o + st + MESHN, o + st); } }
}
/** Pool task: height above the sea level from where the ray met the mesh. */
export function meshEnd(fr: Frame, j0: number, j1: number): void { const { cam, g, sky } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h; for (let j = j0; j < j1; j++) for (let i = 0; i < w; i++) { const o = F * (j * w + i), D = g[o]!; if (D > 1e29) continue; const b = (h / 2 - j - 0.5) * px, a = (i + 0.5 - w / 2) * px; g[o + 5] = cam.z + D * (cam.f[2] + a * cam.r[2] + b * cam.u[2]) + (g[o + 3]! ** 2 + g[o + 4]! ** 2) / (2 * sky.R); } }
function tri(g: Float32Array, w: number, h: number, c0: number, c1: number, A: Float32Array, a: number, b: number, c: number): void {
  const x0 = A[a]!, x1 = A[b]!, x2 = A[c]!; if (!(x0 === x0 && x1 === x1 && x2 === x2)) return; const i0 = Math.max(Math.ceil(Math.min(x0, x1, x2) - 0.5), c0), i1 = Math.min(Math.floor(Math.max(x0, x1, x2) - 0.5), c1 - 1); if (i0 > i1) return; const y0 = A[a + 1]!, y1 = A[b + 1]!, y2 = A[c + 1]!, j0 = Math.max(Math.ceil(Math.min(y0, y1, y2) - 0.5), 0), j1 = Math.min(Math.floor(Math.max(y0, y1, y2) - 0.5), h - 1); if (j0 > j1) return;
  const ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (Math.abs(ar) < 1e-9) return; const q = 1 / ar, e = -1e-4;
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const X = i + 0.5, Y = j + 0.5, l1 = ((X - x0) * (y2 - y0) - (x2 - x0) * (Y - y0)) * q, l2 = ((x1 - x0) * (Y - y0) - (X - x0) * (y1 - y0)) * q, l0 = 1 - l1 - l2; if (l0 < e || l1 < e || l2 < e) continue; const o = F * (j * w + i), D = 1 / (l0 * A[a + 2]! + l1 * A[b + 2]! + l2 * A[c + 2]!); if (D >= g[o]!) continue; g[o] = D; for (let k = 1; k < 5; k++) g[o + k] = l0 * A[a + 2 + k]! + l1 * A[b + 2 + k]! + l2 * A[c + 2 + k]!; }
}
/** Pool task: sky as the camera sees it, one ray a pixel. */
export function paintSky(fr: Frame, j0: number, j1: number): void {
  const { cam, sky } = fr, px = 2 * cam.tan / cam.H, dip = Math.sqrt(2 * Math.max(cam.z, 0) / sky.R); for (let j = j0; j < j1; j++) for (let i = 0; i < cam.W; i++) {
    const o = 3 * (j * cam.W + i), sum: V3 = [0, 0, 0]; let n = 1; for (let q = 0; q < n; q++) { const a = (i + (n > 1 ? (q * 0.618 + 0.3) % 1 : 0.5) - cam.W / 2) * px, b = (cam.H / 2 - j - (n > 1 ? (q + 0.5) / n : 0.5)) * px, d = cam.f.map((x, k) => x + a * cam.r[k]! + b * cam.u[k]!) as V3, l = Math.hypot(...d), s: V3 = [d[0] / l, d[1] / l, d[2] / l]; if (!q && s[2] + dip > -0.01 && s[2] < 0.1) n = 4; s[2] = Math.max(s[2] + dip, 0.0015); const m = Math.hypot(...s); s[0] /= m; s[1] /= m; s[2] /= m;
      const c = skyRay(sky, cam.z, s, 64, 0.5), ds = Math.acos(clamp(dot(s, sky.sun), -1, 1)); if (ds < sky.radius) { const k = sky.light[7]!; for (let e = 0; e < 3; e++) c[e]! += k * sky.light[e]! / (Math.PI * sky.radius ** 2) * (1 - 0.6 * (1 - Math.sqrt(Math.max(1 - (ds / sky.radius) ** 2, 0)))); } for (let e = 0; e < 3; e++) sum[e]! += c[e]!; }
    for (let e = 0; e < 3; e++) fr.skyimg[o + e] = sum[e]! / n; } }
const lam = (c: number, s2: number) => { const v = c / Math.sqrt(2 * s2 * Math.max(1 - c * c, 1e-9)); return v > 2.5 ? 0 : v < 0.02 ? 1 / (2 * Math.sqrt(Math.PI) * 0.02) : (Math.exp(-v * v) / (v * Math.sqrt(Math.PI)) - erfc(v)) / 2; };
const erfc = (x: number) => { const t = 1 / (1 + 0.3275911 * x); return ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); };
/** Fair-weather cloud seen from orbit: opacity 0..1. Lumps gather in groups and rows. A stand-in for planet-clouds. */
function deck(cover: number, x: number, y: number, fp: number): number { const g = 0.75 * noise(x / 160e3 + 0.5 * noise(x / 90e3, y / 90e3, 1, 3), y / 160e3, 2, 41) + 0.5 * noise(x / 47e3, y / 47e3, 2, 42) + 0.3 * noise(x / 17e3, y / 17e3, 2, 43), m = g - (1.25 - 1.7 * cover); if (m < -0.9) return 0; let n = 0, a = 0.9, l = 6500; for (let q = 0; q < 6 && l > 1.5 * fp; q++, a *= 0.62, l *= 0.47) n += a * (q < 2 ? noise(x / l, y / l, 5, 44 + q) : noise(x / l, y / l, 5, 44 + q)); return smooth(0.1, 1.9, n + m * 1.1 - 0.3); }
const sprayS = new Float64Array(3); let sprayT = 1;
/** Spray between the eye and a point: a layer torn off the crests, thinning upward, streaked along the wind; droplets scatter mostly forward and do not absorb. */
function spray(fr: Frame, X: number, Y: number, Z: number, T: number, v: V3, sun: number): void {
  const { cam, sky, foam: F0, winds, sea } = fr, S = sky.sun, E = sky.light, top = 14 + 1.2 * sea.Hs, z0 = cam.z, n = 9, co = Math.cos(F0.dir), si = Math.sin(F0.dir), cs = -(v[0] * S[0] + v[1] * S[1] + v[2] * S[2]), g = 0.75, ph = (1 - g * g) / (4 * Math.PI * (1 + g * g - 2 * g * cs) ** 1.5) * 0.6 + 0.4 / (4 * Math.PI); let tau = 0, a = Math.max(0, z0 > 3 * top ? (z0 - 3 * top) / Math.max(z0 - Z, 1e-3) : 0), p = a; const U = winds.src.set?.U ?? 20;
  for (let k = 0; k < n; k++) { const q = a + (1 - a) * ((k + 1) / n) ** 1.7, m = (p + q) / 2, x = X * m, y = Y * m, z = z0 + (Z - z0) * m, u = co * x + si * y, w = -si * x + co * y, st = 1 + 0.55 * noise(u / 160, w / 14, z / 20, 77) + 0.35 * noise(u / 42, w / 4.5, z / 7, 78), lo = Math.exp(-Math.max(z + 0.2 * sea.Hs, 0) / (0.22 * top)), hi = 0.16 * Math.exp(-Math.max(z, 0) / top), lift = Math.max(z - Z * 0, 0); let near = 0; if (q * T < 700) near = foamNear(F0, x - co * (4 + 2 * lift), y - si * (4 + 2 * lift), U); tau += fr.spray * Math.max(st, 0.05) * (hi + lo * (0.25 + 5 * near * near)) * (q - p) * T; p = q; }
  sprayT = Math.exp(-tau); for (let c = 0; c < 3; c++) sprayS[c] = (1 - sprayT) * (E[c]! * sun * ph * 0.9 + (E[3 + c]! * 0.95 + E[c]! * sun * Math.max(S[2], 0) * 0.25) / Math.PI * 0.62);
}
/** Pool task: light the samples, rows of pixels. */
export function shade(fr: Frame, j0: number, j1: number): void {
  const { cam, sea, winds, sky, g, rgb } = fr, W = cam.W, ss = cam.ss, w = W * ss, px = 2 * cam.tan / (cam.H * ss), S = sky.sun, E = sky.light, n1 = fr.n, c: [number, number, number] = [0, 0, 0], X3 = [-1.7320508, 0, 1.7320508], W3 = [1 / 6, 2 / 3, 1 / 6], sh0 = Math.hypot(S[0], S[1]) || 1, dk = E[8] || 1;
  for (let j = j0; j < j1; j++) for (let i = 0; i < W; i++) {
    let r = 0, gg = 0, b = 0; const po = 3 * (j * W + i); for (let q = 0; q < ss * ss; q++) {
      const o = F * ((j * ss + (q / ss | 0)) * w + i * ss + q % ss), t = g[o]!; if (t > 1e29) { r += fr.skyimg[po]!; gg += fr.skyimg[po + 1]!; b += fr.skyimg[po + 2]!; continue; }
      const qx = g[o + 1]!, qy = g[o + 2]!, X = g[o + 3]!, Y = g[o + 4]!, Zc = g[o + 5]!, gd = Math.hypot(X, Y) + 1e-9, z = Zc - gd * gd / (2 * sky.R) - cam.z, T = Math.hypot(gd, z), up: V3 = [X / sky.R, Y / sky.R, Math.sqrt(Math.max(1 - (gd / sky.R) ** 2, 1e-4))], v: V3 = [-X / T, -Y / T, -z / T], a = T * px; let shd = 1; const ex = X / gd, ey = Y / gd;
      if (fr.deck) { const hz1 = 1600, tg = 1 / Math.max(S[2], 0.15); shd = 1 - 0.8 * deck(fr.deck, X + S[0] * tg * hz1, Y + S[1] * tg * hz1, a); }
      const cm = Math.max(v[0] * up[0] + v[1] * up[1] + v[2], 1e-4); slopes(sea, winds, qx, qy, Math.max(a * 6, 0.02)); const cL = clamp((cm - (lightOut.sx * v[0] + lightOut.sy * v[1])) , 0.02, 1), long = Math.min(a / cL, 40 * a), K = Math.max(1, Math.min(Math.ceil(long / (1.8 * a)), [6, 3, 1][fr.tier ?? 0]!)), fp = Math.max(a, K === 1 && long > 2 * a ? Math.min(Math.sqrt(a * long) * 1.5, long) : long / K) * 1.05, jit = (hash4(i, j, q, 3) & 1023) / 1024; c[0] = c[1] = c[2] = 0; const sun = sunShare(sky, X, Y) * shd;
      for (let k = 0; k < K; k++) { const u = ((k + (K > 1 ? jit : 0.5)) / K - 0.5) * long; one(fr, qx + ex * u, qy + ey * u, fp, v, up, ex, ey, Zc, sun, c, S, E, n1, X3, W3); }
      if (fr.spray > 0) { spray(fr, X, Y, Zc, T, v, sun); for (let e = 0; e < 3; e++) c[e] = c[e]! * sprayT + K * sprayS[e]!; }
      if (fr.deck) { const hc = 1600, xc = X - v[0] * -hc / Math.max(v[2], 0.05), yc = Y - v[1] * -hc / Math.max(v[2], 0.05), d0 = deck(fr.deck, xc, yc, a); if (d0 > 0.002) { const d1 = deck(fr.deck, xc + S[0] * 500, yc + S[1] * 500, a), lit = 0.62 + 0.5 * (d0 - d1), br = 0.75 * d0 ** 0.4; for (let e = 0; e < 3; e++) c[e] = c[e]! * (1 - d0) + K * d0 * br / Math.PI * (E[e]! * Math.max(S[2], 0) * clamp(lit * 1.3, 0.3, 1.25) + E[3 + e]!); } }
      if (fr.bare) { r += c[0] / K; gg += c[1] / K; b += c[2] / K; continue; }
      haze(sky, gd / up[2], (X * S[0] + Y * S[1]) / (gd * sh0)); r += c[0] / K * hzOut[3]! + hzOut[0]! * dk; gg += c[1] / K * hzOut[4]! + hzOut[1]! * dk; b += c[2] / K * hzOut[5]! + hzOut[2]! * dk;
    }
    const k = 1 / (ss * ss); rgb[po] = r * k; rgb[po + 1] = gg * k; rgb[po + 2] = b * k;
  }
}
function one(fr: Frame, x: number, y: number, fp: number, v: V3, up: V3, ex: number, ey: number, Z: number, sun: number, out: [number, number, number], S: V3, E: Float32Array, n1: number, X3: number[], W3: number[]): void {
  const { sea, winds, sky, water } = fr; slopes(sea, winds, x, y, fp); const O = lightOut; let left = 1, bf = 0, bo = 0, dep = 1e9; const isl = fr.isles;
  if (fr.ice) { // floes carry snow; between them the short waves are damped away
    const q0 = Math.max(0.6 * fp, 0.06); ice(fr.ice, x + q0, y, fp); const hx = iceOut.h; ice(fr.ice, x, y + q0, fp); const hy = iceOut.h; ice(fr.ice, x, y, fp); const on = iceOut.on, damp = 1 - 0.93 * smooth(0, 0.7, fr.ice); if (on > 0.02) { const gx = O.sx * 0.12 + (hx - iceOut.h) / q0, gy = O.sy * 0.12 + (hy - iceOut.h) / q0, mu = Math.max(S[2] - S[0] * gx - S[1] * gy, 0) / Math.sqrt(1 + gx * gx + gy * gy), b = iceOut.blue; for (let q = 0; q < 3; q++) { const al = [0.84, 0.86, 0.88][q]! * (1 - b) + [0.42, 0.62, 0.70][q]! * b; out[q]! += on * al / Math.PI * (E[q]! * sun * mu + E[3 + q]! * (1 - 0.3 * Math.min(Math.hypot(gx, gy), 1))); } if (on > 0.98) return; }
    left = 1 - on; const d2 = damp * damp; O.sx *= damp; O.sy *= damp; O.xx *= damp; O.yy *= damp; O.xy *= damp; O.vxx *= d2; O.vyy *= d2; O.vxy *= d2; }
  if (isl) { const e = Math.max(fp, 30), h0 = isleHeight(isl, x, y, e); if (h0 > 0) { const gx = (isleHeight(isl, x + e, y, e) - h0) / e, gy = (isleHeight(isl, x, y + e, e) - h0) / e, mu = Math.max(S[2] - S[0] * gx - S[1] * gy, 0) / Math.sqrt(1 + gx * gx + gy * gy), m = noise(x / 900, y / 900, 3, 5) * 0.5 + noise(x / 260, y / 260, 3, 6) * 0.3, al = [0.045 + 0.02 * m, 0.06 + 0.015 * m, 0.028 + 0.008 * m], hi = smooth(500, 1500, h0 + 250 * m), be = smooth(9, 2, h0); for (let q = 0; q < 3; q++) { let r = al[q]!; r += ([0.12, 0.1, 0.075][q]! - r) * hi * 0.7; r += ([0.4, 0.35, 0.26][q]! - r) * be * 0.6; out[q]! += r / Math.PI * (E[q]! * sun * mu + E[3 + q]!); } return; } dep = -h0; }
  if (fr.beach) {
    const B = fr.beach, e = Math.max(0.6 * fp, 0.05), c = Math.cos(B.out), z = Math.sin(B.out), Q = surfOut; const hd = (X: number, Y: number) => { surf(B, X, Y, fr.t); return Math.max(Q.h, -Q.depth); };
    const h1 = hd(x + e * c, y + e * z), d1 = Q.ds, h2 = hd(x - e * c, y - e * z), d2 = Q.ds, h3 = hd(x - e * z, y + e * c), h4 = hd(x + e * z, y - e * c), h0 = hd(x, y), k = Q.calm * smooth(0, 2.5, Q.depth); dep = Q.depth + Q.h; bf = Q.foam; bo = Q.old;
    if (Q.h <= -Q.depth + 1e-4) { // bare sand, darker and shinier while wet
      const wet = Q.wet, n = 0.5 * noise(x / 0.9, y / 0.9, 1, 3) * smooth(2, 1, fp / 0.4) + 0.35 * noise(x / 14, y / 14, 1, 4), gs = (h1 - h2) / (2 * e), gl = (h3 - h4) / (2 * e), gx = gs * c - gl * z, gy = gs * z + gl * c, mu = Math.max(S[2] - S[0] * gx - S[1] * gy, 0), F0 = wet * fresnel(clamp(v[2], 0.02, 1), n1) * 0.55; dome(sky, -v[0], -v[1], v[2] + 0.02, 0.35); for (let q = 0; q < 3; q++) out[q]! += [0.46, 0.38, 0.27][q]! * (1 + 0.08 * n) * (1 - 0.62 * wet) / Math.PI * (E[q]! * sun * mu + E[3 + q]!) * (1 - F0) + F0 * dm[q]!; return; }
    const gs = (h1 - h2) / Math.max(2 * e - (d1 - d2), 0.35 * e), gl = (h3 - h4) / (2 * e); O.sx = O.sx * k + gs * c - gl * z; O.sy = O.sy * k + gs * z + gl * c; O.xx *= k; O.yy *= k; O.xy *= k; const kk = 0.35 + 0.65 * k; O.vxx *= kk; O.vyy *= kk; O.vxy *= kk;
  }
  const a = 1 + O.xx, d = 1 + O.yy, bq = O.xy, det = Math.max(a * d - bq * bq, 0.3), sx = clamp((d * O.sx - bq * O.sy) / det, -3, 3) - up[0] / up[2], sy = clamp((a * O.sy - bq * O.sx) / det, -3, 3) - up[1] / up[2], G = O.G;
  // spread along the view (1) and across (2)
  const vv = O.vxx, vw = O.vyy, vx = O.vxy, v1 = vv * ex * ex + 2 * vx * ex * ey + vw * ey * ey + 1e-6, v2 = vv * ey * ey - 2 * vx * ex * ey + vw * ex * ex + 1e-6, s1 = sx * ex + sy * ey, s2 = -sx * ey + sy * ex, sd = Math.sqrt(v1), hv = -Math.hypot(v[0], v[1]), wid = 2 * Math.sqrt(v2) * (v[2] + 0.12);
  let R0 = 0, R1 = 0, R2 = 0, Fr = 0, sw = 0; const nodes = sd < 0.004 ? 1 : (fr.tier ?? 0) > 1 ? 2 : 3; for (let q = 0; q < nodes; q++) {
    const m1 = s1 + (nodes === 1 ? 0 : nodes === 2 ? (2 * q - 1) * sd : X3[q]! * sd), wq = nodes === 1 ? 1 : nodes === 2 ? 0.5 : W3[q]!, il = 1 / Math.sqrt(1 + m1 * m1 + s2 * s2), ch = (v[2] - hv * m1) * il; if (ch <= 0.001) continue; const F0 = fresnel(ch, n1), k = 2 * ch * il, nx = -(m1 * ex - s2 * ey), ny = -(m1 * ey + s2 * ex); let rx = k * nx - v[0], ry = k * ny - v[1], rz = k - v[2], dimm = 1; const wt = wq * ch / il; if (rz < 0.01) { dimm = 1 - 0.55 * smooth(0.01, -0.35, rz); rz = Math.abs(rz) + 0.02; } dome(sky, rx, ry, rz, wid + (nodes === 1 ? 0 : 0.9 * sd)); void rx; void ry; R0 += wt * F0 * dimm * dm[0]!; R1 += wt * F0 * dimm * dm[1]!; R2 += wt * F0 * dimm * dm[2]!; Fr += wt * F0; sw += wt;
  }
  if (sw > 0) { R0 /= sw; R1 /= sw; R2 /= sw; Fr /= sw; }
  // glitter: share of facets that mirror the sun, on top of the drawn slopes
  let gl = 0; if (sun > 0.002 && S[2] > -0.02) { const hx = S[0] + v[0], hy = S[1] + v[1], hz = S[2] + v[2]; if (hz > 1e-3) { const zx = -hx / hz - sx, zy = -hy / hz - sy, w = sky.radius * sky.radius / 14 + 1.5e-5, A = O.vxx + w, D = O.vyy + w, B = O.vxy, dt = Math.max(A * D - B * B, 1e-12), e = (D * zx * zx - 2 * B * zx * zy + A * zy * zy) / (2 * dt); if (e < 14) { const hl = Math.hypot(hx, hy, hz), c2 = (hz / hl) ** 2, cH = (hx * v[0] + hy * v[1] + hz * v[2]) / hl, muV = Math.max(v[2] * 1 - (v[0] * (sx) + v[1] * (sy)), 0.03), muS = Math.max(S[2] - S[0] * sx - S[1] * sy, 0.02); gl = fresnel(cH, n1) * Math.exp(-e) / (2 * Math.PI * Math.sqrt(dt)) / (4 * muV * c2 * c2) * sun / (1 + lam(sat(S[2]), A + D) + lam(sat(v[2]), A + D)); void muS; } } }
  // light out of the water, and through crests lit from behind
  const mu = Math.max((S[2] - S[0] * sx - S[1] * sy) / Math.sqrt(1 + sx * sx + sy * sy), 0), dn = 1 - Fr, h = Z / Math.max(sea.Hs, 0.05), back = sat(-(S[0] * v[0] + S[1] * v[1])), wedge = sat(s1 * -hv * 0 + s1 * 1.6) * smooth(-0.1, 0.75, h) * back * back * sat(1 - S[2]), th = 0.35 * sea.Hs * (1.2 - h) + 0.15;
  foam(fr.foam, x, y, G, fp); if (bf + bo > 0) { const n = lace(x, y, fp, 5), m = noise(x / 3.1, y / 3.1, 0.8, 8) * 0.25 * smooth(3, 1.5, fp), F1 = smooth(0.25, 0.75, bf + 0.35 * (n - 0.6) * (1 - bf) + m * (1 - bf)), F2 = bo * smooth(0.95 - 0.8 * bo, 1.35 - 0.8 * bo, n + m) * 0.9; foamOut.cover = Math.max(foamOut.cover, F1, F2); foamOut.fresh = Math.max(foamOut.fresh, F1, 0.55 * F2); foamOut.deep = Math.max(foamOut.deep, 0.9 * bo); }
  const fo = foamOut.cover * 0.97, bu = sat(foamOut.deep) * 0.55;
  const al = (0.25 + 0.35 * foamOut.fresh) * foamOut.tex; for (let q = 0; q < 3; q++) { const Ed = E[q]! * sun * Math.max(S[2], 0) + E[3 + q]!, Rb = dep < 60 ? water.R[q]! + ([0.40, 0.36, 0.27][q]! * 0.6 - water.R[q]!) * Math.exp(-2.2 * water.a[q]! * Math.max(dep, 0.01)) : water.R[q]!, Rw = Rb * (1 - bu) + water.bubble[q]! * bu, wl = Ed / Math.PI * Rw * dn / 0.95 + E[q]! * sun * 0.075 * wedge * Math.exp(-water.a[q]! * th * 1.6 - 0.12 * th) * dn * (0.25 + 3 * water.R[q]!), rf = q === 0 ? R0 : q === 1 ? R1 : R2, fL = al / Math.PI * (E[q]! * sun * (0.25 * Math.max(S[2], 0) + 0.75 * mu * foamOut.lit) + E[3 + q]!); out[q]! += left * ((1 - fo) * (rf + gl * E[q]! + wl) + fo * fL); }
}
