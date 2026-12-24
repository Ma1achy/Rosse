// flight.ts SLOT|find:END[:N] OUT.txt : one flight's rocket and path for the drawing program, and its remarks on the screen. find:spun:2 takes the third such flight after the clock's zero.
import { readFileSync, writeFileSync } from 'node:fs';
import { coming, live, type Baked, type Trip } from '../play/programme.ts';
import { remark } from '../say/say.ts';
import { rocket } from '../play/rocket.ts';
import { fly } from '../play/flight.ts';
const b = JSON.parse(readFileSync(new URL('../play/programme.json', import.meta.url), 'utf8')) as Baked; const [what, out] = process.argv.slice(2) as [string, string]; let x: Trip;
if (what.startsWith('find:')) { const [, end, nth, more] = what.split(':'); let n = Number(nth ?? 0); const all = coming(0, 700); let got: Trip | undefined; for (const s of all) { const t = live(s, b, .1); if (t.flight.end === end && (!more || t.rocket.faults.includes(more as never)) && n-- === 0) { got = t; break; } } if (!got) throw new Error('none'); x = got; } else x = live(Number(what), b, .1);
void rocket; void fly; const k = x.rocket, f = x.flight, l: string[] = [`rocket ${k.goal} ${k.mass} ${k.height} ${k.fins} ${k.finSpan} ${k.struts} ${k.seed} ${k.crew}`]; for (const s of k.stages) l.push(`stage ${s.use} ${s.r} ${s.len} ${s.engines} ${s.fuel} ${s.prop} ${s.thrust}`); if (k.boosters) l.push(`booster ${k.boosters.n} ${k.boosters.stage.r} ${k.boosters.stage.len} ${k.boosters.stage.thrust}`); for (const q of k.faults) l.push(`fault ${q}`);
for (const p of f.path) if (p.t < 240) l.push(`at ${p.t.toFixed(2)} ${p.h.toFixed(2)} ${p.east.toFixed(2)} ${p.lean.toFixed(4)} ${p.bend.toFixed(4)} ${p.thrust.toFixed(0)} ${p.stage} ${p.boosters}`); for (const e of f.events) l.push(`event ${e.what} ${e.t} ${e.h.toFixed(1)}`); writeFileSync(out, l.join('\n') + '\n');
const run = coming(0, 2000).filter(s => s <= x.slot).slice(-12).map(s => s === x.slot ? x : live(s, b, 0)); const r = remark(run); console.log(JSON.stringify({ slot: x.slot, no: x.no, goal: x.goal, end: f.end, faults: k.faults, fate: x.after.fate, high: Math.round(f.high), lasts: f.lasts, turns: f.turns, height: k.height, boosters: k.boosters?.n ?? 0, ...r }));
