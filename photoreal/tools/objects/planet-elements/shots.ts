// Every view of the picture branch.
import { type V3, cross, mad, sub, unit, scale } from '../planet-surfaces/core.ts';
import { Surface } from '../planet-surfaces/pages.ts';
import { heading } from '../planet-surfaces/views.ts';
import { type View } from '../planet-surfaces/render.ts';
import { type World } from '../planet-surfaces/worlds.ts';
import { SEVEN, SLOT, bandProbe, elementProbe, gammaProbe, slots } from './probes.ts';
import { GEO } from './worlds.ts';

export interface Shot { view: () => View }
const deg = Math.PI / 180, base = { width: 1600, height: 1600, spp: 4, time: 0, seed: 1, clouds: false, stars: false, detail: 1.1 };
/** Whole globe. phase: angle sun-body-eye, light from the left; tilt lifts the sun. */
export function globe(w: World, lat: number, lon: number, phase: number, o: Partial<View> = {}, fill = 0.93, tilt = 0.12): View {
  const u: V3 = [Math.cos(lat * deg) * Math.cos(lon * deg), Math.cos(lat * deg) * Math.sin(lon * deg), Math.sin(lat * deg)], fov = 20 * deg, size = w.body ? 0.84 * Math.max(...w.body.slice(0, 3)) : 1.004, e = scale(u, w.R * size / Math.sin(fov / 2 * (w.body && w.body.length < 5 ? 0.78 : fill))), f = scale(u, -1), r = unit(cross(f, [0, 0, 1])), up = cross(r, f), s = Math.sin(phase * deg), c = Math.cos(phase * deg);
  return { ...base, world: w, eye: e, fwd: f, up, fov, sun: unit([0, 1, 2].map(i => u[i]! * c - r[i]! * s + up[i]! * s * tilt) as V3), ...o };
}
const FACE: Record<string, [number, number, number]> = { moon: [8, -26, 38], mercury: [5, 60, 55], mars: [6, 262, 34], ice: [8, 60, 30], sulphur: [5, 20, 28], carbon: [12, 30, 52], metal: [10, 100, 52], 'asteroid-S': [18, 62, 45], 'asteroid-C': [-25, 130, 40], 'asteroid-X': [28, 215, 45], 'asteroid-V': [-20, 40, 42], 'asteroid-E': [35, 300, 40], 'asteroid-D': [-10, 100, 40], 'asteroid-A': [25, 40, 45] };
/** Camera near a crater: look from `out` crater widths away at this height angle toward its middle. az: from north, clockwise. */
export function near(w: World, u: V3, D: number, az: number, el: number, dist: number, sunAz: number, sunEl: number, fov = 34, o: Partial<View> = {}): View {
  const s = new Surface(w), h = s.height(scale(u, w.R), D / 200), at = scale(u, w.R + h), back = heading(u, az + 180, el), eye = mad(at, back, dist * D);
  return { ...base, width: 1600, height: 1000, world: w, eye, fwd: unit(sub(at, eye)), up: u, fov: fov * deg, sun: heading(u, sunAz, sunEl), ...o };
}
export const PUNCH: V3 = unit([0.7457, 0.3932, -0.5379]), PUNCH_D = 45.7e3;
export const SHOTS: Record<string, Shot> = {};
const punch = (o: Partial<View> = {}) => near(GEO.moon!, PUNCH, PUNCH_D, 20, 48, 2.6, 285, 34, 34, o);
SHOTS['crater'] = { view: () => punch() }; SHOTS['crater-map'] = { view: () => punch({ um: slots(SLOT.n), probe: elementProbe }) };
for (const k in GEO) { const [a, b, c] = FACE[k]!; SHOTS[k] = { view: () => globe(GEO[k]!, a, b, c) }; SHOTS[k + '-map'] = { view: () => globe(GEO[k]!, a, b, c, { um: slots(SLOT.n), probe: elementProbe }) }; SHOTS[k + '-bands'] = { view: () => globe(GEO[k]!, a, b, c, { um: SEVEN, probe: bandProbe }) }; SHOTS[k + '-gamma'] = { view: () => globe(GEO[k]!, a, b, c, { um: slots(SLOT.n), probe: gammaProbe(GEO[k]!, k === 'mars' ? 540 : 150) }) }; }
