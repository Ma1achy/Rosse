/** The journey's places and cameras. One address, one target; everything else follows. */
import { mkdirSync } from 'node:fs';
import { resolve } from './address';
import { skyAt, altAz } from './site';
import { latlon } from './address';
import { heading, over, writeView, type Camera, type Kit } from './view';
import type { Region } from './shots';

export const HOME = 'OW1:4711/13.-386.-310.6.15/1@-12.4854,142.4343', TARGET = 204, NIGHT = 14463693.3;
const RAD = Math.PI / 180;
export function kit(d: { tables: Float32Array; regions: Region[] }, dir: string): Kit { mkdirSync(dir, { recursive: true }); return { place: resolve(HOME), ...d, target: TARGET, dir }; }
/** First time after NIGHT when the star stands at this height (degrees) at the site, rising or setting. */
export function whenSun(k: Kit, alt: number, rising: boolean, from = NIGHT): number {
  const s = k.place.system, u = latlon(k.place.lat, k.place.lon), f = (t: number) => altAz(u, skyAt(k.place.galaxy, s, t, [0, 0, 0]).sun)[0]; let a = f(from);
  for (let t = from + 120; t < from + 3e5; t += 120) { const b = f(t); if (rising ? a < alt && b >= alt : a > alt && b <= alt) return t; a = b; } throw new Error('the star never stands there');
}
export function cameras(k: Kit): Record<string, () => Camera> {
  const u = latlon(k.place.lat, k.place.lon), sky = skyAt(k.place.galaxy, k.place.system, NIGHT, k.regions[TARGET]!.centre), [alt, az] = altAz(u, sky.target);
  const size: [number, number] = [1600, 1000];
  return {
    night: () => ({ name: 'night', eye: over(k, NIGHT, 1.7), fwd: heading(u, az - 4, alt - 1), up: u, fov: 48 * RAD, t: NIGHT, size, mag: 9 }),
    standing: () => ({ name: 'standing', eye: over(k, whenSun(k, 24, true), 1.7), fwd: heading(u, az, 6), up: u, fov: 40 * RAD, t: whenSun(k, 24, true), size }),
    plane: () => ({ name: 'plane', eye: over(k, whenSun(k, 24, true), 10000), fwd: heading(u, az, -14), up: u, fov: 48 * RAD, t: whenSun(k, 24, true), size }),
    orbit: () => ({ name: 'orbit', eye: over(k, whenSun(k, 24, true), 4e5), fwd: heading(u, az, -62), up: heading(u, az, 20), fov: 48 * RAD, t: whenSun(k, 24, true), size }),
  };
}
export function stills(d: { tables: Float32Array; regions: Region[] }, dir: string, names?: string, scale = 1) {
  const k = kit(d, dir), C = cameras(k);
  for (const n of names ? names.split(',') : Object.keys(C)) { const c = C[n]!(); c.size = c.size.map(x => Math.round(x * scale)) as [number, number]; if (scale < 1) c.spp = 1; console.log(n, JSON.stringify(writeView(k, c))); }
}
