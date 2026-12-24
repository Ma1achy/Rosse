// Places for birds, grown by the shared plant job's own code: node places.ts OUT name[,name]. Writes OUT/name.scene, .view and .ground (heights round the eye).
// Water itself is drawn by the bird tool (the sheet of the plant scene is left out there), so wakes and rings are possible.
import { mkdirSync, writeFileSync } from 'node:fs';
import { type Setup, scene } from '../living-ground/scenes.ts';
import { gentle } from '../living-ground/sites.ts';
import type { Site } from '../living-ground/place.ts';
import { noise, smooth } from '../living-ground/kit.ts';
import { LAST } from '../living-ground/places.ts';
/** A lake: a low near shore, water `far` metres across, a wooded bank rising beyond. Heights replace the made-up ground's; everything else follows from them. */
function lake(base: Site, far: number, high: number): Site {
  const z = (x: number, y: number) => { const w = 9 * noise(x / 40, 1, 2, 5) + 3 * noise(x / 11, 1, 2, 6), n = y - 2.2 - 0.12 * w, f = y - far - 2.2 * w - 0.02 * x, near = -0.055 * n - 0.02 * n * smooth(0, 12, n), shore = Math.max(near, -2.6), away = 0.05 * f + high * smooth(0, 150, f) * (0.75 + 0.5 * noise(x / 90, y / 90, 3, 7)); return Math.max(shore, Math.min(away, high * 1.6)) + 0.05 * noise(x / 3, y / 3, 1, 8) * smooth(4, 0, Math.abs(n)); };
  return { ...base, water: 0, at(x, y) { const s = base.at(x, y), h = z(x, y), e = 0.4; return { ...s, z: h, gx: (z(x + e, y) - z(x - e, y)) / (2 * e), gy: (z(x, y + e) - z(x, y - e)) / (2 * e), wet: h < 0.6 ? 0.97 : 0.6 }; } };
}
const marsh = (o: Partial<Setup> = {}): Setup => ({ site: gentle(85, { T: 11, wet: 0.72, relief: 0.9, cover: 0.6, water: -0.05, tilt: [0, 0.030, 0], open: 0.0, patch: 60 }), trees: ['willow', 'alder', 'birch'], bushes: [], herbs: ['reed', 'cattail', 'iris', 'water-lily', 'loosestrife', 'marsh-marigold', 'sedge', 'horsetail', 'sward', 'meadow'], much: { reed: 0.30, 'water-lily': 0.8, iris: 2, loosestrife: 2, cattail: 0.6, sedge: 0.5 }, clear: 1.2, eye: [0, -8], high: 1.1, to: [8, -3], reach: 230, herb: 55, soil: [0.10, 0.08, 0.055], litter: 0.2, view: { sun: [140, 19], haze: 0.24 }, fov: 40, ...o });
const ALL: Record<string, () => Setup> = {
  marsh: () => marsh(),
  lake: () => ({ site: lake(gentle(31, { T: 10, wet: 0.62, relief: 2, cover: 0.95, water: 0, open: -0.35, patch: 120 }), 95, 13), trees: ['alder', 'birch', 'oak'], bushes: ['hazel'], keep: s => s.y > 60, herbs: ['sedge', 'sward'], much: { sedge: 0.5 }, clear: 3, eye: [0, 0], high: 1.0, to: [90, -1.5], reach: 260, herb: 16, soil: [0.12, 0.10, 0.075], litter: 0.2, fov: 40, view: { sun: [40, 7], haze: 0.5 } }),
  wood: () => ({ site: gentle(23, { T: 11, wet: 0.52, relief: 2.4, cover: 0.9, open: -0.1, patch: 140 }), trees: ['oak', 'birch', 'beech'], bushes: ['hazel', 'elder'], herbs: ['sward', 'fescue', 'bracken', 'fern', 'bluebell'], much: { sward: 1.6, bracken: 0.6 }, clear: 1.5, open: 16, eye: [6, -4], high: 1.7, to: [78, 0], reach: 160, herb: 40, fov: 42, view: { sun: [150, 36], haze: 0.15 }, keep: s => Math.hypot(s.x - LAST.eye[0], s.y - LAST.eye[1]) > 14 + s.R }),
};
const out = process.argv[2]!; mkdirSync(out, { recursive: true });
for (const n of process.argv[3]!.split(',')) {
  const s = ALL[n]!(), r = scene(s), v = r.view as Record<string, number | number[]>, e = v.eye as number[] ?? LAST.eye; r.scene.write(`${out}/${n}.scene`); writeFileSync(`${out}/${n}.view`, Object.entries(v).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join(' ') : b}`).join('\n'));
  const rel = s.relief ?? 0.03, z = (x: number, y: number) => s.site.at(x, y).z + rel * (noise(x * 1.7, y * 1.7, 1, 5) + 0.5 * noise(x * 5.1, y * 5.1, 3, 6)), nets: [number, number][] = [[0.2, 500], [6, 400]], buf: number[] = [];
  for (const [d, k] of nets) { buf.push(e[0]! - d * k / 2, e[1]! - d * k / 2, d, k + 1); for (let j = 0; j <= k; j++) for (let i = 0; i <= k; i++) buf.push(z(e[0]! + (i - k / 2) * d, e[1]! + (j - k / 2) * d)); }
  writeFileSync(`${out}/${n}.ground`, new Uint8Array(Float32Array.from(buf).buffer)); console.log(n, 'eye', e, 'look', v.look, 'trees', r.stems.length);
}
