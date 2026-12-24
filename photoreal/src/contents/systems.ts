// The bodies of a star, and places on them. A STAND-IN for the star system record planned in
// docs/modules.md, 4.3 (its generator is Python, on another branch): companions, planets,
// moons, rings and landmarks from the star alone, with shares that are right to a factor of
// about two (from memory). No orbits: distances and warmth only, which is what search asks.
import { child, uniform, type Name } from '../photometric/census/chance';
import { exp, log, pow } from '../universe/det';
import { FAMILIES } from '../names/pack';
import { between, type Thing } from './stars';

export type WorldKind = 'lava world' | 'rock world' | 'desert world' | 'ocean world' | 'steam world' | 'ice world' | 'gas dwarf' | 'ice giant' | 'gas giant' | 'hot giant';
export interface World {
  name: Name; kind: WorldKind; /** Earths. */ mass: number; radius: number;
  /** Mean at the surface, or at 1 bar; K. */ kelvin: number;
  /** Orbit: AU round the star, 1000 km round a planet. */ far: number;
  /** Share of the light sent back. */ bright: number;
  water: number; rings: boolean; moons: World[];
  /** Only with `imaginedLife`, `imaginedPeople`. */ life: boolean; people: boolean;
}
export interface Sun { mass: number; light: number; kelvin: number; /** AU from the first; 0 for the first. */ far: number; dead: boolean }
export interface System { suns: Sun[]; worlds: World[] }
export interface Imagined { life?: boolean; people?: boolean }
export const LANDMARKS = ['crater', 'range', 'peak', 'canyon', 'plain', 'sea', 'bay', 'island', 'dunes', 'ice field', 'storm', 'fire mountain'] as const;
export interface Landmark { kind: typeof LANDMARKS[number]; /** Degrees. */ lat: number; lon: number; /** km across. */ size: number }

const SMALL: Record<string, number> = { 'great star': 0.02, 'blue giant': 0.05, 'giant': 1, 'white star': 1, 'yellow-white star': 2.6, 'sunlike star': 3.4, 'red dwarf': 2.8, 'brown dwarf': 0.7, 'black hole': 0.03, 'neutron star': 0.03, 'white dwarf': 0.5 };
const PAIRS: Record<string, number> = { 'great star': 0.75, 'blue giant': 0.7, 'giant': 0.4, 'white star': 0.5, 'yellow-white star': 0.45, 'sunlike star': 0.4, 'red dwarf': 0.25, 'brown dwarf': 0.12, 'black hole': 0.2, 'neutron star': 0.1, 'white dwarf': 0.25 };
export const MOST_WORLDS = 10;

function kindOf(mass: number, kelvin: number, water: number): WorldKind {
  if (mass > 60) return kelvin > 900 ? 'hot giant' : 'gas giant';
  if (mass > 9) return kelvin > 900 ? 'hot giant' : mass > 40 ? 'gas giant' : 'ice giant';
  if (mass > 4.5) return 'gas dwarf';
  if (kelvin > 1100) return 'lava world';
  if (water > 0.35) return kelvin > 390 ? 'steam world' : kelvin > 262 ? 'ocean world' : 'ice world';
  return kelvin < 170 ? 'ice world' : water > 0.05 && kelvin > 250 && kelvin < 340 ? 'desert world' : kelvin > 340 || mass < 0.3 ? 'rock world' : 'desert world';
}
const sizeOf = (m: number, kind: WorldKind, u: number) => kind === 'hot giant' && m > 60 ? 12 + 6 * u : m > 60 ? 10 + 2.5 * u : m > 9 ? 3.6 + 1.2 * u + m / 30 : m > 4.5 ? 2 + 0.9 * u : (kind === 'ocean world' || kind === 'ice world' || kind === 'steam world' ? 1.08 : 1) * pow(m, 0.28);

