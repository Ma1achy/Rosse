// Every view of the picture branch.
import { type V3, cross, unit, scale } from '../planet-surfaces/core.ts';
import { type View } from '../planet-surfaces/render.ts';
import { type World } from '../planet-surfaces/worlds.ts';
import { SLOT, elementProbe, gammaProbe, slots } from './probes.ts';
import { GEO } from './worlds.ts';

export interface Shot { view: () => View }
const deg = Math.PI / 180, base = { width: 1600, height: 1600, spp: 4, time: 0, seed: 1, clouds: false, stars: false, detail: 1.1 };
/** Whole globe. phase: angle sun-body-eye, light from the left; tilt lifts the sun. */
export function globe(w: World, lat: number, lon: number, phase: number, o: Partial<View> = {}, fill = 0.93, tilt = 0.12): View {
  const u: V3 = [Math.cos(lat * deg) * Math.cos(lon * deg), Math.cos(lat * deg) * Math.sin(lon * deg), Math.sin(lat * deg)], fov = 20 * deg, size = w.body ? 0.84 * Math.max(...w.body.slice(0, 3)) : 1.004, e = scale(u, w.R * size / Math.sin(fov / 2 * fill)), f = scale(u, -1), r = unit(cross(f, [0, 0, 1])), up = cross(r, f), s = Math.sin(phase * deg), c = Math.cos(phase * deg);
  return { ...base, world: w, eye: e, fwd: f, up, fov, sun: unit([0, 1, 2].map(i => u[i]! * c - r[i]! * s + up[i]! * s * tilt) as V3), ...o };
}
const FACE: Record<string, [number, number, number]> = { moon: [8, -26, 28], mercury: [5, 60, 40], mars: [6, 262, 30], ice: [8, 60, 30], sulphur: [5, 40, 25], carbon: [12, 30, 38], metal: [10, 100, 42], 'asteroid-S': [18, 62, 45], 'asteroid-C': [15, 80, 45], 'asteroid-X': [20, 70, 45], 'asteroid-V': [-20, 40, 42], 'asteroid-E': [15, 65, 40], 'asteroid-D': [15, 75, 40], 'asteroid-A': [18, 70, 45] };
export const SHOTS: Record<string, Shot> = {};
for (const k in GEO) { const [a, b, c] = FACE[k]!; SHOTS[k] = { view: () => globe(GEO[k]!, a, b, c) }; SHOTS[k + '-map'] = { view: () => globe(GEO[k]!, a, b, c, { um: slots(SLOT.n), probe: elementProbe }) }; SHOTS[k + '-gamma'] = { view: () => globe(GEO[k]!, a, b, c, { um: slots(SLOT.n), probe: gammaProbe(GEO[k]!, 150) }) }; }
