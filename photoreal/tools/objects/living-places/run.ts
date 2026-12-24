// Draws places: node run.ts OUT name[,name] [key=value ...]. Keys go to the picture (size=800x500 spp=8 ...) except t=seconds and keep=1. Pictures are developed by the shared film step.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { build } from './build.ts';
import { PLACES } from './places.ts';
import './more.ts';
const LG = `${import.meta.dirname}/../living-ground`, out = process.argv[2]!, over = process.argv.slice(4).map(x => x.split('=')), get = (k: string, d: string) => over.find(o => o[0] === k)?.[1] ?? d; mkdirSync(out, { recursive: true });
type Rec = Record<string, number | number[]>;
const spell = (view: Rec, more: string[][]): Record<string, string> => { const k: Record<string, string> = Object.fromEntries(Object.entries(view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of more) k[a!] = b!.replace(/[x,]/g, ' '); return k; };
/** Draws FILE.scene as FILE.view says and develops it. */
function finish(name: string, file: string): void { const k = Object.fromEntries(readFileSync(`${file}.view`, 'utf8').split('\n').map(l => [l.split(' ')[0]!, l.split(' ').slice(1).join(' ')])); const log = execFileSync(`${LG}/draw/target/release/living-draw`, [`${file}.scene`, `${file}.view`, `${file}.raw`]).toString().trim(); rmSync(`${file}.scene`); execFileSync('python3', [`${import.meta.dirname}/film.py`, `${file}.raw`, `${file}.png`, k.stops ?? '0', k.night ?? '0', k.band ?? '0', k.lift ?? '0.2']); console.log(`${name}: ${log}`); }
function lay(v: { scene: { write(p: string): void }; view: Rec }, file: string, more: string[][]): void { v.scene.write(`${file}.scene`); writeFileSync(`${file}.view`, Object.entries(spell(v.view, more)).map(([a, b]) => `${a} ${b}`).join('\n')); }
export function picture(name: string, v: ReturnType<typeof build>, file: string, more: string[][]): void { lay(v as never, file, more); finish(name, file); }
// Building and drawing each want gigabytes, so the builder is a process of its own that is gone before the drawing starts.
if (process.argv[1]?.endsWith('run.ts')) for (const name of process.argv[3] === 'all' ? Object.keys(PLACES) : process.argv[3]!.split(',')) { const f = PLACES[name], file = `${out}/${get('as', name)}`; if (!f) { console.log('no place', name); continue; } if (get('step', '') === 'build') { const t0 = performance.now(), v = build(f(), +get('t', '0')); console.log(name, `built in ${((performance.now() - t0) / 1000).toFixed(0)} s`, JSON.stringify(v.counts)); lay(v as never, file, over.filter(o => !['t', 'as', 'step'].includes(o[0]!))); continue; }
  process.stdout.write(execFileSync(process.execPath, [...process.execArgv, process.argv[1]!, out, name, ...process.argv.slice(4), 'step=build'], { maxBuffer: 1 << 26 })); finish(name, file); }
