// The land under the climate: plates and raw ground from ../planet-surfaces, rivers and slopes from ../planet-land, with this folder's climate as their rain and warmth.
//   node globe.ts crust WORLD.json OUT.f32 N             raw ground before mountains are raised and cut, for the first, coarse climate
//   node globe.ts land  WORLD.json OUT.f32 N CLIMATE_DIR ground after rivers have cut it under that climate; also what it needs again for finer maps
// WORLD.json comes from `planet-climate record NAME`. Files hold 6 x N x N heights (m, sea bed below 0), then the share of sea.
import { readFileSync, writeFileSync } from 'node:fs';
import { type V3, clamp, mix, noise, sat, smooth } from '../planet-surfaces/core.ts';
import { type World, WORLDS, earthHeight, prepare } from '../planet-surfaces/worlds.ts';
import { earthSource } from '../planet-land/sources.ts';
import { Globe, Land, type Source } from '../planet-land/land.ts';
import { Store } from '../planet-land/store.ts';

export interface Made { seed: number; radius: number; g: number; sea: number; land: number; tilt: number; lapse: number }
export function worldOf(j: Made): World { const w: World = { ...WORLDS.earth, R: j.radius, g: j.g, seed: j.seed, seaShare: j.sea, landPlates: j.land, given: true, top: 9000 * 9.81 / j.g }; delete w.rain; delete w.shift; delete w.plates; return prepare(w); }
/** Equal-angle cube cell centres, as in Globe.chart and grid.rs. */
export const chart = (f: number, x: number, y: number, n: number): V3 => { const u = Math.tan(((x + 0.5) / n * 2 - 1) * Math.PI / 4), v = Math.tan(((y + 0.5) / n * 2 - 1) * Math.PI / 4), w = f & 1 ? -1 : 1, r = 1 / Math.sqrt(1 + u * u + v * v); return (f < 2 ? [w * r, u * r, v * r] : f < 4 ? [v * r, w * r, u * r] : [u * r, v * r, w * r]) as V3; };
/** Bilinear reading of a cube map, clamped at sector edges (used for broad fields only). */
export function readCube(a: Float32Array, n: number, d: V3): number {
  const m = Math.max(Math.abs(d[0]), Math.abs(d[1]), Math.abs(d[2])), k = Math.abs(d[0]) === m ? 0 : Math.abs(d[1]) === m ? 1 : 2, f = 2 * k + (d[k]! < 0 ? 1 : 0), q = (t: number) => clamp((Math.atan(t / m) * 4 / Math.PI + 1) / 2 * n - 0.5, 0, n - 1.001), x = q(d[(k + 1) % 3]!), y = q(d[(k + 2) % 3]!), i = Math.floor(x), j = Math.floor(y), o = f * n * n + j * n + i, p = x - i, r = y - j;
  return (a[o]! * (1 - p) + a[o + 1]! * p) * (1 - r) + (a[o + n]! * (1 - p) + a[o + n + 1]! * p) * r;
}
const F = (p: string) => { const b = readFileSync(p); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
/** planet-land's source with rain, run-off and warmth of the climate maps (12 months each). */
export function sourceOf(w: World, j: Made, dir: string): Source {
  const area = F(`${dir}/area.f32`), c = area.length, n = Math.round(Math.sqrt(c / 6)), year = (k: string) => { const a = F(`${dir}/${k}.f32`), o = new Float32Array(c); for (let i = 0; i < a.length; i++) o[i % c]! += a[i]! / 12; return o; }, rain = year('rain'), run = year('run'), t = year('t'), h = F(`${dir}/h.f32`), ice = F(`${dir}/ice.f32`), Y = 86400 * 365.25 / 1000;
  const low = t.map((x, i) => x + j.lapse * h[i]!), s = earthSource({ ...w, rain: [0, 1, 2, 3, 4, 5].map(() => new Float32Array(96 * 96).fill(0.5)), zonal: { T: new Float64Array(90).fill(15), albedo: new Float64Array(90), mean: 15, bond: 0.3, iceLat: 90 } });
  // river steepness follows from water: the solver's K is per unit run-off, so only run-off is handed over
  const at = s.at; s.lapse = j.lapse; s.at = (d, o) => { at(d, o); const p = readCube(rain, n, d) * Y, r = readCube(run, n, d) * Y, wob = Math.exp(0.22 * noise(d[0] * 9, d[1] * 9, d[2] * 9, w.seed + 91)); o.run = 0.015 + (0.75 * r + 0.25 * p * p / (p + 1.2)) * wob; o.arid = smooth(0.6, 0.15, p * wob); o.T = readCube(low, n, d); void ice; void sat; void mix; };
  return s;
}
/** The whole land of a made world, coarse to fine, from its folder. Solved maps are kept on disk beside it. */
export function landOf(dir: string, n: number): { w: World; j: Made; land: Land } { const j = JSON.parse(readFileSync(`${dir}/world.json`, 'utf8')) as Made, w = worldOf(j), s = sourceOf(w, j, `${dir}/c0`); return { w, j, land: new Land(s, n, () => {}, new Store(`${dir}/maps`, `n${n}`)) }; }
if (process.argv[1]?.endsWith('globe.ts')) {
  const [, , what, world, out, size, dir] = process.argv, j = JSON.parse(readFileSync(world!, 'utf8')) as Made, w = worldOf(j), n = +size!, c = 6 * n * n, h = new Float32Array(2 * c), t0 = performance.now();
  if (what === 'crust') { for (let i = 0; i < c; i++) { const e = earthHeight(w, chart(Math.floor(i / (n * n)), i % n, Math.floor(i / n) % n, n)); h[i] = e.h; h[c + i] = e.h > 0 ? 0 : 1; } }
  else { const s = sourceOf(w, j, dir!), at = out!.replace(/\/[^/]*$/, ''), G = new Globe(s, n, t => console.log(t), new Store(`${at}/maps`, `n${n}`)); for (let i = 0; i < c; i++) { const z = G.h[i]!; h[i] = z; h[c + i] = z > 0 ? 0 : 1; } writeFileSync(out!.replace('.f32', '.area.f32'), G.A); }
  writeFileSync(out!, h); console.log(`${what} 6 x ${n}^2: ${((performance.now() - t0) / 1000).toFixed(1)} s`);
}
