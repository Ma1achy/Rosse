/**
 * Mist in the air of the trace (falling water, cloud and fog of things, the air of old places) as an optional part. Its text (body/mist.wgsl) always stands there, for the list of small lamps and what
 * others share with it; but the two functions that hold every form of mist cost as much to compile as the rest of the trace, so a scene in which no mist has been seen has them empty.
 * Then a list that already names some is walked by as air, until the trace with this part is ready.
 */
import { cloudOf } from './cloud';
import type { PartLayer, TracePart } from './parts';
import type { BodyScene } from './scene';

export const mistPart: TracePart = { id: 'mist', module: '', at: {} };
/** Nothing of its own to bind: the list lies behind the air's tables. */
export class MistLayer implements PartLayer {
  readonly part = mistPart;
  /** The air of an old place, or of a state of the air, is known before anything of it is made. That things have some says the pass (`mist`). */
  static wanted(scene: BodyScene) { return scene.spheres.some(s => !!cloudOf(s)); }
  wanted(scene: BodyScene) { return MistLayer.wanted(scene); }
  write(): void {} entries(): GPUBindGroupEntry[] { return []; } destroy(): void {}
}
const EMPTY = { mist_walk: 'return MistHit(vec3f(0.0), 1.0, 0.0);', mist_depth: 'return 0.0;' } as const;
/** The trace's text with those two empty. */
export function withoutMist(text: string): string {
  for (const [name, does] of Object.entries(EMPTY)) {
    const from = text.indexOf(`\nfn ${name}(`), open = text.indexOf('{\n', from), end = text.indexOf('\n}\n', open);
    if (from < 0 || open < 0 || end < 0) throw new Error(`The trace has no function ${name}`);
    text = `${text.slice(0, open)}{ ${does} }${text.slice(end + 2)}`;
  }
  return text;
}
