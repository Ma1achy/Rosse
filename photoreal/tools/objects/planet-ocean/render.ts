// The picture of the sea. Near: a mesh laid out from the eye, moved by the waves, so crests hide troughs. High up: rays meet the surface directly.
// Then every sample is lit: mirror sky over the slopes too fine to draw, sun glitter, light out of the water, foam, haze.
import { type V3, clamp, dot, hash4, sat, smooth } from '../planet-surfaces/core.ts';
import { fresnel } from '../planet-surfaces/sea.ts';
import { type Sea, geoOut, geometry, lightOut, slopes } from './field.ts';
import { type Foam, foam, foamOut } from './foam.ts';
import { type SkyPlan, dm, dome, haze, hzOut, skyRay, sunShare } from './sky.ts';
import type { Winds } from './winds.ts';

export interface Cam { z: number; f: V3; r: V3; u: V3; tan: number; W: number; H: number; /** samples a pixel side */ ss: number }
export function camera(z: number, az: number, pitch: number, fov: number, W: number, H: number, ss: number, roll = 0): Cam { const a = az * Math.PI / 180, p = pitch * Math.PI / 180, q = roll * Math.PI / 180, f: V3 = [Math.cos(p) * Math.cos(a), Math.cos(p) * Math.sin(a), Math.sin(p)], r0: V3 = [Math.sin(a), -Math.cos(a), 0], u0: V3 = [r0[1] * f[2] - r0[2] * f[1], r0[2] * f[0] - r0[0] * f[2], r0[0] * f[1] - r0[1] * f[0]], c = Math.cos(q), s = Math.sin(q); return { z, f, r: r0.map((x, i) => x * c + u0[i]! * s) as V3, u: u0.map((x, i) => x * c - r0[i]! * s) as V3, tan: Math.tan(fov * Math.PI / 360), W, H, ss }; }
/** Everything one frame needs; arrays are shared. g: per sample t, qx, qy, X, Y, Z. */
export interface Frame { cam: Cam; sea: Sea; winds: Winds; foam: Foam; sky: SkyPlan; g: Float32Array; rgb: Float32Array; water: { R: V3; a: V3; bubble: V3 }; n: number; seed: number; mesh: boolean; flat?: boolean; skyimg: Float32Array }
const F = 6;
/** Pool task: strips of sample columns, 0..cols/64. */
export function lay(fr: Frame, i0: number, i1: number): void { for (let i = i0; i < i1; i++) (fr.mesh ? mesh : direct)(fr, i * 64, Math.min((i + 1) * 64, fr.cam.W * fr.cam.ss)); }
function direct(fr: Frame, c0: number, c1: number): void {
  const { cam, sea, winds, sky, g } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h, R = sky.R;
  for (let j = 0; j < h; j++) for (let i = c0; i < c1; i++) {
    const o = F * (j * w + i), a = (i + 0.5 - w / 2) * px, b = (h / 2 - j - 0.5) * px, d: V3 = [0, 0, 0]; let l = 0; for (let k = 0; k < 3; k++) { d[k] = cam.f[k]! + a * cam.r[k]! + b * cam.u[k]!; l += d[k]! ** 2; } l = 1 / Math.sqrt(l); d[0] *= l; d[1] *= l; d[2] *= l; g[o] = 1e30; let Z = 0, qx = 0, qy = 0, t = 0, ok = true;
    for (let it = 0; it < 4; it++) { const B = (R + cam.z) * d[2], C = (cam.z - Z) * (2 * R + cam.z + Z), D = B * B - C; if (D < 0 || d[2] >= 0) { ok = false; break; } t = C / (-B + Math.sqrt(D)); const X = d[0] * t, Y = d[1] * t, fp = t * px * 1.5; if (it === 3) break; if (fp > 0.4 * sea.Hs || fr.flat) { qx = X; qy = Y; Z = 0; if (it) break; continue; } geometry(sea, winds, X - geoOut.x * (it ? 1 : 0), Y - geoOut.y * (it ? 1 : 0), fp); qx = X - geoOut.x; qy = Y - geoOut.y; Z = geoOut.h; }
    if (!ok) continue; g[o] = t; g[o + 1] = qx; g[o + 2] = qy; g[o + 3] = d[0] * t; g[o + 4] = d[1] * t; g[o + 5] = Z;
  }
}
function mesh(fr: Frame, c0: number, c1: number): void {
  const { cam, sea, winds, sky, g } = fr, w = cam.W * cam.ss, h = cam.H * cam.ss, px = 2 * cam.tan / h, R = sky.R, Dm = 0.75 * sea.Hs + 0.05, sp = Math.max(-cam.f[2], -0.999), cp = Math.hypot(cam.f[0], cam.f[1]), hx = cam.f[0] / cp, hy = cam.f[1] / cp, He = Math.max(cam.z + 0.35 * sea.Hs, 0.3);
  for (let j = 0; j < h; j++) for (let i = c0; i < c1; i++) g[F * (j * w + i)] = 1e30;
  const step = 1.25, rows: number[] = [], end = Math.sqrt(2 * R * Math.max(cam.z, 0.5)) + Math.sqrt(2 * R * sea.Hs) + 50, thMax = Math.min(Math.asin(clamp(sp, -1, 1)) + Math.atan(cam.tan * Math.hypot(1, w / h)) + 0.02, 1.53); let d = Math.max(He / Math.tan(Math.max(thMax, 0.05)) - Dm, 0.12 * He);
  while (d < end && rows.length < 20000) { rows.push(d); const lat = d * px * 6; d += Math.max(Math.min(px * (d * d + He * He) / He * 1.1, Math.max(lat, 0.004)), 1e-3); } rows.push(end);
  let prev: Float64Array | null = null, cur: Float64Array, cnt = 0, M = -1; const line = (dist: number, m: number, n: number): Float64Array => {
    const V = new Float64Array(n * 8), th = He / dist, fp = Math.max(dist * px * 1.2, 0.004), wide = 2 * m + (c1 - c0);
    for (let k = 0; k < n; k++) {
      const uc = ((c0 - m + wide * k / (n - 1)) - w / 2) * px, K = Math.sqrt(1 + uc * uc * cp * cp), ph = Math.atan(uc * cp) + Math.asin(clamp(uc * th * sp / K, -1, 1)), c = Math.cos(ph), s = Math.sin(ph), x = dist * (hx * c + hy * s), y = dist * (hy * c - hx * s), o = 8 * k;
      if (fr.flat || (sea.Hs < 0.3 * dist * px)) { geoOut.h = geoOut.x = geoOut.y = 0; } else geometry(sea, winds, x, y, fp);
      const X = x + geoOut.x, Y = y + geoOut.y, Z = geoOut.h, z = Z - (X * X + Y * Y) / (2 * R) - cam.z, D = X * cam.f[0] + Y * cam.f[1] + z * cam.f[2]; V[o] = D > 0.05 ? w / 2 + (X * cam.r[0] + Y * cam.r[1] + z * cam.r[2]) / D / px : NaN; V[o + 1] = h / 2 - (X * cam.u[0] + Y * cam.u[1] + z * cam.u[2]) / D / px; V[o + 2] = 1 / D; V[o + 3] = x; V[o + 4] = y; V[o + 5] = X; V[o + 6] = Y; V[o + 7] = Z;
    } return V; };
  for (let r = 0; r < rows.length; r++) {
    const dist = rows[r]!, want = Math.min(Dm / Math.max(dist - 0.7 * Dm, 0.35 * dist) / px + 3, 2.5 * w), q = Math.ceil(Math.log2(want)); if (q !== M) { const n = 2 ** q; cnt = Math.ceil((c1 - c0 + 2 * n) / step) + 1; if (r) prev = line(rows[r - 1]!, n, cnt); M = q; } cur = line(dist, 2 ** M, cnt);
    if (prev) for (let k = 0; k < cnt - 1; k++) { tri(g, w, h, c0, c1, prev, 8 * k, prev, 8 * k + 8, cur, 8 * k); tri(g, w, h, c0, c1, prev, 8 * k + 8, cur, 8 * k + 8, cur, 8 * k); } prev = cur;
  }
}
function tri(g: Float32Array, w: number, h: number, c0: number, c1: number, A: Float64Array, a: number, B: Float64Array, b: number, C: Float64Array, c: number): void {
  const x0 = A[a]!, x1 = B[b]!, x2 = C[c]!; if (!(x0 === x0 && x1 === x1 && x2 === x2)) return; const y0 = A[a + 1]!, y1 = B[b + 1]!, y2 = C[c + 1]!, i0 = Math.max(Math.ceil(Math.min(x0, x1, x2) - 0.5), c0), i1 = Math.min(Math.floor(Math.max(x0, x1, x2) - 0.5), c1 - 1); if (i0 > i1) return; const j0 = Math.max(Math.ceil(Math.min(y0, y1, y2) - 0.5), 0), j1 = Math.min(Math.floor(Math.max(y0, y1, y2) - 0.5), h - 1); if (j0 > j1) return;
  const ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (Math.abs(ar) < 1e-12) return; const q = 1 / ar, e = -1e-6;
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const X = i + 0.5, Y = j + 0.5, l1 = ((X - x0) * (y2 - y0) - (x2 - x0) * (Y - y0)) * q, l2 = ((x1 - x0) * (Y - y0) - (X - x0) * (y1 - y0)) * q, l0 = 1 - l1 - l2; if (l0 < e || l1 < e || l2 < e) continue; const o = F * (j * w + i), D = 1 / (l0 * A[a + 2]! + l1 * B[b + 2]! + l2 * C[c + 2]!); if (D >= g[o]!) continue; g[o] = D; for (let k = 1; k < 6; k++) g[o + k] = l0 * A[a + 2 + k]! + l1 * B[b + 2 + k]! + l2 * C[c + 2 + k]!; }
}
/** Pool task: sky as the camera sees it, one ray a pixel. */
export function paintSky(fr: Frame, j0: number, j1: number): void { const { cam, sky } = fr, px = 2 * cam.tan / cam.H; for (let j = j0; j < j1; j++) for (let i = 0; i < cam.W; i++) { const a = (i + 0.5 - cam.W / 2) * px, b = (cam.H / 2 - j - 0.5) * px, d = cam.f.map((x, k) => x + a * cam.r[k]! + b * cam.u[k]!) as V3, l = Math.hypot(...d), s: V3 = [d[0] / l, d[1] / l, d[2] / l], o = 3 * (j * cam.W + i); if (s[2] < -4 * px) { continue; } s[2] = Math.max(s[2], 0.0015); const c = skyRay(sky, cam.z, s, 64, (hash4(i, j, 1, 1) & 255) / 256), ds = Math.acos(clamp(dot(s, sky.sun), -1, 1)); if (ds < sky.radius) { const k = sky.light[7]!; for (let q = 0; q < 3; q++) c[q]! += k * sky.light[q]! / (Math.PI * sky.radius ** 2) * (1 - 0.6 * (1 - Math.sqrt(Math.max(1 - (ds / sky.radius) ** 2, 0)))); } fr.skyimg.set(c, o); } }
const lam = (c: number, s2: number) => { const v = c / Math.sqrt(2 * s2 * Math.max(1 - c * c, 1e-9)); return v > 2.5 ? 0 : v < 0.02 ? 1 / (2 * Math.sqrt(Math.PI) * 0.02) : (Math.exp(-v * v) / (v * Math.sqrt(Math.PI)) - erfc(v)) / 2; };
const erfc = (x: number) => { const t = 1 / (1 + 0.3275911 * x); return ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); };
/** Pool task: light the samples, rows of pixels. */
export function shade(fr: Frame, j0: number, j1: number): void {
  const { cam, sea, winds, sky, g, rgb } = fr, W = cam.W, ss = cam.ss, w = W * ss, px = 2 * cam.tan / (cam.H * ss), S = sky.sun, E = sky.light, n1 = fr.n, c: [number, number, number] = [0, 0, 0], X3 = [-1.7320508, 0, 1.7320508], W3 = [1 / 6, 2 / 3, 1 / 6], sh0 = Math.hypot(S[0], S[1]) || 1;
  for (let j = j0; j < j1; j++) for (let i = 0; i < W; i++) {
    let r = 0, gg = 0, b = 0; const po = 3 * (j * W + i); for (let q = 0; q < ss * ss; q++) {
      const o = F * ((j * ss + (q / ss | 0)) * w + i * ss + q % ss), t = g[o]!; if (t > 1e29) { r += fr.skyimg[po]!; gg += fr.skyimg[po + 1]!; b += fr.skyimg[po + 2]!; continue; }
      const qx = g[o + 1]!, qy = g[o + 2]!, X = g[o + 3]!, Y = g[o + 4]!, Zc = g[o + 5]!, gd = Math.hypot(X, Y) + 1e-9, z = Zc - gd * gd / (2 * sky.R) - cam.z, T = Math.hypot(gd, z), up: V3 = [X / sky.R, Y / sky.R, 1], v: V3 = [-X / T, -Y / T, -z / T], a = T * px, ex = X / gd, ey = Y / gd;
      const cm = Math.max(v[0] * up[0] + v[1] * up[1] + v[2], 1e-4); slopes(sea, winds, qx, qy, Math.max(a * 6, 0.02)); const cL = clamp((cm - (lightOut.sx * v[0] + lightOut.sy * v[1])) , 0.02, 1), long = Math.min(a / cL, 40 * a), K = Math.max(1, Math.min(Math.ceil(long / (1.8 * a)), 6)), fp = Math.max(a, long / K) * 0.85, jit = (hash4(i, j, q, 3) & 1023) / 1024; c[0] = c[1] = c[2] = 0; const sun = sunShare(sky, X, Y);
      for (let k = 0; k < K; k++) { const u = ((k + (K > 1 ? jit : 0.5)) / K - 0.5) * long; one(fr, qx + ex * u, qy + ey * u, fp, v, up, ex, ey, Zc, sun, c, S, E, n1, X3, W3); }
      haze(sky, gd, (X * S[0] + Y * S[1]) / (gd * sh0)); r += c[0] / K * hzOut[3]! + hzOut[0]!; gg += c[1] / K * hzOut[4]! + hzOut[1]!; b += c[2] / K * hzOut[5]! + hzOut[2]!;
    }
    const k = 1 / (ss * ss); rgb[po] = r * k; rgb[po + 1] = gg * k; rgb[po + 2] = b * k;
  }
}
function one(fr: Frame, x: number, y: number, fp: number, v: V3, up: V3, ex: number, ey: number, Z: number, sun: number, out: [number, number, number], S: V3, E: Float32Array, n1: number, X3: number[], W3: number[]): void {
  const { sea, winds, sky, water } = fr; slopes(sea, winds, x, y, fp); const O = lightOut, a = 1 + O.xx, d = 1 + O.yy, bq = O.xy, det = Math.max(a * d - bq * bq, 0.12), sx = clamp((d * O.sx - bq * O.sy) / det, -3, 3) - up[0], sy = clamp((a * O.sy - bq * O.sx) / det, -3, 3) - up[1], G = O.G;
  // spread along the view (1) and across (2)
  const vv = O.vxx, vw = O.vyy, vx = O.vxy, v1 = vv * ex * ex + 2 * vx * ex * ey + vw * ey * ey + 1e-6, v2 = vv * ey * ey - 2 * vx * ex * ey + vw * ex * ex + 1e-6, s1 = sx * ex + sy * ey, s2 = -sx * ey + sy * ex, sd = Math.sqrt(v1), hv = -Math.hypot(v[0], v[1]), wid = 2 * Math.sqrt(v2) * (v[2] + 0.12);
  let R0 = 0, R1 = 0, R2 = 0, Fr = 0, sw = 0; const nodes = sd < 0.004 ? 1 : 3; for (let q = 0; q < nodes; q++) {
    const m1 = s1 + (nodes === 1 ? 0 : X3[q]! * sd), wq = nodes === 1 ? 1 : W3[q]!, il = 1 / Math.sqrt(1 + m1 * m1 + s2 * s2), ch = (v[2] - hv * m1) * il; if (ch <= 0.001) continue; const F0 = fresnel(ch, n1), k = 2 * ch * il, nx = -(m1 * ex - s2 * ey), ny = -(m1 * ey + s2 * ex); let rx = k * nx - v[0], ry = k * ny - v[1], rz = k - v[2], dimm = 1; const wt = wq * ch / il; if (rz < 0.01) { dimm = 1 - 0.55 * smooth(0.01, -0.35, rz); rz = Math.abs(rz) + 0.02; } dome(sky, rx, ry, rz, wid + (nodes === 1 ? 0 : 0.9 * sd)); void rx; void ry; R0 += wt * F0 * dimm * dm[0]!; R1 += wt * F0 * dimm * dm[1]!; R2 += wt * F0 * dimm * dm[2]!; Fr += wt * F0; sw += wt;
  }
  if (sw > 0) { R0 /= sw; R1 /= sw; R2 /= sw; Fr /= sw; }
  // glitter: share of facets that mirror the sun, on top of the drawn slopes
  let gl = 0; if (sun > 0.002 && S[2] > -0.02) { const hx = S[0] + v[0], hy = S[1] + v[1], hz = S[2] + v[2]; if (hz > 1e-3) { const zx = -hx / hz - sx, zy = -hy / hz - sy, w = sky.radius * sky.radius / 14 + 1.5e-5, A = O.vxx + w, D = O.vyy + w, B = O.vxy, dt = Math.max(A * D - B * B, 1e-12), e = (D * zx * zx - 2 * B * zx * zy + A * zy * zy) / (2 * dt); if (e < 14) { const hl = Math.hypot(hx, hy, hz), c2 = (hz / hl) ** 2, cH = (hx * v[0] + hy * v[1] + hz * v[2]) / hl, muV = Math.max(v[2] * 1 - (v[0] * (sx) + v[1] * (sy)), 0.03), muS = Math.max(S[2] - S[0] * sx - S[1] * sy, 0.02); gl = fresnel(cH, n1) * Math.exp(-e) / (2 * Math.PI * Math.sqrt(dt)) / (4 * muV * c2 * c2) * sun / (1 + lam(sat(S[2]), A + D) + lam(sat(v[2]), A + D)); void muS; } } }
  // light out of the water, and through crests lit from behind
  const mu = Math.max((S[2] - S[0] * sx - S[1] * sy) / Math.sqrt(1 + sx * sx + sy * sy), 0), dn = 1 - Fr, h = Z / Math.max(sea.Hs, 0.05), back = sat(-(S[0] * v[0] + S[1] * v[1])), wedge = sat(s1 * -hv * 0 + s1 * 1.6) * smooth(-0.1, 0.75, h) * back * back * sat(1 - S[2]), th = 0.35 * sea.Hs * (1.2 - h) + 0.15;
  foam(fr.foam, x, y, G, fp); const fo = foamOut.cover * 0.97, bu = sat(foamOut.deep) * 0.55;
  const al = 0.42 + 0.2 * fo; for (let q = 0; q < 3; q++) { const Ed = E[q]! * sun * Math.max(S[2], 0) + E[3 + q]!, Rw = water.R[q]! * (1 - bu) + water.bubble[q]! * bu, wl = Ed / Math.PI * Rw * dn / 0.95 + E[q]! * sun * 0.075 * wedge * Math.exp(-water.a[q]! * th * 1.6 - 0.12 * th) * dn * (0.25 + 3 * water.R[q]!), rf = q === 0 ? R0 : q === 1 ? R1 : R2, fL = al / Math.PI * (E[q]! * sun * (0.35 * Math.max(S[2], 0) + 0.65 * mu) + E[3 + q]!); out[q]! += (1 - fo) * (rf + gl * E[q]! + wl) + fo * fL; }
}
