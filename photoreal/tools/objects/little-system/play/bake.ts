// Works out the story before the clock's zero, once, and writes programme.json. The same seed gives the same file.
import { writeFileSync } from 'node:fs';
import { FIRST, GOALS, SLOT, YEAR, goalOf, reached, trip, used, type Baked } from './programme.ts';
const b: Baked = { version: 1, flights: 0, tries: {}, done: {}, ends: {}, firsts: [], left: [], spent: 0, longest: { slot: 0, no: 0, before: 0, year: 0 } }, yearOf = (s: number) => (s - FIRST) * SLOT / YEAR; let now = FIRST; const open = (g: string) => GOALS.some(q => q.id === g && yearOf(now) >= q.from && (!q.after || b.done[q.after])), done = (g: string) => !!b.done[g];
const t0 = performance.now();
for (let s = FIRST; s < 0; s++) if (used(s)) { now = s;
  const g = goalOf(s, open, done), before = b.tries[g] ?? 0, x = trip(s, g, before, ++b.flights), year = Math.floor(yearOf(s)) + 1; b.tries[g] = before + 1; b.ends[x.flight.end] = (b.ends[x.flight.end] ?? 0) + 1; if (x.flight.end === 'orbit') b.spent += 1 + Math.min(2, x.rocket.stages.length - 2);
  if (reached(x)) { if (!b.done[g]) b.firsts.push({ goal: g, slot: s, no: x.no, before, year }); b.done[g] = (b.done[g] ?? 0) + 1; }
  const a = x.after; if (['landed', 'tipped', 'roof', 'hard', 'passed', 'adrift', 'sunk', 'swallowed'].includes(a.fate) || a.fate === 'home' && a.flag) b.left.push({ slot: s, no: x.no, before, year, goal: g, world: a.at, fate: a.fate, lat: a.lat, lon: a.lon, speed: Math.round(a.speed * 10) / 10, crew: x.rocket.crew, flag: a.flag });
}
writeFileSync(new URL('./programme.json', import.meta.url), JSON.stringify(b)); const count: Record<string, number> = {}; for (const l of b.left) count[`${l.world} ${l.fate}`] = (count[`${l.world} ${l.fate}`] ?? 0) + 1;
console.log(((performance.now() - t0) / 1000).toFixed(0), 's', b.flights, 'flights', b.tries, b.done, b.ends); for (const f of b.firsts) console.log(f.goal, 'year', f.year, 'flight', f.no, 'after', f.before); console.log(count);
