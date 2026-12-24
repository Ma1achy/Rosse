// The views of the sheets: where the camera stands, which way it looks, where the sun is.
import { type V3, Rand, add, basis, cross, dot, mad, scale, unit } from './core.ts';
import { Surface } from './pages.ts';
import { type View } from './render.ts';
import { F, FIELDS, type Kind, WORLDS, macro, prepare } from './worlds.ts';

const deg = Math.PI / 180;
const latlon = (a: number, b: number): V3 => [Math.cos(a * deg) * Math.cos(b * deg), Math.cos(a * deg) * Math.sin(b * deg), Math.sin(a * deg)];
export const east = (u: V3): V3 => unit([-u[1], u[0], 1e-9]);
/** Direction from local azimuth (from north, clockwise) and height, degrees. */
export const heading = (u: V3, az: number, el: number): V3 => { const e = east(u), n = cross(u, e); return unit(add(add(scale(e, Math.sin(az * deg) * Math.cos(el * deg)), scale(n, Math.cos(az * deg) * Math.cos(el * deg))), scale(u, Math.sin(el * deg)))); };
const base = { width: 1600, height: 1000, spp: 4, time: 0, seed: 1, clouds: false, stars: false, detail: 1.15 };

export function globe(k: Kind, lat: number, lon: number, phase: number, o: Partial<View> = {}): View {
  const w = prepare(WORLDS[k]), u = latlon(lat, lon), fov = 24 * deg, fill = 0.88, dist = w.R * (k === 'rock' ? 1.75 : 1) / Math.sin(fov / 2 * fill), e = scale(u, dist), f = scale(u, -1), r = unit(cross(f, [0, 0, 1])), up = cross(r, f);
  const sun = unit(add(add(scale(u, Math.cos(phase * deg)), scale(r, -Math.sin(phase * deg) * 0.96)), scale(up, Math.abs(Math.sin(phase * deg)) * 0.28)));
  return { ...base, world: w, eye: e, fwd: f, up, fov, sun: k === 'lava' ? w.axis : sun, ...o };
}
/** Camera `above` m over the ground at u, looking along az/el (degrees); sun at sunAz/sunEl. */
export function stand(k: Kind, u: V3, above: number, az: number, el: number, fov: number, sunAz: number, sunEl: number, o: Partial<View> = {}): View {
  const w = prepare(WORLDS[k]), s = new Surface(w), t = Math.max(above / 300, 0.01); let h = k === 'ocean' ? 0 : s.height(scale(u, w.R), t); if (w.sea) h = Math.max(h, 0);
  return { ...base, world: w, eye: scale(u, w.R + h + above), fwd: heading(u, az, el), up: u, fov: fov * deg, sun: k === 'lava' ? w.axis : heading(u, sunAz, sunEl), ...o };
}
/** Best of n random places by a score on the large-scale maps. */
export function find(k: Kind, score: (m: Float64Array, u: V3, near: (d: number, az: number) => Float64Array) => number, n = 6000, seed = 11): V3 {
  const w = prepare(WORLDS[k]), r = new Rand(seed); let best = -1e30, at: V3 = [0, 0, 1];
  for (let i = 0; i < n; i++) {
    const u = r.dir(), m = new Float64Array(FIELDS); macro(w, u, m);
    const s = score(m, u, (d, az) => { const q = new Float64Array(FIELDS); macro(w, unit(mad(u, heading(u, az, 0), d / w.R)), q); return q; }); if (s > best) { best = s; at = u; }
  }
  return at;
}
/** Azimuth (degrees) with the best score of the map around a place. */
export function facing(k: Kind, u: V3, score: (near: (d: number) => Float64Array) => number): number {
  const w = prepare(WORLDS[k]); let best = -1e30, az = 0;
  for (let a = 0; a < 360; a += 10) { const s = score(d => { const q = new Float64Array(FIELDS); macro(w, unit(mad(u, heading(u, a, 0), d / w.R)), q); return q; }); if (s > best) { best = s; az = a; } }
  return az;
}
export { F, dot, basis, latlon, deg };

/** A place by longitude and latitude, degrees. */
export const at = (lon: number, lat: number): V3 => latlon(lat, lon);
