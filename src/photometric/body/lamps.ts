/**
 * Lamps on the ground of a ball, as rows for the shader (body/lamps.wgsl): the weak half of the one light list (docs/modules.md 2.4). A town
 * is thousands of them, an orbit away a few pixels wide. Every frame those that matter are laid out anew for the eye: lamps that would share
 * a few pixels are added up into one as wide as they lie apart, so their light is kept at every distance; the strongest 256 go into the
 * table; a grid of 24 x 24 cells on the ground names for each cell the 8 that light it most, and what it does not name falls on it as even
 * light. Nothing is lost and nothing is drawn twice.
 *
 * The strength of a lamp is given as people do, in lumens and kelvin; its light in any band follows from a black body of that heat.
 * COUNTS: a texture of 64 x 35 texels, rgba32float, 36 KB. On the ground 3 + 8 x 2 loads a pixel, in haze the same once a ray. No pass of its own.
 * What stands between a lamp and a place (a hill, a wall) is not asked yet: that needs a view from the lamp.
 */
import { radiance } from './scene';
import type { Bands } from './frame';
import type { V3 } from './light';

/** `at`: from the ball's centre on the turning ground's axes, m. Light all round. */
export interface Lamp { at: V3; lumens: number; kelvin: number; /** of the shining body, m */ radiusM: number }
export const LAMPS_MOST = 256, SIDE = 24, EACH = 8, WIDE = 64, ROWS = Math.ceil((2 * LAMPS_MOST + 3 * SIDE * SIDE) / WIDE), HEAD_FLOATS = 16;

