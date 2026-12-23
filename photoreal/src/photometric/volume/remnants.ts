/**
 * Where a galaxy's remnants and wind bubbles are, how old and how bright: the counts and rules of
 * docs/objects/dying-stars.md sections 1 and 2, for the explosions and Wolf-Rayet stars of the scene's own census, its old stars and gas.
 * Shapes come later, from the gas, on the GPU (remnant-build.wgsl).
 */
import { dustField, type DustFieldParams } from '../physics/dust/field';
import { random } from '../physics/gas/clouds';
import type { AnalyticDiscGas } from '../physics/gas/gas-field';
import { blastRadius, blastSpeed, FADED, HA_PER_HB, opticalUntil, pulsarRadius, shellBrightness, shellTime, WR_RINGS } from '../physics/nebular/remnant';
import { carryFront, FEW, sectorLight, type Surroundings } from '../physics/nebular/surroundings';
import type { Census } from '../physics/nebular/census';
import { bubbleRadius, windBubble, windStage } from '../physics/nebular/chain';
import { stellarBudget } from '../physics/galaxy-model';
import { SCENE_RD } from '../physics/units';
import type { GalaxyStructureContext } from '../subsystems/galaxy-field';
import type { SceneMean } from './hii-clusters';

type V3 = [number, number, number];
/** Numbers shared with remnant-build.wgsl. */
export const ShellKind = { OLD: 0, BALMER: 1, EJECTA: 2, THREADS: 3, WIND: 4, SKIN: 5, BOW: 6 } as const;
export interface Shell {
  id: string; kind: number;
  /** Scene units. */
  centre: V3;
  /** Mean radius, pc; age, kyr; mean speed, km/s; mean density met, H per cm^3. */
  radiusPc: number; ageKyr: number; speed: number; n: number;
  /** H-alpha and [O III] 5007, erg/s; smooth synchrotron light, 1e6 Lsun r. */
  ha: number; o3: number; synchrotron: number;
  /** Share of the directions that shine; how strongly the gas's own contrast acts on the front. */
  cover: number; soft: number;
  /** Wrinkle slope (amplitude over wavelength), and how far wrinkles are drawn out along the field (1: not). */
  slope: number; along: number;
  field: V3; axis: V3;
  /** Elongation along axis. */
  stretch: number;
  key: number;
  /** What it runs into and how it went off: the causes of its shape. */
  around: Surroundings;
  /** The explosion or star all its shells belong to. */
  object: number;
}
export interface RemnantPopulation {
  shells: Shell[];
  /** Per century; optical counts remnants whose whole front has cooled and is still above OPTICAL_KMS. */
  ccRate: number; iaRate: number; optical: number; hidden: number; windBubbles: number;
}
export const SHELLS_MAX = 4096;
/** Ages are drawn up to here, kyr: no remnant in gas above 0.03 per cm^3 is optical for longer. */
const WINDOW = 500;

const normal = (seed: number, i: number, l: number) =>
  Math.sqrt(-2 * Math.log(Math.max(1e-9, random(seed, i, l)))) * Math.cos(2 * Math.PI * random(seed, i, l + 1));
const unit = (seed: number, i: number, l: number): V3 => {
  const z = 2 * random(seed, i, l) - 1, a = 2 * Math.PI * random(seed, i, l + 1), r = Math.sqrt(1 - z * z);
  return [r * Math.cos(a), r * Math.sin(a), z];
};
/** Whole number whose mean is x, from one random number. */
const count = (x: number, u: number) => Math.floor(x) + (u < x - Math.floor(x) ? 1 : 0);

