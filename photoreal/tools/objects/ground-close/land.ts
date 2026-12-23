// Takes a square of the planet's own solved land out of ../planet-land into one file the Rust reference reads: heights, drainage, water, ice.
//   node land.ts NAME [threads]        ->  out/NAME.land : u32 count, then for each grid u32 n, f32 cell, f32 z0, 5 planes of n*n f32 (h, log2 A, water, ice, soil wear)
import { mkdirSync, writeFileSync } from 'node:fs';
import { type V3, Rand, basis, sat, sector, smooth, su, sv, unit } from '../planet-surfaces/core.ts';
import { landOf } from '../planet-surfaces/height.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
import { ahead } from '../planet-land/ahead.ts';
import { LEVELS, closure } from '../planet-land/land.ts';
import { type Ground, ground, levelOf } from '../planet-land/sample.ts';

interface Want { T: [number, number]; run: [number, number]; ksn: number; drop: number }
const SITE: Record<string, Want> = { dry: { T: [12, 7], run: [0.16, 0.12], ksn: 120, drop: 900 }, cold: { T: [3, 4], run: [0.9, 0.5], ksn: 150, drop: 1200 } };
const name = process.argv[2] ?? 'dry', want = SITE[name]!, land = landOf(WORLDS.earth), R = land.s.R, q = { base: 0, ksn: 0, strain: 0, along: 0, run: 1, T: 288, crystal: 0, arid: 0 };
const bell = (x: number, [m, s]: [number, number]) => Math.exp(-(((x - m) / s) ** 2));
let best = -1, d: V3 = [1, 0, 0]; const r = new Rand(8);
for (let i = 0; i < 20000; i++) { const c = r.dir(); if (Math.abs(c[2]) > 0.85) continue; const h = land.globe.height(c); if (h < 200 || h > 2600) continue; land.s.at(c, q); let s = bell(q.T - 273.15 - 0.0065 * h, want.T) * bell(q.run, want.run) * bell(q.ksn, [want.ksn, 50]); if (s < 0.05 || s < 0.6 * best) continue; const [a, b] = basis(c); let lo = 1e9, hi = -1e9; for (let k = 0; k < 12; k++) { const t = k * 0.5236, z = land.globe.height(unit([0, 1, 2].map(j => c[j]! + (a[j]! * Math.cos(t) + b[j]! * Math.sin(t)) * 9000 / R) as V3)); lo = Math.min(lo, z); hi = Math.max(hi, z); } s *= smooth(0.2 * want.drop, want.drop, hi - lo) * sat(lo / 60); if (s > best) { best = s; d = c; } }
const [e, n] = basis(d), at = (x: number, y: number) => unit([0, 1, 2].map(k => d[k]! + (e[k]! * x + n[k]! * y) / R) as V3);
const GRIDS: [number, number][] = [[6, 640], [40, 512]], keys: [number, number, number, number][] = [], seen = new Set<string>();
for (const [cell, N] of GRIDS) { const top = levelOf(R, cell); for (let j = 0; j <= 48; j++) for (let i = 0; i <= 48; i++) { const c = at((i / 48 - 0.5) * N * cell, (j / 48 - 0.5) * N * cell), f = sector(c), a = su, b = sv; for (const L of LEVELS) if (L <= top) { const s = 2 ** L / 2, k: [number, number, number, number] = [L, f, Math.floor((a + 1) * s), Math.floor((b + 1) * s)]; if (!seen.has(k.join())) { seen.add(k.join()); keys.push(k); } } } }
const all = closure(keys); console.log(`${name}: score ${best.toFixed(2)}, ${all.length} maps`); console.log(`maps ready in ${(await ahead('earth', all, Number(process.argv[3] ?? 3))).toFixed(0)} s`);
const o: Ground = { h: 0, A: 0, water: 0, arm: 0, ice: 0, fresh: 0, Aw: 0, broad: 0, dx: 0, slope: 0, g: [0, 0, 0] }, parts: Buffer[] = [Buffer.from(new Uint32Array([GRIDS.length]).buffer)];
for (const [cell, N] of GRIDS) { const p = Array.from({ length: 5 }, () => new Float32Array(N * N)); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { ground(land, at((i - (N - 1) / 2) * cell, (j - (N - 1) / 2) * cell), cell * 0.9, o); const k = j * N + i; p[0]![k] = o.h; p[1]![k] = o.A; p[2]![k] = o.water; p[3]![k] = o.ice; p[4]![k] = o.broad; } parts.push(Buffer.from(new Uint32Array([N]).buffer), Buffer.from(new Float32Array([cell, 0]).buffer), ...p.map(a => Buffer.from(a.buffer))); }
mkdirSync(`${import.meta.dirname}/out`, { recursive: true }); writeFileSync(`${import.meta.dirname}/out/${name}.land`, Buffer.concat(parts)); land.s.at(d, q); console.log('done', q, land.globe.height(d));
