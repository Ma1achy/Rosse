// The places the buildings are seen in. Each is a record: land and weather, what stands there, where the camera is and why.
import { type V3, noise, smooth, Rand } from '../living-ground/kit.ts';
import { KINDS } from './kinds.ts';
import { type Scenery, paved } from './scene.ts';
const lane = (f: (y: number) => number, w: number) => (x: number, y: number): number => smooth(w, w * 0.5, Math.abs(x - f(y)) + 0.25 * noise(x * 0.9, y * 0.9, 1, 7));
const SHIRE = { T: 10, swing: 14, wet: 0.55, soil: 0.95, age: 140, graze: 0.5, wind: 3, to: 60 }, MEADOW = ['sward', 'fescue', 'meadow', 'lawn', 'daisy', 'buttercup', 'clover', 'plantain', 'yarrow', 'parsley', 'cranesbill', 'dandelion'];
const TREES = { kinds: [{ name: 'oak', share: 0.5 }, { name: 'ash', share: 0.25 }, { name: 'linden', share: 0.25 }], bushes: [{ name: 'hawthorn', share: 0.5 }, { name: 'hazel', share: 0.3 }, { name: 'elder', share: 0.2 }], young: 200, brush: 500 };
void Rand;
export const VIEWS: Record<string, () => Scenery> = {
  cottage: () => ({ ground: { cause: SHIRE, seed: 23, swell: 1.2, wide: 80, far: ['temperate', 0, 0], cover: (x, y) => smooth(12, 40, Math.hypot(x - 5, y - 3) + 10 * noise(x / 14, y / 14, 1, 5)) * smooth(-1, 0.6, noise(x / 50, y / 50, 2, 9) + 0.4) * smooth(-16, 6, y) }, wood: TREES, herbs: MEADOW, much: { sward: 1.4, meadow: 0.5, parsley: 1.4 }, turf: 0.8, sites: [{ K: KINDS.cottage!(3), at: [0, 0], turn: 0.06, years: 60 }], eye: [-5.5, -12.5], high: 1.55, look: [5.2, 2.5, 2.35], fov: 52, trees: 150, end: 9000, view: { sun: [205, 17], haze: 0.10, cloud: 0.3 } }),
};
