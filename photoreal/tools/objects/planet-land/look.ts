// Quick pictures of land maps from above: node look.ts out.png L lon lat   (shaded, rivers in blue, water by area)
import { Land, type Map2, SIDE } from './land.ts';
import { Store } from './store.ts';
import { earthSource } from './sources.ts';
import { WORLDS } from '../planet-surfaces/worlds.ts';
import { type V3, fromSector, sector, su, sv } from '../planet-surfaces/core.ts';
import { writePng } from '../planet-surfaces/png.ts';

export function shade(h: ArrayLike<number>, W: number, H: number, dx: number, colour: (i: number) => V3, z = 1): Uint8Array {
  const g = new Uint8Array(W * H * 3);
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x, a = z * (h[i + 1]! - h[i - 1]!) / 2 / dx, b = z * (h[i + W]! - h[i - W]!) / 2 / dx, v = (0.75 + 0.6 * a + 0.6 * b) / Math.sqrt(1 + a * a + b * b), c = colour(i); for (let k = 0; k < 3; k++) g[i * 3 + k] = Math.max(0, Math.min(255, 255 * v * c[k]!)); }
  return g;
}
export function picture(m: Map2, path: string) { let z = Math.max(1, m.dx / 400); writePng(path, SIDE, SIDE, shade(m.h, SIDE, SIDE, m.dx, i => { return m.h[i]! <= 0 ? [0.25, 0.35, 0.5] : m.water[i]! > 0.3 ? [0.2, 0.4, 0.9] : m.ice[i]! > 3 ? [0.75, 0.9, 1] : m.fresh[i]! > 0.3 ? [1, 0.9, 0.6] : m.h[i]! > 4500 ? [1, 1, 1] : [0.75, 0.72, 0.62]; }, z)); }
if (process.argv[1]?.endsWith('look.ts')) {
  const [, , out, L, lon, lat] = process.argv, w = WORLDS.earth, land = new Land(earthSource(w), 384, console.log, new Store(new URL('.cache', import.meta.url).pathname, 'earth-like')), G = land.globe, N = G.N;
  if (L === '0') {
    const W = 1400, H = 700, h = new Float32Array(W * H), id = new Int32Array(W * H); for (let i = 0; i < W * H; i++) { const a = ((i % W) / W - 0.5) * 6.2832, b = (0.5 - ((i / W) | 0) / H) * 3.14159, d: V3 = [Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)]; h[i] = Math.max(0, G.height(d)); id[i] = G.cell(d); }
    writePng(out!, W, H, shade(h, W, H, 28000, i => { const c = id[i]!, z = h[i]!; return G.h[c]! <= 0 ? [0.2, 0.3, 0.5] : G.A[c]! > 1.5e11 ? [0.2, 0.4, 0.9] : [0.4 + z / 6000, 0.55 + z / 9000, 0.35 + z / 6000]; }, 25)); let mx = 0, s = 0, n = 0; for (const z of G.h) if (z > 0) { mx = Math.max(mx, z); s += z; n++; } console.log('land share', n / G.h.length, 'mean', s / n, 'max', mx, N);
  } else { let f: number; if (lon![0] === '@') { const [F, I, J, X, Y] = lon!.slice(1).split(',').map(Number), m = land.map(3, F!, I!, J!), d = fromSector(F!, m.u0 + X! * m.step, m.v0 + Y! * m.step); console.log('lon lat', Math.atan2(d[1], d[0]) * 57.2958, Math.asin(d[2]) * 57.2958); f = sector(d); } else { const a = +lon! / 57.2958, b = +lat! / 57.2958; f = sector([Math.cos(b) * Math.cos(a), Math.cos(b) * Math.sin(a), Math.sin(b)]); } const k = 2 ** +L! / 2, i = Math.floor((su + 1) * k), j = Math.floor((sv + 1) * k); for (const l of [3, 6, 9, 12]) if (l <= +L!) { const m = land.map(l, f, i >> (+L! - l), j >> (+L! - l)); picture(m, out!.replace('.png', `-${l}.png`)); console.log(l, m.dx, 'range', m.h.reduce((a, b) => Math.min(a, b)), m.h.reduce((a, b) => Math.max(a, b))); } }
}
