// What other worlds have: src/guide/layers/norms.json, from 600 worlds with ground as they come. Arguments: part, parts (prints raw rows), or `join a.json b.json ...`.
import { readFileSync } from 'node:fs';
import { candidates } from '../../src/guide/layers/places';
import { solid, stateOf } from '../../src/guide/standin/world';
import { namer, stars } from './worlds';
const [a, b, ...rest] = process.argv.slice(2);
if (a === 'join') {
  const rows: { worlds: number; got: Record<string, number[]> }[] = [b!, ...rest].map(f => JSON.parse(readFileSync(f, 'utf8'))), n = rows.reduce((s, r) => s + r.worlds, 0), out: Record<string, { has: number; at: number[] }> = {};
  for (const k of [...new Set(rows.flatMap(r => Object.keys(r.got)))].sort()) { const v = rows.flatMap(r => r.got[k] ?? []).sort((x, y) => x - y); out[k] = { has: Math.round(1000 * v.length / n) / 1000, at: Array.from({ length: 11 }, (_, i) => Number(v[Math.round(i / 10 * (v.length - 1))]!.toPrecision(4))) }; }
  console.log(`{\n${Object.entries(out).map(([k, v]) => ` ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}`);
} else {
  const part = Number(a), parts = Number(b), got: Record<string, number[]> = {}; let worlds = 0, seen = 0;
  for (const s of stars(namer())) {
    for (const w of s.input.system.worlds) {
      const bodies = [{ w, st: stateOf(w, s.input.system.suns, s.t.age), sky: {} }, ...w.moons.slice(0, 1).map(m => ({ w: m, st: stateOf(m, s.input.system.suns, s.t.age, { days: 5, au: w.far }), sky: { over: { name: 'x', deg: 2 * w.radius * 6371 / (m.far * 1000) * 57.3 } } }))];
      for (const q of bodies) { if (!solid(q.st)) continue; if (seen++ % parts !== part) continue; worlds++; for (const f of candidates(q.st, q.sky)) (got[f.kind] ??= []).push(f.measure); }
    }
    if (seen >= 600) break;
  }
  console.log(JSON.stringify({ worlds, got }));
}
