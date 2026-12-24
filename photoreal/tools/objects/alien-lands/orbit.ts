// A world of this job seen from orbit, by the globe renderer of planet-surfaces. The last level of detail: a forest is the mean light its leaves send back, from the same pigments as the leaf in the hand.
import { slab } from '../living-ground/light.ts';
import { type Material, SPECTRA } from '../planet-surfaces/materials.ts';
import { prepare, WORLDS as BODIES } from '../planet-surfaces/worlds.ts';
import { globe } from '../planet-surfaces/views.ts';
import type { View } from '../planet-surfaces/render.ts';
import { flora } from './isle.ts';
import { SPECIES } from '../living-ground/species.ts';
import type { Pigment } from '../living-ground/light.ts';
import { world } from './world.ts';
const UM = [0.35, 0.42, 0.48, 0.55, 0.62, 0.68, 0.75, 0.86, 1.03, 1.25, 1.65, 2.2], WATER = [1, 1, 1, 1, 1, 1, 1, 1, 0.96, 0.9, 0.55, 0.28];
/** Light a crown sends back, from one leaf: many leaves throw it to and fro (r = leaf back plus through), and about two fifths of what is seen is shade. Beyond 720 nm the pigments let all light go; leaf water takes the long waves. */
export function crown(p: Pigment): number[] { return UM.map((u, i) => { const [r, t] = u > 0.73 ? [0.47, 0.44] : slab(p, Math.max(400, u * 1000)), w = (r + t) * WATER[i]!, inf = (1 - Math.sqrt(1 - w)) / (1 + Math.sqrt(1 - w)); return 0.62 * inf * (u > 0.73 && (p.dusk ?? 0) > 0.3 && u < 0.9 ? 0.35 : 1); }); }
export function orbit(name: string, lat: number, lon: number, phase: number): View { const w = world(name, { imaginedLife: true }), F = flora(w), ps = F.trees.map(n => crown(SPECIES[n]!.pigment)), mean = UM.map((_, i) => ps.reduce((s, q) => s + q[i]!, 0) / ps.length), dry = UM.map((_, i) => 0.55 * SPECTRA.dryGrass[i]! + 0.45 * mean[i]!), cover: Partial<Record<Material, number[]>> = { forest: mean, grass: UM.map((_, i) => 0.7 * mean[i]! + 0.3 * SPECTRA.soil[i]!), dryGrass: dry }, body = prepare({ ...BODIES.earth, name, seed: w.seed, star: { T: w.stars[0]!.teff, flux: 1361, radius: name === 'vesper' ? 0.016 : 0.0047 } }), v = globe('earth', lat, lon, phase, { clouds: true, stars: true }); return { ...v, world: body, cover, width: 1920, height: 1200 }; }
