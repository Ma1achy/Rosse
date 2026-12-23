// From a view's words to a finished frame of light.
import { BODIES, lonlat } from '../planet-wind/wind.ts';
import { type V3, dot, hash4 } from '../planet-surfaces/core.ts';
import { type Sea, geoOut, geometry, measure, planSea } from './field.ts';
import { type Foam, STEPS, WINDOW, planFoam, rank } from './foam.ts';
import { parfor, shared } from './pool.ts';
import { type Block, type Frame, MESHN, camera, planMesh } from './render.ts';
import { CH, DH, HD, SN, VN, type SkyPlan, fillLight, finishDome, finishShade, planSky, waterRgb } from './sky.ts';
import { METHANE, WATER } from './spectrum.ts';
import type { ViewSpec } from './views.ts';
import { type Winds, planWinds } from './winds.ts';

export type LiquidName = 'water' | 'methane';
const M = (f: string) => new URL(f, import.meta.url).href, C0: V3 = [0.5, -0.6, 0.6244998];
export interface Scene { v: ViewSpec; sea: Sea; past: Sea; winds: Winds; foam: Foam; sky: SkyPlan; frame: Frame; foamT: number }
let volDone = false; let vbuf = shared(1);
export interface Size { k: number; ss: number; n?: number; /** 0 reference, 1 default, 2 cheap */ tier?: number; log?: boolean }
export async function prepare(v: ViewSpec, z: Size): Promise<Scene> {
  let T0 = performance.now(); const tick = (s: string) => { if (z.log) console.log('  ' + s.padEnd(8), ((performance.now() - T0) / 1000).toFixed(1), 's'); T0 = performance.now(); };
  const liquid = v.liquid === 'methane' ? METHANE : WATER, body = BODIES[v.body ?? 'earth']!, dir = v.wind * Math.PI / 180, W = Math.round((v.W ?? 1600) * z.k), H = Math.round((v.H ?? 900) * z.k);
  const gd = v.z / Math.tan(Math.max(-v.pitch, 5) * Math.PI / 180), aim: [number, number] = [gd * Math.cos(v.az * Math.PI / 180), gd * Math.sin(v.az * Math.PI / 180)];
  const winds = planWinds({ body, seed: v.seed, set: v.weather ? undefined : { U: v.U, dir }, film: v.film ?? 0, isles: v.isles }, v.lonlat ? lonlat(...v.lonlat) : C0, 5e5 + v.t, v.z > 5e4 ? [v.isles ? 9e4 : 1.7e5, 5e5, 2e6] : v.z > 400 ? [1500, 9000, 70000] : [500, 4000, 40000], v.isles || v.z > 5e4 ? 384 : 192, v.isles ? [[v.isles[0]!.x, v.isles[0]!.y], [v.isles[0]!.x, v.isles[0]!.y]] : v.z > 5e4 ? [aim, aim] : []); if (v.vortex) { const q = v.vortex, d = [0, 1, 2].map(i => winds.c[i]! + (winds.ax[i]! * q.x + winds.ay[i]! * q.y) / body.R) as V3, l = Math.sqrt(dot(d, d)); winds.src.vortices = [{ c: d.map(e => e / l) as V3, rm: q.rm, vm: q.vm, kind: 2, turn: Math.sign(d[2]!) || 1, front: 0 }]; winds.lv[0]!.cx = winds.lv[1]!.cx = q.x; winds.lv[0]!.cy = winds.lv[1]!.cy = q.y; }
  winds.src.pools = v.pools?.map(p => { const d = [0, 1, 2].map(i => winds.c[i]! + (winds.ax[i]! * p.x + winds.ay[i]! * p.y) / body.R) as V3, l = Math.sqrt(dot(d, d)); return { c: d.map(q => q / l) as V3, born: 5e5 + v.t - p.age, life: p.life, jump: p.jump, reach: p.reach }; });
  await parfor(M('winds.ts'), 'fillWinds', winds, winds.lv.length * winds.lv[0]!.n, 8); tick('wind');
  const st = { liquid, U: v.U, fetch: v.fetch ?? 5e5, duration: (v.hours ?? 48) * 3600, depth: v.depth ?? 1e9 }, sea = planSea(st, dir, v.seed, v.swells ?? [], { n: z.n ?? (z.tier ? 256 : 512), bands: z.tier === 2 ? 4 : 5 }), past = planSea(st, dir, v.seed, v.swells ?? [], { n: z.n ?? (z.tier ? 256 : 512), bands: z.tier === 2 ? 4 : 5 }); past.bands = past.bands.filter(b => b.swell >= 0 || 2 * Math.PI / b.k1 > 0.35);
  const sky = planSky({ air: v.body === 'titan' ? 'titan' : 'earth', R: body.R, sunEl: v.sunEl, sunAz: v.sunAz, layers: v.layers ?? [], haze: v.haze ?? 1, eyeZ: Math.max(v.z, 2) }); if (!volDone) { await parfor(M('sky.ts'), 'fillVol', sky.vol, VN, 4); volDone = true; } await parfor(M('sky.ts'), 'fillClear', sky, CH + HD, 2); fillLight(sky); sky.light[7] = 1; await parfor(M('sky.ts'), 'fillShade', sky, SN, 4); finishShade(sky); await parfor(M('sky.ts'), 'fillDome', sky, DH, 4); finishDome(sky); sky.light[7] = 0.2 + 0.8 * sky.light[6]!; tick('sky');
  const a = v.az * Math.PI / 180, foam = planFoam(hash4(v.seed, 1, 2, 3), dir, v.U, v.z > 400 ? [400, 1600, 6400] : [24, 120, 600, 3000], v.pitch < -60 ? [0, 0] : [Math.cos(a), Math.sin(a)], z.k < 0.6 || z.tier ? 256 : 512); if (v.z > 5e4) foam.lv.length = 0;
  const cam = camera(v.z, v.az, v.pitch, v.fov, W, H, z.ss), frame: Frame = { cam, sea, winds, foam, sky, g: shared(6 * W * H * z.ss * z.ss), rgb: shared(3 * W * H), skyimg: shared(3 * W * H), water: waterRgb(sky, v.C ?? 0.1, v.silt ?? 0), n: liquid.n, seed: v.seed, tier: z.tier ?? 0, t: v.t, beach: v.beach ? { ...v.beach, g: liquid.g, seed: v.seed } : undefined, isles: v.isles, deck: v.deck, ice: v.ice, mesh: v.mesh ?? v.z < 250, spray: v.U > 14 ? 0.0011 * (v.U / 30) ** 4.2 * (v.spray ?? 1) : 0 };
  await parfor(M('render.ts'), 'paintSky', frame, H, 4); tick('skyview'); return { v, sea, past, winds, foam, sky, frame, foamT: NaN };
}
/** The moment within `span` s when the eye's place lies lowest, so that waves stand over it. */
export async function trough(s: Scene, t: number, span = 14): Promise<number> { let best = 1e9, at = t; const big = { ...s.past, bands: s.past.bands.slice(0, 1).concat(s.past.bands.filter(b => b.swell >= 0)) }; for (let q = 0; q <= span; q++) { await parfor(M('field.ts'), 'fillBand', { sea: big, t: t + q }, big.bands.length, 1); if (!q) measure(big); geometry(big, s.winds, 0, 0, 3); if (geoOut.h < best) { best = geoOut.h; at = t + q; } } return at; }
/** Draws the scene at time t (s). Foam is carried on from the last call when that is near, else rebuilt from its window. */
export async function render(s: Scene, t: number, log = false): Promise<Frame> {
  let T0 = performance.now(); const tick = (q: string) => { if (log) console.log('  ' + q.padEnd(8), ((performance.now() - T0) / 1000).toFixed(1), 's'); T0 = performance.now(); };
  const fill = (sea: Sea, at: number) => parfor(M('field.ts'), 'fillBand', { sea, t: at }, sea.bands.length, 1), rows = s.foam.lv.reduce((a, l) => a + l.n, 0);
  await fill(s.sea, t); measure(s.sea); for (const b of s.past.bands) { const q = s.sea.bands.find(c => c.seed === b.seed)!; b.up = q.up; b.cross = q.cross; } tick('waves');
  { let q = 0; for (const b of s.past.bands) if (2 * Math.PI / b.k0 > 2) q += b.up + b.cross; s.foam.sg = Math.sqrt(q); }
  if (s.foam.on && rows) { const step = async (at: number, dt: number, first: boolean) => { await fill(s.past, at); await parfor(M('foam.ts'), 'stepFoam', { f: s.foam, s: s.past, w: s.winds, dt, first }, rows, 16); }; if (t > s.foamT && t - s.foamT < 1) await step(t, t - s.foamT, false); else for (let k = STEPS - 1; k >= 0; k--) await step(t - k * WINDOW / STEPS, WINDOW / STEPS, k === STEPS - 1); rank(s.foam); s.foamT = t; } tick('foam');
  const fr = s.frame; fr.t = t; if (s.v.ride) { let h = 0; for (let i = 0; i < 25; i++) { geometry(s.sea, s.winds, (i % 5 - 2) * 1.5, ((i / 5 | 0) - 2) * 1.5, 1); h += geoOut.h / 25; } fr.cam.z = s.v.z + h; }
  const strips = Math.ceil(fr.cam.W * fr.cam.ss / 64); if (!fr.mesh) await parfor(M('render.ts'), 'lay', fr, strips, 1);
  else { const bl = planMesh(fr), big = Math.max(...bl.map(b => b.rows.length * b.cnt)) * MESHN; if (vbuf.length < big) vbuf = shared(big); if (log) console.log('  mesh points', (bl.reduce((a, b) => a + b.rows.length * b.cnt, 0) / 1e6).toFixed(1), 'M'); for (const [i, p] of bl.entries()) { const b: Block = { ...p, V: vbuf, clear: i === 0 }; await parfor(M('render.ts'), 'meshRows', { fr, b }, b.rows.length, 4); await parfor(M('render.ts'), 'meshFill', { fr, b }, strips, 1); } await parfor(M('render.ts'), 'meshEnd', fr, fr.cam.H * fr.cam.ss, 16); } tick('mesh'); await parfor(M('render.ts'), 'shade', fr, fr.cam.H, 4); tick('shade'); return fr;
}
