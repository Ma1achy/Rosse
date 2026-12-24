// How small things move, as formulas of time. In water a micrometre-sized body has no coast: it stops within a hair of an atom's width once it stops pushing. So: speed is set by the push now, and heat never lets it be.
import { bell, cos, hash, sin, u01 } from './num.ts';
export const KB = 1.380649e-23;
/** Diffusion of a ball of radius r (m), m2/s: Stokes and Einstein. */
export const diffusion = (r: number, T = 293, eta = 1.0e-3): number => KB * T / (6 * Math.PI * eta * r);
/** How far a ball goes on after its push ends, m: speed times mass over drag. */
export const coast = (r: number, v: number, rho = 1050, eta = 1.0e-3): number => v * 2 * rho * r * r / (9 * eta);
/** Brownian path by midpoints: place at any time t (s) from (seed, axis), the same whichever way t is reached. Windows of W seconds; inside one, `deep` halvings. Between windows the path is pinned to a slow wander, so it does not grow without bound (range: the root of 2 D W). */
export function jostle(seed: number, axis: number, t: number, D: number, W = 64, deep = 14): number {
  const s = Math.sqrt(2 * D * W), k = Math.floor(t / W), pin = (n: number) => bell(seed, axis, n, 1) * s; let a = pin(k), b = pin(k + 1), u = t / W - k, w = 1, id = 1;
  for (let i = 0; i < deep; i++) { w /= 2; const m = (a + b) / 2 + bell(seed, axis, k, id, 2) * Math.sqrt(D * W * w); if (u < 0.5) { b = m; u *= 2; id = id * 2; } else { a = m; u = u * 2 - 1; id = id * 2 + 1; } }
  return a + (b - a) * u;
}
export interface Swim { speed: number; run: number; tumble: number; r: number; range: number }
export const SWIMMERS: Record<string, Swim> = { rod: { speed: 22e-6, run: 1.0, tumble: 0.12, r: 0.6e-6, range: 120e-6 }, whip: { speed: 110e-6, run: 1.6, tumble: 0.25, r: 4e-6, range: 600e-6 }, ciliate: { speed: 900e-6, run: 6, tumble: 0.6, r: 40e-6, range: 6e-3 } };
/** Runs in straight lines and turns on the spot, step n of a fixed grid; its way repeats after 32 steps, whose sum is taken out so that it stays in its room. Closed: any t costs at most 32 sums. */
export function swim(kind: string, seed: number, t: number): { p: [number, number]; a: number; pushing: boolean } {
  const S = SWIMMERS[kind]!, T = S.run + S.tumble, n = Math.floor(t / T), f = t / T - n, on = S.run / T, m = ((n % 32) + 32) % 32; const ang = (i: number) => 6.283185307179586 * u01(seed, i, 3); let mx = 0, my = 0; for (let i = 0; i < 32; i++) { mx += cos(ang(i)); my += sin(ang(i)); } mx /= 32; my /= 32;
  let x = 0, y = 0; const d = S.speed * S.run; for (let i = 0; i < m; i++) { x += cos(ang(i)) - mx; y += sin(ang(i)) - my; } const g = Math.min(1, f / on); x += (cos(ang(m)) - mx) * g; y += (sin(ang(m)) - my) * g; const D = diffusion(S.r);
  return { p: [x * d + jostle(seed, 1, t, D), y * d + jostle(seed, 2, t, D)], a: ang(m), pushing: f < on };
}
export const _h = hash;
