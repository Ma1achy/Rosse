// From facts to a remark: which lines hold, which of them has not been said for a while, and the numbers in it. No chance but by address; no memory beyond one window of flights.
import { chance, pow } from '../record/num.ts';
import { facts, moons, world, WORLDS } from '../record/worlds.ts';
import { landing } from '../record/people.ts';
import type { Fault } from '../play/rocket.ts';
import { YEAR, FIRST, SLOT, type Baked, type Left, type Trip } from '../play/programme.ts';
import type { End } from '../play/flight.ts';
import { need, window } from '../play/needs.ts';
import { AFTER, FLAG, LEFT, PEOPLE, PLAN, SITE, TURN, WAIT, WENT, WORLD, type Remark } from './bank.ts';
export interface FlightFacts { no: number; before: number; goal: string; crew: number; faults: Fault[]; fins: number; boosters: number; struts: number; mass: number; end: End; high: number; highM: number; lasts: number; fastKm: number; push: number; turns: number; both: boolean; earlyBooster: boolean; boosterKm: number; burnKm: number; fire: number; parts: number; back: boolean; asked: number; gives: number; wayDays: number; year: number; fate: string; speed: number; short: number; home: boolean; foundKm: number; g: number }
export interface LeftFacts extends Left { ago: number; g: number }
const SMALL = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'], TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
export const words = (n: number): string => n < 0 || n > 999 || n % 1 ? group(n) : n < 20 ? SMALL[n]! : n < 100 ? TENS[Math.floor(n / 10)]! + (n % 10 ? '-' + SMALL[n % 10] : '') : `${SMALL[Math.floor(n / 100)]} hundred${n % 100 ? ' and ' + words(n % 100) : ''}`;
export const group = (x: number) => { const s = String(Math.round(x)); return s.length < 5 ? s : s.replace(/\B(?=(\d{3})+(?!\d))/g, ' '); };
const O: Record<string, string> = { one: 'first', two: 'second', three: 'third', five: 'fifth', eight: 'eighth', nine: 'ninth', twelve: 'twelfth' };
export const rank = (n: number): string => { if (n > 99) { const e = n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th'; return group(n) + e; } const w = words(n), i = w.lastIndexOf('-') + 1, last = w.slice(i); return w.slice(0, i) + (O[last] ?? (last.endsWith('y') ? last.slice(0, -1) + 'ieth' : last + 'th')); };
export const near = (x: number) => x >= 100 ? group(x) : x >= 10 ? String(Math.round(x)) : x >= 1 ? String(Math.round(x * 10) / 10) : String(Math.round(x * 100) / 100);
export const km = (x: number) => x < 1 ? `${group(Math.max(5, Math.round(x * 200) * 5))} metres` : `${near(x)} km`;
export const time = (s: number) => { s = Math.max(1, Math.round(s)); const m = Math.floor(s / 60), r = s % 60, a = m ? `${words(m)} minute${m > 1 ? 's' : ''}` : '', b = r ? `${words(r)} second${r > 1 ? 's' : ''}` : ''; return a && b ? `${a} and ${b}` : a || b; };
const Up = (s: string) => s.charAt(0).toUpperCase() + s.slice(1), called = (g: string) => g === 'hop' ? 'the top' : g === 'orbit' ? 'orbit' : world(g).name;
const yearOf = (slot: number) => Math.max(1, Math.floor((slot - FIRST) * SLOT / YEAR) + 1);
export function factsOf(x: Trip): FlightFacts {
  const f = x.flight, k = x.rocket, ev = (w: string, note = '') => f.events.find(e => e.what === w && (e.note ?? '').includes(note)), far = x.goal !== 'hop' && x.goal !== 'orbit';
  return { no: x.no, before: x.before, goal: x.goal, crew: k.crew, faults: k.faults, fins: k.fins, boosters: k.boosters?.n ?? 0, struts: k.struts, mass: k.mass / 1000, end: f.end, high: f.high / 1000, highM: Math.round(f.high), lasts: f.lasts, fastKm: f.fast / 1000, push: f.push, turns: f.turns, both: !!ev('part', 'both'), earlyBooster: !!ev('booster-off', 'still') && f.cause.startsWith('a booster'), boosterKm: (ev('booster-off')?.h ?? 0) / 1000, burnKm: (ev('burnout')?.h ?? 0) / 1000, fire: f.fire, parts: k.parts, back: k.back, asked: k.asked, gives: k.gives, wayDays: far ? need(x.goal).time / 86400 : 0, year: yearOf(x.slot), fate: x.after.fate, speed: x.after.speed, short: x.after.short, home: x.after.home, foundKm: x.foundKm, g: far ? world(x.goal).g : 9.81 };
}
function slotsOf(x: Trip, f: FlightFacts): Record<string, string> {
  const c = (w: string) => chance('say', x.slot, w), one = x.crew[0]!, up = x.flight.events.find(e => e.what === 'top'), o = x.flight.orbit, pieces = Math.round(f.mass * 6 + 40);
  const s: Record<string, string> = { no: group(f.no), before: words(f.before), rank: rank(f.before + 1), goal: called(f.goal), crew: words(f.crew), one, short: one.split(' ')[0]!, mass: near(f.mass), tall: near(x.rocket.height), struts: words(f.struts), boosters: words(f.boosters), fins: words(f.fins), finsMeant: words(f.fins + 1), over: `${Math.round(x.rocket.over * 20) * 5} per cent`, daysOut: f.wayDays > 400 ? `${near(f.wayDays / 365.25)} years` : `${words(Math.round(f.wayDays))} days`, parts: words(f.parts), asked: near(f.asked / 1000), gives: near(f.gives / 1000),
    high: km(f.high), highM: group(f.highM), time: time(f.lasts), east: km(Math.abs(x.flight.east) / 1000), fast: group(f.fastKm * 1000), fastK: near(f.fastKm), g: words(Math.round(f.push)), turnsTimes: f.turns < 2 ? 'once' : f.turns < 3 ? 'twice' : `${words(Math.floor(f.turns))} times`, bHigh: km(f.boosterKm), burn: km(f.burnKm), pieces: group(pieces), less: group(Math.round(pieces * (.4 + .4 * c('less')))), need: near(Math.max(1, 155 - f.high)), hopM: String(Math.round(3 + 14 * c('hop'))), upTime: time(up?.t ?? f.lasts / 2),
    found: x.found, foundKm: km(x.foundKm), down: near(x.flight.down), at: x.after.at === 'here' ? 'Here' : world(x.after.at).name, speed: near(x.after.speed), days: words(Math.round(x.after.days)), east2: km(1 + 60 * c('east2')), crater: near(1.6 + 1.1 * pow(Math.max(1e-3, x.after.speed * x.after.speed * 1000 / 1e6), .3)), rounds: group(o ? 3 * 86400 / o.period : 40), low: o ? near(o.low / 1000) : '', top: o ? near(o.high / 1000) : '', round: o ? near(o.period / 60) : '' };
  return s;
}
const fill = (text: string, s: Record<string, string>) => text.replace(/^(.*?\{One\}.*?)\{One\}/, '$1{Short}').replace(/\{(\w+)\}/g, (_, k: string) => { const low = k.charAt(0).toLowerCase() + k.slice(1), v = s[k] ?? s[low]; if (v === undefined) throw new RangeError(`no {${k}} for "${text}"`); return k === low ? v : Up(v); });
/** Lines that hold, most fitting first: a line with a condition is worth more than one that is always true. */
const holds = <T>(list: Remark<T>[], f: T, year: number, of?: string) => list.filter(r => (!r.of || r.of === of) && (!r.age || (r.age === 'late' ? year > 44 : year <= 40)) && (!r.if || r.if(f)));
export interface Said { plan: string; went: string; after: string }
/** Flights remembered when choosing a line. */ export const WINDOW = 40;
/** Remarks for a run of flights, in order. The choice depends only on the flights of the window each one lies in and the window before it, so any flight can be asked for alone (`remark`). */
export class Teller { private last = new Map<string, number>(); private n = 0; private told = '';
  private take<T>(list: Remark<T>[], f: T, year: number, key: string, of?: string): string {
    const l = holds(list, f, year, of); let best = l[0]!, top = -Infinity; for (const r of l) { const ago = this.n - (this.last.get(r.text) ?? -1e4), score = Math.min(ago, 90) * (r.if ? 1.35 : 1) + 22 * chance('line', key, r.text) - (/\{([Bb]efore|rank)\}/.test(r.text) && /\{([Bb]efore|rank)\}/.test(this.told) ? 120 : 0) - (/\{found\}/.test(r.text) ? 14 : 0); if (score > top) { top = score; best = r; } }
    this.last.set(best.text, this.n); this.told += best.text; return best.text; }
  tell(x: Trip): Said { this.n++; this.told = ''; const f = factsOf(x), s = slotsOf(x, f), k = String(x.slot), y = f.year; const said = { plan: fill(this.take(PLAN, f, y, k + 'p'), s), went: fill(this.take(WENT, f, y, k + 'w'), s), after: f.end === 'lost' ? '' : fill(this.take(AFTER, f, y, k + 'a'), s) }; return said; }
}
/** One flight's remarks, told by a teller who has heard the `WINDOW` flights before it and nothing else. */
export function remark(run: Trip[]): Said { const t = new Teller(); let out: Said = { plan: '', went: '', after: '' }; for (const x of run.slice(-WINDOW)) out = t.tell(x); return out; }
/** Pages that do not move: choose `n` different lines by address. */
function some<T>(list: Remark<T>[], f: T, year: number, n: number, key: string, of?: string) { return holds(list, f, year, of).map(r => ({ r, c: chance('page', key, r.text) - (r.if && !r.of ? .15 : 0) })).sort((a, b) => a.c - b.c).slice(0, n).map(x => x.r.text); }
export function ofLeft(l: Left, b: Baked): string[] {
  const now = yearOf(0), f: LeftFacts = { ...l, ago: now - l.year, g: world(l.world).g }, c = (w: string) => chance('left', l.slot, w), here = b.left.filter(q => q.world === l.world && q.flag), n = here.findIndex(q => q.slot === l.slot) + 1;
  const s: Record<string, string> = { no: group(l.no), at: l.world === 'here' ? 'Here' : l.world === 'lamp' ? 'Big Lamp' : world(l.world).name, year: String(l.year), ago: f.ago < 1 ? 'some' : words(f.ago), before: words(l.before), speed: near(l.speed), steps: group(200 + 1900 * c('steps')), slope: words(Math.round(12 + 16 * c('slope'))), drove: words(Math.round(3 + 40 * c('drove'))), crater: near(1.6 + 1.1 * pow(Math.max(1e-3, l.speed * l.speed / 1000), .3)), depth: group(20 + 1400 * c('depth')), spin: words(Math.round(2 + 50 * c('spin'))), fetched: String(Math.min(now, l.year + 1 + Math.floor(3 * c('fetched')))), n: words(Math.max(1, n)), all: words(Math.max(1, here.length)), worlds: words(worldsWithFlag(b)), speedNote: l.before ? `at the ${rank(l.before + 1)} try` : 'at the first try' };
  const lines = some(LEFT, f, 61, 2, String(l.slot)); if (l.flag) lines.push(...some(FLAG, f, 61, 1, 'f' + l.slot)); return lines.map(t => fill(t, s));
}
export const worldsWithFlag = (b: Baked) => new Set(b.left.filter(l => l.flag).map(l => l.world)).size;
export function ofWorld(id: string, b: Baked, n = 3): string[] {
  const w = world(id), F = facts(w), first = b.firsts.find(q => q.goal === id), l = b.left.filter(q => q.world === id), here = facts(world('here')), s: Record<string, string> = { landed: words(l.filter(q => !['passed', 'adrift'].includes(q.fate)).length), someone: group(l[0]?.no ?? 261), first: String(first?.year ?? 1), flown: words(9 + Math.round(12 * chance('arches'))), passed: words(l.filter(q => q.fate === 'passed').length), sunk: words(l.filter(q => q.fate === 'sunk').length), tries: words(b.tries[id] ?? 0), ago: words(61), bulge: near(here.flat * world('here').R * 2 / 3 / 1000 / 2), earths: words(Math.round(F.mass / here.mass)), pipdays: words(Math.round(facts(world('pip')).year / 86400)), drop: words(Math.round(Math.sqrt(2 * 1.5 / world('crumb').g))) };
  return some(WORLD, undefined as never, 61, n, id, id).map(t => fill(t, s));
}
const plain = (b: Baked): Record<string, string> => ({ fall: near(landing(9.81, facts(world('here')).air)), bounce: 'four', worlds: words(worldsWithFlag(b)), flights: group(b.flights), bakery: words(Math.round((b.ends.tipped ?? 0) / 40)), upside: 'eleven' });
export const ofPeople = (b: Baked, page: number, n = 3) => some(PEOPLE, undefined as never, 61, 99, 'people').slice(page * n, page * n + n).map(t => fill(t, plain(b)));
export const ofSite = (b: Baked, page: number, n = 3) => some(SITE, undefined as never, 61, 99, 'site').slice(page * n, page * n + n).map(t => fill(t, plain(b)));
export function ofWait(id: string, t: number, b: Baked): string { const q = window(id, t), n = need(id); const s: Record<string, string> = { goal: world(id).name, wait: words(Math.round(q.wait / 86400)), every: words(Math.round(q.every / 86400)), days: words(Math.round(n.time / 86400)), cost: 'three', built: words(Math.max(1, Math.round((b.tries[id] ?? 1) / 25 * q.every / YEAR))), stay: words(Math.round(q.every / 86400 * .6)) };
  const now = q.wait / q.every < .02 || q.wait / q.every > .98, l = WAIT.filter(r => now === r.text.includes('is now, give or take')); return fill(l[Math.floor(chance('wait', id, Math.floor(t / 864000)) * l.length)]!.text, s); }
export const turns = () => TURN;
void moons; void WORLDS;
