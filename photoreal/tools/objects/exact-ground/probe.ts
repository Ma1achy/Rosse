/** Millions of heights and slopes at chosen places, and one sum of all their bits. The same as src/probe.rs. */
import { onFace } from '../../../src/photometric/body/land/cube';
import type { Footing } from '../../../src/photometric/body/land/footing';
import { add, hash4, len, scale, unit } from '../../../src/photometric/body/land/noise';
import type { Land } from '../../../src/photometric/body/land/relief';
import type { V3 } from '../../../src/photometric/body/light';

export const KINDS = [['scattered', 150_000], ['poles', 100_000], ['edges', 100_000], ['steep', 100_000], ['crowd', 400_000], ['climb', 9_600]] as const;
const chance = (n: number, k: number, kind: number) => hash4(n, k, kind, 0x5eed) / 4294967296, WALKS = 24;
type Name = readonly [number, number, number];
export interface Case { name: string; land: Land; radiusM: number; steep: Name[]; sums: string[] }

function place(across: number, kind: number, steep: readonly Name[], n: number): V3 {
  const half = across / 2, c = (i: number) => chance(n, i, kind), spot = (s: number, i: number) => chance(s, i, kind + 100), on = (face: number, x: number, y: number) => onFace(face, x / half - 1, y / half - 1);
  const start = (s: number, i: number, step: number, share = 1) => Math.floor(spot(s, i) * across / step * share) * step, side = (s: number) => Math.floor(spot(s, 0) * 6);
  if (kind === 0 || kind === 5) { const s = n % 250; return on(side(s), start(s, 1, 8) + 8 * c(1), start(s, 2, 8) + 8 * c(2)); }
  if (kind === 1) { const s = n % 26, t = s < 13 ? s : s + 1, j = (i: number) => n < 26 ? 0 : (c(i) - 0.5) * 12 / half; return [t % 3 - 1 + j(1), Math.floor(t / 3) % 3 - 1 + j(2), Math.floor(t / 9) - 1 + j(3)]; }
  if (kind === 2) {
    const s = n % 60, x = s % 3 === 0 ? 0 : start(s, 1, 64), y = s % 3 === 1 ? across : start(s, 2, 64), near = Math.floor(n / 60) % 4 === 0 ? 0 : (c(1) - 0.5) * 0.02, along = (c(2) - 0.5) * 4, first = Math.floor(n / 240) % 2 === 0;
    return on(side(s), x + (first ? near : along), y + (first ? along : near));
  }
  if (kind === 3) { const [face, a, b] = steep[n % steep.length]!; return on(face, a * 8 + 8 * c(1), b * 8 + 8 * c(2)); }
  return on(side(0), start(0, 1, 8, 0.9) + 112 * c(1), start(0, 2, 8, 0.9) + 112 * c(2));
}
/** The sum for one kind. The places are read in steps of `stride` through their list, and summed in the list's order: any stride gives the same. */
export function probe(f: Pick<Footing, 'at' | 'across'>, radiusM: number, kind: number, steep: readonly Name[], stride = 7919): string {
  const count = KINDS[kind]![1], out = new Float64Array(4 * count), put = (n: number, a: { height: number; rise: V3 }) => { out[4 * n] = a.height; out[4 * n + 1] = a.rise[0]; out[4 * n + 2] = a.rise[1]; out[4 * n + 3] = a.rise[2]; };
  if (kind === 5) {
    const steps = count / WALKS;
    for (let m = 0; m < WALKS; m++) {
      const w = m * stride % WALKS;
      let d = unit(place(f.across, 5, steep, w));
      for (let s = 0; s < steps; s++) { const a = f.at(d), l = len(a.rise); put(w * steps + s, a); if (l > 0) d = unit(add(d, scale(a.rise, 1 / (l * radiusM)))); }
    }
  } else for (let m = 0; m < count; m++) { const n = m * stride % count; put(n, f.at(place(f.across, kind, steep, n))); }
  // Low word first, whichever way round the machine keeps them.
  const words = new DataView(out.buffer), little = new Uint8Array(new Uint32Array([1]).buffer)[0] === 1;
  let a = 0x811c9dc5 | 0, b = 0x2545f491 | 0;
  for (let i = 0; i < out.length; i++) {
    const lo = words.getUint32(8 * i + (little ? 0 : 4), little), hi = words.getUint32(8 * i + (little ? 4 : 0), little);
    a = Math.imul(a ^ lo, 0x01000193) + hi | 0; b = Math.imul(b ^ a, 0x85ebca6b); b ^= b >>> 15;
  }
  return hex(a, b);
}
export const hex = (a: number, b: number) => [a, b].map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');

/** cases.txt: worlds, their steepest blocks and the sums they must give. */
export function cases(text: string): Case[] {
  const out: Case[] = [];
  for (const line of text.split('\n')) {
    const [what, ...t] = line.trim().split(/\s+/), n = t.map(Number);
    if (what === 'world') out.push({ name: t[0]!, land: { seed: n[1]!, gravity: n[2]!, oldestGyr: n[3]! }, radiusM: n[4]!, steep: [], sums: [] });
    else if (what === 'steep') for (let k = 0; k < n.length; k += 3) out[out.length - 1]!.steep.push([n[k]!, n[k + 1]!, n[k + 2]!]);
    else if (what === 'sums') out[out.length - 1]!.sums = t;
  }
  return out;
}
