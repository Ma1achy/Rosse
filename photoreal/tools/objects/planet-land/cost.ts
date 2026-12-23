// What a pixel costs, and steps against error for both tracers.   node cost.ts view[,view] [rays]
// Rays are spread over a 3024 x 1890 frame of a named view (planet-surfaces/sheets.ts). Error is the distance between the point found and the first point
// found by a walk ten times finer over the same heights, across the ray, in pixels: the tracer's own fault, not that of the level of detail.
import { type V3, Rand, cross, dot, len, mad, unit } from '../planet-surfaces/core.ts';
import { levelFor } from '../planet-surfaces/pages.ts';
import { STATS, Scene } from '../planet-surfaces/render.ts';
import { SHEETS } from '../planet-surfaces/sheets.ts';
const W = 3024, H = 1890, [, , names = 'mars-ground', count = '300'] = process.argv;
for (const name of names.split(',')) {
  const v = { ...SHEETS[name]!.view(), width: W, height: H, spp: 1 }, sc = new Scene(v), f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2), rate = 2 * k / H, n = +count, R = v.world.R, rays: V3[] = [];
  for (let i = 0; i < n; i++) { const a = ((i * 0.7548776662) % 1 * 2 - 1) * k * W / H, b = (1 - 2 * ((i * 0.569840291) % 1)) * k; rays.push(unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]])); }
  // the fine walk starts a little before the nearest of the tracers' answers would be missed: from the start of the ray, with a tenth of the usual step
  const clear = (d: V3, t: number) => { const p = mad(v.eye, d, t), l = len(p), fp = rate * t; return sc.clear(p, l, l - R - sc.h(p, fp), fp); };
  const fine = (d: V3): number => { let t = 0.05, last = t; for (let i = 0; i < 30000; i++) { const p = mad(v.eye, d, t), l = len(p); if (l > R + sc.shell && dot(p, d) > 0) return -1; const c = l > R + sc.shell ? (l - R - sc.shell) + 1 : clear(d, t); if (c <= 0) { let a = last, e = t; for (let q = 0; q < 14; q++) { const m = (a + e) / 2; if (clear(d, m) > 0) a = m; else e = m; } return e; } last = t; t += Math.max(0.12 * c, 0.05 * rate * t); if (t > 1e8) return -1; } return t; };
  const truth = rays.map(fine), hit = truth.filter(t => t > 0).length; console.log(`\n${name}: ${n} rays, ${hit} meet the ground`);
  const err = (t: number, i: number) => { const g = truth[i]!; if ((t > 0) !== (g > 0)) return 99; if (g <= 0) return 0; const d = rays[i]!, n = unit(mad(v.eye, d, g)); return Math.abs(t - g) * Math.max(0.03, Math.abs(dot(d, n))) / (rate * g); }, row = (label: string, go: (d: V3) => number) => { STATS.steps = STATS.rays = 0; const reads0 = sc.surf.reads, e = rays.map((d, i) => err(go(d), i)), s = e.slice().sort((a, b) => a - b), q = (p: number) => s[Math.min(n - 1, Math.floor(p * n))]!.toFixed(2); console.log(`${label.padEnd(26)} steps ${(STATS.steps / n).toFixed(1).padStart(6)}  page reads ${((sc.surf.reads - reads0) / n).toFixed(1).padStart(6)}  error px: median ${q(0.5)}  90 % ${q(0.9)}  97 % ${q(0.97)}  | wrong side of the horizon ${e.filter(x => x > 50).length}`); };
  for (const pace of [0.4, 0.9, 1.1, 1.4]) row(`walk, pace ${pace}`, d => sc.trace(v.eye, d, 0.05, 1e12, 0, rate, pace));
  row('ladder of maxima', d => sc.quick(v.eye, d, 0.05, 1e12, rate));
  // where the reads go, and what the lighter settings change: light of every ray against the reference, share of the mean
  const part: Record<string, number> = {}, wrap = <K extends 'trace' | 'seen' | 'open' | 'shade'>(key: K) => { const old = sc[key].bind(sc) as (...a: never[]) => unknown; (sc as unknown as Record<string, unknown>)[key] = (...a: never[]) => { const x = sc.surf.reads, b = { ...part }, o = old(...a); let inner = 0; for (const q in part) inner += part[q]! - (b[q] ?? 0); part[key] = (part[key] ?? 0) + sc.surf.reads - x - inner; return o; }; };
  for (const q of ['trace', 'seen', 'open', 'shade'] as const) wrap(q); const out = new Float64Array(32); let ref: Float64Array | null = null;
  for (const care of ['reference', 'default', 'cheap'] as const) {
    sc.care = care; for (const q in part) part[q] = 0; const light = new Float64Array(n); rays.forEach((d, i) => { sc.ray(v.eye, d, rate, out, new Rand(i)); let z = 0; for (let q = 0; q < sc.n; q++) z += out[q]!; light[i] = z; }); const all = Object.values(part).reduce((a, b) => a + b, 0); ref ??= light; let e = 0, m = 0; for (let i = 0; i < n; i++) { e += (light[i]! - ref[i]!) ** 2; m += ref[i]!; }
    console.log(`${care.padEnd(9)} page reads a pixel ${(all / n).toFixed(0)}: ` + Object.entries(part).map(([q, x]) => `${{ trace: 'finding the ground', seen: 'shadow', open: 'sky light', shade: 'slope and colour' }[q]} ${(x / n).toFixed(0)} (${(100 * x / all).toFixed(0)} %)`).join(', ') + ` | at 3024 x 1890: ${(all / n * W * H / 1e9).toFixed(2)} G reads a frame | light off by ${(100 * Math.sqrt(e / n) / (m / n)).toFixed(2)} % rms`);
  }
}
void levelFor;
