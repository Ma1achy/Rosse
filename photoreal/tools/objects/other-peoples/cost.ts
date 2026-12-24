// Counts, not timings of a graphics card: triangles of each town at four distances, memory, and the time this machine needs to grow one. node cost.ts
import { DESIGNS, PAL, type Pal, design } from './forms.ts';
import { Mesh } from './shape.ts';
import { settle } from './grow.ts';
import { others } from './peoples.ts';
import { askOf } from './raise.ts';
const P = Object.fromEntries(PAL.map((k, i) => [k, i])) as Pal, FULL: Record<string, number> = { latch: 74, toll: 42, umbrel: 120, pend: 64, thrum: 24, weft: 84 };
console.log('| Town | Plots | Grown in, ms | Record of the town, kB | Triangles near (1) | middle (.5) | far (.25) |\n|---|---|---|---|---|---|---|');
for (const p of others()) { const t0 = performance.now(), t = settle(p, { n: FULL[p.id]! }), ms = performance.now() - t0, n = [1, 0.5, 0.25].map(f => t.lots.reduce((s, l) => { const M = new Mesh(); design(p.id, l.form).make(M, P, askOf(t, l, f)); return s + M.nt; }, 0)); console.log(`| ${p.id} | ${t.lots.length} | ${ms.toFixed(0)} | ${(JSON.stringify([t.lots, t.ways]).length / 1024).toFixed(0)} | ${n.map(v => (v / 1000).toFixed(0) + ' k').join(' | ')} |`); }
void DESIGNS;
