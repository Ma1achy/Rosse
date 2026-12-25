/** Every single star of the galaxy round an eye, not only those in its picture: for a sky that is bent, or seen from a ship in flight. Each with the light its record gives it in the bands in use (tile-cull-count.wgsl, point stars). */
import { BAND_LUT_HEADER_VEC4S, BAND_LUT_N_AGE, BAND_LUT_N_Z, LUT_AGE, LUT_FLUX } from '../generated/config';
import { RADIATIVE_SPLAT_3D_FLOATS, Word } from '../types';

/** Cells of star_sky (lens/view.wgsl): longitude and height. */
export const CELLS = [256, 128] as const;
const half = (h: number) => { const e = h >> 10 & 31, m = h & 1023, s = h & 32768 ? -1 : 1; return s * (e === 0 ? m * 2 ** -24 : (1 + m / 1024) * 2 ** (e - 15)); };
const between = (l: Float32Array, at: number, n: number, x: number): [number, number, number] => { let hi = 1; for (let i = 1; i < n - 1; i++) if (l[at + i]! <= x) hi = i + 1; const a = l[at + hi - 1]!, b = l[at + hi]!; return [hi - 1, hi, Math.min(Math.max((x - a) / Math.max(b - a, 1e-8), 0), 1)]; };
/** nMgy of the star in record `o`, as if the table's distance were its own; `kExt`: extinction of the bands, for the colour of single hot stars. */
export function starLight(s: Float32Array, u: Uint32Array, o: number, lut: Float32Array, kExt: readonly number[]): [number, number, number] {
  const la = s[o + Word.log_amp]!; if (la === -22) return [0, 0, 0];
  const amp = la > 20 ? la : Math.log1p(Math.exp(la)), a = u[o + Word.spec01]!, b = u[o + Word.spec23]!, [i0, i1, f] = between(lut, LUT_AGE, BAND_LUT_N_AGE, half(a & 65535)), [z0, z1, h] = between(lut, 0, BAND_LUT_N_Z, half(a >>> 16)), w = half(b >>> 16);
  const at = (z: number, i: number, c: number) => lut[4 * (BAND_LUT_HEADER_VEC4S + z * BAND_LUT_N_AGE + i) + c]!, row = (i: number, c: number) => at(z0, i, c) * (1 - h) + at(z1, i, c) * h;
  return [0, 1, 2].map(c => {
    let v = amp * (row(i0, c) * (1 - f) + row(i1, c) * f); if (w > -1 && w < 0) v *= Math.exp(8 * w * (kExt[c]! - .86012));
    if (s[o + Word.quat + 3] === 2) { const hot = row(0, c), cool = row(BAND_LUT_N_AGE - 1, c); v *= 1 + s[o + Word.scale]! * Math.min(Math.max(3 * (hot - cool) / Math.max(hot + cool, 1e-30), -.9), .9); }
    return v;
  }) as [number, number, number];
}
export interface StarSky { cells: Uint32Array<ArrayBuffer>; stars: Float32Array<ArrayBuffer>; count: number }
/** `lists`: records, how many, and whether one counts. `eye`: scene units. `far`: scene units at which the table's light is what is seen (the distance it was made for). `past`: nearer than this belongs to the star system by the eye. */
export function starSky(lists: readonly { records: Float32Array; count: number; weight?: (i: number) => number }[], eye: readonly number[], lut: Float32Array, kExt: readonly number[], far: number, past = 0): StarSky {
  const stride = RADIATIVE_SPLAT_3D_FLOATS, out: { c: number; v: number[] }[] = []; void LUT_FLUX;
  for (const { records: s, count, weight } of lists) {
    const u = new Uint32Array(s.buffer, s.byteOffset, s.length);
    for (let i = 0; i < count; i++) {
      const o = i * stride, w = weight ? weight(i) : 1; if (w <= 0) continue;
      const own = s[o + Word.quat + 3] === 2, d = [0, 1, 2].map(k => s[o + Word.pos + k]! - eye[k]! + (own ? s[o + Word.quat + k]! : 0)), r = Math.hypot(...d); if (!(r > past)) continue;
      const n = d.map(x => x / r), l = starLight(s, u, o, lut, kExt).map(x => x * w * (far / r) ** 2); if (!(l[0]! + l[1]! + l[2]! > 0)) continue;
      out.push({ c: Math.min(Math.floor((1 - n[2]!) / 2 * CELLS[1]), CELLS[1] - 1) * CELLS[0] + Math.min(Math.floor((Math.atan2(n[1]!, n[0]!) / (2 * Math.PI) + .5) * CELLS[0]), CELLS[0] - 1), v: [...n, r, ...l, 0] });
    }
  }
  out.sort((a, b) => a.c - b.c); const cells = new Uint32Array(CELLS[0] * CELLS[1] + 1), stars = new Float32Array(Math.max(8 * out.length, 8));
  out.forEach((x, i) => { cells[x.c + 1]!++; stars.set(x.v, 8 * i); }); for (let i = 0; i < cells.length - 1; i++) cells[i + 1]! += cells[i]!;
  return { cells, stars, count: out.length };
}
