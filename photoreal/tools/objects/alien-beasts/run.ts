// Draws views: node run.ts OUT name[,name] [key=value ...]. The tracer and film of living-ground.
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { keepIn } from '../living-ground/store.ts';
import { VIEWS } from './views.ts';
const here = import.meta.dirname, lg = here + '/../living-ground', out = process.argv[2]!, over = process.argv.slice(4).map(x => x.split('=')), opt = Object.fromEntries(over) as Record<string, string>; mkdirSync(out, { recursive: true }); keepIn(here + '/out/plants');
for (const name of process.argv[3]!.split(',')) { const v = VIEWS[name]; if (!v) { console.log('no view', name); continue; } const t0 = performance.now(), r = await v(opt), to = `${out}/${opt.as ?? name}`; r.scene.write(to + '.scene'); const k: Record<string, string> = Object.fromEntries(Object.entries(r.view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of over) k[a!] = b!.replace(/(\d)x(\d)/g, '$1 $2').replace(/,/g, ' '); const t1 = performance.now();
  writeFileSync(to + '.view', Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n')); const log = execFileSync(`${lg}/draw/target/release/living-draw`, [to + '.scene', to + '.view', to + '.raw']).toString().trim(); execFileSync('python3', [`${lg}/develop.py`, to + '.raw', to + '.png', k.stops ?? '0', k.adapt ?? '0', k.lift ?? '0.22', k.band ?? '0', k.auto ?? '0']); rmSync(to + '.scene'); if (!opt.keep) { rmSync(to + '.raw'); rmSync(to + '.view'); } console.log(`${name}: made in ${((t1 - t0) / 1000).toFixed(1)} s; ${log}`); }
