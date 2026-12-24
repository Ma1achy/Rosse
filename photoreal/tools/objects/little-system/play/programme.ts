// The program: which rocket goes when, from the clock and a seed, and what became of it. Launch slots are numbered from the first launch; whether a slot is used, what for, and how the
// rocket is built are chances by address, so any one flight can be asked for directly. Only the story before the clock's zero remembers (a goal opens when the one before it was reached);
// that story is worked out once (`bake.ts`) and kept in programme.json. After zero nothing opens any more, so a day a thousand years on costs one flight, not a thousand years of them.
import { between, chance, clamp, cos, exp, log, pow, sin, PI, pick } from '../record/num.ts';
import { facts, mu, world, WORLDS } from '../record/worlds.ts';
import { crewName, HABIT, landing } from '../record/people.ts';
import { need, window } from './needs.ts';
import { rocket, type Rocket } from './rocket.ts';
import { fly, type Flight } from './flight.ts';
export const SEED = 'little', YEARS = 61, DAY = 1 / (1 / world('here').day - 1 / facts(world('here')).year), YEAR = facts(world('here')).year;
/** One slot is two of Here's sunrises; the hour is a little after dawn at the site. */ export const SLOT = 2 * DAY, FIRST = -Math.floor(YEARS * YEAR / SLOT), DAWN = .27 * DAY;
export const when = (slot: number) => slot * SLOT + DAWN + between(0, .06 * DAY, SEED, 'hour', slot);
export const slotAt = (t: number) => Math.floor(t / SLOT);
const age = (slot: number) => (slot - FIRST) / -FIRST;
/** Share of slots used: a few a year at first, two hundred now. */ export const busy = (slot: number) => slot < FIRST ? 0 : clamp(.012 + .27 * pow(clamp(age(slot), 0, 1), 1.6), 0, .282);
export const used = (slot: number) => slot === FIRST || slot >= FIRST && chance(SEED, 'slot', slot) < busy(slot);
/** Goals in the order they were thought of, with what must have been reached first. `again` once reached, how often they go back. */
export const GOALS: { id: string; /** year it was first thought of */ from: number; after: string | null; again: number; /** flights a year at the peak, about */ want: number }[] = [
  { id: 'hop', from: 0, after: null, again: .12, want: 1 }, { id: 'orbit', from: 2, after: 'hop', again: .8, want: 1.2 }, { id: 'nearly', from: 7, after: 'orbit', again: .55, want: 1 }, { id: 'second', from: 10, after: 'nearly', again: .35, want: .8 }, { id: 'regret', from: 14, after: 'second', again: .6, want: 2 }, { id: 'crumb', from: 18, after: 'regret', again: .5, want: 2 },
  { id: 'further', from: 15, after: 'second', again: 1, want: 2.4 }, { id: 'elbow', from: 19, after: 'further', again: .4, want: 1.6 }, { id: 'crisp', from: 22, after: 'crumb', again: .4, want: 1 }, { id: 'also', from: 24, after: 'elbow', again: .25, want: 1 }, { id: 'goodness', from: 28, after: 'elbow', again: .5, want: 1.2 }, { id: 'pip', from: 32, after: 'goodness', again: .4, want: 1.2 }, { id: 'lump', from: 33, after: 'goodness', again: .4, want: 1.2 },
  { id: 'bath', from: 34, after: 'goodness', again: .9, want: 1.6 }, { id: 'slip', from: 38, after: 'pip', again: .5, want: 1 }, { id: 'ouch', from: 42, after: 'bath', again: .5, want: .9 }, { id: 'enough', from: 47, after: 'bath', again: .5, want: .9 },
];
/** Which goal a slot serves, given what is open and what has been reached. */
export function goalOf(slot: number, open: (id: string) => boolean, done: (id: string) => boolean): string {
  let sum = 0, got = 'hop'; const t = when(slot); for (const g of GOALS) { if (!open(g.id)) continue; let w = g.want * (done(g.id) ? g.again : 1); const far = g.id !== 'hop' && g.id !== 'orbit' && world(g.id).parent !== 'here'; if (far) { const o = Math.abs(window(g.id, t).off); w *= 14 * exp(-((o / .035) ** 2)); } if (w < 1e-3) continue; sum += w; if (chance(SEED, 'goal', slot, g.id) * sum < w) got = g.id; } return got;
}
export type Fate = 'round' | 'landed' | 'tipped' | 'roof' | 'hard' | 'passed' | 'adrift' | 'sunk' | 'swallowed' | 'home' | 'stranded' | 'docked' | 'none';
export interface After { fate: Fate; /** worlds reached */ at: string; /** m/s at touching */ speed: number; lat: number; lon: number; /** days on the way */ days: number; /** what the fuel said */ short: number; note: string; home: boolean; flag: boolean }
/** What followed once in orbit: fuel against need, then a landing by true sums. ROUGH: errors of aim are bells whose widths are typed here. */
export function onward(k: Rocket, f: Flight, slot: number): After {
  const c = (w: string) => chance(SEED, 'on', slot, w), out: After = { fate: 'none', at: 'here', speed: 0, lat: 0, lon: 0, days: 0, short: 0, note: '', home: false, flag: false };
  if (f.end === 'lost') return { ...out, fate: 'adrift', at: 'lamp', note: 'on its own way round Big Lamp' }; if (f.end !== 'orbit') return out;
  if (k.goal === 'orbit') { const dock = c('dock') < .22 && age(slot) > .3; return { ...out, fate: dock ? 'docked' : 'round', speed: dock ? .3 + 3.4 * c('bump') : 0, home: !k.faults.includes('ladder') || c('l') < .5, note: dock ? 'joined the station' : 'went round' }; }
  const n = need(k.goal), w = world(k.goal), S = facts(w), sloppy = 1 + .10 * k.reckless * (c('aim') + c('aim2')), all = n.out + n.stop + n.down, have = (k.back ? all + n.up + n.home : all) * 1.05 * (k.faults.includes('hose') ? .8 : 1) * (k.faults.includes('heavy') ? .86 : 1);
  out.days = n.time / 86400; out.at = k.goal; const spent = (n.out + n.stop) * sloppy;
  if (have < n.out * sloppy) return { ...out, fate: 'adrift', at: 'here', short: n.out * sloppy - have, note: 'ran dry on the way out' }; if (have < spent || c('miss') < .10 * k.reckless) return { ...out, fate: 'passed', short: Math.max(0, spent - have), note: 'went by' };
  if (k.goal === 'goodness') return { ...out, fate: 'swallowed', note: 'went into the clouds', lat: 60 * (c('lat') - .5), lon: 360 * c('lon') };
  out.lat = Math.round((c('lat') - .5) * 900) / 10; out.lon = Math.round((c('lon') - .5) * 3600) / 10; const left = have - spent - n.down * sloppy;
  // the last metres: they stop too high, or not quite; the drop does the rest
  const high = Math.abs(between(-1, 1, SEED, slot, 'hi') + between(-1, 1, SEED, slot, 'hi2')) * 17 * k.reckless * (left < 0 ? 4 : 1), drop = Math.sqrt(2 * w.g * high) + Math.max(0, -left) * .5; let speed = drop; if (S.pressure > 3e4) speed = landing(w.g, S.air) * (.3 + .3 * c('sh')); if (k.faults.includes('order-chute')) speed *= 1.5; out.speed = Math.min(speed, S.pressure > 3e4 ? landing(w.g, S.air) : 58);
  const slope = 25 * c('slope') * c('slope2'), side = 4 * c('side') * k.reckless; const wet = (k.goal === 'bath' && c('sea') < .8) || (k.goal === 'regret' && c('sea') < .35);
  if (wet) return { ...out, fate: 'sunk', flag: false, note: k.goal === 'bath' ? 'landed on the sea and later in it' : 'landed on the acid' };
  out.flag = true; out.home = k.back && left > (n.up + n.home) * .8 && out.speed < 14 && !k.faults.includes('ladder');
  if (out.speed > 30) { out.fate = 'hard'; out.home = false; out.note = 'arrived all at once'; } else if (out.speed > 9 || slope + side * 3 > 14) { out.fate = c('roof') < .35 ? 'roof' : 'tipped'; out.home = false; out.note = out.fate === 'roof' ? 'came to rest on its roof' : 'lies on its side'; }
  else { out.fate = out.home ? 'home' : 'landed'; out.note = out.home ? 'came back' : 'still there'; } return out;
}
/** Where the crew were found after a flight that did not leave. Always whole, always waving. */
export const PLACES = ['up a tree', 'in the reed bed', 'on the roof of the hall', 'in a crater of their own size', 'in the harbour, afloat', 'on the wrong side of the hill', 'in a hay cart', 'on top of the water tower', 'in the next village, at lunch', 'on a sandbank', 'inside the scrapyard, on the correct shelf', 'in the net that had been put up for birds', 'on the beach, facing the wrong way', 'in a pear tree', 'on the runway, applauding', 'in the pond behind the hall'] as const;
export interface Trip { slot: number; t: number; no: number; goal: string; before: number; rocket: Rocket; flight: Flight; after: After; crew: string[]; found: string; foundKm: number }
/** One flight, whole. `before`: tries at this goal before it. */
export function trip(slot: number, goal: string, before: number, no: number, keep = 0): Trip {
  const years = age(slot), k = rocket(goal, Math.min(before, 14), `${SEED}/${slot}`, { ...HABIT, recklessness: clamp(1.05 - .3 * years, .7, 1.1) }), f = fly(k, keep), a = onward(k, f, slot);
  return { slot, t: when(slot), no, goal, before, rocket: k, flight: f, after: a, crew: Array.from({ length: k.crew }, (_, i) => crewName(SEED, slot, i)), found: pick(PLACES, SEED, slot, 'found'), foundKm: Math.round(Math.max(.1, Math.abs(f.east) / 1000 + 3 * chance(SEED, slot, 'km')) * 10) / 10 };
}
/** Reached: what counts as having done it, by the Tupple's own rules. */
export const reached = (x: Trip) => x.goal === 'hop' ? x.flight.high > 1e4 : x.goal === 'orbit' ? x.flight.end === 'orbit' : x.goal === 'goodness' ? x.after.fate === 'swallowed' : ['landed', 'tipped', 'roof', 'hard', 'home', 'sunk'].includes(x.after.fate);
export interface Baked { version: 1; flights: number; tries: Record<string, number>; done: Record<string, number>; ends: Record<string, number>; firsts: { goal: string; slot: number; no: number; before: number; year: number }[]; left: Left[]; spent: number; longest: { slot: number; no: number; before: number; year: number } }
/** What stands or drifts out there. */
export interface Left { slot: number; no: number; before: number; year: number; goal: string; world: string; fate: Fate; lat: number; lon: number; speed: number; crew: number; flag: boolean }
/** Slots with a flight between two moments after zero. */
export function coming(from: number, count: number): number[] { const out: number[] = []; for (let s = Math.max(FIRST, slotAt(from)); out.length < count; s++) if (used(s) && when(s) >= from) out.push(s); return out; }
/** A flight after the clock's zero: tries before it are the baked ones and the uses of the same goal since, counted without flying them. */
export function live(slot: number, b: Baked, keep = .5): Trip { const open = (g: string) => GOALS.some(q => q.id === g && (!q.after || b.done[q.after])), done = (g: string) => !!b.done[g]; const goal = goalOf(slot, open, done); let same = b.tries[goal] ?? 0, no = b.flights + 1; for (let s = Math.max(0, slot - 4000); s < slot; s++) if (used(s)) { no++; if (goalOf(s, open, done) === goal) same++; } return trip(slot, goal, same, no, keep); }
void cos; void log; void sin; void PI; void mu; void WORLDS;
