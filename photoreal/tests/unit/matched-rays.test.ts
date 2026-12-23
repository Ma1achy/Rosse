import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { finishingKernel } from '../../src/photometric/observe/matched';

const gaussian = (sigma: number, radius: number) => {
  const n = 2 * radius + 1, flux = new Float64Array(n * n);
  for (let i = 0; i < flux.length; i++) {
    const x = i % n - radius, y = Math.floor(i / n) - radius;
    flux[i] = Math.exp(-(x * x + y * y) / (2 * sigma * sigma));
  }
  const sum = flux.reduce((a, b) => a + b, 0);
  return { radius, flux: flux.map(v => v / sum) };
};
const variance = ({ radius, flux }: { radius: number; flux: Float64Array }) => {
  const n = 2 * radius + 1;
  return flux.reduce((a, v, i) => a + v * (i % n - radius) ** 2, 0);
};

describe('finishing blur', () => {
  it('gives up exactly the star spline, a third of a square pixel, and keeps the light', () => {
    for (const [sigma, radius] of [[1.42, 9], [2.85, 40]] as const) {
      const k = gaussian(sigma, radius), b = finishingKernel(k);
      expect(b.flux.reduce((a, v) => a + v, 0)).toBeCloseTo(1, 10);
      expect(Math.min(...b.flux)).toBeGreaterThanOrEqual(0);
      expect(variance(k) - variance(b)).toBeCloseTo(1 / 3, 1);
    }
  });
  it('never sharpens: a spread narrower than the spline becomes a spike, not a negative ring', () => {
    const b = finishingKernel(gaussian(0.3, 4));
    expect(Math.min(...b.flux)).toBeGreaterThanOrEqual(0);
    expect(b.flux[40]!).toBeGreaterThan(0.95);
  });
});

describe('solved table', () => {
  const file = readFileSync(new URL('../../src/photometric/physics/data/matched-rays.bin', import.meta.url));
  const data = file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength);
  const words = 16 * 256 * 9, entries = new Uint16Array(data, 0, 2 * words), cover = new Float32Array(data, 4 * words, 4096);
  const places = new Uint16Array(data, 4 * words + 4 * 4096, 1024);
  it('covers every pixel once over the cycle', () => {
    expect(data.byteLength).toBe(4 * words + 4 * 4096 + 2048);
    for (let p = 0; p < 256; p++) expect(cover[15 * 256 + p]!).toBeCloseTo(1, 1);
    for (let p = 0; p < 4096; p++) {
      let alone = 0;
      for (let k = 5; k < 17; k++) alone += (entries[18 * p + k]! >> 5) / 2047;
      expect(alone).toBeCloseTo(1, 2);
      for (let k = 0; k < 17; k++) expect(entries[18 * p + k]! & 31).toBeLessThan(25);
    }
  });
  it('spreads the step phases of a frame', () => {
    for (let f = 0; f < 16; f++) {
      const seen = new Set<number>();
      for (let i = 0; i < 64; i++) seen.add((places[64 * f + i]! >> 7) & 7);
      expect(seen.size).toBe(8);
    }
  });
});
