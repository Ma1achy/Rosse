// THE LITTLE SYSTEM: a star, seven worlds and nine moons at real-life size, on rails. Layout after the published numbers, scale and causes our own.
// Off by default: it exists only under `imaginedPeople`. SI units; angles in degrees here, radians in the journey record.
import { AU, G, SUN_L, SUN_MU, SUN_R, SIGMA, PI, TAU, pow, rad } from './num.ts';
import * as P from './physics.ts';
import { PUBLISHED } from './layout.ts';
import { System, type World as Rail } from '../shared/journey/system.ts';

/** Sizes: the home world comes out at .98 of Earth's radius. */ export const SIZE = 10.4;
/** Distances round the star: the home world at the distance where a star of this colour gives Earth's light. */ export const FAR = AU / 13599840256;
export const STAR = { mass: .99, radius: 1.0, T: 5750 };
export const LIGHT = 4 * PI * (SUN_R * STAR.radius) ** 2 * SIGMA * pow(STAR.T, 4);
/** Age, years: young enough that Nearly has not drifted off, old enough for air one can breathe. */ export const AGE = 3.2e9;
export interface Change { what: string; game: string; ours: string; why: string }
export interface World {
  id: string; name: string; /** what their word means, in the observer's dry gloss */ gloss: string; parent: string | null;
  g: number; R: number; a: number; e: number; inc: number; node: number; peri: number; /** mean anomaly at the clock's zero, deg */ mean: number;
  day: number; /** tilt of the axis against its own orbit, deg */ lean: number; locked: boolean;
  /** share of light thrown back */ albedo: number; /** depth of its air in heat light */ tau: number; /** partial pressures at the ground, Pa */ air: Record<string, number>;
  /** softness over springiness for tides */ k2Q: number; /** mean length of its orbit under the others' pull, where the n-body run found one */ kept?: number;
  relief: number; changes: Change[];
}
type Own = Partial<World> & Pick<World, 'name' | 'gloss' | 'mean' | 'albedo' | 'relief'>;
const c = (what: string, game: string, ours: string, why: string): Change => ({ what, game, ours, why });
const GOOD = 'goodness', H = 'here';
function made(id: string, parent: string | null, o: Own): World {
  const [g, R, a, e, inc, node, peri, day] = PUBLISHED[id]!, far = parent === 'lamp' ? FAR : SIZE;
  return { id, parent, g, R: R * SIZE, a: a * far, e, inc, node, peri, day, lean: 0, locked: false, tau: 0, air: {}, k2Q: .003, changes: [], ...o };
}
const L: World[] = [
  made('lamp', null, { name: 'Big Lamp', gloss: 'the only name for a star so far found that describes what it is for', mean: 0, albedo: 0, relief: 0, R: SUN_R * STAR.radius, g: SUN_MU * STAR.mass / (SUN_R * STAR.radius) ** 2, day: 26 * 86400,
    changes: [c('mass and size', 'a star of a hundredth the Sun\'s mass, as bright as day', '.99 of the Sun\'s mass, its radius, 5750 K', 'no star of that mass shines yellow; the colour is kept, the rest follows')] }),
  made('crisp', 'lamp', { name: 'Crisp', gloss: 'after the first lander', mean: 180, albedo: .08, relief: 6e3, day: 5.0595e6,
    changes: [c('day', '14 days of ours, no tie to its year', '58.6 days, two thirds of its year', 'so near the star on so long an orbit, tides catch the turning at 3 to 2, as Mercury\'s')] }),
  made('regret', 'lamp', { name: 'Regret', gloss: 'easy to reach', mean: 180, albedo: .58, tau: 9.0, relief: 7e3, day: 80500, air: { CO2: 4.05e5, N2: 9.0e4, SO2: 900, I2: .015, Ar: 1.0e4 } }),
  made('crumb', 'regret', { name: 'Crumb', gloss: 'they landed on it by jumping', mean: 51, albedo: .06, relief: 9e3, a: 1.8e8,
    changes: [c('distance', '45 radii of its world', '25 radii', 'at 45 radii on so long an orbit the star pulls it away within 400 years (n-body run)')] }),
  made('here', 'lamp', { name: 'Here', gloss: 'the word is also used for the floor', mean: 180, lean: 0, albedo: .29, tau: .83, relief: 6.5e3, air: { N2: 7.9e4, O2: 2.1e4, Ar: 900, CO2: 45, H2O: 900 }, k2Q: .001 }),
  made('nearly', H, { name: 'Nearly', gloss: 'first used of the landing', mean: 0, e: .01, albedo: .12, relief: 7e3, a: 2.7e8, locked: true,
    changes: [c('distance', '20 radii of Here', '43 radii', 'at 20 radii on a world that turns in six hours the tides would drive it off by 3 m a year; it could be only 5 million years old')] }),
  made('second', H, { name: 'Second Go', gloss: 'there had been a first', mean: 120, e: .02, inc: 174, albedo: .38, relief: 5e3, a: 6.1e8,
    changes: [c('way round', 'with the others, leaning 6 degrees', 'against them, leaning 6 degrees', 'with Nearly moved out, no orbit the right way round is safe from both Nearly and the star; backwards it is, and says that it was caught'),
      c('distance', '78 radii of Here', '98 radii', 'the same: room from Nearly, and a hold on Here')] }),
  made('further', 'lamp', { name: 'Further', gloss: 'a compromise between two crews', mean: 180, lean: 0, albedo: .22, tau: .13, relief: 9e3, day: 211398, locked: true, air: { CO2: 6400, N2: 260, Ar: 90 },
    changes: [c('day', '18 hours, the same as its moon\'s round', '58.7 hours, the same as its moon\'s round', 'the lock is kept; at real size the round takes longer')] }),
  made('elbow', 'further', { name: 'Elbow', gloss: 'always in the way', mean: 0, albedo: .10, relief: 6e3, locked: true }),
  made('also', 'lamp', { name: 'Also', gloss: 'added to the list after a count', mean: 180, albedo: .10, relief: 1.1e4 }),
  made(GOOD, 'lamp', { name: 'Goodness', gloss: 'said on first seeing it, and written down', mean: 5.73, lean: 0, g: 16, albedo: .42, relief: 0, k2Q: 1e-5, air: { H2: 1.27e5, He: 2.2e4, CH4: 5.2e3 },
    changes: [c('pull at the cloud tops', '7.85 m/s2', '16 m/s2', 'at 7.85 the giant is thinner than any cold giant can stay, and its great moons throw each other out within a year')] }),
  made('bath', GOOD, { name: 'Bath', gloss: 'most landings there are', mean: 0, albedo: .24, tau: .95, relief: 4e3, locked: true, kept: .0179, k2Q: .00085, air: { N2: 4.7e4, O2: 9.5e3, CO2: 1.6e3, Ar: 700, H2O: 600, SO2: 6 } }),
  made('slip', GOOD, { name: 'Slip', gloss: 'see the list of falls', mean: 180, albedo: .62, relief: 3e3, locked: true, kept: .0297 }),
  made('ouch', GOOD, { name: 'Ouch', gloss: 'there is a separate list for this one', mean: 90, albedo: .21, relief: 1.1e4, locked: true, a: 6.85e7 * SIZE * 1.6, kept: .012, air: { Ar: 180, N2: 25 },
    changes: [c('distance', '11 radii of the giant', '18 radii', 'three such heavy moons need more room between them'), c('air', 'none', 'a breath of argon, 2 thousandths of Here\'s', 'a world this heavy cannot lose the argon its own rock gives off')] }),
  made('lump', GOOD, { name: 'Lump', gloss: 'they were shown a drawing', mean: 130, albedo: .06, relief: 1.6e4, locked: true, a: 1.285e8 * SIZE * 2.2,
    changes: [c('distance', '21 radii of the giant', '47 radii', 'moved out with Ouch')] }),
  made('pip', GOOD, { name: 'Pip', gloss: 'last in the bag', mean: 20, albedo: .47, relief: 9e3, day: 124800, a: 1.7989e8 * SIZE * 3,
    changes: [c('day', 'one face to the giant', '35 hours', 'too small and too far for tides to have held it'), c('distance', '30 radii of the giant', '90 radii', 'moved out so that it no longer crosses Lump\'s way')] }),
  made('enough', 'lamp', { name: 'Enough', gloss: 'so far', mean: 131.8, albedo: .72, relief: 4e3,
    changes: [c('place on its orbit', 'opposite its near point', '48 degrees earlier', 'it crosses the giant\'s way and lives only while the two keep step, 3 rounds to 2, meeting far apart; the game\'s start would lose it in 8000 years')] }),
];
for (const w of L) { const up = L.find(p => p.id === w.parent), mu = up && up.g * up.R * up.R;
  if (w.locked && w.parent !== 'lamp') w.day = P.period(w.a, mu! + w.g * w.R * w.R);
  if (w.id === 'further') { const e = PUBLISHED.elbow!; w.day = P.period(e[2] * SIZE, w.g * w.R * w.R + e[0] * (e[1] * SIZE) ** 2); } }
