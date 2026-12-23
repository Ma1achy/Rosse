// Camera step, kept apart from the light: supersample reduction, drops and stars, glare with wide wings, exposure, film curve, sRGB.
import { writeFileSync } from 'node:fs';
import { writePng } from '../planet-surfaces/png.ts';
import { type Frame, KN, type View } from './trace.ts';

/** Transmittance of the gas in front of a pixel at a distance, from eight knots. */
export function knot(F: Frame, i: number, j: number, t: number): number { const W4 = F.W >> 2, x = Math.min(i >> 2, W4 - 1), y = Math.min(j >> 2, (F.H >> 2) - 1), o = (y * W4 + x) * KN, u = t / F.kd * KN, k = Math.floor(u), f = u - k, a = k <= 0 ? 1 : F.knots[o + Math.min(k, KN) - 1]!, b = F.knots[o + Math.min(k, KN - 1)]!; return a + (b - a) * f * (k >= KN ? 0 : 1); }
/** Seeded stars on empty sky pixels: [x, y, z, lux r, g, b]. */
export function putStars(v: View, F: Frame, S: Float32Array, k = 1): void {
  const px = 2 * v.tan / F.H, om = px * px; for (let q = 0; q < S.length; q += 6) { const x = S[q]!, y = S[q + 1]!, z = S[q + 2]!, d = x * v.f[0]! + y * v.f[1]! + z * v.f[2]!; if (d < 0.1) continue; const u = (x * v.r[0]! + y * v.r[1]! + z * v.r[2]!) / d / px + F.W / 2, w = F.H / 2 - (x * v.u[0]! + y * v.u[1]! + z * v.u[2]!) / d / px, i0 = Math.floor(u - 1.5), j0 = Math.floor(w - 1.5); if (i0 < 0 || j0 < 0 || i0 > F.W - 5 || j0 > F.H - 5) continue; for (let j = j0; j < j0 + 5; j++) for (let i = i0; i < i0 + 5; i++) { const p = j * F.W + i; if (F.t[p]! < 1e8) continue; const g = Math.exp(-((i + 0.5 - u) ** 2 + (j + 0.5 - w) ** 2) / 1.6) / (Math.PI * 1.6) / om * k * knot(F, i, j, F.kd); for (let c = 0; c < 3; c++) F.rgb[p * 3 + c]! += g * S[q + 3 + c]!; } }
}
/** Drops as short streaks: [x, y, z, vx, vy, vz, radius, r, g, b (radiance)] sorted far to near, opaque where they cover. */
export function putDrops(v: View, F: Frame, D: Float32Array, exposure: number): void {
  const px = 2 * v.tan / F.H, n = D.length / 10, dep = new Float32Array(n), P = (x: number, y: number, z: number, o: number[]) => { x -= v.eye[0]!; y -= v.eye[1]!; z -= v.eye[2]!; const d = x * v.f[0]! + y * v.f[1]! + z * v.f[2]!; o[2] = d; o[0] = (x * v.r[0]! + y * v.r[1]! + z * v.r[2]!) / d / px + F.W / 2; o[1] = F.H / 2 - (x * v.u[0]! + y * v.u[1]! + z * v.u[2]!) / d / px; }, a = [0, 0, 0], b = [0, 0, 0];
  for (let q = 0; q < n; q++) { P(D[q * 10]!, D[q * 10 + 1]!, D[q * 10 + 2]!, a); dep[q] = a[2]!; } const ord = Array.from({ length: n }, (_, i) => i).filter(i => dep[i]! > 0.5).sort((x, y) => dep[y]! - dep[x]!);
  for (const q of ord) { const e = q * 10; P(D[e]!, D[e + 1]!, D[e + 2]!, a); P(D[e]! + D[e + 3]! * exposure, D[e + 1]! + D[e + 4]! * exposure, D[e + 2]! + D[e + 5]! * exposure, b); const R = D[e + 6]! / px / a[2]!, r = Math.max(R, 0.75), dx = b[0]! - a[0]!, dy = b[1]! - a[1]!, L = Math.hypot(dx, dy), al = Math.min(1, Math.PI * R * R / (Math.PI * r * r + 2 * r * L) * (R > 0.75 ? 1.6 : 1)); const i0 = Math.max(0, Math.floor(Math.min(a[0]!, b[0]!) - r)), i1 = Math.min(F.W - 1, Math.ceil(Math.max(a[0]!, b[0]!) + r)), j0 = Math.max(0, Math.floor(Math.min(a[1]!, b[1]!) - r)), j1 = Math.min(F.H - 1, Math.ceil(Math.max(a[1]!, b[1]!) + r)); if (i1 - i0 > 900 || j1 - j0 > 900) continue;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const p = j * F.W + i; if (F.t[p]! < dep[q]!) continue; const X = i + 0.5 - a[0]!, Y = j + 0.5 - a[1]!, s = L > 0 ? Math.min(1, Math.max(0, (X * dx + Y * dy) / (L * L))) : 0, d = Math.hypot(X - s * dx, Y - s * dy); if (d > r + 0.5) continue; const w = al * Math.min(1, r + 0.5 - d), T = knot(F, i, j, dep[q]!); for (let c = 0; c < 3; c++) F.rgb[p * 3 + c] = F.rgb[p * 3 + c]! * (1 - w * T) + w * T * D[e + 7 + c]!; } }
}
export interface Img { W: number; H: number; rgb: Float32Array }
/** Average ss x ss samples. */
export function reduce(F: Frame, ss: number): Img { const W = F.W / ss | 0, H = F.H / ss | 0, o = new Float32Array(W * H * 3); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) for (let c = 0; c < 3; c++) { let s = 0; for (let b = 0; b < ss; b++) for (let a = 0; a < ss; a++) s += F.rgb[((j * ss + b) * F.W + i * ss + a) * 3 + c]!; o[(j * W + i) * 3 + c] = s / (ss * ss); } return { W, H, rgb: o }; }

