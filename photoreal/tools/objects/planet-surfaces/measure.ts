// Numbers of the generated bodies beside measured ones: node measure.ts slopes|height|albedo|counts|cost [world]
import { type V3, Rand, basis, dot, mad, scale, unit } from './core.ts';
import { density, exposure, gather, type Crater } from './craters.ts';
import { heightAt } from './height.ts';
import { Surface, texelAt } from './pages.ts';
import { Scene } from './render.ts';
import { WORLDS, type Kind, prepare, macro, F, FIELDS } from './worlds.ts';

const med = (v: number[]) => { const s = [...v].sort((a, b) => a - b); return s[s.length >> 1]!; };
/** Median two-way slope (degrees) and rms height difference at a baseline, at random places passing a test. */
export function slopes(k: Kind, base: number, keep: (m: Float64Array) => boolean, places = 40, per = 40, seed = 3): { slope: number; dev: number; p95: number } {
  const w = prepare(WORLDS[k]), s = new Surface(w, 200), r = new Rand(seed), out: number[] = [], m = new Float64Array(FIELDS); let dev = 0, n = 0;
  for (let i = 0, g = 0; i < places && g < 5000; g++) {
    const u = r.dir(); macro(w, u, m); if (!keep(m)) continue; i++; const [a, b] = basis(u), P = base * 14;
    for (let j = 0; j < per; j++) {
      const p = add2(scale(u, w.R), a, b, (r.u() - 0.5) * P, (r.u() - 0.5) * P), h = (x: number, y: number) => s.height(add2(p, a, b, x, y), base / 3), h0 = h(0, 0), dx = h(base, 0) - h0, dy = h(0, base) - h0;
      out.push(Math.atan(Math.hypot(dx, dy) / base) * 57.29578); dev += dx * dx + dy * dy; n += 2;
    }
  }
  return { slope: med(out), dev: Math.sqrt(dev / n), p95: [...out].sort((a, b) => a - b)[Math.floor(out.length * 0.95)]! };
}
const add2 = (p: V3, a: V3, b: V3, x: number, y: number): V3 => mad(mad(p, a, x), b, y);

