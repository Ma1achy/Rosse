// Shaded ground where four maps meet, blended as the renderer blends it: node mosaic.ts out.png L f i j   (the corner shared by i-1, i and j-1, j)
// Rivers in blue by the water they carry; the joins are not drawn. Also prints how steep the ground is along the lines where one map hands over to another.
import { fileURLToPath } from 'node:url';
import { ahead } from './ahead.ts';
import { APRON, CORE, type Key, Land, SIDE, closure } from './land.ts';
import { shade } from './look.ts';
import { Store } from './store.ts';
import { earthSource } from './sources.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
import { writePng } from '../planet-surfaces/png.ts';
const [, , out, ...r] = process.argv, [L, f, i, j] = r.map(Number) as Key, keys: Key[] = [[L, f, i - 1, j - 1], [L, f, i, j - 1], [L, f, i - 1, j], [L, f, i, j]];
await ahead('earth', closure(keys)); const land = new Land(earthSource(WORLDS.earth), 384, () => {}, new Store(fileURLToPath(new URL('.cache', import.meta.url)), 'earth-like')), W = 960, H = 700, s = 2 ** L * CORE / 2, h = new Float32Array(W * H), A = new Float32Array(W * H), wet = new Float32Array(W * H); let dx = 1;
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const X = i * CORE - W / 2 + x + 0.5, Y = j * CORE - H / 2 + y + 0.5, o = land.hold(L, f, X / s - 1, Y / s - 1), c = y * W + x; for (let k = 0; k < o.n; k++) { const m = o.m[k]!, q = Math.round(o.y[k]!) * SIDE + Math.round(o.x[k]!); h[c]! += o.w[k]! * (m.h[q]! + m.ice[q]!); A[c] = Math.max(A[c]!, m.A[q]!); wet[c]! += o.w[k]! * m.water[q]!; dx = m.dx; } }
const z = Math.max(1, dx / 250), lo = 300 * dx * dx; writePng(out!, W, H, shade(h, W, H, dx, c => { const a = Math.min(1, Math.max(0, Math.log2(A[c]! / lo) / 5)); return h[c]! <= 0 ? [0.25, 0.35, 0.5] : wet[c]! > 0.5 || a > 0 ? [0.55 - 0.4 * a, 0.65 - 0.3 * a, 0.75 + 0.2 * a] : [0.75, 0.72, 0.62]; }, z));
// steps across every line of cells parallel to a join, near it: a wall would stand out from its neighbours
for (const ax of [0, 1]) { const n = ax ? H : W, m = ax ? W : H, st = ax ? W : 1, so = ax ? 1 : W, v: number[] = [], top: number[] = []; for (let k = 1; k < n; k++) { let q = 0, t = 0; for (let l = 0; l < m; l++) { const c = l * so + k * st, d = Math.abs(h[c]! - h[c - st]!); q += d; t = Math.max(t, d); } v.push(q / m); top.push(t); } const near = v.map((x, k) => ({ x, k: k + 1 - n / 2, t: top[k]! })).filter(q => Math.abs(q.k) < 60).sort((a, b) => b.x - a.x), all = v.slice().sort((a, b) => a - b); console.log(ax ? 'rows' : 'columns', 'mean step', all[all.length >> 1]!.toFixed(1), 'm; largest within 60 cells of the join:', near.slice(0, 4).map(q => `${q.x.toFixed(1)} at ${q.k}`).join(', '), '| worst single step there', Math.max(...near.map(q => q.t)).toFixed(0), 'anywhere', Math.max(...top).toFixed(0)); }
