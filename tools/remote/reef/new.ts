import { writeFileSync } from 'node:fs';
import { reefView, shapesIn, shapeKey } from '../../../src/reef/reef';
import known from '../../../src/reef/shapes.json';
const K = (known as any).shapes;
for (const n of process.argv[3]!.split(',')) { const [v, t] = n.split(' '), s = reefView(v as never, Number(t ?? 0)).scene as any, own = shapesIn(s), key = s.obj.map((_: any, i: number) => own.has(i) ? shapeKey(own.get(i)!.ask) : ''), of = s.obj.map((o: any, i: number) => key[i] && K[key[i]] ? K[key[i]][3] : o.reduce((a: number, p: any) => a + (s.mesh[p.mesh]?.nt ?? 0), 0)), L: string[] = []; s.copies((o: number, m: number[]) => L.push([o, of[o], ...m, key[o], JSON.stringify(own.get(o)?.ask ?? 0)].join('\t'))); writeFileSync(`${process.argv[2]}/${n}.new`, L.join('\n')); console.log(n, L.length); }
