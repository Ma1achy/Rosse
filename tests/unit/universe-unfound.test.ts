import { expect, it } from 'vitest';
import { LEAST_DEPTH } from '../../src/universe/found';
import { KNOTS } from '../../src/universe/interface';
import { Unfound, type Progress } from '../../src/universe/unfound';

const WAVES = [.65, .55, .45], AREA = 1e6;
/** A sky whose galaxies fainter than m give ever less light. */
const made = () => { const asked: number[] = []; return { asked, sky: new Unfound(m => { asked.push(m); return Promise.resolve(new Float32Array(8 * KNOTS.length).fill(1e7 * 10 ** (-.1 * (m - 11)))); }, () => {}) }; };
const settle = async (sky: Unfound, p: Progress) => { for (let i = 0; i < 80; i++) { sky.follow(p, .05); await Promise.resolve(); await Promise.resolve(); await Promise.resolve(); } return sky.light(WAVES).rgb; };

it('holds all the light from the first picture, whatever has been listed', async () => {
  const at = async (known: number) => settle(made().sky, { known, goal: 16, found: 0, area: 0 }), none = await at(-Infinity), some = await at(14), all = await at(16);
  for (const c of [0, 1, 2]) { expect(none[c]).toBeGreaterThan(some[c]!); expect(some[c]).toBeGreaterThan(all[c]!); expect(all[c]).toBeGreaterThan(0); }
});
it('gives back as much light as the galaxies bring that come up, evenly', async () => {
  const { sky } = made(), first = await settle(sky, { known: 14, goal: 16, found: 0, area: AREA }), last = await settle(made().sky, { known: 16, goal: 16, found: 0, area: AREA }), gap = first[0]! - last[0]!;
  const share = (rgb: number[]) => (rgb[0]! - last[0]!) / gap, brought = async (f: number) => share(await settle(sky, { known: 14, goal: 16, found: f, area: AREA }));
  let before = 1, found = 0; for (; before > 1e-3 && found < 1e12; found = found ? found * 1.5 : 1e-6) { const now = await brought(found); expect(now).toBeLessThanOrEqual(before + 1e-3); before = now; }
  expect(before).toBeLessThanOrEqual(1e-3); expect(await brought(found * 10)).toBeGreaterThanOrEqual(0);
  const { sky: slow } = made(); await settle(slow, { known: 14, goal: 16, found: 0, area: AREA }); slow.follow({ known: 16, goal: 16, found: 0, area: AREA }, .016);
  expect(share(slow.light(WAVES).rgb)).toBeGreaterThan(.9);
});
it('asks once for each depth, and one at a time', async () => {
  const { sky, asked } = made(); await settle(sky, { known: 14.1, goal: 16.1, found: 0, area: 0 }); await settle(sky, { known: 14, goal: 16, found: 0, area: 0 });
  expect(asked).toEqual([16, 14]); await settle(sky, { known: -Infinity, goal: 16, found: 0, area: 0 }); expect(asked).toEqual([16, 14, LEAST_DEPTH]);
});
