// Looks for a river worth following from its springs to the sea on the globe map: node site.ts [count]
import { fileURLToPath } from 'node:url';
import { Land } from '../planet-land/land.ts';
import { Store } from '../planet-land/store.ts';
import { earthSource } from '../planet-land/sources.ts';
import { sector } from '../planet-surfaces/core.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
const land = new Land(earthSource(WORLDS.earth), 384, () => {}, new Store(fileURLToPath(new URL('../planet-land/.cache', import.meta.url)), 'earth-like')), G = land.globe as any, YEAR = 3.156e7;
console.log(Object.keys(G).join(' '), 'sectors', sector([1, 0, 0]));
const n = G.h.length, up = new Int32Array(n).fill(-1); for (let i = 0; i < n; i++) { if (G.h[i] <= 0) continue; const r = G.rec[i]; if (r !== i && (up[r]! < 0 || G.A[up[r]!] < G.A[i])) up[r] = i; }
const out: { s: number; t: string }[] = []; const q = { base: 0, ksn: 0, strain: 0, along: 0, run: 1, T: 288, crystal: 0, arid: 0 };
for (let i = 0; i < n; i++) { if (G.h[i] <= 0 || G.h[G.rec[i]] > 0) continue; const Q = G.A[i] / YEAR; if (Q < 120 || Q > 900) continue; let k = i, len = 0, top = 0, c = 0; while (up[k]! >= 0 && G.A[up[k]!] / YEAR > 8 && c++ < 60) { k = up[k]!; len += 28; top = Math.max(top, G.h[k]); } const d = G.dir(i); if (Math.abs(d[2]) > 0.85) continue; land.s.at(d, q); const e = Math.max(Math.abs(Math.asin(d[2]) * 57.3) - 0, 0); const s = Math.exp(-(((q.T - 286) / 6) ** 2)) * Math.exp(-(((q.run - 0.6) / 0.4) ** 2)) * Math.min(1, top / 1400) * Math.exp(-(((len - 200) / 150) ** 2)); out.push({ s, t: `score ${s.toFixed(2)} dir ${d.map((x: number) => x.toFixed(5)).join(',')} lat ${e.toFixed(0)} Q ${Q.toFixed(0)} len ${len} top ${top.toFixed(0)} T ${(q.T - 273).toFixed(1)} run ${q.run.toFixed(2)}` }); }
out.sort((a, b) => b.s - a.s); for (const o of out.slice(0, Number(process.argv[2] ?? 12))) console.log(o.t);
