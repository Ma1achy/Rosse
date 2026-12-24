// Hands the worlds' numbers and reflectances to the drawing program, at the wavelengths its materials use. Colours are not passed on, only spectra.
import { writeFileSync, mkdirSync } from 'node:fs';
import { FACE, STUFF, blend, giant, iodine, reflect, column } from '../record/chemistry.ts';
import { WORLDS, facts, world } from '../record/worlds.ts';
import { SIGHTS } from '../record/landmarks.ts';
const K = [.35, .47, .55, .64, .85, 1.65, 2.2, 10.6], out: string[] = [], row = (f: (u: number) => number) => K.map(u => f(u).toFixed(4)).join(' ');
for (const w of WORLDS) { if (!w.parent) continue; const F = facts(w), f = FACE[w.id]; out.push(`world ${w.id} ${w.R} ${w.g} ${F.flat} ${F.T} ${F.H} ${F.pressure} ${w.name.replace(/ /g, '_')}`);
  if (f) { out.push('bright ' + row(u => blend(f.bright, u)), 'dark ' + row(u => blend(f.dark, u))); if (f.caps) out.push('cap ' + row(u => blend(f.caps!, u))); if (f.sea) out.push('sea ' + row(u => reflect(f.sea!, u))); } else out.push('bright ' + row(giant), 'dark ' + row(u => giant(u) * (u < .6 ? .8 : .62)));
  for (const s of SIGHTS) if (s.world === w.id) out.push(`sight ${s.shape} ${s.lat} ${s.lon} ${s.size} ${s.height}`); }
out.push('iodine ' + row(u => iodine(u) * column('regret', 'I2'))); for (const k in STUFF) out.push(`stuff ${k} ${row(u => reflect(k, u))}`); void world;
mkdirSync(new URL('../out/', import.meta.url), { recursive: true }); writeFileSync(new URL('../out/faces.txt', import.meta.url), out.join('\n') + '\n');
