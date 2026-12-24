// One place for sums that must come out the same on every machine: the shared exponential, logarithm and turns, and chance by address.
export { cos, exp, log, pow, sin } from '../shared/universe/det.ts';
import { cos, exp, log } from '../shared/universe/det.ts';
export { acos, asin, atan2 } from '../shared/journey/vec.ts';
export const PI = 3.141592653589793, TAU = 2 * PI, G = 6.6743e-11, SIGMA = 5.670374419e-8, KB = 1.380649e-23, AMU = 1.66053907e-27;
export const AU = 1.495978707e11, YEAR = 31557600, SUN_MU = 1.32712440018e20, SUN_L = 3.828e26, SUN_R = 6.957e8, EARTH_M = 5.9722e24;
export const clamp = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x;
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const rad = (d: number) => d * PI / 180;
/** Chance by address: the same number for the same words, whoever asks and whenever. 0 up to 1. */
export function chance(...at: (number | string)[]): number {
  let h = 0x811c9dc5, k = 0x9e3779b9;
  for (const a of at) { const s = String(a); for (let i = 0; i < s.length; i++) { h = Math.imul(h ^ s.charCodeAt(i), 0x01000193); k = Math.imul(k + h, 0x85ebca6b); k ^= k >>> 13; } h = Math.imul(h ^ 0x2f, 0x01000193); k = Math.imul(k ^ h, 0xc2b2ae35); }
  const f = (x: number) => { x ^= x >>> 16; x = Math.imul(x, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); return (x ^ (x >>> 16)) >>> 0; };
  return (f(h) * 2097152 + (f(k ^ h) >>> 11)) / 9007199254740992;
}
export const between = (a: number, b: number, ...at: (number | string)[]) => a + (b - a) * chance(...at);
export const pick = <T>(list: readonly T[], ...at: (number | string)[]): T => list[Math.min(list.length - 1, Math.floor(chance(...at) * list.length))]!;
/** Bell-shaped chance, mean 0 and spread 1. */
export const bell = (...at: (number | string)[]) => Math.sqrt(-2 * log(Math.max(1e-300, chance(...at, 'r')))) * cos(TAU * chance(...at, 'a'));
void exp;