/** Luminance of a black body, cd/m2: the eye's answer by day as a sum of two bells (Wyman, Sloan and Shirley 2013, PRIOR), 683 lm/W. */
export function luminance(kelvin: number): number {
  let s = 0; for (let nm = 380; nm < 780; nm += 5) { const um = nm / 1e3, y = .821 * Math.exp(-.5 * ((nm - 568.8) * (nm < 568.8 ? .0213 : .0247)) ** 2) + .286 * Math.exp(-.5 * ((nm - 530.9) * (nm < 530.9 ? .0613 : .0322)) ** 2); s += y * 1.191042972e-16 / (um * 1e-6) ** 5 / Math.expm1(14387.769 / (um * kelvin)) * 5e-9; }
  return 683 * s;
}
const heat = new Map<number, number>();
/** Light of one lumen of this heat on a face square to it 1 km away, in each channel, nMgy. */
export function perLumen(kelvin: number, bands: Bands): V3 {
  let l = heat.get(kelvin); if (l === undefined) heat.set(kelvin, l = luminance(kelvin));
  // A face of `area` m2 of that heat gives the candelas of one lumen all round.
  const area = 1 / (4 * Math.PI) / l; return [0, 1, 2].map(c => bands.channels[c]!.reduce((a, [um, w]) => a + w * radiance(kelvin, um, bands.z), 0) * area * 1e-6) as V3;
}
/** Share of a town's lamps that burn when the sun stands so high there, degrees: people light them one by one as it gets dark. */
export const burning = (sunUp: number) => { const t = Math.min(Math.max((3 - sunUp) / 8, 0), 1); return t * t * (3 - 2 * t); };
/** A lamp or a group of them, km from the eye on the view's axes. */
export interface Shining { at: V3; light: V3; radius: number }
const sum = (v: V3) => v[0] + v[1] + v[2], far2 = (a: V3, b: V3) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
/** Adds up what lies within `width` x distance of each other, wider and wider until at most `most` are left. The sum of their light stays, to the last digit but rounding. */
export function gathered(all: readonly Shining[], width: number, most = LAMPS_MOST): Shining[] {
  let now = [...all]; for (let w = width; ; w *= 1.6) {
    const cell = new Map<string, { s: number; at: V3; light: V3; own: Shining[] }>();
    for (const x of now) { const d = Math.hypot(...x.at), step = 2 ** Math.ceil(Math.log2(Math.max(d * w, 1e-6))), key = w > 0 ? [Math.log2(step), ...x.at.map(v => Math.floor(v / step))].join() : String(cell.size), c = cell.get(key) ?? { s: 0, at: [0, 0, 0] as V3, light: [0, 0, 0] as V3, own: [] }, q = sum(x.light); c.s += q; for (let i = 0; i < 3; i++) { c.at[i]! += x.at[i]! * q; c.light[i]! += x.light[i]!; } c.own.push(x); cell.set(key, c); }
    now = [...cell.values()].map(c => { if (c.own.length === 1) return c.own[0]!; const at = c.at.map(v => v / c.s) as V3; return { at, light: c.light, radius: Math.sqrt(c.own.reduce((a, x) => a + sum(x.light) * (far2(x.at, at) + x.radius ** 2), 0) / c.s) }; });
    if (now.length <= most) return now.sort((a, b) => sum(b.light) - sum(a.light) || a.at[0] - b.at[0]);
    if (w <= 0) w = 1e-4;
  }
}
/** The lamps of a ball that burn now, from the eye. `view`: from the ground's axes to the view's; `eye`: on the ground's, km; `suns`: ways to them, on the ground's; `pixel`: radians. */
export function shining(lamps: readonly Lamp[], view: (v: V3) => V3, eye: V3, suns: readonly V3[], bands: Bands, pixel: number): Shining[] {
  const out: Shining[] = [], each = new Map<number, V3>();
  for (const l of lamps) {
    const r = Math.hypot(...l.at), up = Math.max(...suns.map(s => (s[0] * l.at[0] + s[1] * l.at[1] + s[2] * l.at[2]) / r), -1), on = burning(Math.asin(Math.min(up, 1)) * 180 / Math.PI); if (on <= 0) continue;
    // Not from behind the round of the world.
    const at = l.at.map((x, i) => x / 1e3 - eye[i]!) as V3, d = Math.hypot(...at), e = Math.hypot(...eye), dip = Math.sqrt(Math.max(e * e - (r / 1e3) ** 2, 0)) + 60; if (d > dip && d > 200) continue;
    let q = each.get(l.kelvin); if (!q) each.set(l.kelvin, q = perLumen(l.kelvin, bands)); out.push({ at: view(at), light: q.map(x => x * l.lumens * on) as V3, radius: l.radiusM / 1e3 });
  }
  return gathered(out, 2 * pixel);
}
export interface LampTable { head: Float32Array<ArrayBuffer>; texels: Float32Array<ArrayBuffer> }
/** The table for lamps already gathered. x, y, up: axes of the level ground; `middle`: a place on it, from the eye; `body`: the ball's row. */
export function lampTable(lamps: readonly Shining[], x: V3, y: V3, up: V3, middle: V3, body: number): LampTable {
  const head = new Float32Array(HEAD_FLOATS), texels = new Float32Array(WIDE * ROWS * 4); if (!lamps.length) return { head, texels };
  const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], rel = (p: V3): V3 => [p[0] - middle[0], p[1] - middle[1], p[2] - middle[2]], reach = Math.max(...lamps.map(l => Math.max(Math.abs(dot(rel(l.at), x)), Math.abs(dot(rel(l.at), y))))), half = Math.max(reach * 1.25, .05);
  head.set([...x, body, ...y, half, ...up, lamps.length, ...middle, 0]);
  lamps.forEach((l, i) => texels.set([...l.at, l.radius, ...l.light, 0], 8 * i));
  for (let j = 0; j < SIDE; j++) for (let i = 0; i < SIDE; i++) {
    const u = ((i + .5) / SIDE * 2 - 1) * half, v = ((j + .5) / SIDE * 2 - 1) * half, at = [0, 1, 2].map(k => middle[k]! + x[k]! * u + y[k]! * v) as V3, w = half / SIDE, o = 4 * (2 * LAMPS_MOST + 3 * (j * SIDE + i));
    // By the light in the cell's nearest corner's reach: one inside the cell always counts as near.
    const by = lamps.map((l, k) => ({ k, e: sum(l.light) / Math.max(far2(l.at, at) - w * w, (.3 * w) ** 2 + l.radius ** 2) })).sort((a, b) => b.e - a.e || a.k - b.k), named = by.slice(0, EACH);
    for (let k = 0; k < EACH; k++) texels[o + k] = named[k]?.k ?? -1;
    for (const { k } of by.slice(EACH)) { const l = lamps[k]!, d = far2(l.at, at) + l.radius ** 2, rise = Math.max(0, dot([l.at[0] - at[0], l.at[1] - at[1], l.at[2] - at[2]], up)) / Math.sqrt(d); for (let c = 0; c < 3; c++) texels[o + 8 + c]! += l.light[c]! / d * rise; }
  }
  return { head, texels };
}
