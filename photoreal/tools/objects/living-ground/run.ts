// Draws views: node run.ts OUTDIR name[,name...] [key=value ...]. Values override the view's own (spp=16 size=800x500).
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { VIEWS } from './views.ts';
const here = import.meta.dirname, out = process.argv[2]!, over = process.argv.slice(4).map(x => x.split('=')); mkdirSync(out, { recursive: true });
for (const name of process.argv[3] === 'all' ? Object.keys(VIEWS) : process.argv[3]!.split(',')) {
  const v = VIEWS[name]; if (!v) { console.log('no view', name); continue; } const t0 = performance.now(), r = v(), sc = `${out}/${name}.scene`, vw = `${out}/${name}.view`; r.scene.write(sc); const t1 = performance.now(), k: Record<string, string> = Object.fromEntries(Object.entries(r.view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of over) k[a!] = b!.replace(/[x,]/g, ' ');
  writeFileSync(vw, Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n')); const log = execFileSync(`${here}/draw/target/release/living-draw`, [sc, vw, `${out}/${name}.raw`]).toString().trim(); execFileSync('python3', [`${here}/develop.py`, `${out}/${name}.raw`, `${out}/${name}.png`, k.stops ?? '0', k.adapt ?? '0', k.lift ?? '0.22', k.band ?? '0', k.auto ?? '0']); rmSync(sc); console.log(`${name}: made in ${((t1 - t0) / 1000).toFixed(1)} s; ${log}`);
}
