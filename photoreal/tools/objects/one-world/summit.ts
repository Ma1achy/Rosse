/** summit.ts: where the mountain's summit is, by the texel it is read at. npx vite-node tools/objects/one-world/summit.ts */
import { heightAt } from '../planet-surfaces/height';
import { latlon, resolve } from './address';
import type { V3 } from './galaxy';
import { HOME, PEAK } from './journey';
import { eastNorth } from './site';
import { heading } from './view';
const p = resolve(HOME), w = p.system.world, u = latlon(p.lat, p.lon), f = heading(u, PEAK.az, 0), c0 = u.map((x, i) => x + f[i]! * PEAK.d / w.R) as V3, l = Math.hypot(...c0), c = c0.map(x => x / l) as V3, [e, n] = eastNorth(c);
const H = (x: number, y: number, t: number) => { const v = c.map((q, i) => q + (e[i]! * x + n[i]! * y) / w.R), m = Math.hypot(...v); return heightAt(w, v.map(q => q / m) as V3, t).h; };
for (const t of [600, 300, 150, 75, 30]) { const s: [number, number, number][] = []; const st = Math.max(t, 75); for (let y = -3000; y <= 3000; y += st) for (let x = -3000; x <= 3000; x += st) s.push([H(x, y, t), x, y]); s.sort((a, b) => b[0] - a[0]); const top = s[0]!, sub = s.find(q => Math.hypot(q[1] - top[1], q[2] - top[2]) > 700)!; console.log(`texel ${t}: summit ${top[0].toFixed(0)} m at ${top[1].toFixed(0)}, ${top[2].toFixed(0)}; next ${sub[0].toFixed(0)} m at ${sub[1].toFixed(0)}, ${sub[2].toFixed(0)}`); }
{ const here = heightAt(w, u, 1).h, rows: string[] = []; for (let az = PEAK.az - 40; az <= PEAK.az + 40; az += 5) { const g = heading(u, az, 0); let best = -9, d0 = 0, h0 = 0; for (let d = 3000; d < 34000; d += 400) { const v = u.map((q, i) => q * Math.cos(d / w.R) + g[i]! * Math.sin(d / w.R)) as V3, h = heightAt(w, v, 200).h, a = Math.atan((h - here - d * d / 2 / w.R) / d) * 57.2958; if (a > best) { best = a; d0 = d; h0 = h; } } rows.push(`${az}: ${best.toFixed(1)} deg, ${h0.toFixed(0)} m at ${d0}`); } console.log('skyline from the place\n' + rows.join('\n')); }
