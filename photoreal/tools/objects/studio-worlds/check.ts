// The atlas's own checker over these places. node check.ts
import { readFileSync, readdirSync } from 'node:fs';
import { all, type World } from '../worlds/record.ts';
import { facts, idle, open, together } from '../worlds/check.ts';
const D = import.meta.dirname + '/records/', ws = readdirSync(D).filter(f => f.endsWith('.json') && !f.startsWith('tmp-')).map(f => JSON.parse(readFileSync(D + f, 'utf8')) as World); let bad = 0;
for (const w of ws) { const f = facts(w); if (process.argv[2]) console.log(w.id.padEnd(10), `g ${(f.g / 9.81).toFixed(2)}  bare ${(f.bare - 273).toFixed(0)}  T ${w.T}  year ${f.year.toFixed(0)} d  day ${w.body.day.toFixed(0)} h  tide ${f.tide.toFixed(2)} m  sun ${f.sunWide.toFixed(2)} deg  light ${f.light.toFixed(2)}  grip ${f.grip.toFixed(1)}`); for (const x of open(w)) { console.log(w.id, x.rule, x.says); bad++; } for (const x of idle(w)) { console.log(w.id, 'owns', x, 'but does not break it'); bad++; } }
const T = together([...all(), ...ws]).filter(s => ws.some(w => s.includes(w.id))); for (const t of T) { console.log(t); if (!t.startsWith('close')) bad++; } console.log(ws.length, 'places,', bad, 'faults'); process.exitCode = bad ? 1 : 0;
