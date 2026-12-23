// One river of the planet from springs to sea, taken once from the solved land: node course.ts plan|make [threads]
//   plan  the maps at 390 m, the main stem, and where along it interesting ground lies
//   make  the 49 m maps under the whole stem, the 6 m maps about the chosen place -> out/river.bin (grids and river tree in one flat frame)
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { type V3, basis, dot, fromSector, sector, su, sv, unit } from '../planet-surfaces/core.ts';
import { landOf } from '../planet-surfaces/height.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
import { ahead } from '../planet-land/ahead.ts';
import { APRON, CORE, type Key, type Map2, SIDE, bend, closure } from '../planet-land/land.ts';
import { type Ground, ground } from '../planet-land/sample.ts';
export const MOUTH: V3 = [0.80455, -0.19978, -0.55927], YEAR = 3.156e7;
const land = landOf(WORLDS.earth), R = land.s.R, threads = Number(process.argv[3] ?? 3), out = fileURLToPath(new URL('out', import.meta.url)); mkdirSync(out, { recursive: true });
const keyAt = (d: V3, L: number): Key => { const f = sector(d), s = 2 ** L / 2; return [L, f, Math.floor((su + 1) * s), Math.floor((sv + 1) * s)]; };
const dirOf = (m: Map2, c: number): V3 => fromSector(m.f, m.u0 + (c % SIDE) * m.step, m.v0 + ((c / SIDE) | 0) * m.step);
/** Where a cell of a coarser map really is: maps above the finest are read a little beside the place. */
const placeOf = (m: Map2, c: number): V3 => { const d = dirOf(m, c); if (m.level >= 12) return d; const p: V3 = [d[0] * R, d[1] * R, d[2] * R]; return fromSector(m.f, m.u0 + (c % SIDE) * m.step - bend(p, 0, m.step * R, land.s.seed) / R, m.v0 + ((c / SIDE) | 0) * m.step - bend(p, 1, m.step * R, land.s.seed) / R); };
const core = (c: number, e = 0) => { const x = c % SIDE, y = (c / SIDE) | 0; return x >= APRON - e && y >= APRON - e && x < APRON + CORE + e && y < APRON + CORE + e; };
/** Main stem up from the largest mouth near a place, crossing from map to map. */
function stem(L: number, start: V3, within: number, least: number): { d: V3; h: number; Q: number }[] {
  const k0 = keyAt(start, L); let m = land.map(...k0), best = -1, at = -1;
  // the largest flow near the place, then down to the last cell of land: deltas are raised after the water was routed, so the cell above the sea cannot be asked for
  for (let c = 0; c < m.h.length; c++) { if (!core(c, 40) || m.h[c]! <= 0) continue; const d = dirOf(m, c); if (Math.acos(Math.min(1, dot(d, start))) * R > within) continue; if (m.A[c]! > best) { best = m.A[c]!; at = c; } }
  for (let q = 0; q < 900 && at >= 0; q++) { const r = m.rec[at]!; if (r < 0 || r === at || m.h[r]! <= 0 || !core(r, 60) || m.A[r]! < 0.6 * m.A[at]!) break; at = r; }
  const o: { d: V3; h: number; Q: number }[] = []; if (at < 0) throw new Error('no mouth'); let up: Int32Array | null = null, g = 0;
  const ups = (m: Map2) => { const u = new Int32Array(m.h.length).fill(-1); for (let i = 0; i < u.length; i++) { const r = m.rec[i]!; if (r >= 0 && r !== i && (u[r]! < 0 || m.A[u[r]!]! < m.A[i]!)) u[r] = i; } return u; };
  while (g++ < 40000) { up ??= ups(m); o.push({ d: placeOf(m, at), h: m.h[at]!, Q: m.A[at]! / YEAR }); const n = up[at]!; if (n < 0 || m.A[n]! / YEAR < least) break; at = n;
    if (!core(at, 30)) { const d = dirOf(m, at), k = keyAt(d, L); if (k.join() !== [m.level, m.f, m.i, m.j].join()) { const q = land.map(...k), a = m.A[at]!, X = Math.round((sector(d), (su - q.u0) / q.step)), Y = Math.round((sv - q.v0) / q.step); let b = -1, bs = -1; for (let y = -6; y <= 6; y++) for (let x = -6; x <= 6; x++) { const c = (Y + y) * SIDE + X + x, s = -Math.abs(Math.log(q.A[c]! / a)) - 0.05 * Math.hypot(x, y); if (b < 0 || s > bs) { bs = s; b = c; } } m = q; at = b; up = null; } } }
  return o;
}
const near = new Map<string, Key>(), want = (d: V3, L: number) => { for (const e of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const [L0, f, i, j] = keyAt(d, L), s = 2 ** L / 2, a = (su + 1) * s + e[0]! * 0.08, b = (sv + 1) * s + e[1]! * 0.08; void i; void j; const k: Key = [L0, f, Math.floor(a), Math.floor(b)]; near.set(k.join(), k); } };
const mode = process.argv[2] ?? 'plan', t0 = performance.now();
want(MOUTH, 6); await ahead('earth', closure([...near.values()]), threads); console.log('coarse maps', ((performance.now() - t0) / 1000).toFixed(0), 's');
const S6 = stem(6, MOUTH, 45e3, 3); let run = 0; const km = (a: V3, b: V3) => Math.acos(Math.min(1, dot(a, b))) * R / 1000;
S6.forEach((p, i) => { if (i) run += km(p.d, S6[i - 1]!.d); if (i % 14 === 0) console.log(`${run.toFixed(0)} km  h ${p.h.toFixed(0)}  Q ${p.Q.toFixed(0)}  width ${(4 * Math.sqrt(p.Q)).toFixed(0)}  slope ${(1000 * (S6[Math.min(S6.length - 1, i + 7)]!.h - S6[Math.max(0, i - 7)]!.h) / 14 / 390).toFixed(1)}/1000`); });
if (mode === 'plan') process.exit(0);
near.clear(); S6.forEach(p => want(p.d, 9)); const K9 = closure([...near.values()]); console.log('49 m level:', near.size, 'maps, with what they rest on', K9.length); console.log('ready in', (await ahead('earth', K9, threads)).toFixed(0), 's');
const S9 = stem(9, S6[2]!.d, 30e3, 1.0); run = 0; S9.forEach((p, i) => { if (i) run += km(p.d, S9[i - 1]!.d); if (i % 160 === 0) console.log(`${run.toFixed(1)} km  h ${p.h.toFixed(0)}  Q ${p.Q.toFixed(0)}`); });
// the frame: x east, y north, about a chosen point of the stem
const HERO = Number(process.argv[4] ?? 30); run = 0; let hero = 0; for (let i = 1; i < S9.length; i++) { run += km(S9[i]!.d, S9[i - 1]!.d); if (run >= HERO) { hero = i; break; } } const O = S9[hero]!.d, [E, N] = basis(O);
console.log('place', O, 'h', S9[hero]!.h, 'Q', S9[hero]!.Q);
near.clear(); for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) want(unit([0, 1, 2].map(k => O[k]! + (E[k]! * x + N[k]! * y) * 1000 / R) as V3), 12); const K12 = closure([...near.values()]); console.log('6 m level:', near.size, 'maps, with what they rest on', K12.length, 'ready in', (await ahead('earth', K12, threads)).toFixed(0), 's');
const flat = (d: V3): [number, number] => { const z = dot(d, O); return [dot(d, E) / z * R, dot(d, N) / z * R]; }, up = (x: number, y: number) => unit([0, 1, 2].map(k => O[k]! + (E[k]! * x + N[k]! * y) / R) as V3);
const o: Ground = { h: 0, A: 0, water: 0, arm: 0, ice: 0, fresh: 0, Aw: 0, broad: 0, dx: 0, slope: 0, g: [0, 0, 0] }, parts: Buffer[] = [], u32 = (...v: number[]) => parts.push(Buffer.from(new Uint32Array(v).buffer)), f32 = (...v: number[]) => parts.push(Buffer.from(new Float32Array(v).buffer));
const GRIDS: [number, number][] = [[6, 640], [40, 700], [330, 900], [3000, 600]]; u32(GRIDS.length);
for (const [cell, n] of GRIDS) { const h = new Float32Array(n * n), A = new Float32Array(n * n), w = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = (i - (n - 1) / 2) * cell, Y = (j - (n - 1) / 2) * cell; ground(land, up(X, Y), Math.max(cell * 0.95, cell === 40 ? 47 : cell), o); const k = j * n + i; h[k] = o.h; A[k] = o.A; w[k] = o.water; } u32(n); f32(cell); for (const a of [h, A, w]) parts.push(Buffer.from(a.buffer)); console.log('grid', cell, 'm written', ((performance.now() - t0) / 1000).toFixed(0), 's'); }
// river tree: every stored map of the two levels, cells carrying enough water: x, y, h, Q, index downstream
for (const [L, least] of [[6, 2.0], [9, 0.25]] as const) { const id = new Map<string, number>(), P: number[] = [], D: number[] = []; const keys = new Map<string, Key>(); if (L === 9) S6.forEach(p => { const k = keyAt(p.d, 9); keys.set(k.join(), k); }); else for (const k of closure([keyAt(MOUTH, 6)]).filter(k => k[0] === 6)) keys.set(k.join(), k);
  for (const k of keys.values()) { const m = land.map(...k); const loc = new Map<number, number>(); for (let c = 0; c < m.A.length; c++) if (core(c, 2) && m.A[c]! / YEAR > least && m.h[c]! > 0) { const [x, y] = flat(placeOf(m, c)); loc.set(c, P.length / 4); P.push(x, y, m.h[c]!, m.A[c]! / YEAR); D.push(-1); } for (const [c, i] of loc) { const r = loc.get(m.rec[c]!); if (r !== undefined) D[i] = r; } } void id; u32(L, D.length); parts.push(Buffer.from(Float32Array.from(P).buffer), Buffer.from(Int32Array.from(D).buffer)); console.log('tree at level', L, D.length, 'cells'); }
u32(S9.length); for (const p of S9) { const [x, y] = flat(p.d); f32(x, y, p.h, p.Q); }
writeFileSync(`${out}/river.bin`, Buffer.concat(parts)); console.log('done', ((performance.now() - t0) / 1000).toFixed(0), 's');
