// From a view's words to a finished frame of light.
import { BODIES } from '../planet-wind/wind.ts';
import { type V3, dot, hash4 } from '../planet-surfaces/core.ts';
import { type Sea, geoOut, geometry, measure, planSea } from './field.ts';
import { type Foam, STEPS, WINDOW, planFoam, rank } from './foam.ts';
import { parfor, shared } from './pool.ts';
import { type Frame, camera } from './render.ts';
import { CH, DH, HD, SN, type SkyPlan, fillLight, finishDome, planSky, waterRgb } from './sky.ts';
import { METHANE, WATER } from './spectrum.ts';
import type { ViewSpec } from './views.ts';
import { type Winds, planWinds } from './winds.ts';

export type LiquidName = 'water' | 'methane';
const M = (f: string) => new URL(f, import.meta.url).href, C0: V3 = [0.5, -0.6, 0.6244998];
export interface Scene { v: ViewSpec; sea: Sea; past: Sea; winds: Winds; foam: Foam; sky: SkyPlan; frame: Frame; foamT: number }
export interface Size { k: number; ss: number; n?: number; log?: boolean }
export async function prepare(v: ViewSpec, z: Size): Promise<Scene> {
  let T0 = performance.now(); const tick = (s: string) => { if (z.log) console.log('  ' + s.padEnd(8), ((performance.now() - T0) / 1000).toFixed(1), 's'); T0 = performance.now(); };
  const liquid = v.liquid === 'methane' ? METHANE : WATER, body = BODIES[v.body ?? 'earth']!, dir = v.wind * Math.PI / 180, W = Math.round((v.W ?? 1600) * z.k), H = Math.round((v.H ?? 900) * z.k);
  const winds = planWinds({ body, seed: v.seed, set: { U: v.U, dir }, film: v.film ?? 0 }, C0, 5e5 + v.t, v.z > 400 ? [1500, 9000, 70000] : [500, 4000, 40000], 192); winds.src.pools = v.pools?.map(p => { const d = [0, 1, 2].map(i => winds.c[i]! + (winds.ax[i]! * p.x + winds.ay[i]! * p.y) / body.R) as V3, l = Math.sqrt(dot(d, d)); return { c: d.map(q => q / l) as V3, born: 5e5 + v.t - p.age, life: p.life, jump: p.jump, reach: p.reach }; });
  await parfor(M('winds.ts'), 'fillWinds', winds, winds.lv.length * 192, 8); tick('wind');
  const st = { liquid, U: v.U, fetch: v.fetch ?? 5e5, duration: (v.hours ?? 48) * 3600, depth: v.depth ?? 1e9 }, sea = planSea(st, dir, v.seed, v.swells ?? [], { n: z.n ?? 512 }), past = planSea(st, dir, v.seed, v.swells ?? [], { n: z.n ?? 512 }); past.bands = past.bands.filter(b => b.swell >= 0 || 2 * Math.PI / b.k1 > 0.35);
  const sky = planSky({ air: v.body === 'titan' ? 'titan' : 'earth', R: body.R, sunEl: v.sunEl, sunAz: v.sunAz, layers: v.layers ?? [], haze: v.haze ?? 1, eyeZ: Math.max(v.z, 2) }); await parfor(M('sky.ts'), 'fillClear', sky, CH + HD, 2); fillLight(sky); sky.light[7] = 1; await parfor(M('sky.ts'), 'fillDome', sky, DH + SN, 4); finishDome(sky); sky.light[7] = 0.2 + 0.8 * sky.light[6]!; tick('sky');
  const a = v.az * Math.PI / 180, foam = planFoam(hash4(v.seed, 1, 2, 3), dir, v.U, v.z > 400 ? [400, 1600, 6400] : [24, 120, 600, 3000], v.pitch < -60 ? [0, 0] : [Math.cos(a), Math.sin(a)]);
  const cam = camera(v.z, v.az, v.pitch, v.fov, W, H, z.ss), frame: Frame = { cam, sea, winds, foam, sky, g: shared(6 * W * H * z.ss * z.ss), rgb: shared(3 * W * H), skyimg: shared(3 * W * H), water: waterRgb(sky, v.C ?? 0.1, v.silt ?? 0), n: liquid.n, seed: v.seed, mesh: v.mesh ?? v.z < 250 };
  await parfor(M('render.ts'), 'paintSky', frame, H, 4); tick('skyview'); return { v, sea, past, winds, foam, sky, frame, foamT: NaN };
}
/** Draws the scene at time t (s). Foam is carried on from the last call when that is near, else rebuilt from its window. */
export async function render(s: Scene, t: number, log = false): Promise<Frame> {
  let T0 = performance.now(); const tick = (q: string) => { if (log) console.log('  ' + q.padEnd(8), ((performance.now() - T0) / 1000).toFixed(1), 's'); T0 = performance.now(); };
  const fill = (sea: Sea, at: number) => parfor(M('field.ts'), 'fillBand', { sea, t: at }, sea.bands.length, 1), rows = s.foam.lv.reduce((a, l) => a + l.n, 0);
  await fill(s.sea, t); measure(s.sea); for (const b of s.past.bands) { const q = s.sea.bands.find(c => c.seed === b.seed)!; b.up = q.up; b.cross = q.cross; } tick('waves');
  if (s.foam.on) { const step = async (at: number, dt: number, first: boolean) => { await fill(s.past, at); await parfor(M('foam.ts'), 'stepFoam', { f: s.foam, s: s.past, w: s.winds, dt, first }, rows, 16); }; if (t > s.foamT && t - s.foamT < 1) await step(t, t - s.foamT, false); else for (let k = STEPS - 1; k >= 0; k--) await step(t - k * WINDOW / STEPS, WINDOW / STEPS, k === STEPS - 1); rank(s.foam); s.foamT = t; } tick('foam');
  const fr = s.frame; if (s.v.ride) { let h = 0; for (let i = 0; i < 25; i++) { geometry(s.sea, s.winds, (i % 5 - 2) * 1.5, ((i / 5 | 0) - 2) * 1.5, 1); h += geoOut.h / 25; } fr.cam.z = s.v.z + h; }
  await parfor(M('render.ts'), 'lay', fr, Math.ceil(fr.cam.W * fr.cam.ss / 64), 1); tick('mesh'); await parfor(M('render.ts'), 'shade', fr, fr.cam.H, 4); tick('shade'); return fr;
}
