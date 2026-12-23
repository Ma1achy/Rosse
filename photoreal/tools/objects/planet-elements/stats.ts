// Global numbers of a world, to set beside measured ones: node stats.ts moon [points]
import { type V3, Rand, dot } from '../planet-surfaces/core.ts';
import { C, CHANNELS } from '../planet-surfaces/height.ts';
import { Surface } from '../planet-surfaces/pages.ts';
import { type World } from '../planet-surfaces/worlds.ts';
import { EL, type Element } from './minerals.ts';
import { reflectance } from './optics.ts';
import { Skin } from './skin.ts';
import { GEO } from './worlds.ts';

export interface Point { u: V3; el: Float64Array; alb: Float64Array; h: number; ch: Float64Array; age: number }
export const BANDS = [0.415, 0.75, 0.95, 0.55];
/** Random points over the body, equal area, on maps with this texel (default: coarse global pages). */
export function survey(w: World, n: number, texel = w.R / 200, deep = false, um = BANDS): Point[] {
  const s = new Surface(w, 4000), k = new Skin(w, um), r = new Rand(4242), out: Point[] = [];
  for (let i = 0; i < n; i++) { const u = r.dir(), p: V3 = [u[0] * w.R, u[1] * w.R, u[2] * w.R], ch = new Float64Array(CHANNELS); s.channels(p, texel, ch); k.at({ p, u, alt: 0, tan: 0, ch, fp: texel, mot: 0 }, deep); const el = new Float64Array(EL.length), alb = new Float64Array(um.length); k.elements(el); k.colour(alb); out.push({ u, el, alb, h: s.height(p, texel), ch, age: k.age }); } return out;
}
export const wt = (p: Point, e: Element, f = 100) => p.el[EL.indexOf(e)]! * f;
const mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / (a.length || 1), sd = (a: number[]) => { const m = mean(a); return Math.sqrt(mean(a.map(x => (x - m) ** 2))); };
export { mean, sd };
if (process.argv[1]?.endsWith('stats.ts')) for (const k of process.argv[2]!.split(',')) {
  const w = GEO[k]!, P = survey(w, +(process.argv[3] ?? 3000)); console.log('==', k, 'lava share', mean(P.map(p => p.ch[C.a]!)).toFixed(3), 'near side', mean(P.filter(p => dot(p.u, w.axis) > 0).map(p => p.ch[C.a]!)).toFixed(3), 'far', mean(P.filter(p => dot(p.u, w.axis) <= 0).map(p => p.ch[C.a]!)).toFixed(3), 'lower crust', mean(P.map(p => p.ch[C.lower]!)).toFixed(3), 'mantle', mean(P.map(p => p.ch[C.deep]!)).toFixed(3), 'mean 0.55', mean(P.map(p => p.alb[3]!)).toFixed(3));
  console.log(['O', 'Si', 'Fe', 'Mg', 'Al', 'Ca', 'Ti', 'Na', 'S', 'C'].map(e => `${e} ${mean(P.map(p => wt(p, e as Element))).toFixed(1)}±${sd(P.map(p => wt(p, e as Element))).toFixed(1)}`).join('  '), ' Th', mean(P.map(p => wt(p, 'Th', 1e6))).toFixed(2), 'K', mean(P.map(p => wt(p, 'K', 1e6))).toFixed(0));
}
void reflectance;
