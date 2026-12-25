import type { JobSource } from '../engine/jobs';
import { makeArc } from './arc';
import { fieldOf, STAR_LIFE, type LineAsk } from './life';

export const STAR_LIFE_WORK: JobSource = { id: STAR_LIFE.id, jobs: { arc: { ...STAR_LIFE.jobs!.arc!, run: (a: LineAsk) => makeArc({ ...a, field: fieldOf(a.field) }) } } };
