// How far the cheaper colour settings are from the full one, on random ground: node cheap.ts [points]
import { survey } from './stats.ts';
import { LESS } from './skin.ts';
import { GEO } from './worlds.ts';
const n = +(process.argv[2] ?? 500), um = [0.45, 0.55, 0.65];
for (const k of process.argv[3]?.split(',') ?? ['moon', 'mercury', 'mars', 'sulphur', 'carbon', 'metal', 'ice']) { LESS.keep = 0; const a = survey(GEO[k]!, n, undefined, false, um); console.log(k.padEnd(9), [4, 3, 2].map(q => { LESS.keep = q; const b = survey(GEO[k]!, n, undefined, false, um), e = a.flatMap((p, i) => um.map((_, j) => Math.abs(b[i]!.alb[j]! / p.alb[j]! - 1) * 100)).sort((x, y) => x - y); return `${q} rocks: rms ${Math.sqrt(e.reduce((s, x) => s + x * x, 0) / e.length).toFixed(2)} %, 99th ${e[Math.floor(e.length * 0.99)]!.toFixed(1)} %`; }).join(' | ')); }
