// Seeded chance and random records for the share tests.
import type { ShareRecord, Value } from '../../../src/share/record';
import type { Vec3 } from '../../../src/universe/interface';

export function dice(seed: number) {
  let a = seed >>> 0;
  const next = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return { next, below: (n: number) => Math.floor(next() * n), some: (p: number) => next() < p };
}
export type Dice = ReturnType<typeof dice>;
export const BASE = 'https://example.github.io/Rosse/';
const f = Math.fround, any = (d: Dice) => (d.next() - 0.5) * 10 ** (d.below(18) - 4);
export function address(d: Dice, open = true) {
  if (open && d.some(0.2)) return {};
  const level = d.below(16), reach = 2 ** (level + 5);
  const a = d.some(0.7) ? { galaxy: { level, cell: [0, 0, 0].map(() => d.below(2 * reach) - reach) as Vec3, path: Array.from({ length: 1 + d.below(4) }, () => d.below(200)) } } : { entry: d.below(70) };
  if (d.some(0.4)) return a;
  const s = { ...a, star: Math.floor(d.next() * 2 ** d.below(53)) };
  return d.some(0.4) ? s : { ...s, body: Array.from({ length: 1 + d.below(3) }, () => d.below(100)) };
}
const place = (d: Dice) => { const at = address(d); return { at, ...('galaxy' in at || 'entry' in at ? {} : { cell: [0, 0, 0].map(() => d.below(60000) - 30000) as Vec3 }), offset: [any(d), any(d), any(d)] as Vec3, ...(d.some(0.3) ? { height: f(d.next()) } : {}) }; };
const value = (d: Dice): Value => [() => d.some(0.5), () => d.below(1e6) - 5e5, () => any(d), () => f(any(d)), () => d.below(1000) / 100, () => 'Ärger im 北 ' + d.below(9), () => 'jwst_hex'][d.below(7)]!();
function turn(d: Dice) { const q = [0, 0, 0, 0].map(() => d.next() - 0.5) as [number, number, number, number], l = Math.hypot(...q); return q.map(x => x / l) as typeof q; }
export function randomRecord(d: Dice): ShareRecord {
  const p = place(d), r: ShareRecord = { world: 1, seed: d.some(0.5) ? { hi: 0, lo: 1 } : { hi: d.below(2 ** 32), lo: d.below(2 ** 32) }, fov: f(1 + d.next() * 100), place: p, turn: turn(d),
    time: { seconds: BigInt(Math.floor(any(d) * 1000)), ...(d.some(0.3) ? { parts: 1 + d.below(2 ** 31) } : {}), ...(d.some(0.3) ? { rate: f(d.next() * 50) } : {}), ...(d.some(0.3) ? { delay: 1 as const } : {}) } };
  if (d.some(0.5)) r.camera = { device: d.below(300), size: [1 + d.below(5000), 1 + d.below(5000)], focus: f(1 + d.next()) };
  if (d.some(0.5)) r.light = { bands: d.some(0.5) ? d.below(40) : [f(0.4), f(0.5), f(0.6)], exposure: f(d.next() * 9) };
  if (d.some(0.3)) r.journey = { from: place(d), to: address(d, false), start: BigInt(d.below(1e9)), law: 1, g: f(d.next()), aboard: any(d) ** 2 };
  if (d.some(0.4)) r.settings = Array.from({ length: 1 + d.below(12) }, (_, i) => [i * 7 + d.below(7), value(d)] as [number, Value]);
  if (d.some(0.4)) r.edits = Array.from({ length: 1 + d.below(12) }, () => { const at = d.some(0.5) ? p.at : address(d); return d.some(0.3) ? { at, hide: true as const } : d.some(0.5) ? { at, rename: 'Quiet water ' + d.below(99) } : { at, setting: d.below(300), value: value(d) }; });
  return r;
}
