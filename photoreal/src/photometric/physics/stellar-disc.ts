/**
 * Face-on light of the disc's stars over 1 Gyr (x) and of 100 Myr to 1 Gyr (y): CPU twin of
 * stellar_disc_surface (stellar-field.wgsl) with the arms' own strength and the mottling that
 * stellar-source.wgsl bakes into the star map. Nothing here costs the march anything.
 *
 * Mottling: stars of 100 Myr to 1 Gyr were born in gas as patchy as today's, and their nests have
 * since spread along the disc's shear, so their light keeps the gas's long patches at less contrast. A spread of
 * .26 in ln is assumed for them and .07 for the old stars (which answer to the clouds' pull only).
 */
import type { GalaxyStructureContext } from '../subsystems/galaxy-field';
import { armState } from './gas/arm-state';
import { discStructure, structureAt } from './gas/disc-structure';

export const MOTTLE = { old: .07, middle: .26 } as const;
/** Strain of the mottling over the gas's: star clouds are rounder than lanes. Assumed. */
export const MOTTLE_TWIST = .6;
/** Where in the noise the older births lie: another place of the same law. */
export const MOTTLE_OFFSET = [23.7, 41.3] as const;
const K = 1.5, MEAN = .367425;
const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Rows of the arms' strength, 64 to a scene unit like the pattern's, `n` arms each. */
export function armGains(ctx: GalaxyStructureContext, n = Math.min(8, Math.ceil(Math.max(0, ctx.params.arms)))): Float32Array {
  const out = new Float32Array(8 * 256);
  for (let i = 0; i < 256; i++) for (let a = 0; a < n; a++) out[8 * i + a] = armState(ctx, a, i / 64 * ctx.units.kpcPerUnit).gain;
  return out;
}

/** One system's block of stellar-source.wgsl `look`: twist, offset, kpc per unit, then the arms' strength. */
export const LOOK_FLOATS = 4 + 8 * 256;
export function discLook(ctx?: GalaxyStructureContext): Float32Array<ArrayBuffer> {
  const out = new Float32Array(LOOK_FLOATS).fill(1);
  if (!ctx) { out.set([0, 0, 0, 1]); return out; }
  const s = discStructure(ctx);
  out.set([MOTTLE_TWIST * s.twist, ...s.offset, ctx.units.kpcPerUnit]);
  out.set(armGains(ctx), 4);
  return out;
}

export function discSurface(ctx: GalaxyStructureContext, pattern: Float32Array, n: number, half: number): Float32Array {
  const out = new Float32Array(2 * n * n), gains = armGains(ctx), s0 = discStructure(ctx), k = ctx.units.kpcPerUnit, cell = 2 * half / n * k;
  const s = { ...s0, twist: MOTTLE_TWIST * s0.twist, offset: [s0.offset[0] + MOTTLE_OFFSET[0], s0.offset[1] + MOTTLE_OFFSET[1]] as const, sun: 0 };
  const arms = pattern[8]!, count = Math.ceil(arms), m = Math.max(arms, 1), start = .12 + (pattern[2]! - .12) * pattern[12]!;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = (i + .5) * 2 * half / n - half, y = (j + .5) * 2 * half / n - half, r = Math.hypot(x, y), angle = Math.atan2(y, x);
    const u = Math.min(254.999, 64 * r), q = Math.floor(u), f = u - q, row = 20 + 12 * q; let ridge = 0;
    for (let a = 0; a < count; a++) {
      const t = pattern[row + a]! + f * (pattern[row + 12 + a]! - pattern[row + a]!), g = gains[8 * q + a]! + f * (gains[8 * (q + 1) + a]! - gains[8 * q + a]!);
      const d = (t - angle) / (2 * Math.PI) + .5, e = Math.min(Math.abs(d - Math.floor(d) - .5) * m, .5);
      ridge = Math.max(ridge, g * Math.exp(K * (Math.cos(2 * Math.PI * e) - 1)) * smooth(a, a + 1, arms));
    }
    const v = Math.min(Math.max(64 * r - .5, 0), 254.999), p = Math.floor(v), h = v - p, at = 20 + 12 * p + 8;
    const live = Math.min(1, arms) * smooth(.7 * start, start + .22, r), fall = Math.exp(-r / .55), { log } = structureAt(s, Math.max(r * k, .05), angle, cell);
    for (let c = 0; c < 2; c++) {
      const light = pattern[at + c]! + h * (pattern[at + 12 + c]! - pattern[at + c]!), depth = pattern[at + 2 + c]! + h * (pattern[at + 14 + c]! - pattern[at + 2 + c]!);
      const sigma = (c ? MOTTLE.middle : MOTTLE.old) * smooth(.15, .6, r);
      out[2 * (j * n + i) + c] = fall * light * Math.max(.1, 1 + (ridge / MEAN - 1) * depth * live) * Math.exp(sigma * log - .5 * sigma * sigma);
    }
  }
  return out;
}
