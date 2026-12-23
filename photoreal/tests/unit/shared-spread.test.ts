import { describe, expect, it } from 'vitest';
import type { Kernel } from '../../src/photometric/observe/psf';
import { blueNoiseRanks } from '../../src/photometric/generated/blue-noise';
import { DV_ACC_FRAMES, dvJitter } from '../../src/photometric/dust-volume';
import { PLACE_TILE, WIDE_SHARE, WIDE_SIGMA, finishingKernel, rayWeight, spreadCoverage, starSpot } from '../../src/photometric/observe/shared-spread';
import wgsl from '../../src/shaders/photometric/shared-spread.wgsl?raw';

const gaussian = (sigma: number, radius: number): Kernel => {
  const n = 2 * radius + 1;
  const flux = Float64Array.from({ length: n * n }, (_, i) => Math.exp(-((i % n - radius) ** 2 + (Math.floor(i / n) - radius) ** 2) / (2 * sigma ** 2)));
  const sum = flux.reduce((a, b) => a + b, 0);
  return { radius, flux: flux.map(v => v / sum) };
};
const variance = ({ radius, flux }: Kernel) =>
  flux.reduce((a, v, i) => a + v * (i % (2 * radius + 1) - radius) ** 2, 0);
/** spot * B on pixels, against the kernel: share of a point's light in the wrong place. */
const misplaced = (k: Kernel, b: Kernel) => {
  const n = 2 * k.radius + 1, s = [1 / 6, 2 / 3, 1 / 6], at = (x: number, y: number) => x >= 0 && y >= 0 && x < n && y < n ? b.flux[y * n + x]! : 0;
  let e = 0;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let v = 0;
    for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) v += s[i]! * s[j]! * at(x + i - 1, y + j - 1);
    e += Math.abs(v - k.flux[y * n + x]!) / 2;
  }
  return e;
};

describe('finishing kernel', () => {
  it('and the star spot make the whole spread, with the same light', () => {
    for (const [sigma, radius, limit] of [[1.0, 8, 0.02], [1.5, 10, 0.004], [4, 40, 0.004]] as const) {
      const k = gaussian(sigma, radius), b = finishingKernel(k);
      expect(b.flux.reduce((a, v) => a + v, 0)).toBeCloseTo(1, 10);
      expect(Math.min(...b.flux)).toBeGreaterThanOrEqual(0);
      expect(misplaced(k, b)).toBeLessThan(limit);
      if (radius <= 24) expect(variance(k) - variance(b)).toBeCloseTo(1 / 3, 1);
    }
  });
  it('never sharpens: under the spot it is one spike', () => {
    const b = finishingKernel(gaussian(0.3, 4));
    expect(Math.min(...b.flux)).toBeGreaterThanOrEqual(0);
    expect(b.flux[40]!).toBeGreaterThan(0.95);
  });
  it('keeps a symmetric 3 x 3 kernel symmetric, for the direct pass', () => {
    const f = finishingKernel({ radius: 1, flux: Float64Array.of(.01, .04, .01, .04, .8, .04, .01, .04, .01) }).flux;
    for (const i of [3, 5, 7]) expect(f[i]!).toBeCloseTo(f[1]!, 12);
    for (const i of [2, 6, 8]) expect(f[i]!).toBeCloseTo(f[0]!, 12);
  });
});

describe('weight of the rays', () => {
  const cover = spreadCoverage(blueNoiseRanks(), Array.from({ length: DV_ACC_FRAMES }, (_, j) => dvJitter(j))), n = PLACE_TILE ** 2;
  it('uses the stars\' own spot: sum 1 at any place, variance 1/3', () => {
    for (const f of [0, .3, .5]) {
      let sum = 0, second = 0;
      for (let i = -3; i <= 3; i++) { sum += starSpot(i - f); second += starSpot(i - f) * (i - f) ** 2; }
      expect(sum).toBeCloseTo(1, 12);
      expect(second).toBeCloseTo(1 / 3, 12);
    }
  });
  it('is above zero everywhere from the first frame and grows to four rays a pixel', () => {
    let least = Infinity, mean = 0, worst = Infinity;
    for (let i = 0; i < n; i++) {
      least = Math.min(least, cover[i]!);
      mean += cover[15 * n + i]! / n;
      worst = Math.min(worst, cover[15 * n + i]!);
    }
    expect(least).toBeGreaterThan(0.003);
    // One ray per four pixels and frame; the wide spot adds its own small share.
    expect(mean).toBeGreaterThan(4);
    expect(mean).toBeLessThan(4 * (1 + WIDE_SHARE * 2 * Math.PI * WIDE_SIGMA ** 2));
    expect(worst).toBeGreaterThan(2);
  });
  it('is the shader\'s', () => {
    expect(wgsl).toContain(`const SS_WIDE_SHARE: f32 = ${WIDE_SHARE};`);
    expect(wgsl).toContain(`const SS_WIDE_SIGMA: f32 = ${WIDE_SIGMA};`);
    expect(wgsl).toContain(`const SS_TILE: u32 = ${PLACE_TILE}u;`);
    expect(rayWeight(2, 0)).toBeCloseTo(WIDE_SHARE * Math.exp(-2 / WIDE_SIGMA ** 2), 12);
  });
});
