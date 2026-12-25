/** Every mix of the body trace's optional parts that a scene can have (a hole with its disc and bent light never stand in one, body/pass.ts), for the parser (tools/kinds/naga.mjs) and for tests/unit/body-parts.test.ts. */
import { bodyTraceCode } from '../../../src/photometric/body/pass';
import type { TracePart } from '../../../src/photometric/body/parts';
import { holePart } from '../../../src/photometric/body/hole/layer';
import { livingPart } from '../../../src/photometric/body/living/compose';
import { ringPart } from '../../../src/photometric/body/ring';
import { closePart } from '../../../src/photometric/body/land/close';
import { starPart } from '../../../src/photometric/body/star';
import { thrownPart } from '../../../src/photometric/body/thrown';
import { zodiacPart } from '../../../src/photometric/body/zodiac';
import { bentPart } from '../../../src/photometric/lens/view';

export const parts: readonly TracePart[] = [livingPart, starPart, ringPart, holePart, closePart, zodiacPart, thrownPart, bentPart];
export const mixes = (): Record<string, string> => Object.fromEntries(Array.from({ length: 1 << parts.length }, (_, m) => parts.filter((_, i) => m >> i & 1)).filter(on => !(on.includes(holePart) && on.includes(bentPart))).map(on => [`trace${on.map(p => `-${p.id}`).join('')}`, bodyTraceCode(on)]));
