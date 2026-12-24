// What a person typed, as a question: `ocean world with two suns`, `biggest galaxy`, `ringed
// planet warmer than 300 K`, `nearest black hole`. Words not understood are given back, so
// that the caller can treat the text as a name instead.
import type { Kind } from '../photometric/census/galaxy';
import type { Family } from '../names/pack';
import { CLOUDS, STARS } from '../contents/stars';
import { LANDMARKS, type Landmark, type WorldKind } from '../contents/systems';

export type Order = 'near' | 'bright' | 'faint' | 'big' | 'small' | 'hot' | 'cold' | 'heavy';
export type Prop = 'kelvin' | 'light' | 'mass' | 'radius' | 'moons' | 'suns' | 'far' | 'distance';
export type Aim = { of: 'galaxy'; kinds?: Kind[]; cluster?: boolean; hole?: boolean } | { of: 'thing'; families: readonly Family[] } | { of: 'world'; kinds?: WorldKind[]; moon?: boolean } | { of: 'place'; kind: Landmark['kind'] };
export interface Question {
  aim: Aim; order: Order;
  /** [least, most] in K, Suns or Earths (light, mass, radius of stars or worlds), AU, pc. */ range: Partial<Record<Prop, [number, number]>>;
  ringed?: boolean; life?: boolean; people?: boolean;
  /** Only bookmarked, visited, renamed. */ book?: 'mark' | 'visit' | 'name';
}
const G = (...kinds: Kind[]): Aim => ({ of: 'galaxy', ...kinds.length ? { kinds } : {} }), F = (...families: Family[]): Aim => ({ of: 'thing', families }), W = (...kinds: WorldKind[]): Aim => ({ of: 'world', ...kinds.length ? { kinds } : {} });
/** Longest first when matched. */
const AIMS: Record<string, Aim> = {
  galaxy: G(), 'barred spiral': G('barred spiral'), 'barred galaxy': G('barred spiral'), 'spiral': G('spiral', 'barred spiral'), 'elliptical': G('elliptical'), lenticular: G('lenticular'), 'irregular': G('irregular', 'clumpy'), merger: G('merger'), 'merging galaxy': G('merger'), 'colliding galaxy': G('merger'), 'compact galaxy': G('compact'),
  'cluster of galaxies': { of: 'galaxy', cluster: true }, 'galaxy cluster': { of: 'galaxy', cluster: true }, 'giant black hole': { of: 'galaxy', hole: true }, 'supermassive black hole': { of: 'galaxy', hole: true },
  star: F(...STARS.slice(0, 7)), sun: F(...STARS.slice(0, 7)), 'red dwarf': F('red dwarf'), 'brown dwarf': F('brown dwarf'), 'white dwarf': F('white dwarf'), 'neutron star': F('neutron star'), pulsar: F('neutron star'), 'black hole': F('black hole'), giant: F('giant'), 'red giant': F('giant'), 'blue giant': F('blue giant', 'great star'), supergiant: F('great star', 'blue giant'), hypergiant: F('great star'), 'great star': F('great star'), 'sunlike star': F('sunlike star'), 'sun like star': F('sunlike star'), 'yellow star': F('sunlike star'), 'white star': F('white star'),
  'star cluster': F('open cluster', 'globular cluster'), cluster: F('open cluster', 'globular cluster'), 'open cluster': F('open cluster'), 'globular cluster': F('globular cluster'), globular: F('globular cluster'),
  nebula: F(...CLOUDS), 'glowing nebula': F('glowing nebula'), 'bright nebula': F('glowing nebula'), 'planetary nebula': F('planetary nebula'), 'supernova remnant': F('supernova remnant'), remnant: F('supernova remnant'), 'dark nebula': F('dark nebula'),
  planet: W(), world: W(), moon: { of: 'world', moon: true }, 'gas giant': W('gas giant', 'hot giant'), 'giant planet': W('gas giant', 'hot giant', 'ice giant'), 'hot giant': W('hot giant'), 'hot jupiter': W('hot giant'), 'ice giant': W('ice giant'), 'gas dwarf': W('gas dwarf'), 'ocean world': W('ocean world'), 'ocean planet': W('ocean world'), 'water world': W('ocean world'), 'ice world': W('ice world'), 'ice planet': W('ice world'), 'frozen world': W('ice world'), 'lava world': W('lava world'), 'lava planet': W('lava world'), 'desert world': W('desert world'), 'desert planet': W('desert world'), 'steam world': W('steam world'), 'rock world': W('rock world'), 'rocky planet': W('rock world', 'desert world', 'lava world'),
  'ocean moon': { of: 'world', moon: true, kinds: ['ocean world'] }, 'ice moon': { of: 'world', moon: true, kinds: ['ice world'] }, 'lava moon': { of: 'world', moon: true, kinds: ['lava world'] },
  ...Object.fromEntries(LANDMARKS.map(k => [k, { of: 'place', kind: k }])), volcano: { of: 'place', kind: 'fire mountain' }, mountain: { of: 'place', kind: 'peak' },
};
const ORDERS: Record<string, Order> = { nearest: 'near', closest: 'near', near: 'near', brightest: 'bright', 'most luminous': 'bright', faintest: 'faint', dimmest: 'faint', biggest: 'big', largest: 'big', widest: 'big', smallest: 'small', hottest: 'hot', warmest: 'hot', coldest: 'cold', coolest: 'cold', heaviest: 'heavy', 'most massive': 'heavy' };
const NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'], num = (s: string) => { const i = NUMBERS.indexOf(s); return i >= 0 ? i : Number(s); };
const N = `(${NUMBERS.join('|')}|\\d{1,3})`, V = '(-?\\d{1,9}(?:\\.\\d{1,6})?(?:e\\d{1,2})?)', AIM_LIST = Object.keys(AIMS).sort((a, b) => b.length - a.length), ORDER_LIST = Object.keys(ORDERS).sort((a, b) => b.length - a.length);
const UNIT: Record<string, number> = { ly: 0.306601, 'light years': 0.306601, 'light year': 0.306601, pc: 1, parsecs: 1, parsec: 1, kpc: 1e3, mpc: 1e6 };
const plural = (w: string) => w === 'galaxy' || w.endsWith(' galaxy') ? `${w.slice(0, -1)}(?:y|ies)` : w.endsWith('nebula') ? `${w}(?:e|s)?` : w.endsWith('of galaxies') ? w.replace('cluster', 'clusters?') : `${w}s?`;

