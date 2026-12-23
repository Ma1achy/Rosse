// Camera, apart from the light: lens and eye glare from true brightness, exposure, film-like curve, sRGB.
import { fft2 } from './fft.ts';
export interface Img { W: number; H: number; rgb: Float32Array }
/** A share of all light spread wide: sum of three (1 + (r/a)^2)^-1.5 cores (sizes in px at 1600 wide). Total light is kept. */
export function glare(I: Img, share = 0.05): Img {
  const k = I.W > 900 ? 2 : 1, W = Math.ceil(I.W / k), H = Math.ceil(I.H / k); let n = 256; while (n < W * 1.3) n <<= 1; const N = n * n, K = new Float64Array(N), Ki = new Float64Array(N);
  for (const [a0, s] of [[1.6, 0.5], [11, 0.28], [80, 0.22]] as const) { const a = a0 * I.W / 1600 / k; let z = 0; const f = (i: number, j: number) => { const x = i < n / 2 ? i : i - n, y = j < n / 2 ? j : j - n; return (1 + (x * x + y * y) / (a * a)) ** -1.5; }; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) z += f(i, j); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) K[j * n + i]! += s / z * f(i, j); } fft2(K, Ki, n, -1);
  const out = new Float32Array(I.rgb.length); for (const cs of [[0, 1], [2, 2]]) { const A = new Float64Array(N), B = new Float64Array(N); for (const [q, P] of [[cs[0]!, A], [cs[1]!, B]] as const) for (let j = 0; j < n; j++) { const y = j < H ? j : j < (n + H) / 2 ? H - 1 : 0; for (let i = 0; i < n; i++) { const x = i < W ? i : i < (n + W) / 2 ? W - 1 : 0; let s = 0, m = 0; for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) { const u = x * k + a, v = y * k + b; if (u < I.W && v < I.H) { s += I.rgb[3 * (v * I.W + u) + q]!; m++; } } P[j * n + i] = s / m; } }
    fft2(A, B, n, -1); for (let o = 0; o < N; o++) { const r = K[o]!, i = Ki[o]!, a = A[o]!, b = B[o]!; A[o] = (a * r - b * i) / N; B[o] = (a * i + b * r) / N; } fft2(A, B, n, 1);
    for (const [q, P] of [[cs[0]!, A], [cs[1]!, B]] as const) for (let j = 0; j < I.H; j++) for (let i = 0; i < I.W; i++) { const u = Math.max((i + 0.5) / k - 0.5, 0), v = Math.max((j + 0.5) / k - 0.5, 0), x = u | 0, y = v | 0, f = u - x, g = v - y, o = y * n + x, p = 3 * (j * I.W + i) + q; out[p] = I.rgb[p]! * (1 - share) + share * Math.max(0, (P[o]! * (1 - f) + P[o + 1]! * f) * (1 - g) + (P[o + n]! * (1 - f) + P[o + n + 1]! * f) * g); } }
  return { W: I.W, H: I.H, rgb: out };
}
export const lum = (a: ArrayLike<number>, o: number) => 0.2126 * a[o]! + 0.7152 * a[o + 1]! + 0.0722 * a[o + 2]!;
/** Brightness that a share of the pixels lies under. */
export function level(I: Img, share: number): number { const y = new Float32Array(I.W * I.H); for (let p = 0; p < y.length; p++) y[p] = lum(I.rgb, 3 * p); y.sort(); return y[Math.min(y.length - 1, Math.floor(y.length * share))]!; }
/** Camera white balance from the light on level ground (sun part and sky part), done by `share`: 1 makes a white card white, less keeps some of the colour of the hour. */
export function balance(light: ArrayLike<number>, sunZ: number, share: number, warm = 1): number[] { const g = [0, 1, 2].map(q => light[q]! * Math.max(sunZ, 0) + light[q + 3]!), k = g.map(x => (g[1]! / Math.max(x, 1e-9)) ** share); return [k[0]! * warm, k[1]!, k[2]! / warm]; }
/** `mid` lands on middle grey. Layers see a little of each other, so highlights roll to white while the fall-off keeps its colour. `cool`: white balance, red over blue. */
export function develop(I: Img, mid: number, warm: number | readonly number[] = 1, cross = 0.03): Uint8Array {
  const wb = typeof warm === 'number' ? [warm, 1, 1 / warm] : warm, e = 0.18 / mid, out = new Uint8Array(I.rgb.length), cv = (v: number) => { v = Math.max(v, 0) * 0.9; return Math.min(1, v * (2.51 * v + 0.03) / (v * (2.43 * v + 0.59) + 0.14)); };
  for (let p = 0; p < out.length; p += 3) { const r = Math.max(I.rgb[p]!, 0) * e * wb[0]!, g = Math.max(I.rgb[p + 1]!, 0) * e * wb[1]!, b = Math.max(I.rgb[p + 2]!, 0) * e * wb[2]!, q = [r * (1 - 2 * cross) + (g + b) * cross, g * (1 - 2 * cross) + (r + b) * cross, b * (1 - 2 * cross) + (r + g) * cross]; for (let c = 0; c < 3; c++) { const x = cv(q[c]!), s = x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055, d = ((Math.imul(p + c, 2654435761) >>> 16) & 255) / 256 - 0.5; out[p + c] = Math.max(0, Math.min(255, Math.round(255 * s + d))); } }
  return out;
}
