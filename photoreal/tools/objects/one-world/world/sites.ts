// Looks for coasts with mountains behind them: node sites.ts SEED [north=1]. Reads the globe map only.
import { WORLDS, macro, prepare, FIELDS } from '../../planet-surfaces/worlds.ts';
import { landOf } from '../../planet-surfaces/height.ts';
import { Rand } from '../../planet-surfaces/core.ts';
import { eastNorth, place } from './record.ts';
const w = prepare({ ...WORLDS.earth, seed: +(process.argv[2] ?? 21) }), t0 = performance.now(), land = landOf(w), r = new Rand(+(process.argv[3] ?? 5)), m = new Float64Array(FIELDS), out: [number, string][] = []; land.globe.height([1, 0, 0]); console.log('globe', ((performance.now() - t0) / 1000).toFixed(1), 's');
for (let i = 0; i < 40000; i++) {
  const d = r.dir(); if (Math.abs(d[2]) > 0.8 || Math.abs(d[2]) < 0.2) continue; const h = land.globe.height(d); if (h < 1 || h > 400) continue; const [e, n] = eastNorth(d), at = (a: number, l: number) => land.globe.height(place(d, e, n, w.R, l * Math.cos(a), l * Math.sin(a)));
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; let sea = 0, top = 0; for (const l of [20e3, 40e3, 80e3, 150e3]) if (at(a, l) < 0) sea++; for (const l of [15e3, 25e3, 35e3, 50e3]) for (const q of [-0.5, 0, 0.5]) top = Math.max(top, at(a + Math.PI + q, l)); if (sea < 3 || top < +(process.argv[4] ?? 700)) continue; macro(w, d, m); if (m[3]! < 0.45) continue;
    out.push([top, `lon ${(Math.atan2(d[1], d[0]) * 57.29578).toFixed(2)} lat ${(Math.asin(d[2]) * 57.29578).toFixed(2)} sea toward ${k * 45} deg from east, ground ${h.toFixed(0)} m, top ${top.toFixed(0)} m, rain ${m[3]!.toFixed(2)}, T ${(m[2]! - 273).toFixed(0)}`]); break; }
}
out.sort((a, b) => b[0] - a[0]); for (const o of out.slice(0, 40)) console.log(o[1]);
