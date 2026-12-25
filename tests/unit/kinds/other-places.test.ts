import { expect, it } from 'vitest';
import { OTHERS } from '../../../src/alien/others';
import { alienScene } from '../../../src/alien/places';
import '../../../src/flora/trees/all';
import old from './other-places.old.json';

/** Written by the old program (cloud/other-life): of every shape of a place its points, its triangles and the sum of its coordinates; its eye and its sun. */
type Then = { mesh: [number, number, number][]; eye: number[]; sun: number[] };
it.each([...OTHERS])('%s has the shapes of the old place', id => {
  const was = (old as unknown as Record<string, Then>)[id]!, { scene, view } = alienScene({ id }) as unknown as { scene: { mesh: { nv: number; nt: number; p: { a: Float32Array } }[] }; view: { eye: number[]; sun: number[] } }, left = [...was.mesh], strange: unknown[] = [];
  for (const m of scene.mesh) { let s = 0; for (let i = 0; i < 3 * m.nv; i++) s += m.p.a[i]!; const i = left.findIndex(q => q[0] === m.nv && q[1] === m.nt && Math.abs(q[2] - s) < 0.02 + 1e-6 * m.nv + 1e-7 * Math.abs(s)); if (i < 0) strange.push([m.nv, m.nt, +s.toFixed(2)]); else left.splice(i, 1); }
  expect({ left: left.length, strange: strange.length, first: [left[0], strange[0]] }).toEqual({ left: 0, strange: 0, first: [undefined, undefined] }); expect(view.eye).toEqual(was.eye); expect(view.sun).toEqual(was.sun);
}, 600_000);