/** Large-scale heights: share of land, mean land and sea floor, and the rms height difference with distance. */
export function heights(k: Kind, n = 4000) {
  const w = prepare(WORLDS[k]), r = new Rand(8), h: number[] = [], m = new Float64Array(FIELDS); for (let i = 0; i < n; i++) { macro(w, r.dir(), m); h.push(m[F.h]!); }
  const land = h.filter(x => x > 0), sea = h.filter(x => x <= 0), mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / Math.max(v.length, 1), mu = mean(h);
  const dev = [3e4, 1e5, 3e5, 1e6, 3e6].map(L => { let s = 0; const N = 1500; for (let i = 0; i < N; i++) { const u = r.dir(), [a] = basis(u), v = unit(mad(u, a, L / w.R)); macro(w, u, m); const x = m[F.h]!; macro(w, v, m); s += (m[F.h]! - x) ** 2; } return Math.sqrt(s / N); });
  return { land: land.length / n, meanLand: mean(land), meanSea: mean(sea), rms: Math.sqrt(mean(h.map(x => (x - mu) ** 2))), dev };
}
/** Craters over the whole body wider than each size, expected from the law, with regions weighted by area. */
export function counts(k: 'moon' | 'mars', sizes: number[]): number[] {
  const w = prepare(WORLDS[k]), r = new Rand(2), m = new Float64Array(FIELDS), N = 1500, A = 4 * Math.PI * w.R ** 2, out = sizes.map(() => 0);
  const law = w.craters!, at = new Map<number, number[]>();
  for (let i = 0; i < N; i++) { macro(w, r.dir(), m); const q = Math.round(Math.log(m[F.n1]!) * 20), c = at.get(q) ?? sizes.map(D => { let s = 0; for (let d = D; d < 1.4e6; d *= 2) s += density(d, Math.exp(q / 20), law); return s; }); at.set(q, c); c.forEach((x, j) => out[j]! += x * A / N); }
  return out;
}
/** Disc-integrated light at each phase angle: geometric and Bond-type albedo at each wavelength. */
export function albedo(k: Kind, px = 44, clouds = true) {
  const w = prepare(WORLDS[k]), um = [0.44, 0.55, 0.65, 0.86], phases = [0.5, 7, 20, 40, 60, 80, 100, 120, 145], res: number[][] = [];
  const u0: V3 = unit([0.5, -0.8, 0.12]), [a, b] = basis(u0);
  for (const g of phases) {
    const x = g / 57.29578, view = unit([u0[0] * Math.cos(x) + a[0] * Math.sin(x), u0[1] * Math.cos(x) + a[1] * Math.sin(x), u0[2] * Math.cos(x) + a[2] * Math.sin(x)]), D = 60 * w.R;
    const sc = SCENES.get(k) ?? new Scene({ world: w, eye: [0, 0, 0], fwd: [0, 0, 1], up: b, fov: 1, sun: u0, width: px, height: px, spp: 1, time: 0, seed: 1, um, clouds: clouds && !!w.climate, stars: false }); SCENES.set(k, sc);
    const eyeP = scale(view, D), [e1, e2] = basis(scale(view, -1)), lim = 1.03, sum = um.map(() => 0), out = new Float64Array(32), rnd = new Rand(4), cell = 2 * lim * w.R / px;
    for (let i = 0; i < px; i++) for (let j = 0; j < px; j++) { const X = (i + rnd.u()) * cell - lim * w.R, Y = (j + rnd.u()) * cell - lim * w.R; if (Math.hypot(X, Y) > lim * w.R) continue; const target: V3 = mad(mad([0, 0, 0], e1, X), e2, Y); sc.ray(eyeP, unit([target[0] - eyeP[0], target[1] - eyeP[1], target[2] - eyeP[2]]), cell / D, out, rnd); um.forEach((_, l) => sum[l]! += out[l]! * cell * cell); }
    res.push(sum.map((s, l) => s / (w.R ** 2 * sc.lights[0]!.E[l]!)));        // against a white Lambert disc facing the light
  }
  return um.map((x, l) => { const f = res.map(r => r[l]! * 1), p = f[0]!; let q = 0; for (let i = 0; i < phases.length; i++) { const g0 = i ? phases[i - 1]! : 0, g1 = phases[i]!, a0 = i ? f[i - 1]! : p, n = 8; for (let j = 0; j < n; j++) { const g = (g0 + (g1 - g0) * (j + 0.5) / n) / 57.29578; q += 2 * (a0 + (f[i]! - a0) * (j + 0.5) / n) / p * Math.sin(g) * (g1 - g0) / n / 57.29578; } } return { um: x, geometric: p, q, bond: p * q, phase: f.map(v => +(v / p).toFixed(3)) }; });
}
/** Mean light from a patch for growing pixels: detail that is filtered away must not brighten or darken the ground. */
export function zoom(k: Kind, u: V3, inc: number, em: number, sizes: number[], half = 3000, n = 500): number[] {
  const w = prepare(WORLDS[k]), [a, b] = basis(u), dir = (x: number, az: number): V3 => { const s = Math.sin(x / 57.29578), c = Math.cos(x / 57.29578); return unit([c * u[0] + s * (Math.cos(az) * a[0] + Math.sin(az) * b[0]), c * u[1] + s * (Math.cos(az) * a[1] + Math.sin(az) * b[1]), c * u[2] + s * (Math.cos(az) * a[2] + Math.sin(az) * b[2])]); };
  const v = dir(em, 2.2), sc = new Scene({ world: w, eye: scale(u, w.R + 1e4), fwd: scale(u, -1), up: a, fov: 1, sun: dir(inc, 0.3), width: 8, height: 8, spp: 1, time: 0, seed: 1, um: [0.65], clouds: false, stars: false, airless: true }), out = new Float64Array(32);
  return sizes.map(fp => { const r = new Rand(6); let s = 0; for (let i = 0; i < n; i++) { const g = Math.sqrt(n) | 0, x = ((i % g) + r.u()) / g * 2 - 1, y = (Math.floor(i / g) + r.u()) / g * 2 - 1, c = add2(scale(u, w.R), a, b, x * half, y * half), o = mad(c, v, 3e4), t = sc.trace(o, scale(v, -1), 0, 1e6, fp, 0); if (t < 0) continue; sc.shade(mad(o, v, -t), scale(v, -1), fp, out, r); s += out[0]!; } return s / n * Math.PI / sc.lights[0]!.E[0]!; });
}
const SCENES = new Map<Kind, Scene>();
void exposure; void gather; void dot; void heightAt; void texelAt; export type { Crater };

