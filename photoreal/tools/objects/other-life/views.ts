// Places and cameras.
import { type V3, Mesh, Rand, TAU, cell2, clamp, fbm, ground, mix, noise, smooth, stand, stone, unit } from './bodies.ts';
import { UNIT } from '../living-ground/kit.ts';
import { AWAKE, type State, fits, grow, plan } from './kinds.ts';
import { type Band, BANDS, World, brown, steps } from './matter.ts';
export interface Shot { w: World; view: Record<string, number | number[] | string>; film: Record<string, string | number> }
type Opt = Record<string, string>;
export const VIEWS: Record<string, (o: Opt) => Shot | Promise<Shot>> = {};
const num = (o: Opt, k: string, d: number) => o[k] === undefined ? d : +o[k]!;
const world = (o: Opt) => new World((o.band as Band) ?? 'visible');
/** Light and air of each place. Star in W/m2/um above the air at the three wavelengths of the band (black body of `star` K, dimmed by distance). */
export function sky(site: string, band: Band): Record<string, number | number[]> { const um = BANDS[band].um, B = (T: number, k: number) => um.map(u => k * 1.191e8 / u ** 5 / (Math.exp(14388 / (u * T)) - 1)), vis = band === 'visible', near = band === 'near', ray = (d: number) => um.map(u => d * (0.55 / u) ** 4), haze = (d: number, p: number) => um.map(u => d * (0.55 / u) ** p), base = { um: [...um], wide: BANDS[band].wide }; void vis; void near;
  const S: Record<string, Record<string, number | number[]>> = {
    slag: { star: B(4300, 1.9e-4), sun: [205, 9], gas: ray(0.16), haze: haze(0.30, 0.9), white: [0.90, 0.80, 0.62], hazeg: 0.72, scale: 9000, warm: 500, cloud: 0.12, sunr: 0.012 },
    brim: { star: B(5600, 5.5e-5), sun: [215, 32], gas: ray(0.004), haze: haze(0.05, 1.2), white: [0.97, 0.96, 0.85], hazeg: 0.6, scale: 3000, warm: 120, sunr: 0.0012 },
    clang: { star: B(5000, 6e-5), sun: [212, 24], gas: ray(0.22), haze: haze(0.22, 0.5), white: [0.95, 0.94, 0.92], hazeg: 0.7, scale: 7000, warm: 224, cloud: 0.42, sunr: 0.003 },
    tallow: { star: B(5772, 7.4e-7), sun: [200, 26], gas: ray(0.2), haze: um.map(u => 2.2 * (0.55 / u) ** 1.6), white: um.map(u => clamp(0.985 - 0.42 * Math.exp(-(u - 0.45) / 0.07), 0.3, 0.99)), hazeg: 0.62, scale: 18000, warm: 92, sunr: 0.0005 },
    pan: { star: B(5400, 5.0e-5), sun: [218, 30], gas: ray(0.07), haze: haze(0.08, 1), white: [0.95, 0.93, 0.88], scale: 9000, warm: 300, sunr: 0.0045, cloud: 0.1 },
    ring: { star: B(5772, 7.4e-7), sun: [20, 12], gas: [0, 0, 0], haze: [0, 0, 0], white: [1, 1, 1], scale: 1e9, warm: 3, stars: 1, sunr: 0.0005 },
    press: { star: B(4800, 4e-5), sun: [215, 38], gas: ray(2.4), haze: haze(0.5, 0.3), white: [0.97, 0.96, 0.94], hazeg: 0.75, scale: 2600, warm: 350, sunr: 0.02 },
  }; return { ...base, ...S[site]! }; }
