/**
 * From a star field's point to the suns of its system, without a step. The field draws a star with the colour of a population of its age and scales all its stars by one
 * weight, which moves with the camera; a system's suns are black bodies of their own warmth. Where the suns take over they start with the point's very light, channel by channel,
 * and come to their own by a tenth of that distance. Only the look of the suns from afar is touched, never what falls on the planets.
 */
import { BAND_LUT_HEADER_VEC4S, BAND_LUT_N_AGE, BAND_LUT_N_Z, LUT_AGE, LUT_FLUX } from '../generated/config';
import { compileBandLut } from '../spectra';
import type { ObsState } from '../types';
import { BALL_FLOATS, SOURCE_FLOATS, type BodyFrame } from './frame';
import type { V3 } from './light';
import { AU_M, type BodyScene } from './scene';

/** Share of the hand-over's distance at which the suns are wholly their own. */
const OWN = .1;
type Table = Pick<ReturnType<typeof compileBandLut>, 'lut' | 'kExt'>;
const tables = new Map<string, Table>();
function tableOf(obs: ObsState): Table {
  const key = JSON.stringify(obs); let t = tables.get(key);
  if (!t) { if (tables.size > 3) tables.clear(); tables.set(key, t = compileBandLut(obs)); }
  return t;
}
function between(t: Float32Array, first: number, n: number, x: number): [number, number, number] {
  let i = 0;
  while (i < n - 2 && t[first + i + 1]! < x) i++;
  const a = t[first + i]!, b = t[first + i + 1]!;
  return [i, i + 1, Math.min(1, Math.max(0, (x - a) / (b - a || 1)))];
}
/** Light of a point of the field in each channel, nMgy, at one unit of the scene; `reach2`: the square of the distance the tables are made for, scene units. */
export function pointLight(p: NonNullable<BodyScene['arrival']>, { lut: table, kExt }: Table, weight: number, reach2: number): V3 {
  const [a0, a1, fa] = between(table, LUT_AGE, BAND_LUT_N_AGE, p.logAge), [z0, z1, fz] = between(table, 0, BAND_LUT_N_Z, p.metals), at = (z: number, a: number, c: number) => table[4 * (BAND_LUT_HEADER_VEC4S + z * BAND_LUT_N_AGE + a) + c]!;
  const colour = [0, 1, 2].map(c => (1 - fz) * ((1 - fa) * at(z0, a0, c) + fa * at(z0, a1, c)) + fz * ((1 - fa) * at(z1, a0, c) + fa * at(z1, a1, c))), m = p.measured;
  // Catalogue stars are drawn by their measured brightness, and take no part in the weight (tile-cull-count.wgsl, catalogue_flux).
  return colour.map((x, c) => m ? m.visual * x / table[LUT_FLUX]! * Math.exp(-m.redder * (kExt[c]! - 1)) : p.light * weight * reach2 * x) as V3;
}
/** What the suns' discs are brightened by in each channel: 1 near by. `near`: where the star field begins, `unitM`: m in a unit of the scene. */
export function easing(f: BodyFrame, point: V3, unitM: number, near: number): V3 {
  const suns = [0, 1, 2].map(c => f.sourceRow.reduce((a, _, k) => a + f.sources[k * SOURCE_FLOATS + c]!, 0) * (AU_M / unitM) ** 2), x = Math.min(1, Math.max(0, 1 - Math.log(f.distanceM / unitM / near) / Math.log(OWN))), w = x * x * (3 - 2 * x);
  return suns.map((s, c) => s > 0 && point[c]! > 0 ? Math.min(20, Math.max(.05, point[c]! / s)) ** w : 1) as V3;
}
export function ease(scene: BodyScene, f: BodyFrame, obs: ObsState, weight: number, reach2: number, unitM: number, near: number): void {
  if (!scene.arrival || f.distanceM < OWN * near * unitM) return;
  const g = easing(f, pointLight(scene.arrival, tableOf(obs), weight, reach2), unitM, near);
  for (const row of f.sourceRow) for (let c = 0; c < 3; c++) f.balls[row * BALL_FLOATS + 12 + c]! *= g[c]!;
}
