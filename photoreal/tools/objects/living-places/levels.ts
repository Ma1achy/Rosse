// Is a wood of squares the same wood? One view from 700 m up, drawn with every tree single, then with squares from close by: node levels.ts OUT place[,place]. levels.py compares the raw light.
import { build } from './build.ts';
import { PLACES } from './places.ts';
import './more.ts';
import { picture } from './run.ts';
import { mkdirSync } from 'node:fs';
const out = process.argv[2]!; mkdirSync(out, { recursive: true });
for (const n of (process.argv[3] ?? 'taiga').split(',')) for (const [tag, trees, near] of [['single', 1150, [1, 200, 700, 2500]], ['cells', 1150, [1, 2, 3, 4]], ['squares', 60, [1, 2, 3, 4]]] as const) { const p = PLACES[n]!(), v = build({ ...p, open: undefined, high: 700, to: [p.to[0], -48], fov: 40, trees, end: 4000, near: near as never, living: {}, herbs: [], stones: undefined, litter: 0.6, wood: { ...p.wood!, young: 150, brush: 0, where: undefined }, view: { ...p.view, mist: 0, fog: 0, haze: 0.05, cloud: 0 } }); picture(`${n} ${tag}`, v, `${out}/${n}-${tag}`, [['size', '480x300'], ['spp', process.argv[4] ?? '10'], ['clean', '0']]); }
