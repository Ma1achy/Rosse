/** The sky inside a moon's shadow (body/wander.ts), against what the old maker measured and wrote down (cloud/many-suns b0bae97b1, docs/objects/many-suns.md 1 and 5). */
import { expect, it } from 'vitest';
import kept from '../../src/photometric/body/wander.json';
import { KEPT_H, PARTS, SOFT, partOf, softReach, softRows, wander, type Wander } from '../../src/photometric/body/wander';
import { channelsOf, gasScaleM } from '../../src/photometric/body/air';
import { WORLDS, airOf } from '../../src/photometric/body/living/record';
import lightWgsl from '../../src/shaders/photometric/body/light.wgsl?raw';

const W = kept as Wander, shares = Array.from({ length: PARTS }, (_, k) => partOf(k)), within = (l: readonly number[], share: number) => { const k = shares.findIndex(([, near]) => near >= share); return l[k]! / 1000; };
/** The moon of the old picture, 1.045 suns wide, before the Sun. */
const TOTAL = { star: 0.004652, cover: 0.004652 * 1.045, farM: 3.7e8, limb: [0.52, 0.6, 0.75] as [number, number, number] };
it('light turned more than once has wandered as far as the old maker found', () => {
  expect(shares.reduce((s, [w]) => s + w, 0)).toBeCloseTo(1, 9);
  // Star 20 degrees up: half within 15 km, nine tenths within 62 km (blue) and 84 km (red), the last hundredth from beyond 140 to 200 km.
  const [red, , blue] = W[1]![1]!; console.log('half, nine tenths, last hundredth, km:', [red!, blue!].map(l => [within(l, 0.5), within(l, 0.9), within(l, 0.99)].map(x => x.toFixed(0)).join(' ')).join(' | '));
  for (const l of [red!, blue!]) { expect(within(l, 0.5)).toBeGreaterThan(9); expect(within(l, 0.5)).toBeLessThan(22); expect(within(l, 0.99)).toBeGreaterThan(100); expect(within(l, 0.99)).toBeLessThan(260); }
  expect(within(blue!, 0.9) / 62).toBeGreaterThan(0.7); expect(within(blue!, 0.9) / 62).toBeLessThan(1.35); expect(within(red!, 0.9) / 84).toBeGreaterThan(0.7); expect(within(red!, 0.9) / 84).toBeLessThan(1.35); expect(within(red!, 0.9)).toBeGreaterThan(within(blue!, 0.9));
});
it('is what the chance paths give, by fewer of them', () => {
  const p = { ...WORLDS.wet, gravity: 9.81 }, air = airOf(p)!, C = channelsOf(air, 9.81, { channels: [[[0.55, 1]], [[0.55, 1]], [[0.55, 1]]], z: 0 })[1]!, H = gasScaleM(air, 9.81); expect(H / KEPT_H).toBeCloseTo(1, 1);
  const [sky] = wander({ H, radiusM: 6.371e6, ground: 0.2, turns: { gas: C.gas, haze: (1 - C.peak) * C.scatter, hazeTakes: C.dust - C.scatter } }, 20, 40000, 5); expect(within(sky, 0.5) / within(W[0]![1]![1]!, 0.5)).toBeCloseTo(1, 0); expect(within(sky, 0.9) / within(W[0]![1]![1]!, 0.9)).toBeGreaterThan(0.8);
});
it('in the middle of a total eclipse the sky falls some 2700 times, and not at all far away', () => {
  const r = softRows(TOTAL, 17, KEPT_H), at = (kind: number, j: number, c = 1) => r[3 * (kind * SOFT + j) + c]!;
  // The old maker's sky fell 2 700 times, the published one in three dimensions some 2 100.
  console.log('middle:', [0, 1, 2].map(c => at(0, 0, c).toExponential(2)).join(' ')); expect(at(0, 0)).toBeGreaterThan(1 / 8000); expect(at(0, 0)).toBeLessThan(1 / 900);
  for (const kind of [0, 1]) { for (let j = 1; j < SOFT; j++) expect(at(kind, j)).toBeGreaterThanOrEqual(at(kind, j - 1) - 1e-6); expect(at(kind, SOFT - 1)).toBeGreaterThan(0.97); }
  expect(softReach(TOTAL)).toBeGreaterThan(3.3e6);
});
it('the shader finds the rows where the page lays them', () => { expect(lightWgsl).toContain(`const SOFT_ROWS = ${SOFT}u;`); expect(lightWgsl).toContain(`const SOFT_WORDS = ${4 + 6 * SOFT}u;`); });