export function remnants(ctx: GalaxyStructureContext, gas: AnalyticDiscGas, dust: DustFieldParams, census: Census, mean: SceneMean): RemnantPopulation {
  const seed = (gas.frame.params.seed ^ 0x5e4a) >>> 0, pc = 1 / (1000 * gas.kpcPerUnit), shells: Shell[] = [];
  const out: RemnantPopulation = { shells, ccRate: census.ccRate, iaRate: census.iaRate, optical: 0, hidden: 0, windBubbles: 0 };
  // Gas around a blast: the disc's mean, part of it the smooth warm gas that fills the space between the clouds (0.3 [A]),
  // the rest the field averaged over the remnant's size. Off the disc: the hot halo, 0.003 per cm^3 [A].
  const around = (p: V3) => Math.min(30, Math.max(0.003, mean(p) * (0.3 + 0.7 * dustField(dust, null, p, 20 * pc))));
  const logn = (key: number, l: number, mid: number, sigma: number) => mid * Math.exp(sigma * Math.max(-2.2, Math.min(2.2, normal(seed, key, l))));
  const times = (v: V3, s: number) => v.map(x => x * s) as V3;
  const plain = (centre: V3): Surroundings => ({ layer: { z: centre[2] / pc, height: 120 }, grain: 1 });
  const base = (key: number, centre: V3) => ({ centre, key, object: key, field: unit(seed, key, 40), axis: unit(seed, key, 42), stretch: 0, around: plain(centre),
    along: 0.18 + 0.5 * random(seed, key, 44), slope: 0.035 + 0.05 * random(seed, key, 45), synchrotron: 0, o3: 0 });

  /** The causes of one remnant's shape; mass: the star's at birth (0: Type Ia). Shares and sources: docs/objects/variety.md. */
  const causes = (key: number, centre: V3, n: number, mass: number, size: number): Surroundings => {
    const u = (l: number) => random(seed, key, l), e = plain(centre), field = unit(seed, key, 40);
    e.grain = 0.7 + 0.7 * u(46);
    // Gas on the disc's own clumps thins out one way over some tens of pc.
    e.slope = { dir: unit(seed, key, 50), perPc: 1 / logn(key, 52, mass ? 35 : 60, 0.6) };
    // Core collapses go off near their birth clouds, Type Ia anywhere.
    if (u(54) < (mass ? 0.3 : 0.06)) {
      const radius = logn(key, 55, 12, 0.5), gap = Math.max(0.4 * size, 5) * 6 ** u(57);   // nearer ones are long swallowed
      e.cloud = { at: times(unit(seed, key, 58), gap + radius), radius, ln: Math.min(6.5, Math.max(1.5, Math.log(logn(key, 60, 120, 0.7) / n))) };
    }
    if (mass > 9) {
      // Main-sequence wind bubble: about 1.22 M - 9.2 pc in a cloud's pressure, up to twice that outside; drawn out along
      // the field. The star drifts off its middle; a runaway sits at the head of a long tube.
      const radius = Math.min(45, Math.max(1.5, 1.22 * mass - 9.2) * (1 + u(62))), runaway = u(63) < 0.2, way = unit(seed, key, 64);
      const off = runaway ? 0.8 : 0.85 * Math.min(1, logn(key, 66, 0.35, 0.6));
      const long = runaway ? 2.2 : 1 + 0.7 * u(68);
      const wide = runaway ? 0.5 * radius : radius;
      e.cavity = { at: times(way, -off * wide * (runaway ? long : 1)), radius: wide, axis: runaway ? way : field, long, depth: -2.5 - 2 * u(69), wall: 1.2 + 1.2 * u(70), thick: 0.06 + 0.08 * u(71) };
    } else if (!mass && u(72) < 0.12) {
      // A few Type Ia go off in a hole their own binary blew (RCW 86).
      e.cavity = { at: times(unit(seed, key, 64), 5 * u(66)), radius: 8 + 10 * u(67), axis: field, long: 1 + 0.4 * u(68), depth: -2 - u(69), wall: 1.6, thick: 0.1 };
    }
    // Lopsided blasts, stronger in core collapse, and forgotten as the gas swept up outweighs the ejecta.
    const keep = Math.min(1, (((mass ? 6 : 1.4) / Math.max(1e-3, 0.145 * n * size ** 3)) ** 0.25));
    e.lopsided = times(unit(seed, key, 78), keep * logn(key, 80, mass ? 0.55 : 0.18, 0.5));
    if (mass && u(82) < 0.08) e.jets = { axis: unit(seed, key, 83), ln: keep * (1.6 + 1.6 * u(85)) };
    return e;
  };
  /** Pulsar speed, km/s: two Maxwellians, 42 % slow (128) and the rest fast (298). */
  const kick = (key: number) => { const s = random(seed, key, 90) < 0.42 ? 128 : 298; return s * Math.hypot(normal(seed, key, 91), normal(seed, key, 93), normal(seed, key, 95)); };

  const aged = new Map<number, number>(), ageOf = (key: number) => aged.get(key) ?? Math.max(0.15, WINDOW * random(seed, key, 1));
  /** older: the group's remnants still standing when this one goes off. Returns its own radius now, pc. */
  const explode = (key: number, centre: V3, mass: number, older: readonly { at: V3; radius: number }[] = []): number => {
    const ia = !mass, age = ageOf(key), n = around(centre);
    const E = Math.exp(Math.log(0.6) + 0.6 * Math.max(-1.5, Math.min(1.5, normal(seed, key, 2)))), M = ia ? 1.4 : mass > 30 ? 6 : Math.max(5, 0.75 * mass);
    // Walls and clouds keep a front shining for longer than the plain gas would.
    if (age > 1.6 * opticalUntil(n, E)) return blastRadius(age, n, E, M);
    // Young ones are found by their X-rays, ejecta or hydrogen light; old ones only while they outshine the diffuse gas.
    if (age > 20 && shellBrightness(blastSpeed(age, n, E, M), n) < FADED) { out.hidden++; return blastRadius(age, n, E, M); }
    const b = base(key, centre), e = causes(key, centre, n, mass, blastRadius(age, n, E, M)), x = Math.min(1, Math.max(0, age / shellTime(n, E) - 0.1)),
      // Radius ~ (density met)^-0.17 while hot, -0.32 once cooled (runs of nebula-physics.md row 10): half as strong an answer to clumps before.
      soft = (0.5 + 0.45 * x * x * (3 - 2 * x)) * (0.9 + 0.2 * random(seed, key, 11));
    // The nearest older remnant of the group: this front meets its wall, then its empty inside.
    const beside = older.map(o => ({ radius: o.radius, at: o.at.map((x, i) => (x - centre[i]!) / pc) as V3 })).sort((a, b) => Math.hypot(...a.at) - a.radius - Math.hypot(...b.at) + b.radius)[0];
    if (beside) e.neighbour = { at: beside.at, radius: Math.min(beside.radius, 0.85 * Math.hypot(...beside.at)) };
    b.around = e;
    const f = carryFront(e, age, n, E, M, FEW), light = sectorLight(e, f.radius, f.speed, n, soft, 14, FEW), id = { ageKyr: age, speed: f.speed, radiusPc: f.radius, n };
    const pulsar = !ia && mass < 25, away = times(unit(seed, key, 97), kick(key) * age * 1.0227e-3), dead = (at: V3) => centre.map((x, i) => x + at[i]! * pc) as V3;
    if (!ia && age <= 3) for (const l of [0, 1]) shells.push({ ...b, ...id, id: `c${key}.${l}`, key: key + 0x400000 * l, kind: ShellKind.EJECTA, radiusPc: Math.min(0.68 * f.radius, 4 * age) * (l ? 0.94 : 1), speed: 5000,
      // Optical light of Cas A's knots, about 1e36 erg/s [U], falling as the ejecta thin out.
      ha: 0.5 * 4e35 / Math.max(0.3, age), o3: 0.5 * 8e35 / Math.max(0.3, age), cover: 0.6, soft: 0.15, slope: 0.02 });
    if (pulsar && age < 12 && random(seed, key, 8) < 0.3) {
      // Lines and smooth light of the Crab at 1 kyr (V 8.4, A_V 1.6, 2 kpc: 5500 Lsun; lines about 2e36 erg/s) [U], fading with
      // the pulsar's power. It rides along with its pulsar; after some 5 kyr the returning shock pushes it off the denser side.
      const r = pulsarRadius(age) * Math.min(1, 6 / age), q = 0.15 + 0.75 * random(seed, key, 9) ** 1.5, fade = (1 + age / 0.7) ** -2.5 / (1 + 0.97 / 0.7) ** -2.5;
      const pushed = times(e.slope!.dir, -0.25 * r * Math.min(1, Math.max(0, age - 4) / 4)), at = dead(away.map((x, i) => x + pushed[i]!) as V3);
      for (const [l, w] of [[0, 0.6], [1, 0.4]] as const) shells.push({ ...b, ...id, centre: at, id: `p${key}.${l}`, key: key + 0x400000 * l, kind: ShellKind.THREADS, radiusPc: r * (l ? 0.8 : 1), speed: 1500,
        ha: w * 1e36 * fade, o3: w * 1.5e36 * fade, synchrotron: l ? 0 : 5.5e-3 * fade, cover: 1, soft: 0, slope: 0, stretch: q });
    }
    if (pulsar && age > 15 && Math.hypot(...away) > 0.68 * f.radius && random(seed, key, 98) < 0.2) {
      // Beyond the old shell's hot inside its pulsar runs faster than sound: a small bow of hydrogen light (nine are known).
      const way = times(away, 1 / Math.hypot(...away));
      shells.push({ ...b, ...id, centre: dead(away), axis: way, id: `k${key}`, key: key + 0x800000, kind: ShellKind.BOW, radiusPc: 0.05 + 0.15 * random(seed, key, 99), speed: 400, ha: 3e31, cover: 1, soft: 0.2, slope: 0.03 });
    }
    if (light.ha < 2e32) { out.hidden++; return f.radius; }
    if (light.share < 0.01) {
      // Cooling nowhere: hydrogen alone, over more of the front where the gas is denser and so more neutral.
      const cover = Math.min(0.9, Math.max(0.05, 0.25 * (n / 0.2) ** 0.5 * Math.exp(0.6 * normal(seed, key, 6))));
      shells.push({ ...b, ...id, id: `b${key}`, kind: ShellKind.BALMER, ha: light.ha, cover, soft: 0.45 * soft, slope: 0.7 * b.slope });
      return f.radius;
    }
    shells.push({ ...b, ...id, id: `s${key}`, kind: ShellKind.OLD, ha: light.ha, o3: light.o3, cover: light.share, soft });
    if (light.share > 0.3) out.optical++;
    return f.radius;
  };

  // Core collapse: the census's own stars, each with its place, mass and time since it went off.
  const groups = new Map<number, { key: number; at: V3; age: number; mass: number }[]>();
  // A number of its own for each explosion or ring of a complex.
  const counts = new Map<number, number>(), next = (complex: number) => { const n = counts.get(complex) ?? 0; counts.set(complex, n + 1); return 1009 * census.complexes[complex]!.slot + n; };
  for (const b of census.blasts) {
    const c = census.complexes[b.complex]!, key = 0x100000 + next(b.complex);
    // Inside the hole that its own group has blown there is next to no gas left to light, up to the wall.
    const hole = c.msun > 300 ? bubbleRadius(c.msun, c.ageMyr, c.discN) : 0;
    if (Math.hypot(...b.at.map((x, a) => x - c.at[a]!)) / pc < 0.9 * hole) { out.hidden++; continue; }
    aged.set(key, Math.max(0.15, b.ageKyr));
    const g = { key, at: b.at, age: b.ageKyr, mass: b.msun }, list = groups.get(b.complex);
    if (list) list.push(g); else groups.set(b.complex, [g]);
  }
  for (const group of groups.values()) {
    const standing: { at: V3; radius: number }[] = [];
    for (const g of group.sort((a, b) => b.age - a.age)) {
      // Nor inside an older remnant.
      if (standing.some(o => Math.hypot(...g.at.map((x, i) => x - o.at[i]!)) / pc < o.radius)) { out.hidden++; continue; }
      standing.push({ at: g.at, radius: explode(g.key, g.at, g.mass, standing) });
    }
  }
  // Rings round Wolf-Rayet stars.
  const blown: { at: V3; radius: number }[] = [];
  census.wolfRayet.forEach(w => {
    const key = 0x8000000 + next(w.complex);
    if (random(seed, key, 47) >= WR_RINGS) return;
    const at = w.at.map((x, a) => x + 15 * pc * normal(seed, key, 22 + 2 * a)) as V3, b = base(key, at);
      // Radius from the star's own time in this phase, 1.2-12 pc; clean while inside its slow wind, broken past it. The star's
      // light, about 1e49 photons/s, is what makes them shine; a thin shell takes some 5 % of it [A].
      const L = (l: number) => random(seed, key, l), n = around(at), ha = logn(key, 12, 7e35, 0.6);
      const e = b.around, way = unit(seed, key, 14);
      e.grain = 0.6 + 1.1 * L(46);
      if (L(13) < 0.08) {
        // A runaway: its wind meets the gas head-on, a bow instead of a bubble. Stand-off 0.2-1.5 pc.
        shells.push({ ...b, id: `w${key}`, kind: ShellKind.BOW, axis: way, radiusPc: 2.2 * 0.2 * 7.5 ** L(6), ageKyr: 100, speed: 60, n, ha: 0.1 * ha, o3: 0.03 * ha, cover: 1, soft: 0.3, slope: 0.05 });
        out.windBubbles++; return;
      }
      const R = windBubble(w.sinceMyr) * (0.8 + 0.4 * L(6)), stage = windStage(R / logn(key, 48, 8, 0.35)), soft = 0.2 + stage.clumped;
      // Stars closer than their bubbles share one hole, and the ring round them belongs to the first.
      if (blown.some(o => Math.hypot(...at.map((x, i) => x - o.at[i]!)) / pc < 0.8 * (o.radius + R))) return;
      blown.push({ at, radius: R });
      // The star's own motion, 5-40 km/s, and the gas around thin the shell on one side; a partner or fast spin makes it long.
      e.slope = { dir: way, perPc: logn(key, 16, 0.55, 0.7) / R };
      if (L(18) < 0.2) { const r = R * (0.6 + 1.2 * L(19)); e.cloud = { at: times(unit(seed, key, 20), r + R * (0.5 + 0.4 * L(26))), radius: r, ln: 1.5 + 2 * L(27) }; }
      const stretch = L(28) < 0.25 ? 0.4 + 0.5 * L(8) : 0.25 * L(8);
      const shell = { ...b, ageKyr: 30, speed: 80, n, stretch, soft }, o = L(29) ** 1.5;
      shells.push({ ...shell, id: `w${key}`, kind: ShellKind.WIND, radiusPc: R, ha, o3: 0.4 * o * HA_PER_HB * ha, cover: 1 - stage.holes, slope: 0.03 + 0.12 * stage.spread },
        { ...shell, id: `o${key}`, kind: ShellKind.SKIN, radiusPc: R * (1.03 + 0.17 * L(9)), ha: 0, o3: (0.1 + 0.6 * o) * ha, cover: 0.5, soft: 0.7 * soft, slope: 0.04 });
      out.windBubbles++;
  });
  // Type Ia follow the old stars: the spheroid's share round the middle, the disc's half thin, half 800 pc high.
  const { bulgeFraction } = stellarBudget(ctx.params);
  for (let k = 0, m = count(out.iaRate * 10 * WINDOW, random(seed, 0, 3)); k < m; k++) {
    const key = 0x4000000 + k, t = 2 * Math.PI * random(seed, key, 32), z = random(seed, key, 34) - 0.5;
    let at: V3;
    if (random(seed, key, 35) < bulgeFraction) {
      // As the planetary nebulae (planetary/population.ts).
      const q = Math.sqrt(0.694 * random(seed, key, 30)), r = 0.2 * SCENE_RD * q / (1 - q), h = r * Math.sqrt(1 - 4 * z * z);
      at = [h * Math.cos(t), h * Math.sin(t), 0.7 * 2 * z * r];
    } else {
      const r = -SCENE_RD * Math.log(Math.max(1e-6, random(seed, key, 30) * random(seed, key, 31))), h = random(seed, key, 33) < 0.5 ? 300 : 800;
      at = [r * Math.cos(t), r * Math.sin(t), -h * pc * Math.sign(z) * Math.log(Math.max(1e-6, 1 - 2 * Math.abs(z)))];
    }
    explode(key, at, 0);
  }
  return out;
}
