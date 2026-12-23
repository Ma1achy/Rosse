// Do coarse rivers survive into the finer map? node carry.ts [level] [count] [parents, such as 0-30-12,0-31-12]
// For parent river cells inside a child's core: is there, within 14 child cells, a child cell carrying at least half the parent's water?
import { fileURLToPath } from 'node:url';
import { readdirSync } from 'node:fs';
import { ahead } from './ahead.ts';
import { APRON, CORE, type Key, Land, SIDE, bend, closure } from './land.ts';
import { Store, VERSION } from './store.ts';
import { earthSource } from './sources.ts';
import { fromSector, type V3 } from '../planet-surfaces/core.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
const L = +(process.argv[2] ?? 9), most = +(process.argv[3] ?? 6), only = process.argv[4]?.split(','), root = fileURLToPath(new URL('.cache', import.meta.url)), store = new Store(root, 'earth-like'), land = new Land(earthSource(WORLDS.earth), 384, () => {}, store), R = land.s.R;
// children under the largest rivers of the stored parents, not picked by hand
if (only) await ahead('earth', closure(only.map(k => [L - 3, ...k.split('-').map(Number)] as Key)));
const cand: { a: number; k: Key }[] = [];
for (const n of readdirSync(`${root}/earth-like-${VERSION}`)) { const q = n.match(new RegExp(`^${L - 3}-(\\d)-(\\d+)-(\\d+)\\.bin`)); if (!q || only && !only.includes(`${q[1]}-${q[2]}-${q[3]}`)) continue; const P = land.map(L - 3, +q[1]!, +q[2]!, +q[3]!), best = new Map<string, number>(); for (let y = APRON; y < APRON + CORE; y++) for (let x = APRON; x < APRON + CORE; x++) { const c = y * SIDE + x; if (P.h[c]! <= 5) continue; const k = `${P.i * 8 + ((x - APRON) >> 6)}-${P.j * 8 + ((y - APRON) >> 6)}`; if (P.A[c]! > (best.get(k) ?? 0)) best.set(k, P.A[c]!); } for (const [k, a] of best) { const [i, j] = k.split('-').map(Number); cand.push({ a, k: [L, P.f, i!, j!] }); } }
cand.sort((a, b) => b.a - a.a); const step = Math.max(1, Math.floor(Math.min(cand.length, 60) / most));
const todo: Key[] = []; for (let q = 0; q < most * step && q < cand.length; q += step) todo.push(cand[q]!.k); await ahead('earth', closure(todo)); let kept = 0, all = 0, gone = 0;
for (let q = 0; q < most * step && q < cand.length; q += step) {
  const k = cand[q]!.k, P = land.map(L - 3, k[1], k[2] >> 3, k[3] >> 3), m = land.map(...k); let ok = 0, n = 0; const off: number[] = [], big: number[] = []; for (let c = 0; c < m.A.length; c++) if (m.A[c]! > 0.1 * cand[q]!.a) big.push(c);
  for (let y = APRON; y < APRON + CORE; y++) for (let x = APRON; x < APRON + CORE; x++) { const c = y * SIDE + x; if (P.A[c]! < 0.2 * cand[q]!.a || P.h[c]! <= 5) continue; const u = P.u0 + x * P.step, v = P.v0 + y * P.step, d = fromSector(k[1], u, v), p: V3 = [d[0] * R, d[1] * R, d[2] * R], X = Math.round((u - bend(p, 0, P.step * R, land.s.seed) / R - m.u0) / m.step), Y = Math.round((v - bend(p, 1, P.step * R, land.s.seed) / R - m.v0) / m.step); if (X < APRON || Y < APRON || X >= APRON + CORE || Y >= APRON + CORE) continue; n++; let hit = false; for (let b = -14; b <= 14 && !hit; b++) for (let a = -14; a <= 14; a++) if (m.A[(Y + b) * SIDE + X + a]! > 0.5 * P.A[c]!) { hit = true; break; } if (hit) ok++; let e = 1e9; for (const g of big) if (m.A[g]! > 0.5 * P.A[c]!) e = Math.min(e, Math.hypot(g % SIDE - X, ((g / SIDE) | 0) - Y)); off.push(e); }
  off.sort((a, b) => a - b); gone += off.filter(e => e > 1e8).length;
  kept += ok; all += n; console.log(k.join('-'), cand[q]!.a.toExponential(1), `${ok} of ${n}`, 'median shift', n ? (off[n >> 1]! * m.dx / 1000).toFixed(2) + ' km' : '-', 'worst', n ? (off[n - 1]! * m.dx / 1000).toFixed(2) : '-');
}
console.log('river cells carried', kept, 'of', all, (100 * kept / Math.max(all, 1)).toFixed(1), '% within 14 cells; not in the map at all', gone);