/** `rest`: words that were not understood. aim null: it names no kind of thing. */
export function read(text: string): { question: Question | null; rest: string } {
  let t = ` ${text.slice(0, 200).toLowerCase().replace(/[°,;?!]/g, ' ').replace(/-/g, ' ').replace(/\s+/g, ' ')} `;
  const range: Question['range'] = {}, take = (r: RegExp, f?: (m: RegExpExecArray) => void) => { const m = r.exec(t); if (!m) return false; f?.(m); t = `${t.slice(0, m.index)} ${t.slice(m.index + m[0].length)}`.replace(/\s+/g, ' '); return true; };
  const most = (p: Prop, v: number) => { range[p] = [range[p]?.[0] ?? -Infinity, v]; }, least = (p: Prop, v: number) => { range[p] = [v, range[p]?.[1] ?? Infinity]; };
  const kelvin = (v: string, u?: string) => u?.startsWith('c') ? Number(v) + 273.15 : Number(v);
  const q: Omit<Question, 'aim'> = { order: 'near', range };
  take(new RegExp(` (?:warmer|hotter|over|above) (?:than )?${V} ?(k|kelvin|c|celsius) `), m => least('kelvin', kelvin(m[1]!, m[2])));
  take(new RegExp(` (?:colder|cooler|under|below) (?:than )?${V} ?(k|kelvin|c|celsius) `), m => most('kelvin', kelvin(m[1]!, m[2])));
  take(new RegExp(` between ${V} and ${V} ?(k|kelvin|c|celsius) `), m => { range.kelvin = [kelvin(m[1]!, m[3]), kelvin(m[2]!, m[3])]; });
  take(new RegExp(` (?:within|closer than|nearer than) ${V} ?(light years?|ly|parsecs?|pc|kpc|mpc) `), m => most('distance', Number(m[1]) * UNIT[m[2]!]!));
  for (const [p, up, down] of [['mass', 'heavier|more massive', 'lighter|less massive'], ['radius', 'bigger|larger|wider', 'smaller|narrower'], ['light', 'brighter|more luminous', 'fainter|dimmer']] as const) {
    take(new RegExp(` (?:${up}) than (?:${V} )?(?:the )?(?:earth|sun|suns|earths) `), m => least(p, m[1] ? Number(m[1]) : 1)); take(new RegExp(` (?:${down}) than (?:${V} )?(?:the )?(?:earth|sun|suns|earths) `), m => most(p, m[1] ? Number(m[1]) : 1));
  }
  for (const p of ['suns', 'moons'] as const) { const s = p === 'suns' ? '(?:suns?|stars?)' : 'moons?'; take(new RegExp(` (?:with )?(?:at least|more than) ${N} ${s} `), m => least(p, num(m[1]!) + (m[0].includes('more') ? 1 : 0))); take(new RegExp(` with ${N} ${s} `), m => { range[p] = [num(m[1]!), num(m[1]!)]; }); if (p === 'moons') take(/ with (?:many )?moons /, m => least(p, m[0].includes('many') ? 4 : 1)); }
  take(/ (?:double|binary) (?=star)/, () => least('suns', 2));
  if (take(/ (?:with rings|ringed|with a ring) /)) q.ringed = true;
  if (take(/ (?:with life|living|inhabited|with (?:people|peoples)) /, m => { if (/people|inhabited/.test(m[0])) q.people = true; })) q.life = true;
  if (take(/ (?:my )?(?:bookmarks|bookmarked) /)) q.book = 'mark'; else if (take(/ (?:my )?visit(?:ed|s) /)) q.book = 'visit'; else if (take(/ (?:my )?renamed /)) q.book = 'name';
  if (take(/ hot (?!giant|jupiter)/)) least('kelvin', 400); if (take(/ (?:cold|frozen) (?!world)/)) most('kelvin', 200);
  for (const o of ORDER_LIST) if (take(new RegExp(` ${o} `), () => { q.order = ORDERS[o]!; })) break;
  let aim: Aim | null = null;
  for (const a of AIM_LIST) if (take(new RegExp(` ${plural(a)} `), () => { aim = AIMS[a]!; })) break;
  take(/ galax(?:y|ies) /);
  for (let i = 0; i < 6; i++) if (!take(/ (?:the|a|an|find|show|me|any|all|with|to|my|of|here|in|is|are|and|that|which) /)) break;
  if (!aim && q.ringed) aim = { of: 'world' };
  return { question: aim || q.book ? { ...q, aim: aim ?? { of: 'galaxy' } } : null, rest: t.trim() };
}
export { AIMS };
