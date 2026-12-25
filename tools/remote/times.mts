import { crustMaps } from '../../src/land-makers/geology/index.ts';
import { WORLDS } from '../../src/photometric/body/living/record.ts';
import { crustCause } from '../../src/photometric/body/living/crust.ts';
import { globe } from '../../src/photometric/body/living/globe.ts';
const middle = (l: number[]) => [...l].sort((a, b) => a - b)[l.length >> 1]!, time = (name: string, f: () => unknown, n = 5) => { f(); const l: number[] = []; for (let i = 0; i < n; i++) { const t = performance.now(); f(); l.push(performance.now() - t); } console.log(name, 'middle', (middle(l) / 1e3).toFixed(2), 's, from', (Math.min(...l) / 1e3).toFixed(2), 'to', (Math.max(...l) / 1e3).toFixed(2)); };
const p = { ...WORLDS.wet, seed: 1 }, planet = { ...p, crust: crustCause(p as never) }, c = planet.crust, w = { seed: c.seed, radiusM: 6.371e6, gravity: p.gravity, age: p.age, heat: c.heat, warmth: p.warmth, swing: 45, sea: p.water, land: .62, grain: c.grain, rain: 1, air: 1, pull: 90 };
for (const coarse of [48, 64, 96]) { time(`plates ${coarse}, history alone`, () => crustMaps(w, coarse, 8)); for (const fine of [128, 192]) time(`plates ${coarse}, maps ${fine}`, () => crustMaps(w, coarse, fine)); }
time('plates 64, maps 128, with earlier times', () => crustMaps(w, 64, 128, 10));
time('the whole slow map of a world without a crust', () => globe(p as never, 6.371e6)); time('the whole slow map with one', () => globe(planet as never, 6.371e6));
