/** The studied nebulae: objects made and judged one by one on branches of their own, each as the engine draws it (README.md here). */
import debrisSrc from '../../shaders/photometric/study/debris.wgsl?raw';
import { debris } from './debris';
import type { StudyBuild, StudyKind } from './types';

export const STUDIES = {
  cassiopeia: { name: 'Remnant of a stripped star, 340 years', make: () => debris('cassiopeia') },
  old_cc: { name: 'Remnant of a massive star, 2500 years', make: () => debris('old_cc') },
  tycho: { name: 'Remnant of a white dwarf, 430 years', make: () => debris('tycho') },
  old_ia: { name: 'Remnant of a white dwarf, 2200 years', make: () => debris('old_ia') },
} as const satisfies Record<string, { name: string; make: () => StudyBuild }>;
export type StudyId = keyof typeof STUDIES;
export const isStudy = (id: string): id is StudyId => Object.hasOwn(STUDIES, id);
export const studyBuild = (id: StudyId): StudyBuild => STUDIES[id].make();
const SOURCES: Partial<Record<StudyKind, string>> = { debris: debrisSrc };
export function studySource(kind: StudyKind): string { const s = SOURCES[kind]; if (!s) throw new Error(`No shader for a study of the kind ${kind}`); return s; }
