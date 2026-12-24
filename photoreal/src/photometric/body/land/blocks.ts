/** Answers jobs of ahead.ts: with the Rust core where it is given, else in TypeScript. The same bits either way. */
import type { BlocksJob, BlocksMade } from './ahead';
import type { Core } from './core';
import { Maker } from './maker';
import { firm } from './relief';

type Blocks = { block(face: number, a: number, b: number): Float64Array; free?(): void };
export function blocks(core?: Core): (job: BlocksJob) => BlocksMade {
  // The last few worlds: a planet and its moons are walked on in turn.
  const worlds = new Map<string, Blocks>();
  return ({ id, land, radiusM, level, names }) => {
    const key = JSON.stringify([land, radiusM, level]), w = worlds.get(key) ?? (core ? core.ground({ ...land, radiusM }) : new Maker(firm(land, radiusM), level)), heights = new Float64Array(81 * names.length);
    worlds.delete(key); worlds.set(key, w);
    if (worlds.size > 4) { const old = worlds.keys().next().value!; worlds.get(old)!.free?.(); worlds.delete(old); }
    names.forEach((n, k) => heights.set(w.block(n.face, n.a, n.b), 81 * k));
    return { id, heights };
  };
}
