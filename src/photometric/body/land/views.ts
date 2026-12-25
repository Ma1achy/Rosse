/** Scenes of the old made worlds, each from the camera and under the light of its picture (cloud/planet-land-2, planet-surfaces/sheets.ts; views.json is written from that list). */
import views from '../../../land-makers/views.json';
import dry from '../../../land-makers/views-dry.json';
import fire from '../../../land-makers/views-fire.json';
import kinds from '../../../land-makers/views-kinds.json';
import lava from '../../../land-makers/views-lava.json';
import faults from '../../../land-makers/views-faults.json';
import crags from '../../../land-makers/views-crags.json';
import water from '../../../land-makers/views-water.json';
import { PC_PER_KM, childFrame } from '../../../core/frames';
import { SUN_POSITION, MILKY_WAY_KPC_PER_UNIT, galacticDirection } from '../../milky-way';
import { sceneFrame } from '../../scene/frames';
import { thinAir } from '../air';
import { AU_M, SUN_RADIUS_M, type BodyScene } from '../scene';
import type { V3 } from '../light';
import { WORLDS as LIVING, airOf } from '../living/record';
import { hasCloud } from '../../../land-makers/cloud';
import { geologyOf, oldWorld, siteOf, onOld, sortOf, type MadeKind } from './made';

