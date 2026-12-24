// The plants of a floating world, grown once by the shared generators and kept as one scene file: each kind is one object, put in a row far apart. node stock.ts OUT
// It asks the two switches first: with imaginedLand or imaginedLife off there is nothing to write. hangingLife is passed on with them.
import { mkdirSync, writeFileSync } from 'node:fs';
import { Scene, TAU, spin, UNIT } from '../living-ground/kit.ts';
import { keepIn } from '../living-ground/store.ts';
import { plant } from '../living-ground/plants.ts';
import '../living-ground/herbs.ts';
import { grow } from '../living-ground/grow.ts';
import { ready, tree } from '../living-ground/tree.ts';
import { BUSHES, SPECIES } from '../living-ground/species.ts';
import { flora } from '../alien-lands/isle.ts';
import { draftBeasts } from '../alien-lands/views.ts';
import { build, hide, pose } from '../life-core/beast.ts';
import { grows, lifts, world } from '../alien-lands/world.ts';
export function stock(out: string, on = { imaginedLand: true, imaginedLife: true, hangingLife: 1 }): Record<string, number> {
  const w = world('holm', on); mkdirSync(out, { recursive: true }); if (!lifts(w)) return {};
  const sc = new Scene(), at: Record<string, number> = {}; let n = 0; const put = (name: string, obj: number) => { at[name] = n; sc.put(obj, [1, 0, 0, 1000 * n, 0, 1, 0, 0, 0, 0, 1, 0]); n++; };
  if (grows(w)) {
    keepIn(import.meta.dirname + '/out/grown'); const F = flora(w), look = { star: F.star }, g = { g: F.g };
    for (const k of ['holm-1', 'holm-3', 'holm-4', 'holm-2', 'tree-fern', 'fig']) { const S = SPECIES[k]!, K = ready(sc, S, look); for (const [q, age] of [0.3, 0.75, 1.05].entries()) for (let v = 0; v < 2; v++) { const E = { age, seed: 11 + 7 * v + q, crowd: v * 0.5, epi: 0.5, liana: 0.7, T: 21, ...g }, G = grow(S, E); for (const lv of q === 2 ? [1, 2] : [1]) { const t = tree(K, E, lv, 0, 4, G); put(`${k}/${q}/${v}/${lv}`, t.obj); if (v === 0) console.log(k, age, lv, 'triangles', t.tris, 'high', G.H?.toFixed(1)); } } }
    for (const k of ['rhododendron', 'laurel-understory', 'hazel']) { const S = BUSHES[k]!, K = ready(sc, S, { ...look, flower: k === 'rhododendron' }); for (let v = 0; v < 3; v++) { const E = { age: 0.6 + 0.25 * v, seed: 5 + v, crowd: 0, ...g }; put(`${k}/${v}`, tree(K, E, 1, 0, 4, grow(S, E)).obj); } }
    for (const k of ['fern', 'nest-fern', 'bromeliad', 'tree-orchid', 'moss', 'feather-moss', 'haircap', 'beard-lichen', 'ivy', 'philodendron', 'heliconia', 'begonia', 'ginger', 'sedge', 'saxifrage', 'seedling', 'tussock', 'twigs', 'harebell', 'dusk-fern']) for (const f of [1, 2]) for (let v = 0; v < 4; v++) put(`${k}/${v}/${f}`, plant(sc, k, v, f, look));
    const L = draftBeasts(5, 30), h = { seed: w.seed, g: w.g / 9.81, air: w.air, T: w.T, wet: w.wet, wind: 0.2, star: F.star, light: 1 }; L.forEach(({ g: G }, i) => { const P = pose(G, h, 0.2 * G.size, {}), M = build(sc, G, P, hide(sc, G, null), G.size / 60); put(`beast/${i}`, sc.single(M)); console.log('beast', i, 'size', G.size.toFixed(2)); });
  }
  sc.write(out + '/stock.scene'); writeFileSync(out + '/stock.txt', Object.entries(at).map(([k, v]) => `${v} ${k}`).join('\n')); void TAU; void spin; void UNIT; return at;
}
if (process.argv[1] === import.meta.filename) console.log(Object.keys(stock(process.argv[2]!)).length, 'kinds');
