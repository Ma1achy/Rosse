// Plans of the settlements as data for plan.py: node plan.ts OUT.json [year shares]
import { writeFileSync } from 'node:fs';
import { settle } from './grow.ts';
import { other } from './peoples.ts';
export const FULL: Record<string, number> = { latch: 74, toll: 42, umbrel: 120, pend: 64, thrum: 24, weft: 84 };
const at = (process.argv[3] ?? '1').split(',').map(Number), only = process.argv[4]?.split(','), out = Object.keys(FULL).filter(k => !only || only.includes(k)).flatMap(id => at.map(s => { const p = other(id), y = p.time.came + (p.time.now - p.time.came) * s, t0 = performance.now(), t = settle(p, { n: FULL[id]!, year: y }), g = t.g, N = 90, z: number[] = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) z.push(+g.z((i / (N - 1) * 2 - 1) * g.reach, (j / (N - 1) * 2 - 1) * g.reach).toFixed(2)); console.log(id, Math.round(y), 'plots', t.lots.length, 'ways', t.ways.length, 'bodies', t.bodies, (performance.now() - t0).toFixed(0) + ' ms'); return { id, base: p.base, year: Math.round(y), reach: g.reach, from: g.from, kind: g.ways, N, z, lots: t.lots, ways: t.ways, bodies: t.bodies }; }));
writeFileSync(process.argv[2]!, JSON.stringify(out));
