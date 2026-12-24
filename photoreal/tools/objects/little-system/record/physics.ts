// The laws each world is held to. Every function is a textbook one; what is rough is said.
import { AMU, G, KB, PI, SIGMA, TAU, exp, log, pow } from './num.ts';
export const mass = (g: number, R: number) => g * R * R / G;
export const density = (g: number, R: number) => 3 * g / (4 * PI * G * R);
export const escape = (g: number, R: number) => Math.sqrt(2 * g * R);
export const round = (g: number, R: number, h: number) => R * Math.sqrt(g / (R + h));
export const period = (a: number, mu: number) => TAU * Math.sqrt(a * a * a / mu);
/** Reach of a world's own pull at the near end of its orbit (Hill). */
export const hill = (a: number, e: number, m: number, M: number) => a * (1 - e) * pow(m / (3 * M), 1 / 3);
/** Closest a loose moon can come (fluid Roche limit). */
export const roche = (R: number, rho: number, moonRho: number) => 2.44 * R * pow(rho / moonRho, 1 / 3);
/** Warmth with no air: light taken in = heat given out all round. */
export const bare = (S: number, albedo: number) => pow(S * (1 - albedo) / (4 * SIGMA), .25);
/** Mean ground warmth under grey air of depth tau, with heat q from inside (grey layer, Eddington). ROUGH: one number for all bands. */
export const ground = (S: number, albedo: number, tau: number, q = 0) => pow((S * (1 - albedo) / 4 + q) * (1 + .75 * tau) / SIGMA, .25);
export const scaleHeight = (T: number, mu: number, g: number) => KB * T / (mu * AMU * g);
/** Jeans's number at the top of the air: under about 15 a gas is gone within the age of a star. */
export const jeans = (g: number, R: number, mu: number, top: number) => mu * AMU * g * R / (KB * top);
/** Mean heat of tides in a locked moon on a slightly long orbit, W (Peale and others 1979). k2Q: how soft over how springy. */
export const tideHeat = (k2Q: number, M: number, R: number, a: number, e: number) => 10.5 * k2Q * G * M * M * R * R * R * R * R * (TAU / period(a, G * M)) * e * e / (a * a * a * a * a * a);
/** Years a moon needs to drift out to where it is, on a world that turns faster than it goes round. */
export const driftAge = (k2Q: number, m: number, M: number, R: number, a: number) => pow(a, 6.5) / (19.5 * k2Q * m / M * R * R * R * R * R * Math.sqrt(G * M)) / 31557600;
/** Years to brake a turning body to one face (Gladman and others 1996), starting at a 12 hour day. Q 100, k2 from strength. */
export function lockAge(m: number, R: number, g: number, M: number, a: number) { const rho = density(g, R), k2 = 1.5 / (1 + 19 * 5e10 / (2 * rho * g * R)); return TAU / 43200 * pow(a, 6) * .4 * m * R * R * 100 / (3 * G * M * M * k2 * pow(R, 5)) / 31557600; }
/** Flattening of a turning fluid world (Darwin and Radau, with the middle's share of turning c = C/MR2). */
export function flat(day: number, g: number, R: number, c = .33) { const w = TAU / day, q = w * w * R / g; return q * 2.5 / (1 + 6.25 * (1 - 1.5 * c) * (1 - 1.5 * c)); }
/** Pressure over a liquid or ice, Pa, from one known point and the heat of evaporation, J/mol (Clausius and Clapeyron). */
export const over = (T: number, T0: number, P0: number, L: number) => P0 * exp(-L / 8.314462 * (1 / T - 1 / T0));
/** Warmth at which it boils under P. */
export const boils = (P: number, T0: number, P0: number, L: number) => 1 / (1 / T0 - 8.314462 * log(P / P0) / L);
/** Bare solid lost to empty space, kg/m2/s (Hertz and Knudsen). */
export const sublimes = (P: number, T: number, molar: number) => P * Math.sqrt(molar / (TAU * 8.314462 * T));
/** An arch as a parabola of span s and rise f, uniform weight: push in the stone at crown and foot, Pa. */
export function arch(rho: number, g: number, span: number, rise: number) { const H = rho * g * span * span / (8 * rise), V = rho * g * span / 2 * (1 + 8 / 3 * (rise / span) * (rise / span)); return { crown: H, foot: Math.sqrt(H * H + V * V) }; }
