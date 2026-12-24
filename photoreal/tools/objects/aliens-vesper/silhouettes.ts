// FIRST | NOW: black shapes of the ten beside the first ideas, from the side, the front and above, each with a person at the same scale. node silhouettes.ts OUT.pgm [only=a,b] [px=170] [poses=stand,alarm]
import { type Look, type Plan, cloths, grow, limbs, look, soup } from '../life-core/anatomy.ts';
import { strike } from '../life-core/stance.ts';
import type { V3 } from '../living-ground/kit.ts';
import { IDEAS, PERSON } from '../aliens-2/ideas.ts';
import { POSES } from './poses.ts';
import { TEN } from './ten.ts';
const opt = Object.fromEntries(process.argv.slice(3).map(a => a.split('=') as [string, string])), only = opt.only?.split(','), px = +(opt.px ?? 170), old = (n: string): Plan => IDEAS.find(i => i.world === 'vesper' && i.name.replace(' ', '') === n)!.plan;
/** How a creature that lives on a wall is turned to stand against it: its back to us, or seen edge on. */
const WALL = new Set(['fanhand']);
export function shape(p: Plan, name: string, pose?: string): { tri: Float32Array; lo: V3; hi: V3 } {
  const L0 = limbs(p), L = pose ? strike(p, L0, POSES[name]?.[pose] ?? {}) : L0, lo: V3 = [9e9, 9e9, 9e9], hi: V3 = [-9e9, -9e9, -9e9], box = (q: ArrayLike<number>, o = 0, r = 0) => { for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k]!, q[o + k]! - r); hi[k] = Math.max(hi[k]!, q[o + k]! + r); } }; for (const l of L) for (const s of l.st) box(s.p, 0, s.w);
  const S = grow(p, { cell: Math.max(...hi.map((v, k) => v - lo[k]!)) / px, limbs: L }), t = soup(S, cloths(p, L)); if (pose && WALL.has(name)) for (let i = 0; i < t.length; i += 3) { const [x, y, z] = [t[i]!, t[i + 1]!, t[i + 2]!]; t[i] = z; t[i + 1] = -y; t[i + 2] = x + 1.4; } lo.fill(9e9); hi.fill(-9e9); for (let i = 0; i < t.length; i += 3) box(t, i); return { tri: t, lo, hi }; }
if (import.meta.main ?? process.argv[1]!.endsWith('silhouettes.ts')) {
  const list = Object.keys(TEN).filter(n => !only || only.includes(n)), CW = 1010, CH = 400, V: Look[] = [], man = shape(PERSON, 'person');
  list.forEach((n, q) => [shape(old(n), n), shape(TEN[n]!, n, 'stand')].forEach((s, c) => { const x0 = c * CW, y0 = q * CH + 44, box = 320, pad = 1.10, z0 = Math.min(0, s.lo[2]), z1 = Math.max(s.hi[2], 1.85), manW = 0.9, spanX = s.hi[0] - s.lo[0] + manW * 1.3, spanY = s.hi[1] - s.lo[1], S2 = Math.max(spanX, spanY + manW * 1.3, z1 - z0) * pad, mid: V3 = [(s.lo[0] + s.hi[0]) / 2, (s.lo[1] + s.hi[1]) / 2, (z0 + z1) / 2];
    const at = (dx: number, dy: number): Float32Array => { const t = man.tri.slice(); for (let i = 0; i < t.length; i += 3) { t[i]! += dx; t[i + 1]! += dy; } return t; }, join = (a: Float32Array, b: Float32Array) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; }, m1 = join(s.tri, at(s.lo[0] - manW * 0.8, mid[1])), m2 = join(s.tri, at(0, s.lo[1] - manW * 0.8));
    V.push({ tri: m1, right: [1, 0, 0], up: [0, 0, 1], mid: [mid[0] - manW * 0.6, 0, mid[2]], across: S2, box: [x0 + 10, y0, box, box] }, { tri: m2, right: [0, 1, 0], up: [0, 0, 1], mid: [0, mid[1] - manW * 0.6, mid[2]], across: S2, box: [x0 + 340, y0, box, box] }, { tri: m1, right: [1, 0, 0], up: [0, 1, 0], mid: [mid[0] - manW * 0.6, mid[1], 0], across: S2, box: [x0 + 675, y0, box, box] }); }));
  look(process.argv[2]!, 2 * CW, list.length * CH, false, V); console.log(JSON.stringify(list)); }
