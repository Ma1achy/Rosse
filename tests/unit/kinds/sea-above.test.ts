import { mkdirSync, writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { expect, it } from 'vitest';
import { type Ask, grownIn, middleOf, sceneOf, wildSea, zoneAt } from '../../../src/alien-seas/wild';
import type { Cell } from '../../../src/engine/kind';
import { cellLevel } from '../../../src/engine/place';
import { inFrame, standing } from '../../../src/engine/stand';
import { chanceIn } from '../../../src/engine/strewn';
import { seaWild } from '../../../src/kinds/sea-wild/index';
import { direction, faceOf } from '../../../src/photometric/body/land/cube';
import type { Planet } from '../../../src/photometric/body/living/record';
type V3 = [number, number, number];
const N = 1200, WIDE = 300, R = 6.3e6, planet: Planet = { seed: 5, gravity: 9, age: 4, water: 0.7, warmth: 293, pressure: 1.2e5, gases: { o2: 0.2 }, haze: 0.1, hazeKind: 'salt', day: 1e5, tilt: 0.3, past: { world: 9, star: 5100, light: 0.9 }, imagined: 1234 };
const dot = (a: readonly number[], b: readonly number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!;
const crc = (b: Uint8Array) => { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c >>> 1 ^ (c & 1 ? 0xedb88320 : 0); } return ~c >>> 0; };
function png(w: number, h: number, rgb: Uint8Array): Buffer {
  const raw = Buffer.alloc(h * (3 * w + 1)); for (let y = 0; y < h; y++) Buffer.from(rgb.buffer, 3 * w * y, 3 * w).copy(raw, y * (3 * w + 1) + 1);
  const part = (t: string, d: Buffer) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length, 0); o.write(t, 4, 'latin1'); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; }, head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head[8] = 8; head[9] = 2; return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), part('IHDR', head), part('IDAT', deflateSync(raw)), part('IEND', Buffer.alloc(0))]);
}
const z = new Float32Array(N * N), col = new Float32Array(3 * N * N), px = N / WIDE;
const put = (i: number, j: number, h: number, c: readonly number[], l: number) => { const k = j * N + i; if (h > z[k]!) { z[k] = h; for (let a = 0; a < 3; a++) col[3 * k + a] = c[a]! * l; } };
function dab(x: number, y: number, r: number, h: number, c: readonly number[]) {
  const cx = (x + WIDE / 2) * px, cy = (WIDE / 2 - y) * px, q = Math.max(r * px, 0.5);
  for (let j = Math.max(0, Math.floor(cy - q)); j <= Math.min(N - 1, cy + q); j++) for (let i = Math.max(0, Math.floor(cx - q)); i <= Math.min(N - 1, cx + q); i++) { const u = (i + 0.5 - cx) / q, v = (j + 0.5 - cy) / q, d = u * u + v * v; if (d <= 1 || q <= 0.6) put(i, j, h + r * Math.sqrt(Math.max(0, 1 - d)), c, 0.75 - 0.3 * Math.max(-1, Math.min(1, u + v))); }
}
function tri(p: number[][], c: readonly number[]) {
  const [a, b, d] = p.map(v => [(v[0]! + WIDE / 2) * px, (WIDE / 2 - v[1]!) * px, v[2]!]) as [number[], number[], number[]], area = (b[0]! - a[0]!) * (d[1]! - a[1]!) - (b[1]! - a[1]!) * (d[0]! - a[0]!); if (!area) return;
  const e = [0, 1, 2].map(k => p[1]![k]! - p[0]![k]!), g = [0, 1, 2].map(k => p[2]![k]! - p[0]![k]!), n = [e[1]! * g[2]! - e[2]! * g[1]!, e[2]! * g[0]! - e[0]! * g[2]!, e[0]! * g[1]! - e[1]! * g[0]!], l = Math.hypot(...n) || 1, lit = 0.35 + 0.65 * Math.max(0, (Math.sign(n[2]!) || 1) * (-0.5 * n[0]! + 0.5 * n[1]! + 0.7 * n[2]!) / l);
  const lo = (k: number) => Math.max(0, Math.floor(Math.min(a[k]!, b[k]!, d[k]!))), hi = (k: number) => Math.min(N - 1, Math.max(a[k]!, b[k]!, d[k]!));
  for (let j = lo(1); j <= hi(1); j++) for (let i = lo(0); i <= hi(0); i++) { const x = i + 0.5, y = j + 0.5, u = ((x - a[0]!) * (d[1]! - a[1]!) - (y - a[1]!) * (d[0]! - a[0]!)) / area, v = ((b[0]! - a[0]!) * (y - a[1]!) - (b[1]! - a[1]!) * (x - a[0]!)) / area; if (u >= 0 && v >= 0 && u + v <= 1) put(i, j, a[2]! + u * (b[2]! - a[2]!) + v * (d[2]! - a[2]!), c, lit); }
}
it.each([['shallows', 7], ['stalks', 25], ['rafts', 150], ['dark', 700]] as const)('%s from above', (place, deep) => {
  z.fill(-1e9); const mid: V3 = [0.8, 0.36, 0.48], level = cellLevel(R, 52), n = 2 ** level, f = faceOf(mid), i0 = Math.floor((f.u + 1) / 2 * n), j0 = Math.floor((f.v + 1) / 2 * n), centre = direction(f.face, 2 * (i0 + 0.5) / n - 1, 2 * (j0 + 0.5) / n - 1), turn = standing(centre), X = inFrame(turn, [1, 0, 0]), Y = inFrame(turn, [0, 1, 0]);
  const high = (d: readonly number[]) => -deep + 0.02 * dot(d, X) * R + 0.8 * Math.sin(dot(d, Y) * R / 9), sea = wildSea(planet)!, zone = zoneAt(sea, deep)!; expect(zone.place).toBe(place); let copies = 0, shapes = 0, most = 0, squares = 0, ms = 0, mounds = 0;
  const g = grownIn(sea, zone); console.log(`ABOVE ${place}: ${g.stood.length} shapes, ${g.heaps.length} windows, largest share ${Math.max(...g.heaps.map(h => h.share)).toFixed(3)}, ${g.stood.filter(s => s.rock !== undefined).length} mounds of ${g.stood.filter(s => s.rock !== undefined).reduce((s, l) => s + sceneOf((l.laid.shape.of as unknown as { ask: Ask }).ask).meshes[(l.laid.shape.of as unknown as { parts: { mesh: number }[] }).parts[0]!.mesh]!.triangles, 0)} triangles`);
  for (let dj = -4; dj <= 4; dj++) for (let di = -4; di <= 4; di++) {
    const cell = { frame: 'w', level, layer: 0, at: [f.face, i0 + di, j0 + dj] } as unknown as Cell, own = chanceIn('sea-wild', 7, cell), t0 = performance.now();
    const items = [...seaWild.place!.items({ seed: own.seed, settings: {}, body: { id: 'w', radiusM: R, gravity: 9, land: { planet } }, fields: { at: (id: string, p: { dir: V3 }) => id === 'land.height' ? high(p.dir) : 1 }, chance: own.chance, chanceIn: (c: Cell) => chanceIn('sea-wild', 7, c).chance } as never, cell)];
    ms += performance.now() - t0; if (items.length) squares++; shapes += items.length; let here = 0;
    for (const it of items) {
      const own = grownIn(sea, sea.zones[Math.floor(it.n / 100000)]!).stood[it.n % 100000]!, { laid } = own, at = it.place as unknown as { offset: V3; turn: typeof turn }, ax = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map(v => inFrame(at.turn, v as V3)), org = [X, Y].map(a => dot(at.offset, a) - R * dot(centre, a));
      const to = (p: readonly number[]) => [org[0]! + p[0]! * dot(ax[0]!, X) + p[1]! * dot(ax[1]!, X), org[1]! + p[0]! * dot(ax[0]!, Y) + p[1]! * dot(ax[1]!, Y), p[2]!], h = laid.shape.half, k = it.n * 2654435761 % 997 / 997, c = own.rock !== undefined ? [0.5, 0.46, 0.4] : [0.35 + 0.6 * k, 0.25 + 0.6 * (k * 7 % 1), 0.2 + 0.6 * (k * 13 % 1)];
      for (const q of it.pieces!) {
        here++; if (own.rock === undefined) { const p = to(middleOf(laid, q.m)); dab(p[0]!, p[1]!, 0.8 * Math.min(...[0, 1].map(r => Math.abs(q.m[4 * r]!) * h[0] + Math.abs(q.m[4 * r + 1]!) * h[1] + Math.abs(q.m[4 * r + 2]!) * h[2])), p[2]!, c); continue; }
        mounds++; const o = laid.shape.of as unknown as { ask: Ask; parts: { mesh: number }[] }, M = sceneOf(o.ask).meshes[o.parts[0]!.mesh]!, pt = (i: number) => to([0, 1, 2].map(r => q.m[4 * r]! * M.p[3 * i]! + q.m[4 * r + 1]! * M.p[3 * i + 1]! + q.m[4 * r + 2]! * M.p[3 * i + 2]! + q.m[4 * r + 3]!)); for (let t = 0; t < 3 * M.triangles; t += 3) tri([pt(M.f[t]!), pt(M.f[t + 1]!), pt(M.f[t + 2]!)], c);
      }
    }
    copies += here; most = Math.max(most, here);
  }
  const rgb = new Uint8Array(3 * N * N), under = place === 'rafts' ? [0.04, 0.1, 0.14] : [0.62, 0.57, 0.46];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i, x = (i + 0.5) / px - WIDE / 2, y = WIDE / 2 - (j + 0.5) / px, v = [0, 1, 2].map(a => centre[a]! * R + x * X[a]! + y * Y[a]!), l = Math.hypot(...v), h = place === 'rafts' ? -1e8 : high(v.map(a => a / l)); for (let a = 0; a < 3; a++) rgb[3 * k + a] = Math.round(255 * Math.min(1, Math.max(0, z[k]! > h ? col[3 * k + a]! : under[a]!)) ** 0.8); }
  mkdirSync('out', { recursive: true }); writeFileSync(`out/${place}.png`, png(N, N, rgb));
  // Does it look like itself, moved? Its brightness at 1 m against itself moved by 20 to 104 m.
  const M = 300, b = new Float32Array(M * M); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = 3 * (j * N + i); b[Math.floor(j / 4) * M + Math.floor(i / 4)]! += (rgb[k]! + rgb[k + 1]! + rgb[k + 2]!) / 48; } const mean = b.reduce((p, q) => p + q) / b.length; let best = 0, bx = 0, by = 0, one = 0;
  for (let dy = 0; dy <= 104; dy++) for (let dx = -104; dx <= 104; dx++) { if (Math.hypot(dx, dy) < 20) continue; let s = 0, p2 = 0, q2 = 0; for (let j = 0; j < M - dy; j += 2) for (let i = Math.max(0, -dx); i < Math.min(M, M - dx); i += 2) { const p = b[j * M + i]! - mean, q = b[(j + dy) * M + i + dx]! - mean; s += p * q; p2 += p * p; q2 += q * q; } const c = s / Math.sqrt(p2 * q2); if (c > best) { best = c; bx = dx; by = dy; } const l = Math.hypot(dx, dy); if (l > 35 && l < 60) one = Math.max(one, c); }
  console.log(`ABOVE ${place}: ${squares} squares, ${shapes} items, ${copies} copies, ${most} in one square, ${mounds} mounds, ${(ms / Math.max(squares, 1)).toFixed(0)} ms a square; like itself moved ${best.toFixed(3)} at ${bx},${by}; by about a square ${one.toFixed(3)}`);
}, 900_000);
