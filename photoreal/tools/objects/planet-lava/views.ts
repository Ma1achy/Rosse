// The pictures: which body, where the camera stands, when.
import { cool, glowTable } from './thermal.ts';
import { shared } from './fast.ts';
import { type LakeMap, type LakeSpec, solveLake } from './lake.ts';
import { lakeLights } from './crust.ts';
import { type LakeArgs, LEVEL } from './scene-lake.ts';
import { type Grid, blockMax, frame, grid, ground, look, slabs, volume } from './trace.ts';
import { dome, stars } from './sky.ts';
import { level, putStars, reduce, save } from './develop.ts';
import type { Ctx } from './draw.ts';
import * as SL from './scene-lake.ts';

const LAKE = new URL('./scene-lake.ts', import.meta.url).href, TRACE = new URL('./trace.ts', import.meta.url).href;
type Draw = (c: Ctx, name: string) => Promise<void>;
const spec: LakeSpec = { seed: 7, size: 220, n: 640, speed: 0.35, plates: 15, dt: 0.5, time: 420, shots: [420] };
export function lakeMaps(c: Ctx, s: LakeSpec): LakeMap[] { const a = c.keep('lake', s, () => { const r: Float32Array[] = []; solveLake(s, (_, m) => r.push(m.age, m.id, m.pu, m.pv, m.shore, m.stir)); return r; }); return s.shots.map((_, k) => ({ n: s.n, size: s.size, age: a[k * 6]!, id: a[k * 6 + 1]!, pu: a[k * 6 + 2]!, pv: a[k * 6 + 3]!, shore: a[k * 6 + 4]!, stir: a[k * 6 + 5]! })); }

/** A place on the rim, within an arc of azimuths (degrees), that sees most of the lake from `up` m above the ground. */
function vantage(gs: Grid[], a0: number, a1: number, up: number): number[] { let best = -1, at = [0, 0, 0]; for (let a = a0; a <= a1; a += 3) for (let r = 140; r < 215; r += 1.5) { const x = Math.sin(a / 57.296) * r, y = Math.cos(a / 57.296) * r, g = ground(gs, x, y); if (g < -8) continue; const z = g + up; let s = 0; for (let j = 0; j < 9; j++) for (let i = 0; i < 9; i++) { const X = (i - 4) * 20, Y = (j - 4) * 17; if (Math.hypot(X / 92, Y / 74) > 1) continue; let ok = 1; for (let k = 1; k < 60; k++) { const t = k / 60; if (z + (LEVEL + 0.5 - z) * t < ground(gs, x + (X - x) * t, y + (Y - y) * t) - (t > 0.97 ? 1 : 0)) { ok = 0; break; } } s += ok; } if (s > best) { best = s; at = [x, y, z]; } } return at; }
async function lake(c: Ctx, name: string, o: { eye: number[]; at: number[]; fov: number; sun?: number; sunAz?: number; mid: number; smoke: number; rim?: boolean }): Promise<void> {
  const m = lakeMaps(c, spec)[0]!; c.log('lake map'); const inner = grid(2048, 1300, shared(2048 ** 2)), outer = grid(1024, 48000, shared(1024 ** 2));
  await Promise.all([c.par(LAKE, 'bake', { spec, g: inner, outer: false }, 2048)]); await c.par(LAKE, 'bake', { spec, g: outer, outer: true }, 1024); blockMax(inner); blockMax(outer); const gs = [inner, outer], g = glowTable(), k = cool(), L = lakeLights(m, k, g, LEVEL + 0.3);
  const D = o.sun !== undefined ? dome(o.sun, o.sunAz ?? 0) : null, v = volume(-190, -190, LEVEL, 420, 420, 330, 3.0, 2, { alb: [0.93, 0.9, 0.86], amb: D ? D.amb : [2.2e-4, 2.2e-4, 2.2e-4], sunG: 0.6 }); await c.par(LAKE, 'gas', { v, spec, t: 40, k: o.smoke }, v.nz); await c.par(TRACE, 'lightSlab', { v, L }, slabs(v)); c.log(`ground, gas, ${L.length / 10} lights`);
  const W = Math.round(1600 * c.scale) * c.ss, H = Math.round(900 * c.scale) * c.ss, F = frame(W, H, 900), eye = o.rim ? vantage(gs, o.eye[0]!, o.eye[1]!, o.eye[2]!) : o.eye, cam = look(eye, o.at, o.fov), A: LakeArgs = { key: name + W, spec, lake: m, cool: k, glow: g, gs, lights: L, vol: v, dome: D, night: 1, cam, F, level: LEVEL, t: 0, seed: 1 };
  await c.par(LAKE, 'strip', A, H, 8); c.log('light'); putStars(SL.make(A), F, stars()); const I = reduce(F, c.ss); save(`${c.out}/${name}`, I, o.mid, { linear: true }); c.log(`exposed for ${o.mid} cd/m2; median ${level(I, 0.5).toPrecision(3)}, 99th ${level(I, 0.99).toPrecision(3)}`);
}
export const VIEWS: Record<string, Draw> = {
  'lake-night': (c, n) => lake(c, n, { eye: [170, 215, 3], rim: true, at: [4, 0, -118], fov: 54, mid: 5, smoke: 0.011 }),
  'lake-dusk': (c, n) => lake(c, n, { eye: [170, 215, 3], rim: true, at: [10, 30, -88], fov: 68, sun: -5.5, sunAz: 0.5, mid: 14, smoke: 0.009 }),
  'lake-close': (c, n) => lake(c, n, { eye: [-20, -52, LEVEL + 9], at: [5, 20, LEVEL - 2], fov: 50, mid: 30, smoke: 0.006 }),
};
