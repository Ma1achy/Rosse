// Levels of detail in numbers.
//   node descent.ts stream          pages and maps wanted during a fast descent, 1000 km to 2 m in 60 s
//   node descent.ts error earth     height, slope and shade kept between page levels, in pixels, and cost against error
import { type V3, basis, cross, dot, fromSector, len, mad, scale, sector, su, sv, unit } from '../planet-surfaces/core.ts';
import { CHANNELS, C } from '../planet-surfaces/height.ts';
import { SIZE, Surface, levelFor } from '../planet-surfaces/pages.ts';
import { Scene, STATS } from '../planet-surfaces/render.ts';
import { heading, stand } from '../planet-surfaces/views.ts';
import { type Kind, WORLDS, prepare } from '../planet-surfaces/worlds.ts';
import { levelOf, CELLS } from './sample.ts';

const [, , what, kind = 'earth'] = process.argv, W = 3024, H = 1890;
if (what === 'stream') {
  // geometry only: which page columns and maps a 3024 x 1890 view asks for, from a grid of rays against the mean ground
  const R = 6.371e6, u = unit([0.4, -0.7, 0.45]), k = Math.tan(25 * Math.PI / 180), alpha = 2 * k / H, seen = new Set<string>(), maps = new Set<string>(); let peakP = 0, peakM = 0, live = 0; const rows: string[] = [];
  for (let t = 0; t <= 60; t++) {
    const h = 1e6 * (2e-6) ** (t / 60), eye = scale(u, R + h), tip = h > 1e5 ? -80 : h > 1e3 ? -35 : -12, f = heading(u, 40, tip), r = unit(cross(f, u)), up = cross(r, f), now = new Set<string>(), nowM = new Set<string>();
    for (let y = 0; y < 118; y++) for (let x = 0; x < 189; x++) { const a = (x / 94 - 1) * k * W / H, b = (1 - y / 58.5) * k, d = unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]]), c = dot(eye, eye) - R * R, q = dot(eye, d), D = q * q - c; if (D <= 0) continue; const s = -q - Math.sqrt(D); if (s <= 0) continue; const p = unit(mad(eye, d, s)), tex = alpha * s, F = sector(p), l = Math.max(0, levelFor({ R } as never, tex)); for (const L of [Math.floor(l), Math.floor(l) + 1]) { const z = 2 ** L / 2; now.add(`${F}.${L}.${Math.floor((su + 1) * z)}.${Math.floor((sv + 1) * z)}`); } const M = levelOf(R, tex); if (M) { const z = 2 ** M / 2; nowM.add(`${F}.${M}.${Math.floor((su + 1) * z)}.${Math.floor((sv + 1) * z)}`); } }
    let nP = 0, nM = 0; for (const s of now) if (!seen.has(s)) { seen.add(s); nP++; } for (const s of nowM) if (!maps.has(s)) { maps.add(s); nM++; } if (t) { peakP = Math.max(peakP, nP); peakM = Math.max(peakM, nM); } live = Math.max(live, now.size); if (t % 6 === 0) rows.push(`${t} s  ${h.toExponential(1)} m  in view ${now.size} pages, new ${nP}, new maps ${nM}`);
  }
  console.log(rows.join('\n')); console.log('most in view', live, '| pages in all', seen.size, '| peak new pages a second', peakP, '| maps in all', maps.size, 'peak a second', peakM);
} else {
  const w = prepare(WORLDS[kind as Kind]), site: Record<string, V3> = { earth: unit([0.7946, -0.0604, -0.6063]), mars: unit([0.3, 0.5, 0.2]), moon: unit([-0.3, 0.6, 0.2]), ice: unit([0.3, 0.5, 0.2]) }, u = site[kind]!, s = new Surface(w), [e1, e2] = basis(u), ch = new Float64Array(CHANNELS), ch2 = new Float64Array(CHANNELS);
  console.log('level step      height change rms (texels of the finer)   mean (texels)   slope variance: drawn + left, coarse and fine');
  for (const tex of process.argv[4] === "cost" ? [] : [400, 100, 25, 6, 1.5, 0.4, 0.1]) {
    const L = Math.round(levelFor(w, tex)), T = 2 * w.R / (2 ** L * SIZE); let d2 = 0, d1 = 0, va = 0, vb = 0, n = 0;
    for (let y = -14; y <= 14; y++) for (let x = -14; x <= 14; x++) { const p = scale(unit(mad(mad(u, e1, x * T * 1.37 / w.R), e2, y * T * 1.37 / w.R)), w.R), a = s.read(p, L), b = s.read(p, L + 1), sl = (l: number, t: number) => { const f = (q: V3) => s.read(q, l); return ((f(mad(p, e1, t / 2)) - f(mad(p, e1, -t / 2))) / t) ** 2 + ((f(mad(p, e2, t / 2)) - f(mad(p, e2, -t / 2))) / t) ** 2; }; d1 += b - a; d2 += (b - a) ** 2; s.channels(p, T, ch); s.channels(p, T / 2, ch2); va += sl(L, T) / 2 + ch[C.slope]!; vb += sl(L + 1, T / 2) / 2 + ch2[C.slope]!; n++; }
    console.log(`${T.toFixed(2).padStart(8)} m   ${(Math.sqrt(d2 / n) / (T / 2)).toFixed(3).padStart(10)}   ${(d1 / n / (T / 2)).toFixed(3).padStart(24)}   ${(va / n).toFixed(4).padStart(22)} ${(vb / n).toFixed(4)}`);
  }
  // cost against error: distance to the ground along rays, against pages four times finer
  const above = kind === 'earth' ? 900 : 300, v = { ...stand(kind as Kind, u, above, 40, -14, 50, 300, 25), width: W, height: H }, sc = new Scene({ ...v, clouds: false }), f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2), alpha = 2 * k / H, rays: V3[] = []; for (let i = 0; i < 70; i++) { const a = ((i * 0.7548776662) % 1 * 2 - 1) * k * W / H, b = (0.42 - (i * 0.5698402910) % 1 * 1.3) * k; rays.push(unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]])); }
  const go = (q: number) => rays.map(d => sc.trace(v.eye, d, 0.05, 1e12, 0, alpha * q)), truth = go(0.5); console.log('texel over pixel   steps a ray   error in pixels: median  90 %');
  for (const q of [0.7, 1, 1.5, 2.5, 4]) { STATS.steps = STATS.rays = 0; const g = go(q), e = g.map((t, i) => t > 0 && truth[i]! > 0 ? (() => { const o = mad(v.eye, rays[i]!, t), z = mad(v.eye, rays[i]!, truth[i]!), n = unit(z); return Math.abs(t - truth[i]!) * Math.max(0.02, -dot(rays[i]!, n)) / (alpha * truth[i]!) + 0 * len(o); })() : (t > 0) === (truth[i]! > 0) ? 0 : 9).sort((a, b) => a - b); console.log(`${q.toFixed(1).padStart(8)} ${(STATS.steps / STATS.rays).toFixed(1).padStart(16)} ${e[e.length >> 1]!.toFixed(2).padStart(22)} ${e[Math.floor(e.length * 0.9)]!.toFixed(2)}`); }
}
void fromSector; void CELLS;
