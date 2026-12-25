/** Where the eye stands on the way inward, and the one flight from a galaxy to an atom. Places in metres on the thing's sheet (thing.ts). */
import { aimAt, LADDERS, type Ladder, type ThingId } from './ladder';

type V3 = [number, number, number];
/** `rows`: the picture's right, its down and the way back, on the sheet's axes. */
export interface SheetPose { at: V3; rows: [V3, V3, V3] }
/** How far off a view is `field` wide: `half`, tangent of half the picture's width. */
export const wayOff = (field: number, half: number): number => field / 2 / half;
/** The eye that sees the old picture of this width: over the way's middle, turned and leant as that picture was. `off`: the middle moved aside, in widths. */
export function poseAt(l: Ladder, field: number, half: number, off: readonly [number, number] = [0, 0]): SheetPose {
  const a = aimAt(l, field), c = Math.cos(a.turn), s = Math.sin(a.turn), n = Math.sin(a.lean), k = Math.cos(a.lean), far = wayOff(field, half);
  // Leant: the eye stands below the upright, and looks at a place as far under the sheet as the old eye did (8 of 130 nm).
  const deep = a.lean ? 8 / 130 * field * Math.min(1, a.lean / 0.27) : 0, right: V3 = [c, s, 0], back: V3 = [s * n, -c * n, k], down: V3 = [s * k, -c * k, -n];
  return { at: [a.x + off[0] * field + back[0] * far, a.y + off[1] * field + back[1] * far, back[2] * far - deep], rows: [right, down, back] };
}
/** Seconds of flight for each power of ten of distance. */
const DECADE_S = 1.1;
/** From any pose to a view of the thing: the distance shrinks by equal ratios, the direction goes over to the sheet's front, and the way's middle is always in the middle. */
export function wayIn(from: SheetPose, id: ThingId, to: number, half: number): { seconds: number; at(u: number): SheetPose } {
  const l = LADDERS[id], far = Math.hypot(...from.at), near = wayOff(to, half), dir = from.at.map(x => x / far) as V3, steps = Math.log10(far / near), ease = (t: number) => { const x = Math.min(1, Math.max(0, t)); return x * x * x * (10 - 15 * x + 6 * x * x); };
  return { seconds: Math.max(4, DECADE_S * steps), at(u) {
    if (u <= 0) return from;
    // Slow at both ends only (clip.py, frames).
    const s = Math.min(1, u) ** 2 * (3 - 2 * Math.min(1, u)) * 0.25 + Math.min(1, u) * 0.75, d = far * (near / far) ** s, end = poseAt(l, 2 * d * half, half), w = ease((s * steps) / Math.max(1, steps - Math.log10(1 / near) - 1)), aim = aimAt(l, 2 * d * half);
    if (w >= 1) return end;
    const mix = [0, 1, 2].map(i => dir[i]! * (1 - w) + end.rows[2][i]! * w), m = Math.hypot(...mix), back = mix.map(x => x / m) as V3;
    const lean = [0, 1, 2].map(i => from.rows[1][i]! * (1 - w) + end.rows[1][i]! * w) as V3, along = lean[0] * back[0] + lean[1] * back[1] + lean[2] * back[2], q = lean.map((x, i) => x - along * back[i]!), n = Math.hypot(...q), down = q.map(x => x / n) as V3;
    // At first the eye still looks where it looked.
    const right: V3 = [down[1] * back[2] - down[2] * back[1], down[2] * back[0] - down[0] * back[2], down[0] * back[1] - down[1] * back[0]];
    return { at: [aim.x + back[0] * d, aim.y + back[1] * d, back[2] * d], rows: [right, down, back] };
  } };
}
