// Pictures. VIEWS[name](options) gives a scene and a camera; run.ts draws it. Scenes live in scenes-*.ts and join this list.
import { Scene, UNIT, type V3 } from '../living-ground/kit.ts';
import { bulk, eyes } from '../life-core/anatomy.ts';
import { plate } from '../aliens-2/views.ts';
import { body, put } from './dress.ts';
export interface View { scene: Scene; view: Record<string, number | number[]>; develop?: Record<string, string | number>; /** Where the maker that knocks stands, for the sound view. */ knock?: V3 }
export type Opt = Record<string, string>;
export const VIEWS: Record<string, (o: Opt) => View> = {}, num = (o: Opt, k: string, d: number): number => o[k] === undefined ? d : +o[k]!;
const REST: Record<string, string> = { latch: 'lay', toll: 'set', umbrel: 'work', pend: 'work', thrum: 'work', weft: 'work' };
/** One maker on bare ground in a low side sun: n, pose, az, part=face. */
VIEWS.study = o => { const n = o.n ?? 'latch', sc = new Scene(), R = body(n, o.cell ? +o.cell : undefined), B = bulk(R.S), big = Math.max(...B.hi.map((v, k) => v - B.lo[k]!)), lift = ['pend', 'thrum', 'weft'].includes(n) ? 0.25 : 0, W = put(sc, n, { at: [0, 0, lift - (lift ? Math.min(0, B.lo[2]) : 0)], yaw: 0, pose: o.pose ?? REST[n]!, seed: 1, cell: o.cell ? +o.cell : undefined, hairs: num(o, 'hairs', 1) }); plate(sc, big); const az = num(o, 'az', -42) * Math.PI / 180, el = num(o, 'el', 7) * Math.PI / 180, E = eyes(R.P, W.limbs)[0], face = o.part === 'face' && E, mid: V3 = o.at ? o.at.split(',').map(Number) as V3 : face ? W.world(E.c) : [(B.lo[0] + B.hi[0]) / 2, 0, lift + (Math.max(0, B.lo[2]) + B.hi[2]) / 2], wide = num(o, 'wide', face ? E.r * 24 : 1.2 * Math.max(B.hi[0] - B.lo[0], B.hi[1] - B.lo[1], 1.55 * (B.hi[2] - B.lo[2]))), fov = 22, D = wide / 2 / Math.tan(fov * Math.PI / 360), eye: V3 = [mid[0] + D * Math.cos(az) * Math.cos(el), mid[1] + D * Math.sin(az) * Math.cos(el), Math.max(0.1, mid[2] + D * Math.sin(el))]; void UNIT; return { scene: sc, view: { size: [1600, 1000], eye, look: mid, fov, sun: [num(o, 'az', -42) + num(o, 'saz', 70), num(o, 'sel', 26)], haze: 0.05, cloud: 0.25, spp: 32 } }; };
/** left=N: the town was left N years before the picture; nothing has been repaired since. */
export const aged = <T extends { lots: { left: number }[]; year: number }>(t: T, o: Opt): T => { if (o.left) { const y = t.year; for (const l of t.lots) l.left = y; t.year = y + +o.left; } return t; };
