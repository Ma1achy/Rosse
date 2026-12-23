// Grounds for animals, from the plant job's own sites and plants: node places.ts OUT name[,name]. Writes OUT/name.scene, name.view and name.ground (heights).
import { mkdirSync, writeFileSync } from 'node:fs';
import { type Setup, scene } from '../living-ground/scenes.ts';
import { gentle } from '../living-ground/sites.ts';
import { noise } from '../living-ground/kit.ts';
import { LAST } from '../living-ground/places.ts';
/** Leaves a strip of open grass before the eye. */
const open = (far: number, wide: number, az = 78) => (s: { x: number; y: number; R: number }): boolean => { const a = az * Math.PI / 180, x = s.x - LAST.eye[0], y = s.y - LAST.eye[1], u = x * Math.cos(a) + y * Math.sin(a), v = Math.abs(-x * Math.sin(a) + y * Math.cos(a)); return !(u > -9 && u < far && v < wide * u * 0.4 + 7 + s.R); };
const FLOWERS = ['daisy', 'buttercup', 'clover', 'plantain', 'yarrow', 'sorrel', 'knapweed'], out = process.argv[2]!; mkdirSync(out, { recursive: true });
/** Pasture: grazing keeps the grass short and favours low rosettes; tall kinds stand in ungrazed tufts. */
const pasture = (o: Partial<Setup> = {}): Setup => ({ site: gentle(23, { T: 11.5, wet: 0.49, relief: 2.6, cover: 0.85, open: 0.12, patch: 170 }), trees: ['oak', 'linden', 'ash', 'beech'], bushes: ['hazel', 'elder', 'hawthorn'].filter(b => b !== 'hawthorn'), herbs: ['sward', 'fescue', 'lawn', 'meadow', ...FLOWERS], much: { sward: 2.6, lawn: 2.0, fescue: 0.10, meadow: 0.02, daisy: 0.6, buttercup: 0.25, clover: 1.6, plantain: 0.8, yarrow: 0.15, sorrel: 0.15, knapweed: 0.1 }, clear: 1.2, open: 38, eye: [6, -4], high: 1.35, to: [78, -6.5], reach: 420, herb: 70, stones: 0.02, keep: open(48, 1), relief: 0.012, browse: 1.6, ...o, view: { sun: [205, 34], cloud: 0.26, haze: 0.12, auto: 1, ...o.view } });
const ALL: Record<string, () => Setup> = {
  'near': () => pasture({ fov: 44 }),
  'short': () => pasture({ fov: 44, herbs: ['sward', 'lawn', 'clover', 'daisy', 'plantain', 'fescue'], much: { sward: 2.2, lawn: 2.2, clover: 2.2, daisy: 0.35, plantain: 0.7, fescue: 0.02 }, clear: 0.5, reach: 300, herb: 60 }),
  'clip': () => pasture({ site: gentle(23, { T: 11.5, wet: 0.49, relief: 1.1, cover: 0.85, open: 0.12, patch: 170 }), fov: 50, herbs: ['sward', 'lawn', 'clover', 'daisy', 'plantain'], much: { sward: 1.8, lawn: 2.0, clover: 1.6, daisy: 0.4, plantain: 0.6 }, clear: 0.6, reach: 260, herb: 34 }),
  'flat': () => pasture({ site: gentle(23, { T: 11.5, wet: 0.49, relief: 1.1, cover: 0.85, open: 0.12, patch: 170 }), fov: 50, herbs: ['sward', 'lawn', 'clover', 'daisy', 'plantain', 'buttercup'], much: { sward: 2.2, lawn: 2.2, clover: 2.0, daisy: 0.35, plantain: 0.7, buttercup: 0.25 }, clear: 0.6, reach: 420, herb: 75 }),
  // a pond in a hollow at first light, its margin trodden bare by those who come to drink
  'pool': () => pasture({ site: gentle(85, { T: 12, wet: 0.62, relief: 1.0, cover: 0.62, water: -0.05, tilt: [0.004, 0.024, 0], open: 0.02, patch: 80 }), trees: ['willow', 'alder', 'birch', 'oak'], bushes: [], herbs: ['sward', 'lawn', 'plantain', 'horsetail', 'buttercup'], much: { sward: 1.7, lawn: 1.6, plantain: 0.8, horsetail: 0.12, buttercup: 0.3 }, open: undefined, eye: [0, -24], high: 2.55, to: [80, -1], fov: 56, reach: 260, herb: 60, soil: [0.10, 0.08, 0.055], litter: 0.2, body: [0.75, 0.40, 0.62], keep: undefined, view: { sun: [103, 6.5], haze: 0.22, mist: 0.0026, cloud: 0.2 } }),
  'savanna': () => pasture({ site: gentle(63, { T: 25, wet: 0.19, relief: 1.6, cover: 0.40, open: 0.30, patch: 70 }), trees: ['acacia', 'acacia', 'baobab'], bushes: [], herbs: ['feathergrass', 'fescue', 'tussock', 'sward'], much: { feathergrass: 0.7, tussock: 1.6, sward: 1.6, fescue: 0.6 }, look: { autumn: 0.32 }, looks: () => ({}), open: 26, eye: [0, 0], high: 1.8, to: [38, -2], fov: 44, reach: 700, herb: 95, stones: 0.05, browse: 4.2, grass: [0.21, 0.155, 0.075], soil: [0.17, 0.10, 0.055], litter: 0, more: 1.3, keep: open(60, 0.7, 38), view: { sun: [275, 21], haze: 0.20, cloud: 0.35 } }),
  'plain': () => pasture({ site: gentle(63, { T: 25, wet: 0.19, relief: 1.6, cover: 0.40, open: 0.30, patch: 70 }), trees: ['acacia', 'acacia', 'baobab'], bushes: [], herbs: ['feathergrass', 'fescue', 'tussock', 'sward'], much: { feathergrass: 0.7, tussock: 1.6, sward: 1.6, fescue: 0.6 }, look: { autumn: 0.32 }, looks: () => ({}), open: 26, eye: [0, 0], high: 7, to: [38, -1.5], fov: 44, reach: 1300, far: 4200, herb: 60, stones: 0.05, browse: 4.2, grass: [0.21, 0.155, 0.075], soil: [0.17, 0.10, 0.055], litter: 0, more: 1.3, keep: open(2300, 0.075, 38), view: { sun: [275, 21], haze: 0.20, cloud: 0.35 } }),
  'draft': () => pasture({ herb: 26, reach: 200, fov: 44 }),
  'wide': () => pasture({ herb: 90, fov: 50 }),
  'far': () => pasture({ high: 6, to: [100, -1.2], reach: 900, fov: 30 }),
};
for (const n of process.argv[3]!.split(',')) {
  const s = ALL[n]!(), r = scene(s), v = r.view as Record<string, number | number[]>, e = v.eye as number[]; r.scene.write(`${out}/${n}.scene`); writeFileSync(`${out}/${n}.view`, Object.entries(v).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join(' ') : b}`).join('\n'));
  // two nets of heights round the eye: 0.2 m within 50 m, 6 m within 2.4 km
  const rel = s.relief ?? 0.03, z = (x: number, y: number) => s.site.at(x, y).z + rel * (noise(x * 1.7, y * 1.7, 1, 5) + 0.5 * noise(x * 5.1, y * 5.1, 3, 6)), nets: [number, number][] = [[0.2, 500], [6, 800]], buf: number[] = [];
  for (const [d, k] of nets) { buf.push(e[0]! - d * k / 2, e[1]! - d * k / 2, d, k + 1); for (let j = 0; j <= k; j++) for (let i = 0; i <= k; i++) buf.push(z(e[0]! + (i - k / 2) * d, e[1]! + (j - k / 2) * d)); }
  writeFileSync(`${out}/${n}.ground`, new Uint8Array(Float32Array.from(buf).buffer)); if (s.site.water !== undefined) writeFileSync(`${out}/${n}.view`, `\nwater ${s.site.water}`, { flag: 'a' }); console.log(n, 'eye', e, 'look', v.look);
}
