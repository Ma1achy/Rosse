/** One sum, or all of them one after the other: for check.mjs. */
import { Core } from '../../../src/photometric/body/land/core';
import { Footing } from '../../../src/photometric/body/land/footing';
import { firm } from '../../../src/photometric/body/land/relief';
import { KINDS, cases, hex, probe } from './probe';

let core: Promise<Core> | undefined;
export async function one(text: string, world: number, kind: number, wasm: BufferSource | undefined, stride: number): Promise<{ sum: string; reads: number }> {
  const c = cases(text)[world]!, reads = KINDS[kind]![1];
  if (wasm) return { sum: hex(...(await (core ??= Core.from(wasm))).probe(world, kind, stride)), reads };
  return { sum: probe(new Footing(firm(c.land, c.radiusM)), c.radiusM, kind, c.steep, stride), reads };
}
export function run(text: string, say: (s: string) => void): void {
  let off = 0;
  for (const c of cases(text)) {
    const got = KINDS.map((_, k) => probe(new Footing(firm(c.land, c.radiusM)), c.radiusM, k, c.steep)), wrong = got.filter((s, k) => s !== c.sums[k]).length;
    off += wrong; say(`${c.name} ${got.join(' ')} ${wrong ? 'DIFFERS' : 'agrees'}`);
  }
  say(`${off} sums differ`);
}
