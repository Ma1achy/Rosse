import { KNOTS } from './interface';
import { COMES_IN, LEAST_DEPTH } from './found';
import { unresolved } from './sky';

const R = [0.6166];
const step = (m: number, by: number) => Math.round(m / by) * by;
/** `known`: magnitude to which the view was listed before the question under way; `found`: light the question has brought since, nMgy in r, over `area` square arcseconds. */
export interface Progress { known: number; goal: number; found: number; area: number }

/** The even light of galaxies that are not drawn one by one: those too faint for the picture, and those still being looked for. */
export class Unfound {
  private readonly means = new Map<number, { mean: Float32Array; r: number }>();
  private asking = false; private from = LEAST_DEPTH; private to = LEAST_DEPTH;
  /** Light still to come, nMgy a square arcsecond in r. */
  private owed: number | null = null;
  trouble = '';
  /** `mean`: light by knot and band of all galaxies fainter than a magnitude (catalogue.ts). */
  constructor(private readonly mean: (magnitude: number) => Promise<Float32Array>, private readonly changed: () => void) {}

  private has(m: number) {
    const got = this.means.get(m);
    if (!got && !this.asking) {
      this.asking = true;
      this.mean(m).catch((e: unknown) => { this.trouble = `The light of the faint galaxies was not summed: ${e instanceof Error ? e.message : String(e)}`; return new Float32Array(8 * KNOTS.length); })
        .then(mean => { this.means.set(m, { mean, r: unresolved(mean, KNOTS, R)[0]! }); this.asking = false; this.changed(); });
    }
    return got;
  }
  follow(p: Progress, dt: number): void {
    const to = step(p.goal, 0.25), from = step(Math.min(p.goal, Math.max(LEAST_DEPTH, p.known)), 0.5), b = this.has(to), a = b && this.has(from);
    if (!a || !b) return;
    this.from = from; this.to = to;
    const target = p.known >= p.goal ? 0 : Math.max(0, a.r - b.r - (p.area > 0 ? p.found / p.area : 0)), was = this.owed;
    this.owed = was === null ? target : was + (target - was) * Math.min(1, 1000 * dt / COMES_IN);
    if (was === null || Math.abs(this.owed - was) > 1e-3 * a.r) this.changed();
  }
  /** Light a square arcsecond at these wavelengths, nMgy, and a name that changes with it. */
  light(waves: readonly number[]): { rgb: number[]; key: string } {
    const a = this.means.get(this.from), b = this.means.get(this.to), owed = this.owed ?? 0;
    if (!a || !b) return { rgb: waves.map(() => 0), key: '' };
    const rest = unresolved(b.mean, KNOTS, waves), gap = a.r - b.r, all = gap > 0 && owed > 0 ? unresolved(a.mean, KNOTS, waves) : rest;
    return { rgb: rest.map((x, c) => x + (gap > 0 ? owed / gap : 0) * Math.max(0, all[c]! - x)), key: [this.from, this.to, owed.toPrecision(3)].join('/') };
  }
}
