// What buildings answer to settlements: the outline on the ground, doors, height, signs of life, ground to be levelled, fallen stone, and the least margin of the structural check.
import { Scene } from '../living-ground/kit.ts';
import { Hands } from './solid.ts';
import { type Kind, houseOf, raise } from './kinds.ts';
import { heightOf } from './house.ts';
import { fate } from './age.ts';
import { least, stand } from './stand.ts';
import type { Climate, P2, Plot, Standing } from './plot.ts';
/** A dwelling for a plot, in the plot's own frame. */
export function build(p: Plot): { K: Kind; standing: Standing } { const K = houseOf('house', p, Math.min(1, p.climate.rain)); const x0 = Math.min(...p.outline.map(q => q[0])), y0 = Math.min(...p.outline.map(q => q[1])), w = Math.max(...p.outline.map(q => q[0])) - x0, at: P2 = p.party.length ? [x0, y0] : [x0 + Math.max(0, (w - K.w) / 2), y0 + 1.5]; for (const W of K.wings) W.at = [W.at[0] + at[0], W.at[1] + at[1]]; for (const d of K.doors) d.at = [d.at[0] + at[0], d.at[1] + at[1]]; return { K, standing: standing(K, p.climate, p.ground, p.neglect, p.robbed) }; }
export function standing(K: Kind, c: Climate, ground: (x: number, y: number) => number = () => 0, neglect = 0, robbed = 0.3): Standing {
  const f = neglect > 0 ? fate(neglect, { ...K.main, wet: K.wet ?? 0.6, robbed, seed: K.seed }) : undefined, foot: P2[][] = K.wings.map(W => { const a = W.turn ?? 0, c = Math.cos(a), s = Math.sin(a); return ([[0, 0], [W.w, 0], [W.w, W.d], [0, W.d]] as P2[]).map(([x, y]) => [W.at[0] + c * x - s * y, W.at[1] + s * x + c * y] as P2); }); for (const D of K.drums) foot.push(Array.from({ length: 16 }, (_, i) => [D.c[0] + (D.r + D.spread) * Math.cos(i * Math.PI / 8), D.c[1] + (D.r + D.spread) * Math.sin(i * Math.PI / 8)] as P2)); if (!foot.length) foot.push([[0, 0], [K.w, 0], [K.w, K.d], [0, K.d]]);
  let debris = 0, high = 0; for (const W of K.wings) { const top = heightOf(W), n = 24; for (let i = 0; i < n; i++) for (const s of [0, 1]) { const x = W.at[0] + W.w * i / n, y = W.at[1] + s * W.d, h = f ? Math.min(top, f.head(x, y, top, W.wall.t, 0)) : top; high = Math.max(high, h + W.base); debris += (top - h) * W.wall.t * (W.w + W.d) / n * (1 - (f?.robbed ?? 0)); } }
  const H = new Hands(new Scene(), K.seed, () => 6), smoke = f && f.cover > 0.2 ? [] : raise(H, K, { ground }).smoke, checks = stand(K, c); const zs = foot.flat().map(p => ground(p[0], p[1])), z = zs.reduce((a, b) => a + b, 0) / zs.length;
  return { footprint: foot, doors: K.doors.map(d => ({ at: [d.at[0], d.at[1], z] as [number, number, number], faces: d.faces })), height: f && K.wings.length && f.timber > 0.5 ? high : K.h, signs: smoke.map(at => ({ kind: 'smoke' as const, at })), level: foot.map(outline => ({ outline, z, slope: 0.6 })), debris, margin: checks.length ? least(checks).margin : Infinity }; }
