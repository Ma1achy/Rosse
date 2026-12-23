// One reflection law for every surface: a rough matte part and a gloss part, each keeping its energy and sharing the light between them.
// Matte: the energy-preserving Oren-Nayar model (EON; Portsmouth, Kutz and Hill, JCGT 2025). Written from its published formulas; the four fit numbers are the paper's.
// Gloss: GGX with height-correlated Smith masking, and the light of later bounces between facets put back by a reciprocal lobe (after Kulla and Conty 2017).
// Sharing: matte light must get in and out past the gloss, so it is scaled by what the gloss leaves at both angles (after Kelemen and Szirmay-Kalos 2001).
// Everything is per channel, so a channel may be red, 1.6 um or 10 um: the law does not know. Directions point away from the surface.

const PI = Math.PI, clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);

// ---- matte
const C1 = 0.5 - 2 / (3 * PI), C2 = 2 / 3 - 28 / (15 * PI);
/** Share of light a white rough face returns after one meeting, seen at cosine mu. r: roughness 0..1. */
export function matteE(mu: number, r: number): number {
  const m = 1 - clamp01(mu);
  return (1 + r * m * (0.0571085289 + m * (0.491881867 + m * (-0.332181442 + m * 0.0714429953)))) / (1 + C1 * r);
}
/** Matte reflection for one channel, 1/sr. li: cosine between the two directions. */
export function matte(rho: number, r: number, mi: number, mo: number, li: number): number {
  const s = li - mi * mo, st = s > 0 ? s / Math.max(mi, mo, 1e-6) : s, A = 1 / (1 + C1 * r), avg = A * (1 + C2 * r);
  const one = rho / PI * A * (1 + r * st), again = rho * rho * avg / (1 - rho * (1 - avg));
  return one + again / PI * Math.max(1e-7, 1 - matteE(mo, r)) * Math.max(1e-7, 1 - matteE(mi, r)) / Math.max(1e-7, 1 - avg);
}

// ---- gloss
export const ggxD = (nh: number, a: number) => { const a2 = a * a, d = nh * nh * (a2 - 1) + 1; return a2 / (PI * d * d); };
/** Smith masking and shadowing together, over 4 mi mo. */
export const ggxV = (mi: number, mo: number, a: number) => { const a2 = a * a; return 0.5 / (mi * Math.sqrt(mo * mo * (1 - a2) + a2) + mo * Math.sqrt(mi * mi * (1 - a2) + a2) + 1e-9); };
export const schlick = (f0: number, c: number) => { const m = 1 - clamp01(c), m2 = m * m; return f0 + (1 - f0) * m2 * m2 * m; };
/** A facet normal among those seen from (vx, vy, vz), z up (after Heitz 2018; written from the geometry: a point on the half disc the stretched view sees). */
export function facet(vx: number, vy: number, vz: number, a: number, u: number, w: number, o: Float64Array): void {
  let X = a * vx, Y = a * vy, Z = vz; const l = 1 / Math.hypot(X, Y, Z); X *= l; Y *= l; Z *= l;
  const q = Math.hypot(X, Y), tx = q > 1e-9 ? -Y / q : 1, ty = q > 1e-9 ? X / q : 0, bx = -Z * ty, by = Z * tx, bz = X * ty - Y * tx;
  const r = Math.sqrt(u), p = 2 * PI * w, c = r * Math.cos(p), k = 0.5 * (1 + Z), s = (1 - k) * Math.sqrt(Math.max(0, 1 - c * c)) + k * r * Math.sin(p), e = Math.sqrt(Math.max(0, 1 - c * c - s * s));
  const hx = a * (c * tx + s * bx + e * X), hy = a * (c * ty + s * by + e * Y), hz = Math.max(1e-6, s * bz + e * Z), m = 1 / Math.hypot(hx, hy, hz); o[0] = hx * m; o[1] = hy * m; o[2] = hz * m;
}
/** Table of the gloss part's own albedo, split so that any reflectance f0 can be put in afterwards: total = f0 A + B. Rows: roughness alpha = (i/(N-1))^2 floor 0.02; columns: cosine. */
export const N = 24;
const TA = new Float64Array(N * N), TB = new Float64Array(N * N), AV = new Float64Array(N);
export const alphaOf = (i: number) => Math.max(0.02, (i / (N - 1)) ** 2);
{ // our own integration: 32 x 16 visible-normal samples for each entry
  const h = new Float64Array(3);
  for (let i = 0; i < N; i++) { const a = alphaOf(i), a2 = a * a; for (let j = 0; j < N; j++) {
    const mo = Math.max(0.01, j / (N - 1)), vx = Math.sqrt(1 - mo * mo); let A = 0, B = 0;
    for (let p = 0; p < 32; p++) for (let q = 0; q < 16; q++) { facet(vx, 0, mo, a, (p + 0.5) / 32, (q + 0.5) / 16, h); const vh = vx * h[0]! + mo * h[2]!, mi = 2 * vh * h[2]! - mo; if (mi <= 0) continue;
      const li = Math.sqrt(a2 + (1 - a2) * mi * mi), lo = Math.sqrt(a2 + (1 - a2) * mo * mo), w = mi * (lo + mo) / (mo * li + mi * lo), f = (1 - vh) ** 5; A += w * (1 - f); B += w * f; }
    TA[i * N + j] = A / 512; TB[i * N + j] = B / 512; }
    let s = 0; for (let j = 0; j < N - 1; j++) { const m0 = j / (N - 1), m1 = (j + 1) / (N - 1), o = i * N + j; s += ((TA[o]! + TB[o]!) * (2 * m0 + m1) + (TA[o + 1]! + TB[o + 1]!) * (m0 + 2 * m1)) * (m1 - m0) / 3; } AV[i] = s; }
}
/** The table itself, for the shader twin. */
export const TABLE = { A: TA, B: TB, mean: AV };
/** Result of a table read. */
export const T = { A: 0, B: 0, mean: 0 };
export function look(mu: number, a: number): void {
  const u = Math.sqrt(clamp01(a)) * (N - 1), v = clamp01(mu) * (N - 1), i = Math.min(N - 2, u | 0), j = Math.min(N - 2, v | 0), s = u - i, t = v - j, o = i * N + j;
  const m = (G: Float64Array) => (G[o]! * (1 - t) + G[o + 1]! * t) * (1 - s) + (G[o + N]! * (1 - t) + G[o + N + 1]! * t) * s; T.A = m(TA); T.B = m(TB); T.mean = AV[i]! * (1 - s) + AV[i + 1]! * s;
}
/** Mean of Schlick's law over all directions. */
const fMean = (f0: number) => f0 + (1 - f0) / 21;
/** Colour gained by the light that bounces again between facets. */
const again = (f0: number, mean: number) => { const f = fMean(f0); return f * f * mean / (1 - f * (1 - mean)); };
/** Whole share of light the gloss part returns when seen at cosine mu, in even light. */
export function glossE(f0: number, a: number, mu: number): number { look(mu, a); return f0 * T.A + T.B + (1 - T.A - T.B) * again(f0, T.mean); }
/** Mean of glossE over the hemisphere, cosine weighted (8 points). */
const GM = new Map<number, number>();
export function glossMean(f0: number, a: number): number { const k = Math.round(f0 * 255) * 256 + Math.round(clamp01(a) * 255); let v = GM.get(k); if (v === undefined) { v = 0; const f = Math.round(f0 * 255) / 255, b = Math.round(clamp01(a) * 255) / 255; for (let i = 0; i < 16; i++) v += glossE(f, b, Math.sqrt((i + 0.5) / 16)) / 16; GM.set(k, v); } return v; }