function world(name: Name, mass: number, far: number, flux: number, imagined: Imagined, moonOf: number, ice: boolean): World {
  const u = (l: number) => uniform(name, l), water = ice ? 0.3 + 0.7 * u(1) : u(1) < 0.34 ? 0.35 + 0.65 * u(2) : 0.12 * u(2);
  const cold = 278.6 * Math.sqrt(Math.sqrt(flux)), bright0 = mass > 4.5 ? 0.45 : cold < 180 && water > 0.3 ? 0.4 + 0.5 * u(3) : 0.08 + 0.35 * u(3);
  // air warms: more on heavier worlds
  const held = mass > 0.25 && mass < 4.5 && cold < 700 ? u(4) * u(4) * Math.min(1, mass) : 0, kelvin = Math.max(24, cold * Math.sqrt(Math.sqrt(1 - bright0)) * (1 + 0.9 * held) + (moonOf > 60 ? 25 * u(5) : 0)), kind = kindOf(mass, kelvin, water);
  const w: World = { name, kind, mass, radius: sizeOf(mass, kind, u(6)), kelvin, far, bright: bright0, water, rings: mass > 9 ? u(7) < 0.34 : u(7) < 0.02 && !moonOf, moons: [], life: false, people: false };
  const mild = kind === 'ocean world' && kelvin < 330 && mass > 0.2;
  w.life = !!imagined.life && mild && u(8) < 0.35; w.people = !!imagined.people && !!imagined.life && w.life && u(9) < 0.06;
  if (!moonOf) {
    const n = mass > 60 ? 2 + Math.floor(5 * u(10)) : mass > 9 ? 1 + Math.floor(4 * u(10)) : u(10) < 0.35 && mass > 0.1 ? 1 + (u(11) < 0.15 ? 1 : 0) : 0;
    for (let i = 0; i < n; i++) { const c = child(name, 40 + i); w.moons.push(world(c, mass > 9 ? between(3e-5, 0.06 * Math.min(1, mass / 300) + 1e-4, Math.sqrt(uniform(c, 20))) : mass * between(1e-5, 0.013, uniform(c, 20)), (mass > 9 ? 250 : 60) * pow(1.75, i) * (1 + 0.4 * uniform(c, 21)), flux, imagined, mass, flux < 0.3)); }
  }
  return w;
}
export const sunsOf = (s: Thing): number => { const u = uniform(s.name, 200); const p = PAIRS[s.inner.family] ?? 0; return u < p * 0.18 ? 3 : u < p ? 2 : 1; };
export function systemOf(s: Thing, imagined: Imagined = {}): System {
  const f = s.inner.family, u = (l: number) => uniform(s.name, l), suns: Sun[] = [{ mass: s.mass, light: s.light, kelvin: s.kelvin, far: 0, dead: FAMILIES.indexOf(f) >= 8 }], n = sunsOf(s);
  for (let i = 1; i < n; i++) {
    const m = Math.max(0.08, Math.min(8, s.mass) * (0.12 + 0.86 * u(200 + 3 * i))), light = m < 0.43 ? 0.23 * pow(m, 2.3) : pow(m, m < 2 ? 4 : 3.5), r = pow(m, m < 1 ? 0.85 : 0.6);
    suns.push({ mass: m, light, kelvin: 5772 * Math.sqrt(Math.sqrt(light) / r), far: i === 1 ? between(0.05, 3000, u(201 + 3 * i)) : between(4000, 20000, u(201 + 3 * i)), dead: false });
  }
  const worlds: World[] = [], pair = n > 1 && suns[1]!.far < 1, light = Math.max(1e-6, s.light + (pair ? suns[1]!.light : 0)), snow = 2.7 * Math.sqrt(light);
  let mean = SMALL[f] ?? 0, count = 0, q = u(210), p = exp(-mean), sum = p;
  while (q > sum && count < MOST_WORLDS) { count++; p *= mean / count; sum += p; }
  // from the innermost place that lasts, outwards in steps; nothing where the second star would tear it out
  let a = pair ? suns[1]!.far * 3.5 : (0.02 + 0.1 * u(211)) * pow(Math.max(0.1, s.mass), 0.6) * (f === 'giant' ? 12 : 1);
  const edge = n > 1 && !pair ? suns[1]!.far * 0.2 : 400;
  for (let i = 0; i < count; i++) {
    const c = child(s.name, 300 + i), v = (l: number) => uniform(c, l);
    a *= 1.35 + 1.5 * v(30);
    if (a > edge) break;
    const giant = v(31) < (a > snow * 0.7 ? 0.38 : 0.03) * Math.min(1.4, 0.3 + s.mass), far = a > snow;
    worlds.push(world(c, giant ? between(9, 2500, v(32) * v(33) + 0.1) : between(0.05, far ? 14 : 9, v(32)), a, light / (a * a), imagined, 0, far));
  }
  return { suns, worlds };
}
/** Landmarks of a world with ground or clouds, largest first. */
export function landmarks(w: World): Landmark[] {
  const u = (l: number) => uniform(w.name, l), giant = w.mass > 4.5, out: Landmark[] = [], n = giant ? 2 + Math.floor(4 * u(60)) : 10 + Math.floor(22 * Math.min(1, w.radius) * (0.4 + 0.6 * u(60)));
  const may: Landmark['kind'][] = giant ? ['storm'] : w.kind === 'ocean world' ? ['sea', 'sea', 'bay', 'island', 'island', 'range', 'peak', 'plain'] : w.kind === 'ice world' ? ['ice field', 'crater', 'crater', 'canyon', 'range', 'plain'] : w.kind === 'lava world' ? ['fire mountain', 'sea', 'plain', 'range'] : ['crater', 'crater', 'range', 'peak', 'canyon', 'plain', 'dunes', 'fire mountain'];
  for (let i = 0; i < n; i++) { const c = child(w.name, 1000 + i), v = (l: number) => uniform(c, l), kind = may[Math.floor(v(1) * may.length)]!; out.push({ kind, lat: Math.round(1800 * (2 * v(2) - 1) / 2) / 10, lon: Math.round(3600 * v(3)) / 10 - 180, size: Math.round((kind === 'peak' ? 0.004 : kind === 'sea' || kind === 'plain' ? 0.25 : 0.06) * w.radius * 6371 * exp(-2 * v(4) + log(1.5))) }); }
  return out.sort((x, y) => y.size - x.size);
}
