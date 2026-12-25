/** Life on a star as a scene holds it: which star, which world it quarries, how far along it is. The laws are the first pass's (old/rules.ts). What the page needs is here; the strands are made in a worker (jobs.ts). */
import type { BodyScene } from '../photometric/body/scene';
import type { JobSource } from '../engine/jobs';
import type { Moment } from '../universe/clock';
import { AU } from './old/cell';
import { course, infection, type Infection, type Stage } from './old/rules';
import { SOL } from './old/stars';
import type { ArcAsk, StarField } from './arc';
import kept from './kept-star.json';

export interface StarLife {
  /** Ids of the spheres. */ star: string; world: string; /** share of the star's light held back */ cover: number; arc: Infection['arc'];
  /** Of the strands. */ seed: number; strands: number; yearDays: number; /** The field they leave by: the first pass's own star, or a field given. */ field: 'kept' | StarField;
  /** The moment for which the seed's lumps hold. */ from: Moment;
}
/** The record of a star like the Sun at the year its cover first passes `cover` in this stage (record.ts of the first pass). */
export function solAt(stage: Stage, cover: number, seed = 77): Infection & { year: number } {
  const c = course(SOL, 0, seed, -1, 0, 5)!; let was = infection(SOL, c, 0).cover;
  for (let t = 0; t < 400; t += .01) { const i = infection(SOL, c, t); if (i.stage === stage && (i.cover - cover) * (was - cover) <= 0) return { year: t, ...i }; was = i.cover; }
  throw new RangeError(`This star never comes to ${stage} at ${cover}`);
}
export type LineAsk = Omit<ArcAsk, 'field'> & { field: 'kept' | StarField };
const KEPT: StarField = kept;
export const fieldOf = (f: LineAsk['field']): StarField => f === 'kept' ? KEPT : f;
export const KEPT_STAR = { radiusM: kept.radiusM, kelvin: kept.kelvin } as const;
/** What the strands of a scene are made from. The study's axes are right-handed, a scene's left-handed: y turns its sign. */
export function askOf(scene: BodyScene): LineAsk | null {
  const l = scene.life, star = l && scene.spheres.find(s => s.id === l.star), world = l && scene.spheres.find(s => s.id === l.world); if (!l || !star || !world) return null;
  const x = world.position[0] - star.position[0], y = star.position[1] - world.position[1];
  return { field: l.field, radiusM: star.radiusM, seed: l.seed, strands: l.strands, planet: +Math.atan2(y, x).toFixed(9), au: +(Math.hypot(x, y) / AU).toFixed(9), planetM: world.radiusM, yearDays: l.yearDays, out: l.arc.out, back: l.arc.back, flight: l.arc.flight, powerOut: l.arc.powerOut, powerBack: l.arc.powerBack };
}
/** As the page knows the work; the maker loads in the workers only. */
export const STAR_LIFE: JobSource = { id: 'star-life', jobs: { arc: { estimateMs: 8000, keep: '1', run: () => { throw new Error('This is worked out in a worker'); } } } };
