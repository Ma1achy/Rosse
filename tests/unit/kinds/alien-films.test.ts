import { describe, expect, it } from 'vitest';
import { limbs } from '../../../src/fauna/plans/anatomy';
import { DESIGNS } from '../../../src/fauna/plans/bodies';
import { strike } from '../../../src/fauna/plans/stance';
import { filmOf } from '../../../src/fauna/plans/words';
import old from './alien-films.old.json';

/** Written by the old programs (clip.ts of cloud/aliens-2 and cloud/aliens-vesper): at six moments of each clip the eye, the end of every limb, and a sum over all stations. */
interface Then { secs: number; keys: number; o: { t: number; at?: number[]; eye: number[]; look: number[]; fov: number; glow?: number; ends: number[]; all: number[] }[] }
describe('the movements of the sixteen designs', () => {
  it('has all sixteen', () => { expect(Object.keys(old).sort()).toEqual(Object.keys(DESIGNS).filter(n => DESIGNS[n]!.coat).sort()); });
  it.each(Object.entries(old as unknown as Record<string, Then>))('%s moves as in the old clip', (id, was) => {
    const film = filmOf(id)!, plan = DESIGNS[id]!.plan, rest = limbs(plan); expect([film.secs, rest.length]).toEqual([was.secs, was.keys]);
    for (const w of was.o) {
      const q = film.pose(w.t) as ReturnType<typeof film.pose> & { at?: readonly number[]; glow?: number }, L = strike(plan, rest, q.s), near = (a: readonly number[], b: readonly number[], by: number, what: string) => { expect(a.length, what).toBe(b.length); expect(Math.max(0, ...a.map((x, k) => Math.abs(x - b[k]!))), `${what} at ${w.t} s`).toBeLessThan(by); };
      near(L.flatMap(l => l.st[l.st.length - 1]!.p), w.ends, 2e-5, 'ends of limbs'); near([0, 1, 2].map(k => L.reduce((s, l, j) => s + (1 + j % 7) * l.st.reduce((a, x) => a + x.p[k]!, 0), 0)), w.all, 2e-2, 'all stations');
      near(q.eye, w.eye, 2e-5, 'eye'); near(q.look, w.look, 2e-5, 'look'); near([q.fov, ...q.at ?? [], q.glow ?? 0], [w.fov, ...w.at ?? [], w.glow ?? 0], 2e-5, 'camera and place');
    }
  }, 300_000);
});
