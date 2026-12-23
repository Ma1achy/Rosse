import { expect, it } from 'vitest';
import { compileBandLut, displayStretch, displaySupplements, nebularGroupLight, SURVEY_PRESETS, youngLight } from '../../src/photometric/spectra';
import { makeDefaultObs } from '../../src/session/defaults';
import type { ObsState } from '../../src/photometric/types';

const s = SURVEY_PRESETS.hst_true_halpha;
const obs = { ...makeDefaultObs(), presentMode: 1, surveyPreset: 'hst_true_halpha', cameraPreset: 'hst_acs', bandIds: s.bandIds } as ObsState;

it('splits every filter layer into the same three line zones', () => {
  const rows = nebularGroupLight(obs), luts = [compileBandLut(obs), ...displaySupplements(obs)].map(t => youngLight(t.lut));
  expect(rows).toHaveLength(2);
  rows.forEach((r, i) => luts[i]!.gas.forEach((g, c) => expect(r[c]! + r[4 + c]! + r[8 + c]!).toBeCloseTo(g, 5)));
  // F658N: no high-ion line, hydrogen, and the [N II] pair beside it.
  const [high, mid, low] = [0, 4, 8].map(k => rows[1]![k]!);
  expect(Math.abs(high!) / mid!).toBeLessThan(1e-4);
  expect(low! / mid!).toBeGreaterThan(.1);
  expect(low! / mid!).toBeLessThan(.6);
});

it('shows the zones as green centre, pink hydrogen and red rim in the Hubble recipe', () => {
  const [main, ha] = nebularGroupLight(obs), { displayWeightsRgb: w, extraRgb: x } = displayStretch(obs);
  const rgb = (k: number) => [0, 1, 2].map(c => main![k + c]! * w[c]! + ha![k]! * x![c]!);
  const [high, mid, low, all] = [rgb(0), rgb(4), rgb(8), [0, 1, 2].map(c => rgb(0)[c]! + rgb(4)[c]! + rgb(8)[c]!)];
  if (process.env.SHOW) console.log([high, mid, low, all].map(v => v!.map(q => (q / all![1]!).toFixed(2)).join(':')).join('  '));
  expect(high![1]).toBeGreaterThan(5 * high![0]!);
  expect(mid![0]).toBeGreaterThan(2 * mid![1]!);
  expect(low![0]).toBeGreaterThan(2 * low![1]!);
  // The whole region matches release knots: linear red over green 2 to 3.5, blue .5 to 1.1.
  expect(all![0]! / all![1]!).toBeGreaterThan(1.7);
  expect(all![0]! / all![1]!).toBeLessThan(3.5);
});
