// Runs inside the old program: every thing of a view with its triangles and place. node dump.ts OUT name,...
import { VIEWS } from './views.ts'; import { seagrass, shoal } from './scenes.ts'; import { writeFileSync } from 'node:fs';
VIEWS['fish-school 2'] = () => shoal(2); VIEWS['seagrass-bank 2'] = () => seagrass(2);
for (const n of process.argv[3]!.split(',')) { const s = (await VIEWS[n]!()).scene as any, of = s.obj.map((o: any) => o.reduce((a: number, p: any) => a + (s.mesh[p.mesh]?.nt ?? 0), 0)), L: string[] = []; s.instances((o: number, m: number[]) => L.push([o, of[o], ...m].join('\t'))); writeFileSync(`${process.argv[2]}/${n}.old`, L.join('\n')); console.log(n, L.length); }
process.exit(0);
