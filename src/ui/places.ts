/** Ready scenes at one body of a star system, or on the ground of a world: what the system is made from, and from where one looks. The same list serves the app and the picture tools. */
import { DISCS, type DiscState } from '../universe/systems/hole';
import type { SavedSystem } from '../session/star-system';
import { MILKY_WAY_KPC_PER_UNIT as K, SUN_POSITION } from '../photometric/milky-way';
import { steps, written } from '../universe/clock';
import type { V3 } from './travel';

export interface Place { id: string; name: string; kind: string; system: SavedSystem;
  /** Of the main body: degrees above the plane it turns in, and how many of its radii away; a hole's radius is that of its shadow. */ above: number; radii: number;
  /** Not at the main body but down on a world: a bookmark. Degrees on its ground, m over it, and the moment (universe/clock.ts `written`). All that is seen there follows from the system's seed. */ ground?: { world: string; lat: number; lon: number; heightM: number; moment: string };
  /** Wait for a flare on this side. */ flare?: true; /** Opened by its name only, not in the page's list. */ unlisted?: true }
const beside: V3 = [SUN_POSITION[0] + 4e-4, SUN_POSITION[1] - 3e-4, SUN_POSITION[2] + 1e-4];
// So heavy a hole has no place beside the Sun: above the disc, with the whole galaxy behind it.
const over: V3 = [8 / K, 0, 5 / K], hole = (id: string, name: string, above: number, far: number, disc: DiscState = 'thin'): Place => ({ id, name, kind: 'Black hole', above, radii: far / Math.sqrt(27), system: { seed: 1, mass: DISCS[disc].massSun, age: 10, metals: 0, fed: DISCS[disc].eddington, ...(disc === 'thin' ? {} : { disc }), at: over } });
/** In a galaxy, beside the first of its young stars' jets: how many there are (0 is the switch: none), how far one stands, pc. */
export const JETS = { id: 'young-star-jets', name: 'Jets of a young star', kind: 'Jets', galaxy: 'spiral', count: 8, farPc: 1.6 } as const;
/** On the ground of worlds that nobody drew: a seed, a spot and an hour, and nothing else. What stands there follows (src/flora/sites/grown.ts). Not in the page's list before their pictures were judged. */
const down = (id: string, name: string, seed: number, world: string, lat: number, lon: number, seconds: number, heightM = 1.7): Place => ({ id, name, kind: 'Ground', above: 0, radii: 3, unlisted: true, system: { seed, mass: 1, age: 4.6, metals: 0, at: beside }, ground: { world, lat, lon, heightM, moment: written(steps(seconds)) } });
export const LANDINGS: readonly Place[] = [
  down('land-dry', 'Dry land', 356, 'A1', -7.2590903, 169.8563551, 26936), down('land-temperate', 'Mild wood', 356, 'A1', -20.6838597, -132.3885312, 80807), down('land-cold', 'Cold land', 356, 'A1', 36.6944669, 3.1990338, 9135),
  down('land-wet', 'Wet forest', 375, 'A1', -15.5508761, -28.9112337, 194664), down('land-coast', 'Coast', 356, 'A1', 37.0831405, 73.9873074, 65348), down('land-mountain', 'High mountain', 17, 'A2', -47.6429978, 126.0108061, 60795),
];
export const PLACES: readonly Place[] = [
  ...LANDINGS,
  { id: 'sun-like-star', name: 'Sun-like star', kind: 'Star', above: 10, radii: 3.2, system: { seed: 7, mass: 1, age: 4.6, metals: 0, stars: 1, at: beside } },
  { id: 'red-dwarf-flare', name: 'Red dwarf with a flare', kind: 'Star', above: 10, radii: 3.2, flare: true, system: { seed: 15, mass: .2, age: .02, metals: 0, stars: 1, at: beside } },
  // Giants are made from their light over the Sun's; the mass follows from the age. As the study's red giant (3900 K, cells .056 of its radius) and its supergiant (3600 K); from 7.5 radii one stands outside the supergiant's veil.
  { id: 'red-giant', name: 'Red giant', kind: 'Star', above: 7, radii: 3.2, system: { seed: 5, mass: 1, light: 1500, age: 1, metals: 0, stars: 1, at: beside } },
  { id: 'red-supergiant', name: 'Red supergiant', kind: 'Star', above: 8, radii: 7.5, system: { seed: 21, mass: 1, light: 5e4, age: .02, metals: 0, stars: 1, at: beside } },
  hole('black-hole-low', 'Black hole, 5° above its disc', 5, 60), hole('black-hole', 'Black hole, 30° above its disc', 30, 75), hole('black-hole-high', 'Black hole, 80° above its disc', 80, 75),
  hole('black-hole-opaque', 'Black hole with an opaque disc', 5, 60, 'opaque'), 
  // From 5 degrees its middle and lower bands are up to 23 % too bright beside the study; unlisted until the cause is found.
  { ...hole('black-hole-thick', 'Black hole with a thick disc', 5, 110, 'thick'), unlisted: true },
];
