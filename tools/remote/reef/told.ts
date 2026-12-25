// What a view holds, by number: node told.ts name,...
import { VIEWS } from './views.ts'; import { seagrass, shoal } from './scenes.ts'; import { appendFileSync, existsSync, readFileSync } from 'node:fs';
VIEWS['seagrass-bank 2'] = () => seagrass(2); VIEWS['fish-school 2'] = () => shoal(2);
const file = `${import.meta.dirname}/told.jsonl`, had = existsSync(file) ? readFileSync(file, 'utf8') : '';
for (const n of process.argv[2]!.split(',')) { if (had.includes(`"n":"${n}"`)) continue; const t = Date.now(), v = await VIEWS[n]!(), s = v.scene as any; let nt = 0, c = 0, stand = 0, size = 0; const at = [0, 0, 0];
  for (const m of s.mesh) { nt += m.nt; for (let i = 0; i < 3 * m.nv; i++) c += Math.abs(m.p.a[i]); }
  const of = s.obj.map((o: any) => o.reduce((a: number, p: any) => a + (s.mesh[p.mesh]?.nt ?? 0), 0));
  s.instances((o: number, m: number[]) => { stand += of[o]; [3, 7, 11].forEach((k, i) => { at[i]! += m[k]!; }); size += Math.hypot(m[0]!, m[4]!, m[8]!); });
  const row = JSON.stringify({ n, meshes: s.mesh.length, triangles: nt, corners: c, stuffs: s.mat.length, objects: s.obj.length, things: s.ni, standing: stand, places: at, sizes: size, ms: Date.now() - t, view: v.view });
  console.log(row); appendFileSync(file, row + '\n'); }
process.exit(0);