function fft(re: Float32Array, im: Float32Array, o: number, st: number, n: number, cs: Float64Array, sn: Float64Array, a: Float64Array, b: Float64Array): void {
  for (let i = 0, j = 0; i < n; i++) { a[j] = re[o + i * st]!; b[j] = im[o + i * st]!; let m = n >> 1; while (m >= 1 && j & m) { j ^= m; m >>= 1; } j |= m; }
  for (let s = 2; s <= n; s <<= 1) { const h = s >> 1, q = n / s; for (let i = 0; i < n; i += s) for (let k = 0; k < h; k++) { const c = cs[k * q]!, d = sn[k * q]!, u = i + k + h, x = a[u]! * c - b[u]! * d, y = a[u]! * d + b[u]! * c; a[u] = a[i + k]! - x; b[u] = b[i + k]! - y; a[i + k]! += x; b[i + k]! += y; } }
  for (let i = 0; i < n; i++) { re[o + i * st] = a[i]!; im[o + i * st] = b[i]!; }
}
function fft2(re: Float32Array, im: Float32Array, n: number, inv: boolean): void { const cs = new Float64Array(n / 2), sn = new Float64Array(n / 2), a = new Float64Array(n), b = new Float64Array(n); for (let i = 0; i < n / 2; i++) { cs[i] = Math.cos(2 * Math.PI * i / n); sn[i] = (inv ? 1 : -1) * Math.sin(2 * Math.PI * i / n); } for (let j = 0; j < n; j++) fft(re, im, j * n, 1, n, cs, sn, a, b); for (let i = 0; i < n; i++) fft(re, im, i, n, n, cs, sn, a, b); }
/** Lens glare: a share of the light spread by a wide profile, sum of (1 + (r/a)^2)^-1.5 cores of three sizes. Share and sizes are typical of a clean camera lens (PRIOR); total light is kept. */
export function glare(I: Img, share = 0.06, scale = 1): Img {
  const half = I.W > 900, k = half ? 2 : 1, W = I.W / k | 0, H = I.H / k | 0; let n = 256; while (n < W * 1.35) n <<= 1; const K = new Float32Array(n * n), Ki = new Float32Array(n * n), w = [[2.2, 0.45], [14, 0.3], [90, 0.25]].map(([a, s]) => [a! * scale * I.W / 1600 / k, s!]); let S = 0;
  for (const [a, s] of w) { let z = 0; const f = (x: number, y: number) => (1 + (x * x + y * y) / (a! * a!)) ** -1.5; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) z += f(i < n / 2 ? i : i - n, j < n / 2 ? j : j - n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) K[j * n + i]! += s! / z * f(i < n / 2 ? i : i - n, j < n / 2 ? j : j - n); S += s!; } void S; fft2(K, Ki, n, false);
  const out = new Float32Array(I.rgb.length), ch = (c: number, A: Float32Array) => { for (let j = 0; j < n; j++) { const y = j < H ? j : j - H < (n - H) / 2 ? H - 1 : 0; void y; if (j >= H) break; for (let i = 0; i < W; i++) { let s = 0; for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) s += I.rgb[((j * k + b) * I.W + i * k + a) * 3 + c]!; A[j * n + i] = s / (k * k); } } };
  const put = (c: number, A: Float32Array) => { for (let j = 0; j < I.H; j++) for (let i = 0; i < I.W; i++) { const u = Math.min(Math.max((i + 0.5) / k - 0.5, 0), W - 1.001), v = Math.min(Math.max((j + 0.5) / k - 0.5, 0), H - 1.001), x = u | 0, y = v | 0, f = u - x, g = v - y, o = y * n + x; const s = (A[o]! * (1 - f) + A[o + 1]! * f) * (1 - g) + (A[o + n]! * (1 - f) + A[o + n + 1]! * f) * g, p = (j * I.W + i) * 3 + c; out[p] = I.rgb[p]! * (1 - share) + share * Math.max(0, s); } };
  for (const pair of [[0, 1], [2]]) { const A = new Float32Array(n * n), B = new Float32Array(n * n); ch(pair[0]!, A); if (pair.length > 1) ch(pair[1]!, B); fft2(A, B, n, false); for (let q = 0; q < n * n; q++) { const r = K[q]!, i = Ki[q]!, a = A[q]!, b = B[q]!; A[q] = (a * r - b * i) / (n * n); B[q] = (a * i + b * r) / (n * n); } fft2(A, B, n, true); put(pair[0]!, A); if (pair.length > 1) put(pair[1]!, B); }
  return { W: I.W, H: I.H, rgb: out };
}
/** Exposure so that luminance `mid` (cd/m2) lands on middle grey, film-like curve per layer, then sRGB. The three film layers each see a little of the others (cross), so strong orange runs to yellow and then white, as film and sensors do. */
export function develop(I: Img, mid: number, o: { cross?: number; toe?: number } = {}): Uint8Array {
  const e = 0.18 / mid, x = o.cross ?? 0.035, out = new Uint8Array(I.rgb.length), M = [1.6605, -0.5876, -0.0728, -0.1246, 1.1329, -0.0083, -0.0182, -0.1006, 1.1187];
  const curve = (v: number) => { v = Math.max(0, v) * 0.82; return Math.min(1, v * (2.51 * v + 0.03) / (v * (2.43 * v + 0.59) + 0.14)) / 1.0; };
  for (let p = 0; p < I.rgb.length; p += 3) {
    const r0 = Math.max(0, I.rgb[p]!) * e, g0 = Math.max(0, I.rgb[p + 1]!) * e, b0 = Math.max(0, I.rgb[p + 2]!) * e, r = r0 * (1 - 2 * x) + (g0 + b0) * x, g = g0 * (1 - 2 * x) + (r0 + b0) * x, b = b0 * (1 - 1.4 * x) + g0 * x + r0 * x * 0.4, R = curve(r), G = curve(g), B = curve(b);
    let q = [0, 3, 6].map(i => M[i]! * R + M[i + 1]! * G + M[i + 2]! * B); const lo = Math.min(...q), y = 0.2627 * R + 0.678 * G + 0.0593 * B; if (lo < 0 && y > 0) { const k = y / (y - lo); q = q.map(z => y + (z - y) * k); }
    for (let c = 0; c < 3; c++) { const s = q[c]!, z = s <= 0.0031308 ? 12.92 * s : 1.055 * Math.min(s, 1) ** (1 / 2.4) - 0.055, d = ((Math.imul(p + c, 2654435761) >>> 16) & 255) / 256 - 0.5; out[p + c] = Math.max(0, Math.min(255, Math.round(255 * z + d))); }
  } return out;
}
/** Luminance below which a share of the pixels lies. */
export function level(I: Img, share: number): number { const y = new Float32Array(I.W * I.H); for (let p = 0; p < y.length; p++) y[p] = 0.2627 * I.rgb[p * 3]! + 0.678 * I.rgb[p * 3 + 1]! + 0.0593 * I.rgb[p * 3 + 2]!; y.sort(); return y[Math.min(y.length - 1, Math.floor(y.length * share))]!; }
export function save(path: string, I: Img, mid: number, o: { cross?: number; glare?: number; linear?: boolean } = {}): void { const g = o.glare === 0 ? I : glare(I, o.glare ?? 0.06); writePng(path + '.png', I.W, I.H, develop(g, mid, o)); if (o.linear) writeFileSync(path + '.f32', Buffer.from(I.rgb.buffer)); }
