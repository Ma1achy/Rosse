/**
 * Light round a hole without spin, exactly, for the camera that falls freely from rest far away ("rain"). That camera
 * exists at every radius, inside the horizon too; any other camera at the same place is a boost of it.
 *
 * With x the angle from the direction of the hole, mass 1 and v = sqrt(2 / r):
 *   energy far away    E = 1 - v cos x        (1 at the camera), so g = 1 / E
 *   impact parameter   b = r sin x / E
 *   sweep              phi = integral du / sqrt(1/b^2 - u^2 + 2 u^3), u = 1 / radius
 * and the light came from the sky direction at angle x - bend(x) from the hole. DERIVED; the sweep is Carlson's R_F.
 */
const B2 = 27, SQ27 = Math.sqrt(27);

/** Carlson's R_F(x, y, z) for real arguments of which at most one is zero. */
export function carlsonRF(x: number, y: number, z: number): number {
  for (let i = 0; i < 60; i++) {
    const m = (x + y + z) / 3, dx = 1 - x / m, dy = 1 - y / m, dz = -dx - dy;
    if (Math.max(Math.abs(dx), Math.abs(dy), Math.abs(dz)) < 3e-3) return series(dx * dy - dz * dz, dx * dy * dz, m);
    const a = Math.sqrt(x), b = Math.sqrt(y), c = Math.sqrt(z), l = a * b + a * c + b * c;
    x = (x + l) / 4; y = (y + l) / 4; z = (z + l) / 4;
  }
  return NaN;
}
const series = (e2: number, e3: number, m: number) =>
  (1 - e2 / 10 + e3 / 14 + e2 * e2 / 24 - 3 * e2 * e3 / 44) / Math.sqrt(m);
/** R_F(x, p + iq, p - iq). */
export function carlsonRFPair(x: number, p: number, q: number): number {
  for (let i = 0; i < 60; i++) {
    const m = (x + 2 * p) / 3, dx = 1 - x / m, dp = 1 - p / m, dq = -q / m;
    if (Math.max(Math.abs(dx), Math.hypot(dp, dq)) < 3e-3) { const n = dp * dp + dq * dq; return series(n - dx * dx, dx * n, m); }
    // The square roots of a conjugate pair are one: re +- i im.
    const a = Math.sqrt(x), n = Math.hypot(p, q), re = Math.sqrt((n + p) / 2), l = 2 * a * re + n;
    x = (x + l) / 4; p = (p + l) / 4; q /= 4;
  }
  return NaN;
}

/**
 * Integral of du / sqrt(c - u^2 + 2 u^3) from 0 to x, c = 1 / b^2, `gap` = 1/27 - c given apart to keep its digits.
 * `turn` takes x at the turning point. Roots: 1/6 - cos(e) / 3 with cos 3e = 1 - 54 gap (three real), or the cosh form.
 */
function sweep(y: number, x: number, c: number, gap: number, turn: boolean): number {
  if (gap >= 0) {
    const e = 2 * Math.asin(Math.sqrt(Math.min(27 * gap, 1))) / 3, third = 2 * Math.PI / 3;
    const low = 1 / 6 - Math.cos(e) / 3, mid = 1 / 6 - Math.cos(e - third) / 3, high = 1 / 6 - Math.cos(e + third) / 3;
    if (turn) x = mid;
    if (x - y < 1e-15) return 0;
    const X1 = Math.sqrt(2 * (x - low)), X2 = turn ? 0 : Math.sqrt(Math.max(mid - x, 0)), X3 = Math.sqrt(Math.max(high - x, 0));
    const Y1 = Math.sqrt(2 * (y - low)), Y2 = Math.sqrt(Math.max(mid - y, 0)), Y3 = Math.sqrt(Math.max(high - y, 0)), d = 1 / (x - y);
    const a = (X1 * X2 * Y3 + Y1 * Y2 * X3) * d, b = (X1 * X3 * Y2 + Y1 * Y3 * X2) * d, g = (X2 * X3 * Y1 + Y2 * Y3 * X1) * d;
    return 2 * carlsonRF(a * a, b * b, g * g);
  }
  const low = 1 / 6 - Math.cosh(Math.acosh(1 - 54 * gap) / 3) / 3, half = 0.25 - low / 2, im2 = Math.max(-c / (2 * low) - half * half, 0);
  const X1 = Math.sqrt(2 * (x - low)), Y1 = Math.sqrt(2 * (y - low)), d = 1 / (x - y), im = Math.sqrt(im2);
  // (u - p)(u - q) and the square roots of its conjugate factors at x and y.
  const root = (u: number) => { const r = half - u, n = Math.hypot(r, im), re = Math.sqrt((n + r) / 2); return [n, re, im / (2 * re)] as const; };
  const [nx, xr, xi] = root(x), [ny, yr, yi] = root(y);
  const g = (nx * Y1 + ny * X1) * d; // U23: the pair multiplied out
  // U12 = X1 X2 Y3 + Y1 Y2 X3, with X2, X3 and Y2, Y3 conjugate: complex, and U13 its conjugate.
  const re = (X1 * (xr * yr + xi * yi) + Y1 * (yr * xr + yi * xi)) * d, i2 = (X1 * (xi * yr - xr * yi) + Y1 * (yi * xr - yr * xi)) * d;
  return 2 * carlsonRFPair(g * g, re * re - i2 * i2, 2 * re * i2);
}

