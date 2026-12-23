// What waves a wind makes: energy by wavenumber and direction for any liquid, gravity, depth, fetch and age, plus swell.
// Form: Elfouhaily et al. 1997 (long waves near JONSWAP, short waves by friction speed), with its constants turned into
// dimensionless ones so that it holds under other gravity and surface tension. Depth: TMA factor. Constants PRIOR, checked in tests.
import { clamp, smooth } from '../planet-surfaces/core.ts';
import { drag } from '../planet-wind/wind.ts';

export interface Liquid { name: string; /** gravity, m/s2 */ g: number; /** surface tension over density, m3/s2 */ tension: number; /** refractive index */ n: number; /** gas over liquid density, Earth = 1 */ push: number; /** gas viscosity, m2/s */ nu: number; /** liquid viscosity, m2/s */ mu: number }
export const WATER: Liquid = { name: 'water', g: 9.81, tension: 7.3e-5, n: 1.34, push: 1, nu: 1.5e-5, mu: 1.1e-6 };
/** Titan: methane, ethane and nitrogen, 550 kg/m3, 0.018 N/m, under nitrogen of 5.4 kg/m3 (PRIOR). */
export const METHANE: Liquid = { name: 'methane', g: 1.35, tension: 3.3e-5, n: 1.28, push: 8.1, nu: 1.2e-6, mu: 3e-7 };

export interface SeaState { liquid: Liquid; /** wind at 10 m, m/s */ U: number; /** m of open water upwind */ fetch: number; /** s the wind has blown */ duration: number; /** m */ depth: number }
export interface Swell { /** significant height, m */ Hs: number; /** wavelength, m */ L: number; /** direction it runs to, rad from the x axis */ dir: number; /** rms spread, rad */ spread: number; /** rms width in ln k */ width: number }

/** Wave age, U over the speed of the longest waves: 0.84 grown out, up to 5 for a short fetch. */
export function age(s: SeaState): number {
  const g = s.liquid.g, U = Math.max(s.U, 0.1), Xt = (g * s.duration / U / 68.8) ** 1.5, X = Math.min(g * s.fetch / (U * U), Xt); return clamp(0.84 * Math.tanh((X / 2.2e4) ** 0.4) ** -0.75, 0.84, 5);
}
/** Angular frequency of a wave, rad/s. */
export const omega = (l: Liquid, k: number, depth = 1e9) => Math.sqrt((l.g * k + l.tension * k * k * k) * Math.tanh(Math.min(k * depth, 20)));
export interface Shape { s: SeaState; W: number; kp: number; cp: number; km: number; cm: number; us: number; ap: number; am: number; gam: number; sig: number }
export function shape(s: SeaState): Shape {
  const l = s.liquid, W = age(s), kp = l.g * (W / Math.max(s.U, 0.1)) ** 2, km = Math.sqrt(l.g / l.tension), cm = Math.sqrt(2 * l.g / km), us = drag(Math.min(Math.max(s.U, 0.05), 45), l.g, l.nu).ustar * Math.sqrt(l.push), r = us / cm;
  return { s, W, kp, cp: Math.sqrt(l.g / kp), km, cm, us, ap: 6e-3 * Math.sqrt(W), am: Math.max(0, 1e-2 * (r < 1 ? 1 + Math.log(Math.max(r, 1e-6)) : 1 + 3 * Math.log(r))) , gam: W < 1 ? 1.7 : 1.7 + 6 * Math.log10(W), sig: 0.08 * (1 + 4 * W ** -3) };
}
/** Curvature spectrum B(k), no unit. Height variance is the integral of B k^-2 over ln k; slope variance, of B. */
export function curvature(q: Shape, k: number): number {
  const l = q.s.liquid, c = Math.sqrt(l.g / k + l.tension * k), x = Math.sqrt(k / q.kp), pm = Math.exp(-1.25 * (q.kp / k) ** 2), G = Math.exp(-((x - 1) ** 2) / (2 * q.sig * q.sig)), J = q.gam ** G;
  const Bl = 0.5 * q.ap * q.cp / c * pm * J * Math.exp(-q.W / Math.sqrt(10) * (x - 1)) * smooth(25, 8, x), Bh = 0.5 * Math.min(q.am, 0.06) * q.cm / c * pm * J * Math.exp(-0.25 * (k / q.km - 1) ** 2);
  const h = k * q.s.depth, sh = h > 12 ? 1 : Math.tanh(h) ** 2 / (1 + 2 * h / Math.sinh(2 * h)); return (Bl + Bh) * sh * smooth(0.6, 2.3, q.s.U * Math.sqrt(l.push));   // below some 1 to 2 m/s no waves grow
}
/** Power s of the spreading cos^2s(angle / 2): narrow at the peak, wide on both sides (Hasselmann-type), never wider than Cox and Munk's ratio asks. */
export function spreading(q: Shape, k: number): number { const w = Math.sqrt(k / q.kp); return Math.max(1.8, w < 1 ? 7 * w ** 4 + 1 : 10 * w ** -2.3 * (q.W < 1 ? 1.15 : 1)); }
const lg = (x: number): number => { let a = 0; while (x < 8) { a -= Math.log(x); x++; } return a + (x - 0.5) * Math.log(x) - x + 0.9189385332 + 1 / (12 * x); };
/** Share of energy per radian at angle a from the wind. */
export const cosine2s = (s: number, a: number) => Math.exp(lg(s + 1) - lg(s + 0.5)) / (2 * Math.sqrt(Math.PI)) * Math.abs(Math.cos(a / 2)) ** (2 * s);

/** Variances over wavenumbers a..b: slope (m2) and height (m0). */
export function bandOf(q: Shape, a: number, b: number): { m2: number; m0: number } { let m2 = 0, m0 = 0; const n = 48, d = Math.log(b / a) / n; if (!(b > a)) return { m2, m0 }; for (let i = 0; i < n; i++) { const k = a * Math.exp((i + 0.5) * d), B = curvature(q, k); m2 += B * d; m0 += B / (k * k) * d; } return { m2, m0 }; }
export const heightOf = (s: SeaState) => { const q = shape(s); return 4 * Math.sqrt(bandOf(q, q.kp / 8, q.kp * 60).m0); };
export const slopeOf = (s: SeaState) => { const q = shape(s); return bandOf(q, q.kp / 8, q.km * 8).m2; };
/** Swell energy in the same unit, per ln k and per radian. */
export function swellB(w: Swell, k: number, a: number): number { let d = a - w.dir; d -= 2 * Math.PI * Math.round(d / (2 * Math.PI)); const x = Math.log(k * w.L / (2 * Math.PI)) / w.width; return k * k * w.Hs * w.Hs / 16 * Math.exp(-0.5 * x * x) / (Math.sqrt(2 * Math.PI) * w.width) * Math.exp(-0.5 * (d / w.spread) ** 2) / (Math.sqrt(2 * Math.PI) * w.spread); }
/** Whitecap share of the sea (Monahan and O'Muircheartaigh 1980), held below the levels seen in hurricanes. */
export const whitecaps = (U: number) => (U < 3.5 ? 0 : 0.6 * (1 - Math.exp(-3.84e-6 * U ** 3.41 * smooth(3.5, 5.5, U) / 0.6)));
