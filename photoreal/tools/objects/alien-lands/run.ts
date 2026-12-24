// Draws views: node run.ts OUT name[,name] [key=value ...]. The same tracer and film as living-ground.
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { keepIn } from '../living-ground/store.ts';
import { VIEWS } from './views.ts';
const here = import.meta.dirname, lg = here + '/../living-ground', out = process.argv[2]!, over = process.argv.slice(4).map(x => x.split('=')); mkdirSync(out, { recursive: true }); keepIn(here + '/out/grown');
for (const name of process.argv[3] === 'all' ? Object.keys(VIEWS) : process.argv[3]!.split(',')) {
  const v = VIEWS[name]; if (!v) { console.log('no view', name); continue; } const t0 = performance.now(), opt = Object.fromEntries(over) as Record<string, string>, r = await v(opt), sc = `${out}/${name}.scene`, vw = `${out}/${name}.view`; r.scene.write(sc); const t1 = performance.now(), k: Record<string, string> = Object.fromEntries(Object.entries(r.view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of over) k[a!] = b!.replace(/[x,]/g, ' ');
  writeFileSync(vw, Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n')); const log = execFileSync(`${lg}/draw-alien/target/release/living-draw`, [sc, vw, `${out}/${name}.raw`]).toString().trim(); execFileSync('python3', [`${lg}/develop.py`, `${out}/${name}.raw`, `${out}/${name}.png`, k.stops ?? '0', k.adapt ?? '0', k.lift ?? '0.22', k.band ?? '0', k.auto ?? '0']); rmSync(sc); if (!opt.keep) rmSync(`${out}/${name}.raw`); console.log(`${name}: made in ${((t1 - t0) / 1000).toFixed(1)} s; ${log}; ${r.scene.lamps.length} lamps, ${r.scene.fog.length} fogs`);
}
