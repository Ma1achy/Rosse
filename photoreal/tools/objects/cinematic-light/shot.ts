// Relit scenes: node shot.ts OUT name[,name] [key=value ...]     film.* keys go to the developing, the rest to the tracer (size, spp, sun, off ...). as=NAME names the files. keep=1 leaves the scene file, so that only light may be changed next time.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { build } from '../living-places/build.ts';
import { SHOTS } from './shots.ts';
const here = import.meta.dirname, [, , out, names, ...rest] = process.argv, over = rest.map(x => { const i = x.indexOf('='); return [x.slice(0, i), x.slice(i + 1)] as [string, string]; }), get = (k: string) => over.find(o => o[0] === k)?.[1]; mkdirSync(out!, { recursive: true });
type Val = number | number[];
export const lines = (v: Record<string, Val>, more: [string, string][] = []): string => { const k: Record<string, string> = Object.fromEntries(Object.entries(v).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of more) k[a] = b.replace(/[x,]/g, ' '); return Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n'); };
for (const name of names === 'all' ? Object.keys(SHOTS) : names!.split(',')) {
  const S = SHOTS[name]; if (!S) { console.log('no shot', name); continue; } const file = `${out}/${get('as') ?? name}`, scene = `${out}/${name}.scene`, vfile = `${out}/${name}.eye`;
  // building wants gigabytes, so it is a process of its own that is gone before the drawing starts
  if (get('step') === 'build') { const v = build(S.place(), S.time ?? 0); v.scene.write(scene); writeFileSync(vfile, JSON.stringify(v.view)); console.log(name, JSON.stringify(v.counts)); continue; }
  if (!existsSync(scene) || get('fresh')) process.stdout.write(execFileSync(process.execPath, ['--max-old-space-size=8000', ...process.execArgv, process.argv[1]!, out!, name, 'step=build'], { maxBuffer: 1 << 26 }));
  const base = JSON.parse(execFileSync('cat', [vfile]).toString()) as Record<string, Val>, view = { ...base, shaded: 1, cloud: 0, clamp: 12, ...S.view }, e = base.eye as number[], l = base.look as number[];
  if (S.lens) (view as Record<string, Val>).fov = 2 * Math.atan(18 / S.lens) * 180 / Math.PI; void e; void l;
  writeFileSync(`${file}.view`, lines(view as Record<string, Val>, over.filter(o => !/^(film\.|as$|keep$|fresh$|step$)/.test(o[0])))); console.log(name, execFileSync(`${here}/../living-ground/draw-animals/target/release/living-draw`, [scene, `${file}.view`, `${file}.raw`]).toString().trim()); if (!get('keep')) rmSync(scene);
  const film = { lens: S.lens ?? 0, ...S.film, ...Object.fromEntries(over.filter(o => o[0].startsWith('film.')).map(o => [o[0].slice(5), o[1]])) }; process.stdout.write(execFileSync('python3', [`${here}/develop.py`, `${file}.raw`, `${file}.png`, ...Object.entries(film).map(([a, b]) => `${a}=${Array.isArray(b) ? b.join(',') : b}`)]).toString());
}