const speed = (r: number) => Math.sqrt(2 / r);
/** Angular radius of the dark for the rain camera at radius r (from the direction of the hole). */
export function darkEdge(r: number): number {
  const p = SQ27 * speed(r), q = Math.acos(Math.min(SQ27 / Math.hypot(r, p), 1));
  return Math.atan2(r, p) + (r > 3 ? -q : q);
}

/** Bend of the light the rain camera at r sees at angle x = darkEdge(r) + past. The sky direction is at x - bend. */
export function bend(r: number, past: number): number {
  const edge = darkEdge(r), x = edge + past, v = speed(r), E = 1 - v * Math.cos(x);
  if (x >= Math.PI - 1e-14) return 0;
  const s = Math.sin(x), c = (E / (r * s)) ** 2, u0 = 1 / r;
  // 1/27 - 1/b^2 = (h(x) h2(x)) / (27 r^2 s^2) with h = r s - sqrt27 E, which is a difference of cosines: keep its digits.
  const p = SQ27 * v, A = Math.hypot(r, p), mid = Math.atan2(r, p);
  const h = A * 2 * Math.sin((2 * mid - edge - x) / 2) * Math.sin(past / 2);
  const gap = h * (r * s + SQ27 * E) / (B2 * r * r * s * s);
  const inward = Math.cos(x) > v; // where the light is followed back to
  if (inward && gap <= 0) return NaN;
  // Followed inwards the light turns and comes out again; outwards it goes straight up.
  const phi = inward ? sweep(0, 1, c, gap, true) + sweep(u0, 1, c, gap, true) : sweep(0, u0, c, gap, false);
  // Swept angle from the camera to infinity, measured from straight out: the sky direction is at phi from "out", and so
  // at pi - phi from the hole.
  return x - (Math.PI - phi);
}

/** Table of the bend over w = ln((pi - edge) / (x - edge)), evenly spaced on [0, W]: value and slope per entry. */
export const ROUND_N = 1024, ROUND_W = 16;
export function roundTable(r: number, out = new Float32Array(2 * ROUND_N)): { edge: number; table: Float32Array } {
  const edge = darkEdge(r), span = Math.PI - edge, h = ROUND_W / (ROUND_N - 1), b = new Float64Array(ROUND_N);
  for (let k = 0; k < ROUND_N; k++) b[k] = bend(r, span * Math.exp(-k * h));
  for (let k = 0; k < ROUND_N; k++) {
    const slope = k > 1 && k < ROUND_N - 2 ? (8 * (b[k + 1]! - b[k - 1]!) - (b[k + 2]! - b[k - 2]!)) / 12
      : k < 2 ? -1.5 * b[k]! + 2 * b[k + 1]! - 0.5 * b[k + 2]! : 1.5 * b[k]! - 2 * b[k - 1]! + 0.5 * b[k - 2]!;
    out[2 * k] = b[k]!;
    out[2 * k + 1] = slope;
  }
  return { edge, table: out };
}
