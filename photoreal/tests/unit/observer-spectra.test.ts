import { describe, expect, it } from 'vitest';
import { compileBandLut, resolveBandWavelengthsUm } from '../../src/photometric/spectra';
import { nodeTables } from '../../src/photometric/observer/passes';
import { gNode, G_NODES } from '../../src/photometric/observer/state';
import { makeDefaultObs } from '../../src/session/defaults';
import { BAND_LUT_HEADER_VEC4S, BAND_LUT_N_AGE, BAND_LUT_N_STAR, BAND_LUT_TOTAL_VEC4S } from '../../src/photometric/generated/config';
import type { ObsState } from '../../src/photometric/types';

const obs: ObsState = { ...makeDefaultObs(), presentMode: 1 };
const exact = compileBandLut(obs), grid = compileBandLut({ ...obs, slide: 1 });
const rest = { exact: exact.lut, grid: grid.lut, kExact: exact.kExt, kGrid: grid.kExt };
const at = (g: number) => nodeTables(obs, g, rest);
// Oldest and youngest stars of one metallicity, and the gas lit by the youngest.
const old = 4 * (BAND_LUT_HEADER_VEC4S + 5 * BAND_LUT_N_AGE - 1), young = 4 * (BAND_LUT_HEADER_VEC4S + 4 * BAND_LUT_N_AGE), gas = young + 4 * BAND_LUT_N_STAR;

describe('colour from the engine spectra', () => {
  it('starts from exactly the table at rest', () => {
    const { lut, kExt } = at(1);
    for (let i = 4 * BAND_LUT_HEADER_VEC4S; i < 4 * BAND_LUT_TOTAL_VEC4S; i++) if (i % 4 < 3) expect(Math.abs(lut[i]! - exact.lut[i]!)).toBeLessThanOrEqual(2e-2 * Math.abs(exact.lut[i]!) + 1e-6 * exact.lut[old + (i % 4)]!);
    kExt.forEach((k, c) => expect(k).toBeCloseTo(exact.kExt[c]!, 6));
  });
  it('reads the same source at another wavelength: a band slid onto the next band sees what that band saw', () => {
    const w = resolveBandWavelengthsUm({ ...obs, presentMode: 2 }), g = w[0]! / w[1]!, s = at(g).lut; // green reads red's light
    for (const pop of [old, young]) expect(s[pop + 1]! / exact.lut[pop]!).toBeGreaterThan(0.75);
    for (const pop of [old, young]) expect(s[pop + 1]! / exact.lut[pop]!).toBeLessThan(1.33);
  });
  it('is not a tint: hot and cool stars change by different factors, and in opposite senses', () => {
    const s = at(0.6).lut, f = (i: number) => s[i + 1]! / exact.lut[i + 1]!;
    expect(f(old)).toBeLessThan(0.2);
    expect(f(young)).toBeGreaterThan(1.3);
  });
  it('moves the gas lines out of and into the filters', () => {
    const rest = exact.lut, away = at(1.26).lut;
    const line = (l: Float32Array, c: number) => l[gas + c]!;
    // Whatever band holds H-alpha at rest has lost it after a quarter's shift.
    const c = [0, 1, 2].reduce((m, i) => (line(rest, i) > line(rest, m) ? i : m), 0);
    expect(line(away, c)).toBeLessThan(0.5 * line(rest, c));
  });
  it('is dark where the engine has no light: below 0.1 um', () => {
    const g = 0.09, n = at(g);
    expect(Array.from(n.lut.subarray(4 * BAND_LUT_HEADER_VEC4S)).filter((_, i) => i % 4 < 3).every(v => v === 0)).toBe(true);
    expect(gNode(0)).toBeLessThan(0.1);
  });
  it('has dust glow in view once its infrared slides in', () => {
    const dust = 4 * (BAND_LUT_HEADER_VEC4S + 2 * BAND_LUT_N_STAR) + 1;
    expect(at(gNode(G_NODES - 10)).lut[dust]!).toBeGreaterThan(100 * Math.abs(exact.lut[dust]!));
  });
});
