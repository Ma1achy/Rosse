/** Every mix of the body trace's optional parts, for the parser (tools/kinds/naga.mjs) and for tests/unit/body-parts.test.ts. */
import { bodyTraceCode } from '../../../src/photometric/body/pass';
import type { TracePart } from '../../../src/photometric/body/parts';
import { birthPart } from '../../../src/photometric/body/birth/layer';
import { holePart } from '../../../src/photometric/body/hole/layer';
import { livingPart } from '../../../src/photometric/body/living/compose';
import { ringPart } from '../../../src/photometric/body/ring';
import { closePart } from '../../../src/photometric/body/land/close';
import { starPart } from '../../../src/photometric/body/star';
import { thrownPart } from '../../../src/photometric/body/thrown';
import { zodiacPart } from '../../../src/photometric/body/zodiac';

export const parts: readonly TracePart[] = [livingPart, starPart, ringPart, holePart, closePart, zodiacPart, thrownPart];
/** A disc in which planets form stands with a star of its own and little else: alone, and beside each of the others, not in every mix. */
const birthMixes = [[], ...parts.map(p => [p])].map(p => [birthPart, ...p]);
const text = (on: readonly TracePart[]) => [`trace${on.map(p => `-${p.id}`).join('')}`, bodyTraceCode(on)] as const;
export const mixes = (): Record<string, string> => Object.fromEntries([...Array.from({ length: 1 << parts.length }, (_, m) => text(parts.filter((_, i) => m >> i & 1))), ...birthMixes.map(text)]);
