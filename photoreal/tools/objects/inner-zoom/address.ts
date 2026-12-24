// Where a thing is, from the universe down to a proton: a chain of frames, each a whole-number cell in its parent and a double inside. Positions are never flattened. Same rules as src/rosse-core/frames.ts; this adds the frames below a body.
export type V3 = [number, number, number];
/** unit: metres of one offset unit. at: where the frame's origin lies in its parent, as a whole number of steps of `step` (parent units) plus a rest. turn: rows of this frame's axes in the parent's. */
export interface Frame { id: string; parent: Frame | null; unit: number; cell: V3; step: number; rest: V3; turn: number[] }
export interface Place { frame: Frame; cell: V3; step: number; off: V3 }
const ONE = [1, 0, 0, 0, 1, 0, 0, 0, 1];
export const frame = (id: string, parent: Frame | null, unit: number, cell: V3 = [0, 0, 0], step = 1, rest: V3 = [0, 0, 0], turn: number[] = ONE): Frame => ({ id, parent, unit, cell, step, rest, turn });
export const place = (frame: Frame, off: V3, cell: V3 = [0, 0, 0], step = 0): Place => ({ frame, cell, step, off });
const rot = (R: number[], v: V3): V3 => [R[0]! * v[0] + R[1]! * v[1] + R[2]! * v[2], R[3]! * v[0] + R[4]! * v[1] + R[5]! * v[2], R[6]! * v[0] + R[7]! * v[1] + R[8]! * v[2]];
const back = (R: number[], v: V3): V3 => [R[0]! * v[0] + R[3]! * v[1] + R[6]! * v[2], R[1]! * v[0] + R[4]! * v[1] + R[7]! * v[2], R[2]! * v[0] + R[5]! * v[1] + R[8]! * v[2]];
const depth = (f: Frame): number => f.parent ? depth(f.parent) + 1 : 0;
/** b less a in metres, along the axes of the deepest frame both share. Whole cells are taken away first, so nothing large is ever rounded. */
export function apart(a: Place, b: Place): { v: V3; frame: Frame } {
  type P = { f: Frame; c: V3; s: number; o: V3 }; let p: P = { f: a.frame, c: a.cell, s: a.step, o: a.off }, q: P = { f: b.frame, c: b.cell, s: b.step, o: b.off };
  const flat = (p: P): V3 => [0, 1, 2].map(i => p.c[i]! * p.s + p.o[i]!) as V3;
  const up = (p: P): P => { const f = p.f, g = f.parent!; const v = back(f.turn, flat(p)), k = f.unit / g.unit; return { f: g, c: f.cell, s: f.step, o: [0, 1, 2].map(i => f.rest[i]! + v[i]! * k) as V3 }; };
  while (depth(p.f) > depth(q.f)) p = up(p); while (depth(q.f) > depth(p.f)) q = up(q);
  while (p.f.id !== q.f.id) { p = up(p); q = up(q); }
  const same = p.s === q.s || !p.s || !q.s, s = p.s || q.s; const v = [0, 1, 2].map(i => same ? ((q.s ? q.c[i]! : 0) - (p.s ? p.c[i]! : 0)) * s + (q.o[i]! - p.o[i]!) : flat(q)[i]! - flat(p)[i]!) as V3;
  return { v: v.map(x => x * p.f.unit) as V3, frame: p.f };
}
/** The same point in a child frame, from any place that shares an ancestor. */
export function inside(p: Place, f: Frame): Place { const o = place(f, [0, 0, 0]); if (p.frame.id === f.id) return p; const d = apart(o, p); let v = d.v; const chain: Frame[] = []; for (let g: Frame | null = f; g && g.id !== d.frame.id; g = g.parent) chain.unshift(g); for (const g of chain) v = rot(g.turn, v); return place(f, v.map(x => x / f.unit) as V3); }
/** Rounding of one offset: the smallest step of a double at the largest offset of a frame, in metres. */
export const grain = (f: Frame, reach: number): number => reach * f.unit * 2 ** -52;
