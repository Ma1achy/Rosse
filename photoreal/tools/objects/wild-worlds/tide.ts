// The tide comes in and the forest folds, hours in seconds: node tide.ts OUT [frames=96] [size=960x540] [spp=8] [from=0] [to=frames] [step=1]
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { smooth } from '../living-ground/kit.ts';
import { keepIn } from '../living-ground/store.ts';
import type { Opt } from './places.ts';
import { words } from './run.ts';
import { HERE, view } from './views.ts';
/** Water, m, and how far the trees are shut, at t 0..1. The trees begin before the water reaches them: they are shut when it is at a third of its height. */
export const tideAt = (t: number, high = 13): { tide: number; fold: number } => { const a = Math.min(1, Math.max(0, (t - 0.12) / 0.80)); return { tide: -1.2 + (high + 1.2) * (0.5 - 0.5 * Math.cos(Math.PI * a)), fold: smooth(0.05, 0.50, t) }; };
if (process.argv[1]?.endsWith('tide.ts')) {
  const out = process.argv[2]!, o = Object.fromEntries(process.argv.slice(3).map(x => x.split('='))) as Opt, N = +(o.frames ?? 96), size = o.size ?? '960x540', lg = HERE + '/../living-ground'; mkdirSync(out, { recursive: true }); keepIn(HERE + '/out/grown');
  for (let f = +(o.from ?? 0); f < +(o.to ?? N); f += +(o.step ?? 1)) { const b = `${out}/${String(f).padStart(4, '0')}`; if (existsSync(b + '.png')) continue; const q = tideAt(f / (N - 1)), r = view('ebb-wide', { size, tide: q.tide.toFixed(3), fold: q.fold.toFixed(4), film: String(f / 24) }); r.scene.write(b + '.scene'); writeFileSync(b + '.view', words({ ...r.view, spp: +(o.spp ?? 8), time: f / 24, seed: 1 + f })); execFileSync(`${lg}/draw/target/release/living-draw`, [b + '.scene', b + '.view', b + '.raw']); execFileSync('python3', [`${lg}/develop.py`, b + '.raw', b + '.png', String(r.view.stops ?? 0), '0', '0.22', '0', '0']); for (const e of ['.scene', '.view', '.raw']) rmSync(b + e); }
}
