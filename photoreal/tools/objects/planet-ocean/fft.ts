// Plain radix-2 Fourier transforms on split arrays, enough for square tiles. Sign +: sum of a_k exp(+i k x), no factor.
const plans = new Map<number, { cs: Float64Array; sn: Float64Array; rev: Uint32Array; a: Float64Array; b: Float64Array }>();
function plan(n: number) { let p = plans.get(n); if (!p) { const h = n >> 1, cs = new Float64Array(h), sn = new Float64Array(h), rev = new Uint32Array(n), bits = Math.log2(n); for (let i = 0; i < h; i++) { cs[i] = Math.cos(2 * Math.PI * i / n); sn[i] = Math.sin(2 * Math.PI * i / n); } for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) r |= (i >> b & 1) << (bits - 1 - b); rev[i] = r; } p = { cs, sn, rev, a: new Float64Array(n), b: new Float64Array(n) }; plans.set(n, p); } return p; }
function line(re: Float64Array, im: Float64Array, o: number, st: number, n: number, sg: number): void {
  const { cs, sn, rev, a, b } = plan(n); for (let i = 0; i < n; i++) { const r = o + rev[i]! * st; a[i] = re[r]!; b[i] = im[r]!; }
  for (let i = 0; i < n; i += 2) { const x = a[i + 1]!, y = b[i + 1]!; a[i + 1] = a[i]! - x; b[i + 1] = b[i]! - y; a[i] = a[i]! + x; b[i] = b[i]! + y; }
  for (let s = 4; s <= n; s <<= 1) { const h = s >> 1, q = n / s; for (let k = 0, w = 0; k < h; k++, w += q) { const c = cs[w]!, d = sg * sn[w]!; for (let i = k; i < n; i += s) { const u = i + h, x = a[u]! * c - b[u]! * d, y = a[u]! * d + b[u]! * c; a[u] = a[i]! - x; b[u] = b[i]! - y; a[i] = a[i]! + x; b[i] = b[i]! + y; } } }
  for (let i = 0; i < n; i++) { const r = o + i * st; re[r] = a[i]!; im[r] = b[i]!; }
}
/** In place, n x n. `used`: rows (by |frequency|) that hold anything; the rest are skipped. */
export function fft2(re: Float64Array, im: Float64Array, n: number, sg = 1, used = n): void {
  for (let j = 0; j < n; j++) if (Math.min(j, n - j) <= used) line(re, im, j * n, 1, n, sg); for (let i = 0; i < n; i++) line(re, im, i, n, n, sg);
}
