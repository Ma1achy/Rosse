// Moving pictures: node clip.ts OUT wind|gust|flyin FRAMES [from=0 step=1] [size=960x540 spp=16]. Frames as PNG; join them with ffmpeg.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { type Setup, scene } from './scenes.ts';
import { Breeze } from './sway.ts';
import { gentle, planet } from './sites.ts';
import { SPECIES } from './species.ts';
import { grown, shared, wood } from './place.ts';
import { Scene, UNIT, at as put, unit, mul } from './kit.ts';
import { ready, tree } from './tree.ts';
import { pose } from './sway.ts';
import { VIEWS } from './views.ts';
import { PLACES } from './places.ts';
import { type V3, clamp, mix, smooth } from './kit.ts';
const [out, kind, count] = [process.argv[2]!, process.argv[3]!, +process.argv[4]!], opt = Object.fromEntries(process.argv.slice(5).map(x => x.split('='))) as Record<string, string>, N = count, here = import.meta.dirname; mkdirSync(out, { recursive: true });
type Shot = { scene: Scene; view: Record<string, number | number[]> };
let make: (f: number) => Shot;
const FIELD = ['sward', 'meadow', 'fescue', 'lawn', 'poppy', 'cornflower', 'daisy', 'knapweed', 'yarrow', 'buttercup', 'scabious', 'clover', 'vetch'];
if (kind === 'wind') { // gusts cross a meadow, trees behind
  const site = gentle(23, { T: 11.5, wet: 0.49, relief: 2.6, cover: 0.85, open: 0.12, patch: 170 }), first = scene({ site, trees: ['oak', 'linden', 'ash', 'beech'], herbs: [], open: 38, eye: [6, -4], high: 1.3, to: [100, -5], reach: 60 }), e = first.view.eye as number[], b = new Breeze({ mean: 7.5, size: 260, cell: 5, centre: [e[0]! - 10, e[1]! + 50], seed: 5 }), at = (x: number, y: number, t: number) => b.at(x, y, t), stems = wood(site, ['oak', 'linden', 'ash', 'beech'], e[0]! - 260, e[1]! - 60, e[0]! + 260, e[1]! + 330, { bushes: ['hazel'], about: [e[0]!, e[1]!, 90] }).filter(s => Math.hypot(s.x - e[0]!, s.y - e[1]!) > (s.bush ? 9 : 20));
  make = f => scene({ site, trees: ['oak', 'linden', 'ash', 'beech'], herbs: FIELD, much: { sward: 1.2, meadow: 0.8, poppy: 1.3, cornflower: 1.6, daisy: 2.5, buttercup: 1.6 }, clear: 0.9, eye: [e[0]!, e[1]!], at: [e[0]!, e[1]!, e[2]!], high: 1.3, to: [100, -6], reach: 250, herb: 45, stems, near: [48, 80, 130], stones: 0, wind: { at, t: 20 + f / 24 }, view: { sun: [165, 34], fov: 58, auto: 0 } });
} else if (kind === 'gust') { // one tree in the open: trunk, limbs and shoots each with their own beat
  const S = SPECIES[opt.tree ?? 'birch']!, b = new Breeze({ mean: 9, size: 60, cell: 5, centre: [0, 0], seed: 11 }), E = { age: 1, seed: 8, crowd: 0, storm: 0.2 }, K = grown(S, E);
  make = f => { const r = VIEWS['tree-' + S.name]!(), sc = new Scene(), k = ready(sc, S), t = tree(k, E, 1, 0, 4, K, pose(S, K, E, (x, y, q) => b.at(x, y, q), 0, 0, 20 + f / 24)); sc.put(t.obj, UNIT); const g = r.scene; void g; const H = K.H; PLAIN(sc); return { scene: sc, view: { ...r.view, look: [0, 0, H * 0.52], cloud: 0.25 } }; };
} else {
<<<<<<< HEAD
  // from the air to the foot of a tree: height falls by the same share each second
  const site = planet({ lon: 0, lat: 0, find: true }), T = [420, 520] as const, kinds = ['oak', 'birch', 'maple', 'spruce', 'pine'], stems = wood(site, kinds, T[0] - 2300, T[1] - 2300, T[0] + 2300, T[1] + 2300, { bushes: ['hazel'], about: [T[0], T[1], 90] }), goal = stems.filter(s => s.S.name === 'oak' && s.age > 0.8 && s.crowd < 0.5).sort((a, b) => Math.hypot(a.x - T[0], a.y - T[1]) - Math.hypot(b.x - T[0], b.y - T[1]))[0] ?? stems[0]!; const h = (Math.atan2(goal.side[1], goal.side[0])), dir = Number.isFinite(h) && goal.lean > 0 ? h : -1.6;
  make = f => { const t = f / (N - 1), s = smooth(0, 1, t) * 0.5 + 0.5 * t, d = 1500 * (9 / 1500) ** s, up = Math.max(1.7, 620 * (1.7 / 620) ** (s ** 0.9)), a = dir + 0.5 * (1 - s), x = goal.x + d * Math.cos(a), y = goal.y + d * Math.sin(a), g = site.at(x, y).z, z = Math.max(g + up, g + 1.7), tz = goal.z + mix(0, 5.5, s ** 3); const el = Math.atan2(tz - z, d) * 57.2958; return { site, trees: kinds, herbs: up < 130 ? ['fescue', 'lawn', 'meadow', 'bracken', 'fern', 'heather', 'buttercup', 'twigs', 'moss'] : [], eye: [x, y], at: [x, y, z] as V3, high: up < 40 ? 1.7 : up, to: [a * 57.2958 + 180, el], reach: 2300, herb: up < 130 ? 95 : 0, stems, near: [18, 45, 120, 480], stones: up < 40 ? 0.2 : 0, litter: up < 40 ? 1 : 0, view: { sun: [200, 36], haze: 0.10, fov: clamp(58 + 6 * s, 50, 66) } }; };
}
for (let f = +(opt.from ?? 0); f < N; f += +(opt.step ?? 1)) { const n = `${out}/${kind}-${String(f).padStart(4, '0')}`; if (existsSync(n + '.png')) continue; const t0 = performance.now(), r = scene(make(f)); r.scene.write(n + '.scene'); const k: Record<string, unknown> = { ...r.view, size: (opt.size ?? '960x540').split('x'), spp: opt.spp ?? 16, seed: f + 1, stops: kind === 'flyin' ? 1.1 * smooth(0.78, 1, f / (N - 1)) : r.view.stops }; writeFileSync(n + '.view', Object.entries(k).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join(' ') : b}`).join('\n')); const t1 = performance.now(); execFileSync(`${here}/draw/target/release/living-draw`, [n + '.scene', n + '.view', n + '.raw']); execFileSync('python3', [`${here}/develop.py`, n + '.raw', n + '.png', String(k.stops)]); for (const e of ['.scene', '.raw', '.view']) rmSync(n + e); console.log(f, ((t1 - t0) / 1000).toFixed(1), ((performance.now() - t1) / 1000).toFixed(1)); }
=======
  // from the air above a forest to one leaf: the distance to that leaf falls by the same share each second, every change of level is blended, nothing is cut
  const site = planet({ lon: 0, lat: 0, find: true }), T = [420, 520] as const, kinds = ['oak', 'birch', 'maple', 'spruce', 'pine', 'beech'], stems = wood(site, kinds, T[0] - 2300, T[1] - 2300, T[0] + 2300, T[1] + 2300, { bushes: ['hazel'], about: [T[0], T[1], 90] }), goal = stems.filter(s => s.S.name === 'oak' && s.age > 0.7 && s.age < 1.05 && !s.snag && s.crowd < 0.6).sort((a, b) => Math.hypot(a.x - T[0], a.y - T[1]) - Math.hypot(b.x - T[0], b.y - T[1]))[0] ?? stems[0]!, w = shared(goal, 0, { eye: [0, 0, 0], blend: true }), K = grown(goal.S, w.E), dir = -1.9;
  // an outer shoot on the side the camera comes from
  const best = K.at.map(a => ({ a, p: put(w.m, [a.m[3]!, a.m[7]!, a.m[11]!]) })).sort((p, q) => { const v = (z: V3) => (z[0] - goal.x) * Math.cos(dir) + (z[1] - goal.y) * Math.sin(dir) - 1.6 * Math.abs(z[2] - goal.z - 5.5); return v(q.p) - v(p.p); })[0]!, leaf = put(mul(w.m, best.a.m), [0, 0, goal.S.shoot.len * 0.8]);
  make = f => { const s = f / (N - 1), e = s * s * (3 - 2 * s) * 0.35 + s * 0.65, d = 1600 * (0.42 / 1600) ** e, el = mix(0.40, -0.10, smooth(0.35, 0.95, e)), a = dir + 0.7 * (1 - e) ** 2, x = leaf[0] + d * Math.cos(a) * Math.cos(el), y = leaf[1] + d * Math.sin(a) * Math.cos(el), z = Math.max(leaf[2] + d * Math.sin(el), site.at(x, y).z + 1.0), up = z - site.at(x, y).z, v = unit([leaf[0] - x, leaf[1] - y, leaf[2] - z]), low = smooth(70, 28, up);
    return scene({ site, trees: kinds, herbs: low > 0 ? ['sward', 'fescue', 'bracken', 'fern', 'heather', 'buttercup', 'moss'] : [], eye: [x, y], at: [x, y, z], high: up, to: [Math.atan2(v[1], v[0]) * 57.29578, Math.asin(v[2]) * 57.29578], reach: 2300, far: 7000, relief: 0, herb: low > 0 ? 60 : 0, appear: low, stems, blend: true, near: [16, 45, 120, 480], stones: low > 0 ? 0.2 : 0, litter: low > 0 ? 1 : 0, view: { sun: [200, 36], haze: 0.10, fov: 56, lens: d < 30 ? 0.004 * smooth(30, 1, d) : 0, focus: Math.max(d, 0.3) } }); };
}
/** Plain ground for a single tree. */
function PLAIN(sc: Scene): void { const r = VIEWS['tree-oak']!; void r; const g = gentle(5, { T: 10, wet: 0.5, cover: 0, relief: 1.2 }); ground(sc, g, { eye: [0, -20, 1.7], reach: 400, n: 200, colour: () => [0.075, 0.095, 0.035] }); }
import { ground } from './place.ts';
void PLACES; void clamp;
for (let f = +(opt.from ?? 0); f < N; f += +(opt.step ?? 1)) { const n = `${out}/${kind}-${String(f).padStart(4, '0')}`; if (existsSync(n + '.png')) continue; const t0 = performance.now(), r = make(f); r.scene.write(n + '.scene'); const k: Record<string, unknown> = { ...r.view, size: (opt.size ?? '960x540').split('x'), spp: opt.spp ?? 16, seed: 1, stops: kind === 'wind' ? 0 : kind === 'flyin' ? 0.1 : r.view.stops ?? 0 }; writeFileSync(n + '.view', Object.entries(k).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join(' ') : b}`).join('\n')); const t1 = performance.now(); execFileSync(`${here}/draw/target/release/living-draw`, [n + '.scene', n + '.view', n + '.raw']); execFileSync('python3', [`${here}/develop.py`, n + '.raw', n + '.png', String(k.stops)]); for (const e of ['.scene', '.raw', '.view']) rmSync(n + e); console.log(f, ((t1 - t0) / 1000).toFixed(1), ((performance.now() - t1) / 1000).toFixed(1)); }
>>>>>>> origin/cloud/plant-kinds
