/**
 * Single cells seen from among them: sparks. The laws of the crowd (old/rules.ts) leave about one cell in a thousand cubic metres mid-way, so the nearest hang some metres off and thousands stand within a few hundred. Each turns about an
 * axis of its own and flashes when one of its faces comes round; they drift slowly and are thicker along trails that lie with the stream. The eye goes along with the crowd: past an eye at rest cells fly at some 1000 km/s and nobody
 * would see one. How bright a flash is beside the glow of all the rest is ours: by its light alone a cell ten metres off is some hundred times fainter than that glow.
 * Eight boxes round the eye, one in another, hold the same number each; a cell fades in and out inside its box, so none appears at once, and a box repeats beyond its sides. Everything comes round after an hour of the clock.
 */
import { Table } from '../engine/table';
import { phase, rate, type Moment } from '../universe/clock';
import type { V3 } from './arc';

/** Boxes, cells in each, side of the first (m) and of the next over it; metres after which the trails repeat. */
export const BOXES = { many: 8, each: 14000, side: 7, grow: 1.62, trails: 4096 } as const;
/** Light of a spark over the glow, how it falls with distance, opening of the lens and where it is sharp (m), the most a spark shines. */
export const SPARK = { light: 150, fall: 1.32, open: .052, focus: 16, most: 40 } as const;
export const SparkRows = new Table('SPARK', { right: ['x', 'y', 'z', 'focal'], up: ['x', 'y', 'z', 'wide'], ahead: ['x', 'y', 'z', 'high'], flow: ['x', 'y', 'z', 'hour'], eye: ['x', 'y', 'z', 'inside'], look: ['light', 'fall', 'open', 'focus'], count: ['many', 'each', 'most', 'still'], boxes: 8 } as const);
const HOUR = rate(3600), wrapped = (x: number, side: number) => x - Math.floor(x / side) * side;
/**
 * `eyeM`: the eye, m, on axes that do not turn; `flow`: which way the stream goes there; `inside`: how far in the crowd the eye is, 0 to 1; `step`: seconds of the clock since the picture before: where many flashes fall into one picture
 * each cell shows its mean, as on a long exposure.
 */
export function sparkRows(eyeM: V3, rows: readonly [V3, V3, V3], focal: number, width: number, height: number, flow: V3, inside: number, now: Moment, step = 0): Float32Array<ArrayBuffer> {
  const xyz = (v: V3) => ({ x: v[0], y: v[1], z: v[2] }), boxes = new Float32Array(32); for (let k = 0; k < BOXES.many; k++) { const side = BOXES.side * BOXES.grow ** k; boxes.set([...eyeM.map(x => wrapped(x, side)), side], 4 * k); }
  return SparkRows.write({ right: { ...xyz(rows[0]), focal }, up: { ...xyz(rows[1]), wide: width }, ahead: { ...xyz(rows[2]), high: height }, flow: { ...xyz(flow), hour: phase(now, HOUR) }, eye: { ...xyz(eyeM.map(x => wrapped(x, BOXES.trails)) as V3), inside }, look: { light: SPARK.light, fall: SPARK.fall, open: SPARK.open, focus: SPARK.focus },
    count: { many: BOXES.many, each: BOXES.each, most: SPARK.most, still: 1 - Math.min(1, Math.max(0, (Math.abs(step) - .2) / 1.8)) }, boxes });
}
/** How far in the crowd the eye is: `near`, radii to the middle of the stream, at a share `f` of the way, where the stream is so wide. */
export const insideAt = (near: number, f: number): number => { const wide = .05 + 2.6 * (4 * f * (1 - f)) ** .85; return Math.exp(-((near / wide) ** 2)); };
