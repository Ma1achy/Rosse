// Do neighbouring maps agree? node join.ts [level] [maps]
// Along joins of finished maps: height difference between the two at the join and across the blend, before any blending; large rivers
// that reach the join and go on beyond it. Places are picked by the largest rivers of the coarser maps, over land.
import { fileURLToPath } from 'node:url';
import { ahead } from './ahead.ts';
import { APRON, BLEND, CORE, Land, type Key, type Map2, SIDE, closure } from './land.ts';
import { Store } from './store.ts';
import { earthSource } from './sources.ts';
import { sector, su, sv, type V3 } from '../planet-surfaces/core.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';

/** Two maps that share a side (b to the right of a, or below it): difference over the blend, and rivers over `big` m3 a year that cross in one and not within 6 cells in the other. */
export function compare(a: Map2, b: Map2, big: number): { diff: number[]; cross: number; lost: number } {
  const down = b.j > a.j, at = (m: Map2, along: number, k: number) => { const o = APRON + (m === a ? CORE : 0) + k, t = APRON + along; return down ? o * SIDE + t : t * SIDE + o; }, diff: number[] = []; let cross = 0, lost = 0;
  for (let s = 0; s < CORE; s++) for (const k of [-BLEND, -BLEND >> 1, 0, BLEND >> 1, BLEND - 1]) { const x = a.h[at(a, s, k)]!, y = b.h[at(b, s, k)]!; if (x > 0 || y > 0) diff.push(Math.abs(x - y)); }
  for (const [m, o] of [[a, b], [b, a]] as const) for (let s = 6; s < CORE - 6; s++) { const c = at(m, s, 0); if (m.A[c]! < big || m.h[c]! <= 1) continue; cross++; let hit = false; for (let q = -6; q <= 6; q++) for (let k = -6; k <= 6; k++) if (o.A[at(o, s + q, k)]! > 0.5 * m.A[c]!) hit = true; if (!hit) lost++; }
  return { diff, cross, lost };
}
if (process.argv[1]?.endsWith('join.ts')) {
  const L = +(process.argv[2] ?? 6), most = +(process.argv[3] ?? 4), land = new Land(earthSource(WORLDS.earth), 384, () => {}, new Store(fileURLToPath(new URL('.cache', import.meta.url)), 'earth-like')), all: number[] = []; let cross = 0, lost = 0;
  const keys: Key[] = [], places: [number, number][] = [[-4.35, -37.3], [175.9, -21.16], [101.2, 23.45], [-0.42, -30.31], [-89.8, 42.9], [-52.5, 4.6]];
  const key = (lon: number, lat: number): Key => { const a = lon / 57.29578, c = lat / 57.29578, d: V3 = [Math.cos(c) * Math.cos(a), Math.cos(c) * Math.sin(a), Math.sin(c)], f = sector(d), k = 2 ** L / 2; return [L, f, Math.floor((su + 1) * k), Math.floor((sv + 1) * k)]; };
  for (const [lon, lat] of places.slice(0, most)) { const [, f, i, j] = key(lon, lat); keys.push([L, f, i, j], [L, f, i + 1, j], [L, f, i, j + 1]); }
  await ahead('earth', closure(keys));
  for (const [lon, lat] of places.slice(0, most)) {
    const [, f, i, j] = key(lon, lat), A = land.map(L, f, i, j), area = A.dx * A.dx * 2000;
    for (const n of [[L, f, i + 1, j], [L, f, i, j + 1]] as Key[]) { const r = compare(A, land.map(...n), area), s = r.diff.slice().sort((x, y) => x - y), q = (p: number) => (s[Math.min(s.length - 1, Math.floor(p * s.length))] ?? 0).toFixed(1); console.log(`${lon} ${lat} ${n.join('-')}: median ${q(0.5)} m, 95 % ${q(0.95)}, worst ${q(1)}; river cells at the join ${r.cross}, gone in the other ${r.lost}`); for (const x of r.diff) all.push(x); cross += r.cross; lost += r.lost; }
  }
  all.sort((x, y) => x - y); console.log(`all: median ${all[all.length >> 1]!.toFixed(1)} m, 95 % ${all[Math.floor(0.95 * all.length)]!.toFixed(1)}, worst ${all[all.length - 1]!.toFixed(1)}; river cells ${cross}, gone ${lost}`);
}
