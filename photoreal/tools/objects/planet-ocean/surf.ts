// Waves over a beach: they slow, turn toward the shore, steepen, break where the water gets as shallow as they are high,
// run on as foaming bores and wash up the sand. Closed form in place and time, laid over the open-sea tiles.
// Phase, height and breaking place follow linear theory, energy flux and the breaker index; the shape of the curl is a drawn curve (approximate).
import { clamp, hash4, noise, sat, smooth } from '../planet-surfaces/core.ts';
export interface Beach { /** shore passes this far from the camera, m, in direction az (rad) out to sea */ at: number; out: number; /** bed slope */ slope: number; /** deep-water height, m, period, s, and angle of the waves to the shore, rad */ H: number; T: number; ang: number; g: number; seed: number }
const N = 512, tabs = new Map<string, { smax: number; S: Float64Array; H: Float64Array; k: Float64Array; ky: number }>();
/** Bed below still water at s m from the shore line; negative on land. A gentle bar, uneven along the shore. */
export function bed(b: Beach, s: number, y: number): number { const v = 9 * noise(y / 85, 0.3, 0.7, b.seed) + 4 * noise(y / 31, 1.3, 0.7, b.seed); s += v * (s > 0 ? 1 : 0.35); return s <= 0 ? s * b.slope * 1.3 : b.slope * (s - 22 * Math.exp(-(((s - 95) / 32) ** 2)) * (0.75 + 0.35 * noise(y / 120, 5, 5, b.seed))) * 1.0 + 0.0 * y; }
/** Local wavenumber by bisection-free Newton steps on w^2 = g k tanh(k d). */
export function wavenumber(w: number, d: number, g: number): number { let k = w * w / g / Math.sqrt(Math.tanh(Math.max(w * w * d / g, 1e-6))); for (let i = 0; i < 6; i++) { const t = Math.tanh(k * d), f = g * k * t - w * w, df = g * t + g * k * d * (1 - t * t); k -= f / df; } return k; }
let lastB: Beach | null = null, lastT: ReturnType<typeof make>;
const table = (b: Beach) => { if (b !== lastB) { lastT = make(b); lastB = b; } return lastT; };
function make(b: Beach) {
  const key = JSON.stringify(b); let t = tabs.get(key); if (t) return t; const smax = 900, S = new Float64Array(N + 1), H = new Float64Array(N + 1), K = new Float64Array(N + 1), w = 2 * Math.PI / b.T, k0 = w * w / b.g, ky = k0 * Math.sin(b.ang), cg0 = 0.5 * b.g / w; let ph = 0;
  for (let i = 0; i <= N; i++) { const s = smax * i / N, d = Math.max(b.slope * s, 0.25), k = wavenumber(w, d, b.g), c = w / k, n = 0.5 * (1 + 2 * k * d / Math.sinh(Math.min(2 * k * d, 40))), ks = Math.sqrt(Math.max(k * k - ky * ky, 1e-8)), Ks = Math.sqrt(cg0 / (n * c)), Kr = Math.sqrt(Math.cos(b.ang) / (ks / k)); if (i) ph += ks * smax / N; S[i] = ph; H[i] = b.H * Math.min(Ks, 1.9) * Kr; K[i] = k; } t = { smax, S, H, k: K, ky }; tabs.set(key, t); return t;
}
const lin = (A: Float64Array, u: number) => { const i = Math.min(u | 0, N - 1); return A[i]! + (A[i + 1]! - A[i]!) * (u - i); };
/** h: height; ds: shift toward the shore (m); foam 0..1 fresh and old; edge: height of the thin wash; depth: still-water depth; s: distance out. */
export const surfOut = { h: 0, ds: 0, foam: 0, old: 0, depth: 0, s: 0, wet: 0, calm: 1 };
export const toShore = (b: Beach, x: number, y: number): [number, number] => { const c = Math.cos(b.out), q = Math.sin(b.out); return [x * c + y * q - b.at, -x * q + y * c]; };
export function surf(b: Beach, x: number, y: number, t: number): void {
  const T = table(b), [s, l] = toShore(b, x, y), O = surfOut, d = bed(b, s, l), w = 2 * Math.PI / b.T; O.s = s; O.depth = d; O.h = O.ds = O.foam = O.old = 0; O.wet = 0; O.calm = smooth(-0.1, 3.5, d); if (s < -90) return;
  const u = clamp(s / T.smax * N, 0, N), wob = 0.9 * noise(l / 130, 0.4 * s / 130, t / 60, b.seed + 3), th = lin(T.S, u) + T.ky * l + w * t + wob + (s > T.smax ? (s - T.smax) * T.k[N]! : 0);
  // wave number n and place in it, 0 at the crest, positive in front (toward the shore)
  const fr = th / (2 * Math.PI), H0 = lin(T.H, u), k = lin(T.k, u), dd = Math.max(d, 0.02);
  for (let q = -1; q < 3; q++) {
    const n = Math.floor(fr) + q, a = (n - fr) * 2 * Math.PI, set = 0.72 + 0.28 * Math.sin(n * 0.83 + b.seed) + 0.18 * (hash4(n, 3, 3, b.seed) / 4294967296 - 0.5), H = Math.max(H0 * set * (1 + 0.30 * noise(l / 70, n * 1.7, 0.5, b.seed + 9)), 0.02), lim = 0.86 * dd, db = H / 0.86, past = (db - dd) / b.slope, over = sat(H / lim);   // past: metres run since breaking began (negative before)
    const near = -a / k, fade = Math.exp(-Math.max(past, 0) / 60), Hl = past <= 0 ? H : lim * (0.45 + 0.55 * fade), sh = 1 + 3.2 * over ** 3;       // peaked crest, flat trough
    const lean = smooth(-14, 3, past) * smooth(16, 5, past), bore = smooth(2, 12, past), front = near < 0 ? 0 : 1; void front;
    // near > 0: behind the crest (seaward); near < 0: in front of it
    const wid = (near > 0 ? 1.0 + 0.6 * bore : 1.0 - 0.62 * Math.max(0.6 * lean, bore)) / (k * sh), e = near / wid, bump = 1 / Math.cosh(Math.min(Math.abs(e) * 1.15, 20)) ** 2; if (bump < 1e-4 && Math.abs(near) > 60) continue;
    O.h += Hl * (bump - (d > 0 ? 0.16 * Math.max(0, 1 - Math.abs(a) / (2 * Math.PI)) : 0)) * smooth(-0.35, 0.4, d);
    // the top runs ahead of its foot: shift grows with height, the lip most, and drops
    const top = bump * bump, r = Hl * lean; O.ds += r * (1.05 * top + 0.75 * smooth(0.72, 1, bump) * (0.6 + 0.4 * noise(l / 9, n, 2, b.seed))); O.h -= r * 0.30 * smooth(0.9, 1, bump) * (near < 0 ? 1 : 0.4);
    if (past > -1) { const age = near * w / k / Math.max(w / k, 0.5) / (w / k) ; const back = Math.max(near, 0), roll = smooth(-1.3, -0.2, e) * Math.exp(-back / (2.2 + 0.35 * Math.min(past, 25))); O.foam = Math.max(O.foam, roll * smooth(-1, 4, past)); O.old = Math.max(O.old, smooth(-1.2, 0, e) * smooth(0, 10, past) * Math.exp(-back / 26)); void age; }
  }
  // wash: the last bores run up the sand and slide back
  const f2 = (w * t + T.ky * l + wob) / (2 * Math.PI), pl = f2 - Math.floor(f2), nn = Math.floor(f2), R = b.H * (1.0 + 0.7 * (hash4(nn, 1, 1, b.seed) / 4294967296 - 0.5) + 0.3 * noise(l / 26, nn, 1, b.seed + 5) + 0.12 * noise(l / 7, nn, 3, b.seed + 6)) * 0.62, up = R * (1 - (2 * pl - 1) ** 2) * (pl < 0.5 ? 1 : 0.9) - 0.08; if (d < 0.35) { const film = (up - Math.max(-d, 0)) * smooth(0.35, 0.1, d); if (film > 0) { O.h = Math.max(O.h, Math.max(-d, 0) + Math.min(film, 0.07)); O.old = Math.max(O.old, (0.95 * Math.exp(-film / (0.05 + 0.10 * R)) + 0.3) * smooth(0.35, 0.1, d)); O.foam = Math.max(O.foam, pl < 0.55 ? Math.exp(-film / 0.035) * smooth(0.35, 0.1, d) : 0); } } O.wet = smooth(1.25, 0.9, -d / (0.62 * b.H * 1.4 + 1e-6));
}
