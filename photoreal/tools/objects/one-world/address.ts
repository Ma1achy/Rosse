/**
 * Where everything is, from a short address: OW1:<galaxy>/<star>/<planet>@<lat>,<lon>[+<metres up>].
 * Each step's seed is a hash of its parent's, and each place is a position in its parent's frame (rosse-core/frames.ts).
 */
import { hash4, Rand, unit as unitV } from '../planet-surfaces/core';
import { prepare, WORLDS, type World } from '../planet-surfaces/worlds';
import { at, childFrame, PC_PER_AU, PC_PER_KM, universeFrame, type Frame, type FramePosition } from '../../../src/rosse-core/frames';
import { galaxy, type Galaxy, type V3 } from './galaxy';
import { starAt, type Star } from './ladder';

const YEAR = 3.15576e7, DEG = Math.PI / 180, SOLAR_R_AU = 0.00465047;
export interface Orbit { a: number; phase: number; period: number; node: number; incl: number }
export interface Planet { index: number; seed: number; orbit: Orbit; radius: number; albedo: number; tint: V3; kind: 'rock' | 'home' | 'giant' | 'ice'; spin: number; spin0: number; pole: V3 }
export interface Moon { orbit: Orbit; radius: number; albedo: number }
export interface System { star: Star; seed: number; mass: number; lum: number; radiusAu: number; frame: Frame; planets: Planet[]; home: number; moon: Moon; world: World }
export interface Place { text: string; galaxy: Galaxy; system: System; lat: number; lon: number; up: number }

const rotation = (r: Rand): number[] => { const z = r.dir(), h = Math.abs(z[2]) < 0.9 ? [0, 0, 1] as V3 : [1, 0, 0] as V3, x = unitV([h[1] * z[2] - h[2] * z[1], h[2] * z[0] - h[0] * z[2], h[0] * z[1] - h[1] * z[0]]); return [...x, z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0], ...z]; };
export const galaxyFrame = (g: Galaxy): Frame => childFrame(universeFrame(), { id: `g${g.seed}`, kind: 'galaxy', unitPc: g.pc, radius: 40 });

export function system(g: Galaxy, star: Star): System {
  const seed = hash4(...(star.id.split('.').slice(0, 4).map(Number) as [number, number, number, number])) ^ Math.imul(+star.id.split('.')[4]! + 1, 0x51ed270b) ^ g.seed, r = new Rand(seed);
  const lum = star.lum * 1e6, mass = lum ** 0.25, radiusAu = SOLAR_R_AU * Math.sqrt(lum) / (star.T / 5772) ** 2;
  const frame = childFrame(galaxyFrame(g), { id: `s${star.id}`, kind: 'system', unitPc: PC_PER_AU, offset: star.at, rotation: rotation(r), radius: 2000 });
  const orbit = (a: number, m = mass): Orbit => ({ a, phase: 2 * Math.PI * r.u(), period: YEAR * Math.sqrt(a ** 3 / m), node: 2 * Math.PI * r.u(), incl: 2.2 * DEG * Math.abs(r.n()) });
  // the planet that can hold a sea sits where it gets the starlight Earth gets, within 3 %; its neighbours space out geometrically
  const a0 = Math.sqrt(lum) * (0.985 + 0.03 * r.u()), planets: Planet[] = [], inner = 1 + Math.floor(2.5 * r.u()), outer = 3 + Math.floor(3 * r.u());
  for (let i = -inner; i <= outer; i++) {
    const a = i === 0 ? a0 : planetA(a0, i, r), cold = a / Math.sqrt(lum), kind = i === 0 ? 'home' : cold < 2.7 ? 'rock' : cold < 14 ? 'giant' : 'ice';
    const radius = kind === 'home' ? 6.0e6 + 0.9e6 * r.u() : kind === 'rock' ? 2.4e6 + 4.4e6 * r.u() : kind === 'giant' ? 4.5e7 + 3.2e7 * r.u() : 2.2e7 + 0.6e7 * r.u();
    planets.push({ index: planets.length, seed: hash4(i, 1, 2, seed), orbit: orbit(a), radius, kind, albedo: kind === 'rock' ? 0.12 + 0.55 * r.u() : kind === 'home' ? 0.3 : 0.45,
      tint: kind === 'rock' ? [1.18, 0.97, 0.72] : kind === 'giant' ? [1.06, 1, 0.86] : [0.8, 1.02, 1.12], spin: 2 * Math.PI / (3600 * (18 + 14 * r.u())), spin0: 2 * Math.PI * r.u(), pole: unitV([0.42 * r.n(), 0.42 * r.n(), 1]) });
  }
  const home = inner, h = planets[home]!, gm = 3.986e14 * (h.radius / 6.371e6) ** 3.7, am = 6.371e6 * (45 + 25 * r.u());
  const moon: Moon = { orbit: { a: am / 1.495978707e11, phase: 2 * Math.PI * r.u(), period: 2 * Math.PI * Math.sqrt(am ** 3 / gm), node: 2 * Math.PI * r.u(), incl: 5 * DEG }, radius: h.radius * (0.2 + 0.09 * r.u()), albedo: 0.12 };
  const flux = 1361 * lum / h.orbit.a ** 2, world: World = { ...WORLDS.earth, name: `${star.id}/${home}`, seed: h.seed & 0xffff, R: h.radius, g: 9.81 * (h.radius / 6.371e6) ** 1.7, star: { T: star.T, flux, radius: radiusAu / h.orbit.a },
    climate: { ...WORLDS.earth.climate!, flux, tilt: Math.acos(h.pole[2]) } };
  return { star, seed, mass, lum, radiusAu, frame, planets, home, moon, world };
}
const planetA = (a0: number, i: number, r: Rand) => a0 * (1.62 + 0.25 * (r.u() - 0.5)) ** i;