if (process.argv[1]?.endsWith('measure.ts')) {
  const [, , what, k] = process.argv as [string, string, string, Kind];
  if (what === 'albedo') for (const r of albedo(k)) console.log(k, r.um, 'p', r.geometric.toFixed(3), 'q', r.q.toFixed(2), 'bond', r.bond.toFixed(3), r.phase.join(' '));
  if (what === 'counts') console.log(k, [1e3, 5e3, 2e4].map((d, i) => `>${d / 1000} km ${counts(k as 'moon', [1e3, 5e3, 2e4])[i]!.toPrecision(3)}`).join('  '));
  if (what === 'heights') console.log(k, heights(k));
  if (what === 'zoom') { const r = new Rand(5), m = new Float64Array(FIELDS); prepare(WORLDS[k]); let u: V3 = [1, 0, 0]; do { u = r.dir(); macro(WORLDS[k], u, m); } while (k === 'moon' ? m[F.flood]! > 0 : k === 'mars' ? m[F.relief]! < 0.1 || m[F.sand]! > 0.1 : k === 'earth' ? m[F.relief]! < 0.6 || m[F.T]! < 290 : false); for (const [i, e] of [[30, 20], [70, 30]] as const) console.log(k, 'i', i, 'e', e, zoom(k, u, i, e, [20, 60, 200, 600]).map(x => x.toFixed(4)).join(' ')); }
  if (what === 'slopes') {
    const T: Record<string, [string, (m: Float64Array) => boolean][]> = { moon: [['highland', m => m[F.flood]! < 0.05], ['mare', m => m[F.flood]! > 0.98]], mars: [['south', m => m[F.h]! > 500 && m[F.relief]! > 0.08], ['north', m => m[F.h]! < -3000 && m[F.relief]! < 0.03]], earth: [['land', m => m[F.h]! > 5], ['mountain', m => m[F.relief]! > 0.6]], ice: [['plain', m => m[F.aux]! < 0.05], ['chaos', m => m[F.aux]! > 0.95]], rock: [['all', () => true]], lava: [['solid', m => m[F.flood]! < 0.05]] };
    for (const [n, f] of T[k]!) console.log(k, n, [1, 5, 17, 100, 1000].map(b => { const r = slopes(k, b, f, 24, 30); return `${b} m: ${r.slope.toFixed(1)} (95%: ${r.p95.toFixed(0)}, rms ${r.dev.toPrecision(2)} m)`; }).join('  '));
  }
}
if (process.argv[1]?.endsWith('measure.ts') && process.argv[2] === 'charts') {
  // everything charts.py draws, as JSON
  const { dayCurve } = await import('./heat.ts'), sizes = [100, 200, 500, 1e3, 2e3, 5e3, 1e4, 2e4, 5e4, 1e5, 2e5], bases = [2, 5, 17, 50, 170, 500, 1500];
  const T = dayCurve({ flux: 1361, albedo: 0.11, day: 2.55e6, lat: 0, steps: 4000, days: 5 }), e = prepare(WORLDS.earth);
  console.log(JSON.stringify({ sizes, moon: counts('moon', sizes), mars: counts('mars', sizes), bases,
    highland: bases.map(b => slopes('moon', b, m => m[F.flood]! < 0.05, 24, 30).slope), mare: bases.map(b => slopes('moon', b, m => m[F.flood]! > 0.98, 24, 30).slope),
    day: Array.from({ length: 200 }, (_, i) => T[i * 20]!), earthT: [...e.zonal!.T], oceanT: [...prepare(WORLDS.ocean).zonal!.T] }));
}
