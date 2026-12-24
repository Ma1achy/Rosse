// The honest eye. The camera has one parameter more, `eye`: what carries the picture. Each has its true sharpness, a width of field at which it is chosen, its noise, and what it answers to. `drawn` is the one view that no instrument gives, and says so on the picture.
import { clamp, exp, ln, smooth } from './num.ts';
export type Eye = 'light' | 'uv' | 'xray' | 'sem' | 'tem' | 'cryo' | 'probe' | 'drawn';
/** sharp: smallest distance told apart, m. best: what the best machines reach. sees: what the signal is made of. colour: does the picture carry any? harm: what it does to the thing. */
export interface Instrument { sharp: number; best: number; sees: string; colour: boolean; noise: string; harm: string; label: string }
const sharpness = (lambda: number, na: number): number => 0.61 * lambda / na;     // Rayleigh
export const INSTRUMENTS: Record<Eye, Instrument> = {
  light: { sharp: sharpness(550e-9, 1.4), best: 20e-9, sees: 'pigment, index of refraction, dyes', colour: true, noise: 'counting of photons', harm: 'little', label: 'light microscope' },
  uv: { sharp: sharpness(260e-9, 1.25), best: 80e-9, sees: 'bases of DNA, rings of proteins', colour: false, noise: 'counting', harm: 'kills cells', label: 'ultraviolet microscope' },
  xray: { sharp: 25e-9, best: 7e-9, sees: 'carbon against water, or one element by its edge', colour: false, noise: 'counting', harm: 'burns within a few pictures', label: 'X-ray microscope' },
  sem: { sharp: 1.5e-9, best: 0.4e-9, sees: 'tilt and edges of a surface, heavier elements brighter', colour: false, noise: 'counting of electrons', harm: 'needs vacuum and usually a metal coat', label: 'electrons, scanning (SEM)' },
  tem: { sharp: 1.5e-9, best: 0.05e-9, sees: 'mass and stain in a slice 70 nm thick', colour: false, noise: 'counting', harm: 'cuts, dries and stains', label: 'electrons, through a thin slice (TEM)' },
  cryo: { sharp: 0.8e-9, best: 0.12e-9, sees: 'electric potential, from a few electrons a square angstrom', colour: false, noise: 'very high: the dose is what life can bear', harm: 'frozen', label: 'electrons, through ice (cryo-EM)' },
  probe: { sharp: 0.2e-9, best: 0.05e-9, sees: 'height of the surface where the force is constant', colour: false, noise: 'heat of the lever, each line its own offset', harm: 'touches', label: 'probe (AFM)' },
  drawn: { sharp: 0, best: 0, sees: 'numbers from theory or from many scattering experiments put together', colour: false, noise: 'none: it is not a photograph', harm: '-', label: 'drawn view' },
};
/** Smallest detail that light can carry at a wavelength and opening. */
export const lightLimit = sharpness;
/** Contrast left in stripes of a period p at a sharpness d (a round lens, in focus): 0 under d / 1.22. */
export function contrast(p: number, d: number): number { const x = d / 1.22 / p; if (x >= 1) return 0; const a = Math.acos(x); return 2 / Math.PI * (a - x * Math.sqrt(1 - x * x)); }
/** Which eye for a field, m across, when the person has not chosen: weights that add to 1 and change over a third of a decade. order: the list for this kind of thing. */
export function auto(field: number, order: { eye: Eye; down: number }[]): { eye: Eye; w: number }[] {
  const L = ln(field) / ln(10), out: { eye: Eye; w: number }[] = []; let left = 1;
  for (const o of order) { const d = ln(o.down) / ln(10), s = o.down > 0 ? smooth(d - 1 / 6, d + 1 / 6, L) : 1; const w = left * s; if (w > 0) out.push({ eye: o.eye, w }); left -= w; }
  return out;
}
export const SOLID = [{ eye: 'light', down: 450e-6 }, { eye: 'sem', down: 0.9e-6 }, { eye: 'probe', down: 4e-9 }, { eye: 'drawn', down: 0 }] as { eye: Eye; down: number }[];
export const LIVING = [{ eye: 'light', down: 20e-6 }, { eye: 'tem', down: 0.4e-6 }, { eye: 'cryo', down: 20e-9 }, { eye: 'drawn', down: 0 }] as { eye: Eye; down: number }[];
/** Signal to noise of a pixel that would hold n quanta at full signal, for a contrast c. */
export const seen = (n: number, c: number): number => c * Math.sqrt(n);
export const _use = { clamp, exp };
