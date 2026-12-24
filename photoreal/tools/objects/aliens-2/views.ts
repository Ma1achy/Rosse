// Pictures of the six. `VIEWS[name](options)` gives a scene and a camera; run.ts draws it.
import { Mesh, Scene, UNIT, type V3 } from '../living-ground/kit.ts';
import { type Limb, bulk, eyes, limbs } from '../life-core/anatomy.ts';
import { type Rest, type Wear, rest, wear } from '../life-core/cover.ts';
import { type Stance, strike } from '../life-core/stance.ts';
import { COATS } from './coats.ts';
import { SIX } from './six.ts';
import { POSES } from './poses.ts';
export interface View { scene: Scene; view: Record<string, number | number[]>; develop?: Record<string, string | number> }
export type Opt = Record<string, string>;
export const VIEWS: Record<string, (o: Opt) => View | Promise<View>> = {}, num = (o: Opt, k: string, d: number) => o[k] === undefined ? d : +o[k]!;
const kept = new Map<string, Rest>(); export const body = (n: string, cell?: number): Rest => { const k = `${n}/${cell ?? ''}`; let r = kept.get(k); if (!r) kept.set(k, r = rest(SIX[n]!, cell)); return r; };
export const posed = (R: Rest, s?: Stance): Limb[] => strike(R.P, limbs(R.P), s);
export function plate(sc: Scene, size: number, tone: V3 = [0.17, 0.155, 0.135]): void { const m = sc.material('plate', () => ({ kind: 2, refl: tone, rough: 0.95, f0: 0.02, bump: 0.004 })), M = new Mesh(), n = 40, w = size * 60; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) M.vert([(i / n - 0.5) * w, (j / n - 0.5) * w, 0], [0, 0, 1], i, j); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; M.tri(a, a + 1, a + n + 2, m); M.tri(a, a + n + 2, a + n + 1, m); } sc.put(sc.single(M), UNIT); }
/** One creature on bare ground in a low side sun. part: whole, face, or at=x,y,z with wide=m. */
VIEWS.study = o => { const n = o.n ?? 'threestep', R = body(n, o.cell ? +o.cell : undefined), sc = new Scene(), L = posed(R, POSES[n]?.[o.pose ?? 'stand']), W = wear(sc, R, COATS[n]!, L, { grey: !!o.grey, wet: num(o, 'wet', 0), dust: num(o, 'dust', 0), hairs: num(o, 'hairs', 1), glow: n === 'twain' ? [0.020, 0.085, 0.080] : undefined } satisfies Wear), B = bulk(R.S), big = Math.max(...B.hi.map((v, k) => v - B.lo[k]!)); sc.put(W.obj, UNIT); plate(sc, big, n === 'moorling' ? [0.15, 0.14, 0.13] : undefined); console.log(n, 'triangles', W.tri, 'hairs', W.hairs);
  const E = eyes(R.P, L)[0], az = num(o, 'az', -48) * Math.PI / 180, el = num(o, 'el', 8) * Math.PI / 180, face = o.part === 'face' && E, mid: V3 = o.at ? o.at.split(',').map(Number) as V3 : face ? E.c : [(B.lo[0] + B.hi[0]) / 2, 0, (Math.max(0, B.lo[2]) + B.hi[2]) / 2 - 0.02 * big], wide = num(o, 'wide', face ? E.r * num(o, 'zoom', 20) : 1.12 * Math.max(Math.hypot(B.hi[0] - B.lo[0], 0.4 * (B.hi[1] - B.lo[1])), 1.6 * (B.hi[2] - Math.max(0, B.lo[2])))), fov = num(o, 'fov', 22), D = wide / 2 / Math.tan(fov * Math.PI / 360), eye: V3 = [mid[0] + D * Math.cos(az) * Math.cos(el), mid[1] + D * Math.sin(az) * Math.cos(el), Math.max(0.05, mid[2] + D * Math.sin(el))];
  return { scene: sc, view: { size: [1600, 1000], eye, look: mid, fov, sun: [num(o, 'az', -48) + num(o, 'saz', 75), num(o, 'sel', 24)], haze: 0.05, cloud: 0.25, spp: 32 } }; };
