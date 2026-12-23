// A tree over grass with the wind in it: node grove.ts OUTDIR [frames=1 from=0 fps=24 mean=5 seed=5 start=20]. Writes OUTDIR/NNNN.scene, one a frame, and OUTDIR/view.txt (eye, look, field of view).
// Everything is ../living-ground's: its kinds, its placing, its growth and its sway; this file only says which place and when.
import { mkdirSync, writeFileSync, renameSync, existsSync } from 'node:fs';
import { type Setup, scene } from '../living-ground/scenes.ts';
import { Breeze } from '../living-ground/sway.ts';
import { gentle } from '../living-ground/sites.ts';
import { SPECIES } from '../living-ground/species.ts';
import { type Stem, wood } from '../living-ground/place.ts';
const [, , out, ...rest] = process.argv, o = Object.fromEntries(rest.map(x => x.split('='))) as Record<string, string>, g = (k: string, d: number) => +(o[k] ?? d); mkdirSync(out!, { recursive: true });
const site = gentle(23, { T: 12, wet: 0.55, relief: 1.6, cover: 0.85, open: 0.05, patch: 120 }), e: [number, number] = [6, -4], z = (x: number, y: number) => site.at(x, y).z;
const b = new Breeze({ mean: g('mean', 5), seed: g('seed', 5), size: 200, cell: 5, centre: [e[0], e[1] + 20] }), at = (x: number, y: number, t: number) => b.at(x, y, t);
const far: Stem[] = wood(site, ['oak', 'birch', 'maple'], e[0] - 120, e[1] - 60, e[0] + 120, e[1] + 170, { bushes: ['hazel'], about: [e[0], e[1], 60] }).filter(s => Math.hypot(s.x - e[0], s.y - e[1] - 8) > 24), one = (n: string, dx: number, dy: number, age: number): Stem => { const S = SPECIES[n]!, x = e[0] + dx, y = e[1] + dy; return { x, y, z: z(x, y), S, age, crowd: 0.45, side: [0, 0, 0], lean: 0, yaw: dx, id: Math.round(dx * 77 + dy * 13 + 900), R: S.R * age ** 0.7, bush: false } as Stem; };
const stems = [one('birch', 1.9, 7.2, 0.62), one('oak', -4.6, 10.5, 0.6), one('birch', 6.4, 12.5, 0.7), one('maple', -9.5, 3.5, 0.55), one('birch', -2.5, -5.0, 0.7), one('oak', 9.0, 1.0, 0.6), ...far];
for (let f = g('from', 0); f < g('from', 0) + g('frames', 1); f++) { const p = `${out}/${String(f).padStart(4, '0')}.scene`; if (existsSync(p)) continue; const t = g('start', 20) + f / g('fps', 24), s: Setup = { site, trees: ['oak', 'birch', 'maple'], herbs: ['lawn', 'fescue', 'meadow', 'fern', 'buttercup', 'parsley', 'clover'], eye: e, at: [e[0], e[1], z(...e) + 1.35], high: 1.35, to: [86, -7], fov: 58, reach: 120, herb: 34, stems, near: [16, 34, 80, 300], stones: 0, litter: 0.5, wind: { at, t } }; const r = scene(s); r.scene.write(p + '.part'); renameSync(p + '.part', p); if (f === g('from', 0)) writeFileSync(`${out}/view.txt`, [...(r.view.eye as number[]), ...(r.view.look as number[]), r.view.fov, z(...e)].join(' ')); }
