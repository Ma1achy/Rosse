/**
 * A body of a star system's record as a living planet, and what follows from that alone: whether leaves grow on its ground and whether it is drawn as such. Numbers only, no ground, no map and no shader: the picture (body/system.ts)
 * and the search (universe/lives.ts) both ask here.
 */
import { draw } from '../../../core/chain';
import { AU, luminosity, starsUnder, worldSeed, type Body, type StarSystem } from '../../../universe/systems/record';
import { fromBody, wet, type Past, type Planet } from './record';

/** Seed of its ground. */
export const landSeed = (s: StarSystem, b: Body): number => b.land ?? 1 + Math.floor(draw(worldSeed(s, b), 'world.land') * 65535);
/** Leaves cover its ground: there is a sea, and the oxygen in its air that they made (living/relief.ts paints them by the same). */
export const hasPlants = (p: Planet): boolean => wet(p) && (p.gases.o2 ?? 0) > 0.02;
/** Seas that are liquid, ground under thick air, and balls of gas. */
export const drawnLiving = (b: Body, p: Planet): boolean => !!p.giant || b.make === 'sea' && wet(p) || b.make === 'rock' && b.air > 2e4 && b.air < 1e6;
/** The living planet's record of a body, as the engine draws it. */
export function livingPlanet(s: StarSystem, b: Body): Planet {
  const p = fromBody({ ...b, still: b.locked && s.bodies.some(x => x.id === b.about && x.temperature > 0) }, landSeed(s, b), s.spec.age, pastOf(s, b)), imagined = b.carries?.imagined;
  if (imagined === undefined) return p;
  const suns = b.orbit ? sunsOf(s, b) : 1;
  return { ...p, imagined, ...suns > 1 && { suns } };
}
/** Suns that light it about as much as the brightest does: those it circles together. A companion far off is a bright star in its sky. */
function sunsOf(s: StarSystem, b: Body): number { const host = b.kind === 'moon' ? s.bodies.find(x => x.id === b.about) : b, l = host?.about ? starsUnder(s, host.about).map(luminosity) : []; return l.filter(x => x > 0.1 * Math.max(...l)).length; }
/** Its suns as its air and leaves have known them: the warmth of the brightest, and their light over what the Earth gets, at its mean distance (of a moon: its planet's). */
function pastOf(s: StarSystem, b: Body): Past {
  const suns = s.bodies.filter(x => x.kind === 'star' && x.temperature > 0), host = b.about ? s.bodies.find(x => x.id === b.about) : undefined, a = (b.kind === 'moon' ? host?.orbit?.a : b.orbit?.a) ?? AU, lum = suns.reduce((n, x) => n + luminosity(x), 0);
  return { world: worldSeed(s, b), star: suns.length ? suns.reduce((p, q) => luminosity(q) > luminosity(p) ? q : p).temperature : 5772, light: lum / (4 * Math.PI * a * a) / 1361 };
}