export function orbitAt(o: Orbit, t: number): V3 {
  const f = o.phase + 2 * Math.PI * t / o.period, c = Math.cos(f), s = Math.sin(f), ci = Math.cos(o.incl), si = Math.sin(o.incl), cn = Math.cos(o.node), sn = Math.sin(o.node);
  return [o.a * (cn * c - sn * s * ci), o.a * (sn * c + cn * s * ci), o.a * s * si];
}
/** The home planet's own turning frame at time t (s): metres, z along its pole, as planet-surfaces draws it. */
export function bodyFrame(s: System, t: number, index = s.home): Frame {
  const p = s.planets[index]!, z = p.pole, x0 = unitV([z[2], 0, -z[0]]), y0: V3 = [z[1] * x0[2] - z[2] * x0[1], z[2] * x0[0] - z[0] * x0[2], z[0] * x0[1] - z[1] * x0[0]], a = p.spin0 + p.spin * t, c = Math.cos(a), sn = Math.sin(a);
  const x = x0.map((q, i) => c * q + sn * y0[i]!), y = x0.map((q, i) => -sn * q + c * y0[i]!);
  return childFrame(s.frame, { id: `${s.frame.id}/p${index}@${t}`, kind: 'body', unitPc: PC_PER_KM / 1000, offset: orbitAt(p.orbit, t), rotation: [...x, ...y, ...z], radius: 60 * p.radius });
}
export const latlon = (lat: number, lon: number): V3 => [Math.cos(lat * DEG) * Math.cos(lon * DEG), Math.cos(lat * DEG) * Math.sin(lon * DEG), Math.sin(lat * DEG)];

export const format = (g: number, star: string, planet: number, lat: number, lon: number, up = 0) => `OW1:${g}/${star}/${planet}@${lat},${lon}${up ? `+${up}` : ''}`;
export function resolve(text: string): Place {
  const m = /^OW1:(\d+)\/([-\d.]+)\/(\d+)@(-?[\d.]+),(-?[\d.]+)(?:\+([\d.]+))?$/.exec(text); if (!m) throw new Error(`not an address: ${text}`);
  const g = galaxy(+m[1]!), s = system(g, starAt(g, m[2]!)); if (+m[3]! !== s.home) throw new Error(`planet ${m[3]} has no ground here yet; the home planet is ${s.home}`);
  prepare(s.world); return { text, galaxy: g, system: s, lat: +m[4]!, lon: +m[5]!, up: +(m[6] ?? 0) };
}
export const inFrame = (f: Frame, p: V3): FramePosition => at(f, p);
