// Prints the table of places for the board. node board.ts
import { readFileSync, readdirSync } from 'node:fs'; import { facts } from '../worlds/check.ts';
const D = import.meta.dirname + '/records/'; console.log('| Place | What it is | Pull | Air, bar | Warmth, C | Day, h | Light |\n|---|---|---|---|---|---|---|');
for (const f of readdirSync(D).filter(f => f.endsWith('.json') && !f.startsWith('tmp-'))) { const w = JSON.parse(readFileSync(D + f, 'utf8')), q = facts(w); console.log(`| ${w.name} | ${w.see} | ${(q.g / 9.81).toFixed(2)} | ${w.air.p} ${Object.keys(w.air.mix).join(' ')} | ${w.T} | ${w.body.locked ? 'fixed sun' : w.body.day} | ${w.stars[0]?.kind ?? 'no sun'} |`); }
