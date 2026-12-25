import { expect, it } from 'vitest';
import { bodiesOf, grown } from '../../../src/fauna/cast/cast';
import { CASTS } from '../../../src/fauna/cast/casts';
import old from './casts.old.json';

/** Written by the old program (cloud/dinosaurs 9aba078c8, `dinosaurs CAST OUT coarse=100000 t=…`, on level ground): mass, points of the grown net, and of the first four meshes (skin, eyes, horn) points, triangles, middles of places, slopes and colours, and their room. */
interface Then { kg: number; points: number; mats: number; mesh: number[][]; more: number; tri: number }
const FEATHERED = ['microraptor', 'quetzalcoatlus', 'ossar'], OLD = old as unknown as Record<string, Record<string, Then>>, level = (cast: string) => CASTS[cast]!.text.replace(/^place .*$/m, '');
/** Every body of one cast, or of several, at the moments that were kept. The same record at the same moment is asked once. */
export function castsHold(names: readonly string[]): void {
  it.each(Object.keys(OLD).filter(k => names.includes(k.slice(0, k.lastIndexOf(' ')))))('%s s: every body as the old program grew it', key => {
    const i = key.lastIndexOf(' '), file = key.slice(0, i), t = Number(key.slice(i + 1)), text = level(file); expect(bodiesOf(text).filter(l => l.kind === 'animal').map(l => l.name).sort()).toEqual(Object.keys(OLD[key]!).sort());
    for (const [name, was] of Object.entries(OLD[key]!)) {
      const g = grown({ file, name, text, t, pull: 9.81 }, { px: 1 }), tag = `${key} ${name}`; expect(g.points, tag).toBe(was.points); expect(Math.abs(g.mass / was.kg - 1), tag).toBeLessThan(2e-3);
      expect(g.scene.mesh.length, tag).toBe(was.more); // Feathers were drawn as many as the old camera could tell apart; here they follow the level. Bodies without them have every triangle of the old.
      const kind = bodiesOf(text).find(l => l.name === name)!.opt.kind![0]!.split(':')[0]!; if (!FEATHERED.includes(kind)) expect(g.scene.mesh.reduce((s, m) => s + m.nt, 0), tag).toBe(was.tri);
      was.mesh.forEach((w, k) => {
        const M = g.scene.mesh[k]!, mean = (a: ArrayLike<number>, by = 1) => [0, 1, 2].map(c => { let v = 0; for (let j = 0; j < M.nv; j++) v += a[3 * j + c]!; return by * v / M.nv; }), size = Math.hypot(...[0, 1, 2].map(c => was.mesh[0]![14 + c]! - was.mesh[0]![11 + c]!)); expect([M.nv, M.nt], `${tag} mesh ${k}`).toEqual([w[0], w[1]]);
        [...mean(M.p.a).map(v => v / size), ...mean(M.q.a), ...mean(M.c.a, 128)].forEach((v, c) => expect(Math.abs(v - w[c + 2]! / (c < 3 ? size : 1)), `${tag} mesh ${k}, number ${c}`).toBeLessThan([1e-4, 2e-3, 0.5][Math.floor(c / 3)]!));
      });
    }
  }, 900_000);
}
