// Finds places worth a close look: craters that dug through one rock into another.
import { type V3, basis, scale, unit, len, mad } from '../planet-surfaces/core.ts';
import { type Crater, exposure, gather } from '../planet-surfaces/craters.ts';
import { C, CHANNELS } from '../planet-surfaces/height.ts';
import { Surface } from '../planet-surfaces/pages.ts';
import { FIELDS, F, type World, macro } from '../planet-surfaces/worlds.ts';
export interface Site { k: Crater; u: V3; score: number; note: string }
/** Best craters between two sizes (m) by a score on the channels just outside, on the rim blanket and in the middle. */
export function craters(w: World, dmin: number, dmax: number, score: (far: Float64Array, rim: Float64Array, mid: Float64Array) => number, fresh = 0.5, top = 5): Site[] {
  const all: Crater[] = [], s = new Surface(w, 6000), m = new Float64Array(FIELDS); gather([0, 0, 0], w.R, w.R, exposure(w.age), w.craters!, w.seed + 901, dmin / 2, all); const out: Site[] = [];
  for (const k of all) {
    if (2 * k.R < dmin || 2 * k.R > dmax || k.left < fresh || k.n1 > 2.6e-3) continue; const u = unit(k.c), [a, b] = basis(u); macro(w, u, m); if (m[F.flood]! < 0.02) continue;
    const ring = (r: number) => { const o = new Float64Array(CHANNELS), c = new Float64Array(CHANNELS); for (let i = 0; i < 6; i++) { const q = unit(mad(mad(u, a, Math.cos(i * 1.047) * r * k.R / w.R), b, Math.sin(i * 1.047) * r * k.R / w.R)); s.channels(scale(q, w.R), k.R / 6, c); for (let j = 0; j < CHANNELS; j++) o[j]! += c[j]! / 6; } return o; };
    const far = ring(3.4), rim = ring(1.15), mid = ring(0.1), v = score(far, rim, mid); out.push({ k, u, score: v, note: `D ${(2 * k.R / 1000).toFixed(1)} km, lava outside ${far[C.a]!.toFixed(2)}, rim ${rim[C.a]!.toFixed(2)}, middle lower ${mid[C.lower]!.toFixed(2)}` });
  }
  void len; return out.sort((x, y) => y.score - x.score).slice(0, top);
}
if (process.argv[1]?.endsWith('sites.ts')) { const { GEO } = await import('./worlds.ts'); const t = process.argv[2]!; for (const x of craters(GEO[t]!, +process.argv[3]!, +process.argv[4]!, (f, r, m) => f[C.a]! - r[C.a]! + 0.4 * m[C.lower]!)) console.log(x.score.toFixed(2), x.note, 'n1', x.k.n1.toExponential(1), x.u.map(v => v.toFixed(4)).join(',')); }