/** What a face is, for light. Every value is per channel where the band matters. */
export interface Face { /** matte reflectance, per channel */ rho: ArrayLike<number>; /** roughness of the matte part, 0 smooth .. 1 */ r: number; /** reflectance facing the surface, per channel; a metal has rho 0 and its spectrum here */ f0: ArrayLike<number>; /** GGX roughness */ a: number }
/** Light leaving towards o for light arriving from i, times the cosine at i. n, i, o unit vectors, all pointing out. Adds matte to `m` and gloss to `g` (so they can be shown and filtered apart). */
export function reflect(F: Face, n: readonly number[], i: readonly number[], o: readonly number[], m: Float64Array, g: Float64Array): void {
  const mi = n[0]! * i[0]! + n[1]! * i[1]! + n[2]! * i[2]!, mo = Math.max(1e-3, n[0]! * o[0]! + n[1]! * o[1]! + n[2]! * o[2]!); if (mi <= 0) return;
  const li = i[0]! * o[0]! + i[1]! * o[1]! + i[2]! * o[2]!, l = 1 / Math.sqrt(Math.max(1e-9, 2 + 2 * li)), nh = Math.min(1, (mi + mo) * l), vh = Math.min(1, (1 + li) * l), a = Math.max(0.02, F.a), D = ggxD(nh, a) * ggxV(mi, mo, a);
  look(mi, a); const Ei = T.A + T.B; look(mo, a); const Eo = T.A + T.B, mean = T.mean, lobe = (1 - Ei) * (1 - Eo) / (PI * Math.max(1e-4, 1 - mean));
  for (let c = 0; c < m.length; c++) { const f0 = F.f0[c]!; g[c] = (D * schlick(f0, vh) + lobe * again(f0, mean)) * mi; m[c] = F.rho[c]! > 0 ? matte(F.rho[c]!, F.r, mi, mo, li) * pass(f0, a, mi, mo) * mi : 0; }
}
/** Share of matte light left by the gloss on the way in and out. */
export const pass = (f0: number, a: number, mi: number, mo: number) => (1 - glossE(f0, a, mi)) * (1 - glossE(f0, a, mo)) / Math.max(1e-4, 1 - glossMean(f0, a));
/** Matte light returned in even light E = 1 at view cosine mo: what soft light (sky, bounces) is multiplied by, instead of rho. */
export function matteAll(rho: number, r: number, f0: number, a: number, mo: number): number {
  const A = 1 / (1 + C1 * r), avg = A * (1 + C2 * r), e = matteE(mo, r); return (rho * e + rho * rho * avg / (1 - rho * (1 - avg)) * (1 - e)) * (1 - glossE(f0, a, mo));
}
/** Share of all light a face sends back, whichever way it came and went: what a bounce is multiplied by. A rough face returns less than its rho, for part of the light meets it twice. */
export function returns(rho: number, r: number, f0: number, a: number): number { const avg = (1 + C2 * r) / (1 + C1 * r), g = glossMean(f0, a); return (rho * avg + rho * rho * avg / (1 - rho * (1 - avg)) * (1 - avg)) * (1 - g) + g; }
/** Relief too small to draw, given as the variance of its slopes, widens the gloss: slope variances add, and GGX's alpha^2 stands for twice the variance (its core, not its endless tail). Also the matte roughness grows. */
export const widen = (a: number, slope2: number) => Math.min(1, Math.sqrt(a * a + 2 * Math.min(slope2, 0.5)));
export const rougher = (r: number, slope2: number) => Math.min(1, Math.sqrt(r * r + 2 * Math.min(slope2, 0.5)));
