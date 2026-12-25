/** The studied nebulae: objects made and judged one by one on branches of their own, each as the engine draws it (README.md here). */
import debrisSrc from '../../shaders/photometric/study/debris.wgsl?raw';
import gasSrc from '../../shaders/photometric/study/planetary-gas.wgsl?raw';
import planetarySrc from '../../shaders/photometric/study/planetary.wgsl?raw';
import { debris } from './debris';
import { planetary } from './planetary';
import netSrc from '../../shaders/photometric/study/net.wgsl?raw';
import { net } from './net';
import edgeSrc from '../../shaders/photometric/study/edge.wgsl?raw';
import { edge } from './edge';
import type { StudyBuild, StudyKind } from './types';

export const STUDIES = {
  cassiopeia: { name: 'Remnant of a stripped star, 340 years', make: () => debris('cassiopeia') },
  old_cc: { name: 'Remnant of a massive star, 2500 years', make: () => debris('old_cc') },
  tycho: { name: 'Remnant of a white dwarf, 430 years', make: () => debris('tycho') },
  old_ia: { name: 'Remnant of a white dwarf, 2200 years', make: () => debris('old_ia') },
  'planetary-70': { name: 'Planetary nebula 70, a ring', make: () => planetary('70') },
  'planetary-17': { name: 'Planetary nebula 17, two lobes', make: () => planetary('17') },
  'planetary-21': { name: 'Planetary nebula 21', make: () => planetary('21') },
  'pulsar-middle': { name: 'Pulsar nebula, middle age', make: () => net('middle') },
  'pulsar-late': { name: 'Pulsar nebula, late', make: () => net('late') },
  'cloud-edge': { name: 'Edge of a cloud lit by a hot star', make: edge },
} as const satisfies Record<string, { name: string; make: () => StudyBuild }>;
export type StudyId = keyof typeof STUDIES;
export const isStudy = (id: string): id is StudyId => Object.hasOwn(STUDIES, id);
export const studyBuild = (id: StudyId): StudyBuild => STUDIES[id].make();
const SOURCES: Record<StudyKind, string> = { debris: debrisSrc, planetary: `${gasSrc}\n${planetarySrc}`, net: netSrc, edge: edgeSrc };
export const studySource = (kind: StudyKind): string => SOURCES[kind];