/** Plain soil of each place, for sheets. */
export const SOIL: Record<string, (w: World) => number> = {
  slag: w => w.stuff('soil slag', () => ({ skin: 0, refl: steps([[0.465, 0.050], [0.61, 0.066], [1, 0.09]]), refl2: steps([[0.465, 0.11], [0.61, 0.15], [1, 0.2]]), patch: 0.35, sharp: 1, rough: 0.8, bump: 0.55, grain: 0.03, eps: 0.95 })),
  brim: w => w.stuff('soil brim', () => ({ skin: 0, refl: steps([[0.44, 0.10], [0.465, 0.18], [0.5, 0.42], [0.55, 0.60], [0.61, 0.66]]), refl2: steps([[0.465, 0.42], [0.55, 0.56], [0.61, 0.60]]), patch: 0.5, sharp: 0.8, rough: 0.9, bump: 0.5, grain: 0.025, eps: 0.85 })),
  clang: w => w.stuff('soil clang', () => ({ skin: 0, refl: steps([[0.465, 0.055], [0.55, 0.09], [0.61, 0.16], [1, 0.2]]), refl2: steps([[0.465, 0.11], [0.55, 0.115], [0.61, 0.12]]), patch: 0.6, sharp: 0.7, rough: 0.85, bump: 0.5, grain: 0.03, eps: 0.92 })),
  tallow: w => w.stuff('soil tallow', () => ({ skin: 0, refl: steps([[0.465, 0.04], [0.55, 0.09], [0.61, 0.13], [1, 0.25]]), refl2: steps([[0.465, 0.10], [0.55, 0.17], [0.61, 0.22]]), patch: 1.6, sharp: 0.6, rough: 0.6, bump: 0.35, grain: 0.05, eps: 0.9 })),
  pan: w => w.stuff('soil pan', () => ({ skin: 0, refl: steps([[0.465, 0.42], [0.55, 0.52], [0.61, 0.56], [1, 0.62]]), refl2: steps([[0.465, 0.17], [0.55, 0.26], [0.61, 0.33]]), patch: 0.35, sharp: 0.6, rough: 0.85, bump: 0.45, grain: 0.012, eps: 0.92 })),
  press: w => w.stuff('soil press', () => ({ skin: 0, refl: steps([[0.465, 0.07], [0.55, 0.10], [0.61, 0.12]]), refl2: brown(0.05, 0.2), patch: 0.02, sharp: 0.6, rough: 0.7, bump: 0.4, grain: 0.002, eps: 0.95 })),
};
export function cam(eye: V3, look: V3, o: Opt, fov: number, extra: Record<string, number | number[]> = {}): Record<string, number | number[]> { return { eye, look, fov, size: (o.size ?? '1600x1000').split('x').map(Number), spp: num(o, 'spp', 48), clamp: num(o, 'clamp', 60), ...extra }; }
/** One rough form on a patch of its own soil, side on. */
VIEWS.one = o => { const w = world(o), p = plan(o.kind ?? 'kiln', num(o, 'n', 1)), s: State = { ...AWAKE, level: num(o, 'level', 0.45), wake: num(o, 'wake', 1), t: num(o, 't', 0), T: num(o, 'T', 0), breath: num(o, 'breath', 0.7), move: num(o, 'move', 0) }, b = grow(w, p, s), lo: V3 = [1e9, 1e9, 1e9], hi: V3 = [-1e9, -1e9, -1e9]; for (let i = 0; i < b.mesh.nv; i++) { const q = b.mesh.at(i); for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k]!, q[k]!); hi[k] = Math.max(hi[k]!, q[k]!); } }
  w.put(w.single(b.mesh), stand([0, 0, 0])); const c: V3 = [(lo[0]! + hi[0]!) / 2, (lo[1]! + hi[1]!) / 2, (Math.max(0, lo[2]!) + hi[2]!) / 2], S = Math.max(hi[0]! - lo[0]!, 1.45 * (hi[2]! - lo[2]!), 0.9 * (hi[1]! - lo[1]!)), fov = 30, D = 0.60 * S / Math.tan(fov * Math.PI / 360), az = (num(o, 'az', 250)) * Math.PI / 180, air = p.strands > 0 || p.wings > 0, eye: V3 = [c[0] + D * Math.cos(az), c[1] + D * Math.sin(az), air ? c[2] + 0.25 * D : Math.max(0.15 * S, c[2] + 0.17 * D)];
  if (!p.strands) { const z0 = p.wings ? lo[2]! - 0.5 * S : 0, m = SOIL[p.site]!(w), f = p.wings ? 0.02 : 1; w.put(w.single(ground(new Mesh(), { eye, toward: az + Math.PI, half: 0.6, near: 0.15 * D, far: 60 * D, rows: 150, cols: 130, h: (x, y) => z0 + 0.03 * S * Math.min(1, Math.hypot(x, y) / S) * fbm(x / S, y / S, 1, 3, 5), mat: () => m })), UNIT); void f; }
  return { w, view: { ...sky(p.site, w.band), ...cam(eye, [c[0], c[1], air ? c[2] : c[2] * 0.95], { size: '480x330', spp: '40', ...o }, fov, p.site === 'slag' ? { sun: [215, 28] } : {}), ...(p.strands ? { stars: 0.4 } : {}) }, film: { auto: 1, ev: p.strands ? 1.5 : 0.2 } }; };
void Rand; void TAU; void cell2; void mix; void noise; void smooth; void stone; void unit; void fits;