export const WORLDS: readonly World[] = L;
export const world = (id: string): World => { const w = L.find(x => x.id === id); if (!w) throw new RangeError(`no world ${id}`); return w; };
export const moons = (id: string) => L.filter(w => w.parent === id);
export const mu = (w: World) => w.g * w.R * w.R;
/** Light where it is, W/m2, mean over its orbit. */
export function shine(w: World): number { let s = w; while (s.parent !== 'lamp') s = world(s.parent!); return LIGHT / (4 * PI * s.a * s.a * Math.sqrt(1 - s.e * s.e)); }
const GAS: Record<string, number> = { H2: 2.016, He: 4.003, CH4: 16.04, H2O: 18.02, N2: 28.01, O2: 32, Ar: 39.95, CO2: 44.01, SO2: 64.07, I2: 253.8 };
export const gasWeight = (id: string) => GAS[id]!;
/** What follows from the record. Nothing here is typed in. */
export function facts(w: World) {
  const up = w.parent ? world(w.parent) : null, m = P.mass(w.g, w.R), M = up ? P.mass(up.g, up.R) : 0, S = up ? shine(w) : 0, p = Object.values(w.air).reduce((a, b) => a + b, 0);
  const weight = p ? Object.entries(w.air).reduce((s, [k, v]) => s + v * GAS[k]!, 0) / p : 0;
  const heat = w.kept && up ? P.tideHeat(w.k2Q, M, w.R, w.a, w.kept) / (4 * PI * w.R * w.R) : 0, T = up ? P.ground(S, w.albedo, w.tau, heat) : STAR.T;
  const H = p ? P.scaleHeight(T, weight, w.g) : 0, high = p ? H * 12 : 0;
  return { mass: m, density: P.density(w.g, w.R), escape: P.escape(w.g, w.R), orbit: P.round(w.g, w.R, Math.max(high, 1e4)), year: up ? P.period(w.a, G * (m + M)) : 0, light: S, bare: up ? P.bare(S, w.albedo) : STAR.T, T, tide: heat, pressure: p, weight, H, top: high,
    hill: up ? P.hill(w.a, w.e, m, M) : Infinity, flat: P.flat(w.day, w.g, w.R, w.id === GOOD ? .25 : .33), spin: TAU * w.R / w.day, disc: up && w.parent !== 'lamp' ? 2 * w.R / w.a * 180 / PI : 0,
    air: p ? p / 287 / T * weight / 28.97 : 0 };
}
/** What does not hold in a world; empty when it does. */
export function faults(w: World): string[] {
  const out: string[] = [], f = facts(w); if (!w.parent) return out; const up = world(w.parent), m = f.mass;
  if (w.id !== GOOD && !(f.density > 1000 && f.density < 8600)) out.push(`density ${f.density}`);
  if (w.id === GOOD && !(f.density > 600 && f.density < 1500)) out.push(`giant's density ${f.density}`);
  for (const [k] of Object.entries(w.air)) if (P.jeans(w.g, w.R, GAS[k]!, w.id === GOOD ? 900 : k === 'H2O' ? 250 : 1000) < 15) out.push(`cannot hold ${k}`);
  if (w.parent !== 'lamp') {
    const far = w.a * (1 + w.e) / P.hill(up.a, up.e, P.mass(up.g, up.R), P.mass(world('lamp').g, world('lamp').R)); if (far > (w.inc > 90 ? .6 : .4)) out.push(`apart at ${far} of the reach`);
    if (w.a * (1 - w.e) < P.roche(up.R, facts(up).density, f.density)) out.push('inside the breaking distance');
    if (w.locked && w.id !== 'elbow' && P.lockAge(m, w.R, w.g, P.mass(up.g, up.R), w.a) > AGE) out.push('has not had time to lock');
  }
  return out;
}
/** The worlds as the shared journey module takes them. Longitudes and tilts as in the record; poles stand square to the orbits, so no world has seasons but by distance. */
export function system(): System {
  const lampM = P.mass(world('lamp').g, world('lamp').R);
  return new System(L.map((w): Rail => { const f = facts(w), up = w.parent ? world(w.parent) : null, inc = rad(w.inc), node = rad(w.node), s = Math.sin(inc);
    return { id: w.id, name: w.name, kind: !up ? 'star' : w.id === GOOD ? 'giant' : w.parent === 'lamp' ? 'planet' : 'moon', parent: w.parent, mu: mu(w), radius: w.R,
      ...(up && { orbit: { a: w.a, e: w.e, inc, node, peri: rad(w.peri), turn: w.mean / 360, period: f.year } }), reach: up ? w.a * pow(f.mass / (w.parent === 'lamp' ? lampM : P.mass(up.g, up.R)), .4) : Infinity,
      pole: w.inc > 90 ? [-Math.sin(node) * s, Math.cos(node) * s, -Math.cos(inc)] : [Math.sin(node) * s, -Math.cos(node) * s, Math.cos(inc)], day: w.day, relief: w.relief,
      ...(f.pressure > 0 && { air: { top: Math.max(8e4, f.H * 14), scale: f.H, density: f.air } }), ...(!up && { light: LIGHT }) }; }));
}
/** A set of orbits as `nbody` reads it. */
export function forNbody(parent: string, withStar = false): string {
  const up = world(parent), out = [`${mu(up)} ${up.R} ${parent === GOOD ? .015 : 0}`]; for (const w of moons(parent)) out.push(`${w.id} ${mu(w)} ${w.a} ${w.e} ${w.inc} ${w.node} ${w.peri} ${w.mean}`);
  if (withStar) out.push(`star ${mu(world('lamp'))} ${up.a} ${up.e} 0 0 0 0`); return out.join('\n') + '\n';
}
