// Ways of looking that show a quantity instead of light. Each is a probe of the same camera and the same ground.
import { type V3, dot, sector, su, sv, unit, clamp, noise } from '../planet-surfaces/core.ts';
import { C, CHANNELS } from '../planet-surfaces/height.ts';
import { Surface } from '../planet-surfaces/pages.ts';
import { type Scene, type View } from '../planet-surfaces/render.ts';
import { type World } from '../planet-surfaces/worlds.ts';
import { EL } from './minerals.ts';
import { type Place, Skin } from './skin.ts';

type Probe = NonNullable<View['probe']>;
export const slots = (n: number) => Array.from({ length: n }, (_, i) => i + 1);        // stands in for wavelengths: one slot a number
/** Soft side light that only shows the relief on maps: never enters the numbers. */
const relief = (s: Scene, n: V3, u: V3) => { const a = dot(n, s.v.sun), b = dot(u, s.v.sun); return clamp(1 + 0.9 * (a - b), 0.45, 1.5); };
const place = (s: Scene, k: { p: V3; u: V3; n: V3; ch: Float64Array; fp: number }): Place => ({ p: k.p, u: k.u, alt: 0, tan: Math.sqrt(Math.max(0, 1 / Math.max(dot(k.n, k.u), 0.05) ** 2 - 1)), ch: k.ch, fp: k.fp, mot: 0 });
/** Elements as mass shares in slots 0.., then exposure state, Christiansen feature, relief. */
export const SLOT = { age: EL.length, cf: EL.length + 1, relief: EL.length + 2, n: EL.length + 3 } as const;
export const elementProbe: Probe = (s, k, out) => { s.skin!.at(place(s, k)); s.skin!.elements(out); out[SLOT.age] = s.skin!.age; out[SLOT.cf] = s.skin!.christiansen(); out[SLOT.relief] = relief(s, k.n, k.u); };

// ---- instruments that see a wide patch: a map on six faces, blurred over the sphere
export const N = 48;
export interface Wide { w: World; el: Float64Array[]; dir: V3[] }
const faceDir = (f: number, i: number, j: number): V3 => { const u = Math.tan(((i + 0.5) / N * 2 - 1) * Math.PI / 4), v = Math.tan(((j + 0.5) / N * 2 - 1) * Math.PI / 4), s = f & 1 ? -1 : 1; return unit(f < 2 ? [s, u, v] : f < 4 ? [v, s, u] : [u, v, s]); };
const wides = new Map<string, Wide>();
/** Elements in the top metre over six 48 x 48 faces, blurred with a round gaussian of this full width at half height, km. */
export function wide(w: World, fwhm: number): Wide {
  const key = w.name + fwhm; const was = wides.get(key); if (was) return was;
  const surf = new Surface(w), skin = new Skin(w, [0.55]), texel = w.R * 1.57 / N, ch = new Float64Array(CHANNELS), raw: Float64Array[] = [], dir: V3[] = [], area: number[] = [];
  for (let f = 0; f < 6; f++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const u = faceDir(f, i, j), p: V3 = [u[0] * w.R, u[1] * w.R, u[2] * w.R]; surf.channels(p, texel * 0.5, ch); skin.at({ p, u, alt: 0, tan: 0, ch, fp: texel * 0.5, mot: 0 }, true); const e = new Float64Array(EL.length); skin.elements(e); raw.push(e); dir.push(u);
    const a = ((i + 0.5) / N * 2 - 1) * Math.PI / 4, b = ((j + 0.5) / N * 2 - 1) * Math.PI / 4, x = Math.tan(a), y = Math.tan(b); area.push((1 + x * x) * (1 + y * y) / (1 + x * x + y * y) ** 1.5);
  }
  const sig = fwhm * 1e3 / w.R / 2.355, cut = Math.cos(Math.min(3.2 * sig, 3)), el = raw.map((r, a) => { if (sig < 0.8 / N) return r; const o = new Float64Array(EL.length); let ws = 0; for (let b = 0; b < raw.length; b++) { const c = dot(dir[a]!, dir[b]!); if (c < cut) continue; const g = area[b]! * Math.exp((c - 1) / (sig * sig)); ws += g; const q = raw[b]!; for (let i = 0; i < o.length; i++) o[i]! += g * q[i]!; } for (let i = 0; i < o.length; i++) o[i]! /= ws; return o; });
  const out = { w, el, dir }; wides.set(key, out); return out;
}
export function readWide(m: Wide, u: V3, out: Float64Array): void {
  const f = sector(u), q = Math.max(Math.abs(u[0]), Math.abs(u[1]), Math.abs(u[2])), g = (a: number) => clamp((Math.atan(a / q) * 4 / Math.PI + 1) / 2 * N - 0.5, 0, N - 1.001), x = g(su), y = g(sv), i = x | 0, j = y | 0, a = x - i, b = y - j, o = f * N * N + j * N + i;
  const A = m.el[o]!, B = m.el[o + 1]!, D = m.el[o + N]!, E = m.el[o + N + 1]!; for (let k = 0; k < EL.length; k++) out[k] = (A[k]! * (1 - a) + B[k]! * a) * (1 - b) + (D[k]! * (1 - a) + E[k]! * a) * b;
}
/** Thermal-neutron absorption cross-sections, barn (PRIOR). */
export const ABSORB: Partial<Record<typeof EL[number], number>> = { H: 0.333, C: 0.0035, N: 1.9, O: 0.0002, Na: 0.53, Mg: 0.063, Al: 0.231, Si: 0.171, S: 0.53, Cl: 33.5, K: 2.1, Ca: 0.43, Ti: 6.09, Fe: 2.56, Ni: 4.49, Th: 7.4, U: 7.6 };
import { MASS } from './minerals.ts';
/** cm2 per g that soak up thermal neutrons; a little is added for rare earths, which follow thorium. */
export function absorption(e: ArrayLike<number>): number { let s = 0; EL.forEach((k, i) => { s += e[i]! / MASS[k] * (ABSORB[k] ?? 0) * 0.6022; }); return s + e[EL.indexOf('Th')]! * 1e6 * 2.6e-4; }
/** Neutrons just above thermal: hydrogen brakes them. Counting rate against dry ground, after the shape of Feldman et al. 1998 (PRIOR): 1/(1 + 42 x) with x the hydrogen share. */
export const epithermal = (e: ArrayLike<number>) => 1 / (1 + 42 * e[0]!);
/** Slots: elements, thermal-neutron absorption, epithermal rate, relief 1. */
export const gammaProbe = (w: World, fwhm: number): Probe => { let m: Wide | null = null; return (_s, k, out) => { m ??= wide(w, fwhm); readWide(m, k.u, out); out[SLOT.age] = absorption(out); out[SLOT.cf] = epithermal(out); out[SLOT.relief] = 1; }; };
void noise; void C;
