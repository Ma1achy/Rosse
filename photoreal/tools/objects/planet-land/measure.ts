// The land maps beside measured rules: node measure.ts [lon lat]   (a level 6 and a level 9 map)
import { fileURLToPath } from 'node:url';
import { APRON, CORE, Land, type Map2, SIDE } from './land.ts';
import { Store } from './store.ts';
import { earthSource } from './sources.ts';
import { sector, su, sv, type V3 } from '../planet-surfaces/core.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';

const fit = (x: number[], y: number[]) => { const n = x.length, a = x.reduce((s, v) => s + v, 0) / n, b = y.reduce((s, v) => s + v, 0) / n; let p = 0, q = 0, r = 0; for (let i = 0; i < n; i++) { p += (x[i]! - a) * (y[i]! - b); q += (x[i]! - a) ** 2; r += (y[i]! - b) ** 2; } return { slope: p / q, r2: p * p / (q * r), at: b - a * p / q }; };
export interface Stats { hack: number; hackR2: number; concavity: number; concR2: number; density: number; hypso: number; steep: number; median: number; uphill: number; rivers: number }
/** cut: drainage area at which a channel starts for the counts, m2. */
export function stats(m: Map2, cut: number): Stats {
  const n = SIDE * SIDE, cell = m.dx * m.dx, a = new Float64Array(n), L = new Float64Array(n), order = Array.from({ length: n }, (_, i) => i).sort((p, q) => m.h[q]! - m.h[p]!), don = new Int32Array(n);
  for (let i = 0; i < n; i++) if (m.rec[i] !== i) don[m.rec[i]!]!++;
  const st: number[] = []; for (let i = 0; i < n; i++) if (!don[i]) st.push(i); const topo: number[] = []; while (st.length) { const i = st.pop()!; topo.push(i); const r = m.rec[i]!; if (r !== i && --don[r]! === 0) st.push(r); } void order;
  a.fill(cell); const hx: number[] = [], hy: number[] = [], bins = new Map<number, number[]>(); let chan = 0, land = 0, up = 0, links = 0; const slopes: number[] = [];
  const inn = (i: number) => { const x = i % SIDE, y = (i / SIDE) | 0; return x > APRON && y > APRON && x < APRON + CORE && y < APRON + CORE; };
  for (const i of topo) { const r = m.rec[i]!; if (r === i) continue; const dx = (i % SIDE) - (r % SIDE), dy = ((i / SIDE) | 0) - ((r / SIDE) | 0), l = Math.hypot(dx, dy) * m.dx; if (L[i]! + l > L[r]!) L[r] = L[i]! + l; a[r]! += a[i]!; if (!inn(i) || m.h[i]! <= 0) continue; land++; const s = (m.h[i]! - m.h[r]!) / l; if (a[i]! > cut) { chan += l; links++; if (m.h[r]! > m.h[i]! + 0.5) up++; } if (a[i]! > cut && a[i]! > 30 * cell && Math.abs(a[i]! * 1.0 - m.A[i]!) < 1e30 && s > 1e-5) { const b = Math.round(Math.log10(a[i]!) * 4); (bins.get(b) ?? bins.set(b, []).get(b)!).push(Math.log10(s)); } if (a[i]! > 100 * cell && (i * 7919) % 5 === 0) { hx.push(Math.log10(a[i]!)); hy.push(Math.log10(L[i]!)); } const e = (m.h[i + 1]! - m.h[i - 1]!) / 2 / m.dx, f = (m.h[i + SIDE]! - m.h[i - SIDE]!) / 2 / m.dx; slopes.push(Math.hypot(e, f)); }
  const X: number[] = [], Y: number[] = []; for (const [b, v] of [...bins].sort((p, q) => p[0] - q[0])) if (v.length > 25) { X.push(b / 4); Y.push(v.reduce((s, z) => s + z, 0) / v.length); }
  const H = fit(hx, hy), C = fit(X, Y); slopes.sort((p, q) => p - q); const z = [...m.h].filter((v, i) => v > 0 && inn(i)); let lo = 1e9, hi = -1e9, sum = 0; for (const v of z) { lo = Math.min(lo, v); hi = Math.max(hi, v); sum += v; }
  const deg = (s: number) => Math.atan(s) * 57.2958; return { hack: H.slope, hackR2: H.r2, concavity: -C.slope, concR2: C.r2, density: chan / (land * cell) * 1000, hypso: (sum / z.length - lo) / (hi - lo), median: deg(slopes[slopes.length >> 1]!), steep: deg(slopes[Math.floor(slopes.length * 0.95)]!), uphill: up / Math.max(links, 1), rivers: links };
}
/** Height difference between neighbouring maps where they overlap, rms in m, and as a share of the relief. */
export function seam(a: Map2, b: Map2): { rms: number; share: number } { let s = 0, k = 0, m = 0; for (let y = APRON; y < APRON + CORE; y += 2) { const p = y * SIDE + APRON + CORE, q = y * SIDE + APRON, d = a.h[p]! - b.h[q]!; s += d * d; m += a.h[p]!; k++; } let v = 0; for (let y = APRON; y < APRON + CORE; y += 2) v += (a.h[y * SIDE + APRON + CORE]! - m / k) ** 2; return { rms: Math.sqrt(s / k), share: Math.sqrt(s / v) }; }
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const land = new Land(earthSource(WORLDS.earth), 384, () => {}, new Store(fileURLToPath(new URL('.cache', import.meta.url)), 'earth-like')), sites: [string, number, number][] = process.argv[2] ? [['given', +process.argv[2], +process.argv[3]!]] : [['wet mountains', -4.35, -37.2], ['dry mountains', 101.2, 23.6], ['wet plain', 142.9, 8.25], ['temperate hills', -91.5, 41.9]];
  for (const [name, lon, lat] of sites) { const a = lon / 57.29578, b = lat / 57.29578, d: V3 = [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)], f = sector(d), x = (su + 1) / 2, y = (sv + 1) / 2; for (const L of [6, 9]) { const i = Math.floor(x * 2 ** L), j = Math.floor(y * 2 ** L), m = land.map(L, f, i, j), t = stats(m, L === 6 ? 2e7 : 5e5), e = seam(m, land.map(L, f, i + 1, j)); console.log(name.padEnd(16), L, `${m.dx.toFixed(0)} m`, 'Hack', t.hack.toFixed(3), `(r2 ${t.hackR2.toFixed(2)})`, 'concavity', t.concavity.toFixed(2), `(r2 ${t.concR2.toFixed(2)})`, 'density', t.density.toFixed(2), 'km/km2, hypsometric', t.hypso.toFixed(2), 'slope median', t.median.toFixed(1), '95 %', t.steep.toFixed(1), 'uphill links', t.uphill.toFixed(4), 'seam rms', e.rms.toFixed(1), 'm', e.share.toFixed(3)); } }
}
