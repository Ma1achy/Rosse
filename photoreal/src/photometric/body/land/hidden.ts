/**
 * Ground that nearer ground hides from an eye: the pages that are here say how high it surely stands in every direction, up to every
 * distance. Told for one eye and place; what it calls hidden is hidden, but not all that is hidden is told.
 */
import type { V3 } from '../light';
import { cross, dot, unit } from './noise';

/** Directions round the eye, and distances: two to each doubling, from a millionth of a millionth of the radius on. */
const WAYS = 1024, RINGS = 82, NEAREST = 1e-12;
/** Part of a page's reach that it surely covers to either side of its middle: at a cube's corner a page is 1.7 times as long as wide. */
const COVERS = 0.4;
/** Rise a page must stay under what hides it, so that it is here before it comes into sight. */
const SPARE = 0.002;
const ring = (angle: number) => Math.min(RINGS - 1, Math.max(0, Math.floor(2 * Math.log2(angle / NEAREST))));

export class Skyline {
  /** Highest rise (tangent over the level) at which ground surely stands, by direction, up to each ring. */
  private readonly rise = new Float64Array(WAYS * RINGS).fill(-Infinity);
  private readonly n: V3; private readonly east: V3; private readonly north: V3; private readonly far: number;
  constructor(eye: V3, private readonly radius: number) {
    this.n = unit(eye); this.far = Math.hypot(...eye);
    this.east = unit(cross(Math.abs(this.n[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0], this.n)); this.north = cross(this.n, this.east);
  }
  /** Tangent of the height over the level at which a place `angle` round the ball and `h` over it is seen. */
  private seen(angle: number, h: number): number {
    const r = this.radius + h, s = Math.sin(angle / 2);
    return (r - this.far - 2 * r * s * s) / (r * Math.sin(angle));
  }
  private place(mid: V3): { angle: number; way: number } {
    const d = [mid[0] - this.n[0], mid[1] - this.n[1], mid[2] - this.n[2]] as V3;
    return { angle: 2 * Math.asin(Math.min(1, Math.hypot(...d) / 2)), way: Math.atan2(dot(d, this.north), dot(d, this.east)) };
  }
  /** Ground no lower than `low` (km over the ball) all over a page. */
  add(mid: V3, reach: number, low: number): void {
    const { angle, way } = this.place(mid), wide = COVERS * reach / this.radius;
    // Under the eye it hides nothing; past a quarter of the ball nothing is seen.
    if (angle < 1.5 * wide || angle > 1) return;
    const side = Math.atan(wide / Math.sin(angle)), from = Math.ceil((way - side) / (2 * Math.PI) * WAYS), to = Math.floor((way + side) / (2 * Math.PI) * WAYS), t = this.seen(angle, low), o = ring(angle) * WAYS;
    // Whole directions only.
    for (let k = from; k < to; k++) { const q = o + (k % WAYS + WAYS) % WAYS; if (t > this.rise[q]!) this.rise[q] = t; }
  }
  /** After all are added: what hides nearer hides farther too. */
  close(): this {
    for (let q = WAYS; q < this.rise.length; q++) if (this.rise[q - WAYS]! > this.rise[q]!) this.rise[q] = this.rise[q - WAYS]!;
    return this;
  }
  /** Whether nearer ground hides all of a page whose ground is nowhere higher than `high`. */
  hides(mid: V3, reach: number, high: number): boolean {
    const { angle, way } = this.place(mid), wide = reach / this.radius, near = angle - wide, r = ring(near) - 1;
    if (near <= 0 || angle + wide > 1.5 || r < 0) return false;
    const t = Math.max(this.seen(near, high), this.seen(angle + wide, high)) + SPARE, side = Math.asin(Math.min(1, Math.sin(Math.min(wide, 1)) / Math.sin(angle)));
    const from = Math.floor((way - side) / (2 * Math.PI) * WAYS), to = Math.floor((way + side) / (2 * Math.PI) * WAYS);
    for (let k = from; k <= to; k++) if (this.rise[r * WAYS + (k % WAYS + WAYS) % WAYS]! < t) return false;
    return true;
  }
}
