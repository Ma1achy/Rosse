// Draws places: node run.ts OUT name[,name] [key=value ...]. Keys go to the picture (size=800x500 spp=8 ...) except t=seconds and keep=1. Pictures are developed by the shared film step.
import { execFile, execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { build } from './build.ts';
import { PLACES } from './places.ts';
import './more.ts';
const LG = `${import.meta.dirname}/../living-ground`, out = process.argv[2]!, over = process.argv.slice(4).map(x => x.split('=')), get = (k: string, d: string) => over.find(o => o[0] === k)?.[1] ?? d; mkdirSync(out, { recursive: true });
export function picture(name: string, v: ReturnType<typeof build>, file: string, more: string[][]): void { const sc = `${file}.scene`, k: Record<string, string> = Object.fromEntries(Object.entries(v.view).map(([a, b]) => [a, Array.isArray(b) ? b.join(' ') : String(b)])); for (const [a, b] of more) k[a!] = b!.replace(/[x,]/g, ' '); v.scene.write(sc); writeFileSync(`${file}.view`, Object.entries(k).map(([a, b]) => `${a} ${b}`).join('\n')); const log = execFileSync(`${LG}/draw/target/release/living-draw`, [sc, `${file}.view`, `${file}.raw`]).toString().trim(); rmSync(sc); execFileSync('python3', [`${import.meta.dirname}/film.py`, `${file}.raw`, `${file}.png`, k.stops ?? '0', k.night ?? '0', k.band ?? '0', k.lift ?? '0.2']); console.log(`${name}: ${log}`); }
if (process.argv[1]!.endsWith('run.ts')) for (const name of process.argv[3] === 'all' ? Object.keys(PLACES) : process.argv[3]!.split(',')) { const f = PLACES[name]; if (!f) { console.log('no place', name); continue; } const t0 = performance.now(), v = build(f(), +get('t', '0')); console.log(name, `built in ${((performance.now() - t0) / 1000).toFixed(0)} s`, JSON.stringify(v.counts)); picture(name, v, `${out}/${get('as', name)}`, over.filter(o => !['t', 'as'].includes(o[0]!))); }
void execFile;
