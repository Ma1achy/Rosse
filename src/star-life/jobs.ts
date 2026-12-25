import type { JobSource } from '../engine/jobs';
import { farStars, makeArc } from './arc';
import { APPROVED } from './places';
import { fieldOf, MAT_CUT, STAR_LIFE, type LineAsk } from './life';
import { matSample, PLACES_TRIED, type MatForm, type MatStar } from './mat';

export const STAR_LIFE_WORK: JobSource = { id: STAR_LIFE.id, jobs: { arc: { ...STAR_LIFE.jobs!.arc!, run: (a: LineAsk) => ({ ...makeArc({ ...a, field: fieldOf(a.field) }), stars: farStars(APPROVED) }) } } };
/** A quarter of the 40,000 places at which the growth's field is tried. */
export interface CutAsk { star: Omit<MatStar, 'field'> & { field: 'kept' | MatStar['field'] }; form: MatForm; part: number }
export const keptField = (): MatStar['field'] => { const f = fieldOf('kept'); return { m: [f.m[0]!, f.m[1]!, f.m[2]!], rss: f.rss, poles: f.poles.map(p => ({ at: [p[0]!, p[1]!, p[2]!], q: p[3]! })) }; };
export const MAT_CUT_WORK: JobSource = { id: MAT_CUT.id, jobs: { cut: { ...MAT_CUT.jobs!.cut!, run: (a: CutAsk) => ({ v: matSample({ ...a.star, field: a.star.field === 'kept' ? keptField() : a.star.field }, a.form, a.part * PLACES_TRIED / 4, (a.part + 1) * PLACES_TRIED / 4) }) } } };
