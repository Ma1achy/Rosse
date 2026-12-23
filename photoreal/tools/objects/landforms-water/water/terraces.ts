// River terraces, incised meanders, slot canyon, travertine steps.
// Terraces: a meandering river that cuts down in bursts; each quiet spell planes a floor, the next burst leaves it as a step (climate or uplift).
// Incised meanders: the same river, steady uplift, strong rock: bends are kept and cut into gorges; necks break through and leave a round hill.
import { type Region, cover, distance, f2, mix, n2, smooth, spread } from '../region.ts';
import { type MeanderIn, type Path, along, migrate } from './meander.ts';

export interface CutIn extends MeanderIn { fall: (t: number) => number; high: (x: number, y: number) => number; side: number }   // fall: river level at step t, m; side: steepest slope of the walls
/** Floor of every cell is the lowest river level that passed over it; walls between lie back to `side`. */
export function cutDown(r: Region, q: CutIn, start: Path): Path {
  const { n, dx } = r, N = n * n, floor = new Float32Array(N).fill(1e6), when = new Float32Array(N).fill(-1), best = new Float32Array(N), st = new Int32Array(N).fill(-1); let mk = 0;
  const last = migrate(start, q, (p, t) => { const z = q.fall(t); along(r, p, q.W * 0.62, (i, o) => { const u = Math.abs(o) / (q.W * 0.62), h = z + 0.6 * u ** 4; if (h < floor[i]!) { floor[i] = h; when[i] = t; } }, best, st, mk++); });
  for (let i = 0; i < N; i++) r.rock[i] = Math.min(q.high((i % n + 0.5) * dx, (((i / n) | 0) + 0.5) * dx), floor[i]!);
  // slopes fail to the angle that holds: sweep the lower envelope of cones
  const h = r.rock, a = q.side * dx, b = a * 1.4142; for (let k = 0; k < 2; k++) { for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++) { const i = y * n + x; h[i] = Math.min(h[i]!, h[i - 1]! + a, h[i - n]! + a, h[i - n - 1]! + b, h[i - n + 1]! + b); } for (let y = n - 2; y > 0; y--) for (let x = n - 2; x > 0; x--) { const i = y * n + x; h[i] = Math.min(h[i]!, h[i + 1]! + a, h[i + n]! + a, h[i + n + 1]! + b, h[i + n - 1]! + b); } }
  const sand = cover(r, 'sand'), z = q.fall(q.steps - 1); along(r, last, q.W * 0.62, (i, o, s) => { const u = Math.abs(o) / (q.W / 2), k = Math.min(last.n - 2, s | 0), ax = last.x[k + 1]! - last.x[k]!, ay = last.y[k + 1]! - last.y[k]!, l = Math.hypot(ax, ay) || 1; if (u < 1.05) { h[i] = Math.min(h[i]!, z - q.D * Math.max(0, 1 - u * u) + 0.3); r.water[i] = z - 0.7; r.vx[i] = ax / l * 1.2; r.vy[i] = ay / l * 1.2; r.silt[i] = 0.06; sand[i] = 0.9; } else sand[i] = 0.7; }, best, st, mk++);
  spread(r, 3); void distance; return last;
}
/** Plants and soil by how flat the ground is and how far above the river. */
export function dressCut(r: Region, wood: number, bare: number): void {
  const { n, dx } = r, h = r.rock, g = cover(r, 'grass'), f = cover(r, 'forest'), so = cover(r, 'soil'); for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++) { const i = y * n + x, s = Math.hypot(h[i + 1]! - h[i - 1]!, h[i + n]! - h[i - n]!) / 2 / dx, X = x * dx, Y = y * dx; so[i] = smooth(0.75, 0.4, s); g[i] = smooth(bare, bare * 0.7, s) * (r.water[i]! > h[i]! ? 0 : 1); f[i] = wood * smooth(bare * 1.25, bare * 0.9, s) * smooth(0.1, 0.6, f2(X, Y, 420, 0.7, 0.5, 30, 6) + 0.35 * smooth(0.12, 0.35, s) + wood * 0.4) * (r.water[i]! > h[i]! + 0.02 ? 0 : 1); if ((r.cover.sand?.[i] ?? 0) > 0.5) { f[i] = 0; g[i] = 0; } }
}
/** Hot or limey water runs over a rim, loses gas and leaves stone where it runs thinnest and fastest, so rims rise and pools level themselves behind them.
 *  Rule: rims grow by flow over them; pools fill to the lowest rim. Drawn as level sets of a slope bent by noise, each step's rim scalloped by overflow points. */
export function travertine(r: Region, base: (x: number, y: number) => number, step: number): void {
  const { n, dx } = r, N = n * n, tr = cover(r, 'travertine'), foam = cover(r, 'foam'), g = cover(r, 'grass'), f = cover(r, 'forest'); for (let i = 0; i < N; i++) { const X = (i % n + 0.5) * dx, Y = (((i / n) | 0) + 0.5) * dx, z = base(X, Y), on = smooth(0.85, 0.55, Math.abs(X / (n * dx) - 0.5) * 2 + 0.16 * n2(Y / 70, 1.5, 5) + 0.05 * n2(X / 12, Y / 12, 6));
    const v = z / step + 0.9 * n2(X / 34, Y / 34, 4) + 0.45 * n2(X / 13, Y / 13, 7) + 0.13 * n2(X / 4, Y / 4, 8), k = Math.floor(v), t = v - k, level = k * step, face = smooth(0.0, 0.17, t), rim = Math.exp(-(((t - 0.21) / 0.05) ** 2)) * 0.16, pool = -0.75 * smooth(0.24, 0.42, t) * smooth(1.0, 0.85, t); const h = level - step + step * face + (rim + pool) * on ; const rough = z + 2.5 + 0.8 * n2(X / 30, Y / 30, 9); r.rock[i] = mix(rough, h, on); if (on > 0.6 && t > 0.2) { r.water[i] = level + 0.05; } tr[i] = on; if (on > 0.6) foam[i] = 0; g[i] = 1 - on; f[i] = smooth(0.35, 0.1, on) * 0.95; }
}
