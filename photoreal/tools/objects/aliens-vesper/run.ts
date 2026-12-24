// Draws views: node run.ts OUT name[,name] [key=value ...]. The tracer of living-ground, the developing step of cinematic-light.
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { keepIn } from '../living-ground/store.ts';
import { VIEWS } from './views.ts';
import './places.ts';
import './groups.ts';
const here = import.meta.dirname, out = process.argv[2]!, over = process.argv.slice(4).map(x => { const i = x.indexOf('='); return [x.slice(0, i), x.slice(i + 1)] as [string, string]; }), opt = Object.fromEntries(over) as Record<string, string>; mkdirSync(out, { recursive: true }); keepIn(here + '/out/plants');
for (const name of process.argv[3]!.split(',')) { const v = VIEWS[name]; if (!v) { console.log('no view', name); continue; } const t0 = performance.now(), r = await v(opt), to = `${out}/${opt.as ?? name}`; r.scene.write(to + '.scene'); const k: Record<string, string> = Object.fromEntries(Object.entries(r.view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of over) k[a] = b.replace(/(\d)x(\d)/g, '$1 $2').replace(/,/g, ' '); const t1 = performance.now();
  writeFileSync(to + '.view', Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n')); const log = execFileSync(`${here}/../living-ground/draw/target/release/living-draw`, [to + '.scene', to + '.view', to + '.raw']).toString().trim(), dev = { ...r.develop, ...Object.fromEntries(over.filter(([a]) => a.startsWith('d.')).map(([a, b]) => [a.slice(2), b])) }; const film = execFileSync('python3', [`${here}/../cinematic-light/develop.py`, to + '.raw', to + '.png', ...Object.entries(dev).map(([a, b]) => `${a}=${b}`)]).toString().trim(); rmSync(to + '.scene'); if (!opt.keep) { rmSync(to + '.raw'); rmSync(to + '.view'); } console.log(`${name}: made in ${((t1 - t0) / 1000).toFixed(1)} s; ${log}; ${film}`); }