/** `eye`, `fwd`, `up`, `sun`: on the world's own old axes, m from its middle; `fov`: degrees from the picture's bottom to its top. */
export interface LandView { id: string; name: string; made: MadeKind; eye: V3; fwd: V3; up: V3; sun: V3; fov: number; /** Of the weather's clock, for a world with clouds of its own. */ hours?: number; /** A world in its sky: the way to it, how wide half of it stands there (radians), and whether it has bands of cloud. */ behind?: { way: V3; rad: number; giant?: true }; /** A second sun: the way to it, half its width, radians, and its light as a share of the first one's. */ second?: { way: V3; rad: number; share: number } }
export const LAND_VIEWS = [...views, ...dry, ...water, ...fire, ...kinds, ...lava, ...faults, ...crags] as unknown as readonly LandView[];
/** What the worlds of one maker have in common, for lists that show each world once. */
export const worldName = (m: MadeKind) => typeof m === 'string' ? m : 'geology' in m ? m.geology : m.site;
/** The sea of planet-geology's wet world: the engine's own, without clouds, as its pictures were. */
const SEA = { ...LIVING.wet, gravity: 9.81, clouds: 'off', rivers: false } as const;
/** Air of the old landforms' worlds: the Earth's; thick and orange over cold ice (its depth thinned as theirs was, so that the ground shows from some km); thin and dusty. */
const TAR = { ...LIVING.thick, gravity: 1.352, warmth: 94, pressure: 1.5e5, gases: { ch4: 0.05 }, haze: 0.76 } as const;
/** The lowest air of a world under cloud that never opens: the old pictures had an even orange sky and a sixth of the light as a beam. Its real weight is past what the air's tables hold. */
const DIM = { ...LIVING.thick, gravity: 8.87, warmth: 330, pressure: 1.9e5, gases: { co2: 0.96 }, haze: 1.8, hazeKind: 'tar' } as const;
/** Liquid methane: it bends light as the old scene of its rivers had it (landforms-water/water/scenes.ts, ior), and freezes at 90.7 K. */
const METHANE = { index: 1.28, freezes: 90.7 };
export function landScene(v: LandView): BodyScene {
  const w = oldWorld(v.made), far = Math.sin(w.star.radius), dir = galacticDirection(75, 18), k = 4.1 / (1e3 * MILKY_WAY_KPC_PER_UNIT), radiusM = SUN_RADIUS_M * (w.star.T < 5000 ? 0.72 : w.star.T < 5500 ? 0.86 : 1), at: V3 = [radiusM / far, 0, 0];
  const frame = childFrame(sceneFrame(MILKY_WAY_KPC_PER_UNIT), { id: v.id, kind: 'system', unitPc: PC_PER_KM / 1e3, offset: SUN_POSITION.map((x, i) => x + dir[i]! * k) as V3, radius: 40 * AU_M });
  const from = (p: V3, s = 1) => { const q = onOld(p); return at.map((x, i) => x + s * q[i]!) as V3; };
  const site = siteOf(v.made), lakes = site?.wet && site.air === 'titan' ? { planet: { ...TAR, gravity: w.g, clouds: 'off' as const, rivers: false, water: 0, liquid: METHANE } } : null, sea = !lakes && ( geologyOf(v.made)?.geology === 'terra' || site?.wet);
  const siteAir = site?.air === 'earth' ? airOf(SEA)! : site?.air === 'dusty' ? airOf({ ...SEA, haze: 0.1, hazeKind: 'dust' })! : site?.air === 'titan' ? airOf(TAR)! : site?.air === 'thick' ? airOf(DIM)! : site?.air === 'mars' ? thinAir : undefined;
  // The march of the air is what draws thrown gas: where there is no air it gets a trace that nobody sees, deep enough for the gas.
  const trace = site && !siteAir && hasCloud(site.site) ? { pressurePa: 1e-7, temperatureK: 15000 * 0.04 * w.g / 8.314, molarKg: 0.04, rayleighM2: 1e-31, dust: { ...thinAir.dust, depth: 0 } } : undefined;
  // Io by day has its giant behind it, as wide as it stands in Io's sky.
  const giant = v.id === 'io-day' ? [{ id: 'giant', position: from(v.fwd, 4.217e8), radiusM: 7.15e7, temperatureK: 0, albedo: 0.45, gravity: 24.8, inertia: 20000, planet: LIVING.giant, spin: { pole: [-0.03, 0.02, 1] as V3, periodS: 35730 } }] : [];
  const b = v.behind, FAR_OFF = 3e8, behind = b ? [{ id: 'behind', position: from(b.way, FAR_OFF), radiusM: FAR_OFF * Math.sin(b.rad), temperatureK: 0, albedo: 0.4, gravity: 10, inertia: 20000, ...(b.giant ? { planet: LIVING.giant, spin: { pole: [-0.03, 0.02, 1] as V3, periodS: 35730 } } : {}) }] : [];
  const s2 = v.second, twin = s2 ? [{ id: 'sun b', position: from(s2.way, 2 * radiusM / Math.sin(s2.rad)), radiusM: 2 * radiusM, temperatureK: w.star.T * (s2.share * (far / Math.sin(s2.rad)) ** 2) ** .25 }] : [];
  return { frame, detailed: twin.length ? 2 : 1, time: 0n, look: { eye: from(v.eye), fwd: onOld(v.fwd), up: onOld(v.up), fov: v.fov }, ...(v.hours === undefined ? {} : { hours: v.hours }), spheres: [
    { id: 'sun a', position: from(v.sun, radiusM / far), radiusM, temperatureK: w.star.T },
    { id: 'world', position: at, radiusM: w.R, temperatureK: 0, albedo: sortOf(v.made) === 'ice' ? 0.6 : v.made === 'first-earth' ? 0.3 : 0.12, gravity: w.g, ...(lakes ?? {}), ...(sea ? { planet: { ...SEA, gravity: w.g } } : {}), land: { seed: w.seed, gravity: w.g, oldestGyr: w.age, made: v.made }, ...(siteAir ?? trace ? { air: (siteAir ?? trace)! } : sortOf(v.made) === 'mars' || geologyOf(v.made)?.geology === 'rust' ? { air: thinAir } : geologyOf(v.made)?.geology === 'terra' ? { air: airOf(SEA)! } : v.made === 'first-earth' ? { air: airOf(LIVING.wet)! } : v.made === 'io' ? { thrown: 'plumes' as const } : v.made === 'young' ? { thrown: 'disc' as const } : {}) }, ...giant, ...behind, ...twin,
  ] };
}
