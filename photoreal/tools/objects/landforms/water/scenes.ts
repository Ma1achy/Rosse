import type { Scene } from '../draw.ts';
import { type RGB, albedo, earthLook } from '../view.ts';
import { type Region, clamp, cover, f2, mix, n2, region, smooth, timed } from '../region.ts';
import { lazy, plain } from './meander.ts';
import { braided } from './braid.ts';
import { GRAND, canyon } from './canyon.ts';
import { migrate } from './meander.ts';
import { dress, glaciers, ice, lakes } from './glacier.ts';
import { relief } from '../relief.ts';

/** Lowland rivers: brown with silt, their cut-off lakes dark with plant stain. */
const PLAINS = { ext: [0.55, 0.55, 1.1] as RGB, scat: [0.006, 0.0085, 0.006] as RGB, waves: 0.5 };
export const WATER: Record<string, Scene> = {
  meander: {
    build() { const r: Region = region('meander', 2048, 5, 11); timed(r, 'river', () => plain(r, { W: 120, D: 6, Cf: 0.0172, k: 5, steps: 1500, bounds: [0, 0], slope: 1.2e-4, free: 2, silt: 0.32, forest: true }, lazy(r, 5100, 260, 1500))); return r; },
    look: () => earthLook({ water: PLAINS }),
    views: [{ name: 'air', eye: [4300, 2600, 1300], at: [5300, 5000, 0], fov: 62, sun: [235, 42] }, { name: 'low', eye: [2500, 2500, 260], at: [5200, 5400, 0], fov: 55, sun: [250, 24] }, { name: 'ground', on: 'sand', eye: [2500, 4600, 1.8], at: [2900, 4780, 6], fov: 62, sun: [215, 32] }],
  },
  braid: {
    build() {
      const r = region('braid', 1024, 6, 23), S = 6144, axis = (x: number) => S * 0.5 + 420 * Math.sin(x / S * 5.2 + 0.4) + 160 * n2(x / 1700, 0.5, 4), wide = (x: number) => 1500 + 260 * n2(x / 1500, 3.5, 8), bed = (x: number, _y: number) => 640 - x * 0.007;
      timed(r, 'mountains', () => relief(r, { uplift: (x, y) => 190 * smooth(0.5, 1.9, Math.abs(y - axis(x)) / wide(x)) + 12, fix: (x, y) => Math.abs(y - axis(x)) < wide(x) * 0.5 ? bed(x, y) : null, limit: 0.8, steps: [90, 40, 16, 6], start: x => bed(x, 0) }));
      const g = cover(r, 'grass'), f = cover(r, 'forest'), d = cover(r, 'debris'), sn = cover(r, 'snow'); timed(r, 'cover', () => skin(r, { grass: g, forest: f, debris: d, snow: sn, treeline: 1050, snowline: 1750, seed: 5 }));
      timed(r, 'braid', () => braided(r, { axis, width: 1150, W: 105, D: 2.2, threads: 5, ages: 9, bed, milk: 0.05, green: 0.9 })); return r;
    },
    look: () => earthLook({ water: MILK, stones: 1.2 }),
    views: [{ name: 'air', eye: [700, 1500, 900], at: [3300, 3150, 0], fov: 60, sun: [310, 34] }, { name: 'low', eye: [1500, 2900, 130], at: [4200, 3000, 0], fov: 60, sun: [300, 26] }, { name: 'ground', on: 'gravel', eye: [2600, 3050, 1.7], at: [4600, 2900, 120], fov: 60, sun: [285, 30] }],
  },
  glacier: {
    build: () => iced('glacier', 110), look: () => alpine(),
    views: [{ name: 'air', eye: [9800, 5600, 1500], at: [5600, 6500, 0], fov: 62, sun: [175, 34], exposure: 0.85 }, { name: 'low', eye: [8000, 6050, 170], at: [6200, 6350, 0], fov: 62, sun: [205, 30], exposure: 0.8 }, { name: 'ice', on: 'ice', eye: [7500, 6000, 2.2], at: [6000, 6500, 60], fov: 64, sun: [215, 34], exposure: 0.7 }],
  },
  snout: {
    build: () => iced('snout', 620), look: () => alpine(),
    views: [{ name: 'air', eye: [9800, 5600, 1500], at: [5600, 6500, 0], fov: 62, sun: [175, 34] }, { name: 'low', eye: [8000, 6050, 260], at: [6200, 6350, 0], fov: 62, sun: [205, 30] }],
  },
  canyon: {
    build() {
      const r = region('canyon', 1024, 14, 31), S = 14336; timed(r, 'canyon', () => { const p = migrate(lazy(r, S * 0.5, 700, 5200), { W: 330, D: 30, Cf: 0.03, k: 26, steps: 60, bounds: [0, 0] }, () => { }); canyon(r, { layers: GRAND, base: 380, plateau: 1845, river: p, W: 95, drop: 60, floor: 520, dry: 0.12, dt: 0.07, steps: [60, 40, 24, 14] }); }); return r;
    },
    look: () => earthLook({ water: { ext: [0.5, 0.4, 0.7], scat: [0.004, 0.009, 0.006] }, cover: { grass: dry(), debris: { a: [0.24, 0.155, 0.10], b: [0.17, 0.12, 0.085], l: 30, rough: 0.06, stone: 0.8 }, soil: { a: [0.33, 0.23, 0.145], b: [0.26, 0.17, 0.11], l: 25, rough: 0.03 } } }),
    views: [{ name: 'air', eye: [2200, 2400, 2100], at: [6800, 7600, 0], fov: 58, sun: [285, 24] }, { name: 'rim', brink: true, eye: [4300, 2800, 6], at: [7400, 8600, -200], fov: 68, sun: [262, 22] }, { name: 'river', on: 'sand', eye: [5200, 6700, 2.5], at: [3000, 7100, 350], fov: 74, sun: [200, 50] }],
  },
};
const level = (r: Region, p: number) => Float32Array.from(r.rock).sort()[Math.floor(p * r.rock.length)]!;
const ICE = { ela: 0, grad: 0.007, cap: 2.2, melt: 9, carve: 300, rounds: 4, now: 110 };
const alps = (name: string, seed: number) => { const n = 1024, dx = 12, S = n * dx, r = region(name, n, dx, seed), ax = (x: number) => S * 0.42 + 900 * Math.sin(x / S * 4.1) + 300 * n2(x / 2500, 0.5, seed); timed(r, 'mountains', () => relief(r, { uplift: (x, y) => (115 * smooth(0, 2600, Math.abs(y - ax(x))) * smooth(-0.1, 0.5, 1 - x / S) + 25) * (1 + 0.45 * n2(x / 2300, y / 2300, seed + 1)), fix: (x, y, d) => x > S - 2 * d && Math.abs(y - ax(S)) < 250 ? 900 : null, start: x => 900 + (S - x) * 0.05, limit: 1.05, steps: [110, 40, 16, 5] })); return r; };
const GNEISS = { a: [0.17, 0.155, 0.14] as RGB, b: [0.105, 0.098, 0.092] as RGB, l: 55, rough: 0.12 };
const iced = (name: string, now: number) => { const r = alps(name, 47), GL = { ...ICE, now, ela: level(r, 0.52) }, g = timed(r, 'ice and carving', () => glaciers(r, GL)), old = timed(r, 'greatest ice', () => ice(r, GL, GL.ela).H); timed(r, 'cover', () => skin(r, { grass: cover(r, 'grass'), forest: cover(r, 'forest'), snow: cover(r, 'snow'), debris: cover(r, 'debris'), treeline: GL.ela - 420 + now * 0.5, snowline: GL.ela + 230 + now, seed: 3 })); timed(r, 'surface', () => { dress(r, GL, g, old); lakes(r, 4e3, 0.05); }); return r; };
const alpine = () => earthLook({ water: MILK, rock: GNEISS, cover: { forest: { a: albedo('forest'), b: albedo('forest', 1.4), l: 60, rough: 0.05, tree: [5.5, 15] } } });
const dry = () => ({ a: albedo('dryGrass', 0.62), b: albedo('soil', 1.05), l: 14, rough: 0.05 });
/** Rivers from glaciers: rock flour makes the water pale and blue-green. */
const MILK = { ext: [0.40, 0.09, 0.075] as RGB, scat: [0.006, 0.012, 0.0125] as RGB, silt: [0.30, 0.36, 0.34] as RGB, siltExt: 14, waves: 1 };
interface Skin { grass?: Float32Array; forest?: Float32Array; debris?: Float32Array; snow?: Float32Array; treeline: number; snowline: number; seed: number }
/** Plain mountain cover by height, slope and gathered water. Plants belong to planet-plants; this is only enough to read the land. */
export function skin(r: Region, q: Skin): void {
  const { n, dx } = r; for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++) { const i = y * n + x, h = r.rock[i]!, sx = (r.rock[i + 1]! - r.rock[i - 1]!) / 2 / dx, sy = (r.rock[i + n]! - r.rock[i - n]!) / 2 / dx, s = Math.hypot(sx, sy), X = x * dx, Y = y * dx, k = f2(X, Y, 500, 0.5, 0.5, 30, q.seed), lap = (r.rock[i + 1]! + r.rock[i - 1]! + r.rock[i + n]! + r.rock[i - n]! - 4 * h) / dx;
    if (q.grass) q.grass[i] = smooth(0.95, 0.62, s + 0.06 * k) * smooth(q.treeline + 650, q.treeline + 250, h + 90 * k); if (q.forest) q.forest[i] = smooth(0.9, 0.7, s) * smooth(q.treeline + 60, q.treeline - 60, h + 130 * k + 60 * (lap < 0 ? 1 : -1)); if (q.debris) q.debris[i] = smooth(0.5, 0.62, s) * smooth(0.85, 0.72, s) * smooth(-0.02, 0.04, lap); if (q.snow) q.snow[i] = smooth(q.snowline - 60, q.snowline + 140, h + 100 * k - 260 * sy * 0.5 + 300 * clamp(lap, -0.3, 0.3)) * smooth(1.15, 0.85, s); }
}
void mix;