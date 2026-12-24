// Grown plants as a kit of parts for the renderer here: every kind in a few ages and turns, near (real leaves) and far (cells of leaf cover). Shapes are all ../living-ground's.
//   node library.ts OUT.liv STAR_K AUTUMN KIND:trees,.. HERBS,..      e.g. node library.ts out/a.liv 5772 0 oak,spruce fescue,heather
// Writes OUT.liv (no placements) and OUT.liv.txt: lines "tree NAME AGE CROWD VARIANT near mid far H R" and "herb NAME VARIANT id".
import { writeFileSync } from 'node:fs';
import { Scene, UNIT } from '../living-ground/kit.ts';
import { BUSHES, SPECIES } from '../living-ground/species.ts';
import { grown } from '../living-ground/place.ts';
import { ready, tree } from '../living-ground/tree.ts';
import { volume } from '../living-ground/levels.ts';
import { plant, stone } from '../living-ground/plants.ts';
const [, , out, star, autumn, trees, herbs, bare = '0', dry = '0'] = process.argv, sc = new Scene(), look = { star: +star!, autumn: +autumn!, bare: +bare! }, low = { star: +star!, autumn: +dry! }, L: string[] = [];
for (const name of trees!.split(',').filter(Boolean)) { const S = SPECIES[name] ?? BUSHES[name]!, evergreen = S.evergreen, k = ready(sc, S, evergreen ? { star: +star! } : look);
  for (const [age, crowd, vs] of [[0.18, 0, 1], [0.45, 0.2, 2], [0.8, 0, 2], [1, 0.75, 2]] as const) for (let v = 0; v < vs; v++) { const E = { age, seed: v * 37 + Math.round(age * 10) + 5, crowd, side: [0, 0, 0], lean: 0 } as unknown as Parameters<typeof tree>[1], K = grown(S, E), near = tree(k, E, 1, 0, 4, K), mid = tree(k, E, 2, 0, 4, K), vol = volume(k, { obj: 0, K, tris: 0, shoots: 0 }, 40, evergreen ? 0 : look.bare); sc.vol.push(vol); const far = sc.object([{ vol: sc.vol.length - 1, m: UNIT }]); L.push(`tree ${name} ${age} ${crowd} ${v} ${near.obj} ${mid.obj} ${far} ${vol.hi[2]} ${Math.max(vol.hi[0] - vol.lo[0], vol.hi[1] - vol.lo[1]) / 2}`); } }
for (const name of herbs!.split(',').filter(Boolean)) for (let v = 0; v < 4; v++) L.push(`herb ${name} ${v} ${plant(sc, name, v, 1, low)} ${plant(sc, name, v, 4, low)}`);
for (let v = 0; v < 6; v++) L.push(`stone stone ${v} ${stone(sc, v, 0.3 + 0.1 * v, 24)}`);
sc.write(out!); writeFileSync(out + '.txt', L.join('\n') + '\n'); console.log(L.length, 'parts');
