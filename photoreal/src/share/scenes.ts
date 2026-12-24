// Twenty scenes for measuring links and for tests: the twelve kept views of the catalogue as they stand in
// the repository, two of today's preset galaxies with changed settings, and six made up for planets, stars and journeys.
import kept from '../universe/scenes.json';
import type { Address, Vec3 } from '../universe/interface';
import type { ShareRecord } from './record';
import type { ShortPlace } from './short';
import { BANDS, DEVICES, ENTRIES, SETTINGS } from './tables';

export interface Example { name: string; record: ShareRecord; clearance: number; /** Missing where the view has no object to name. */ short?: ShortPlace; made?: true }
const seed = { hi: 0, lo: 1 }, home = { hi: 0x3c91b2f7, lo: 0x90ad44e1 };
/** Quaternion of the camera whose rows are right, up, back. */
export function turnOf(look: Vec3, up: Vec3): [number, number, number, number] {
  const unit = (v: Vec3) => { const l = Math.hypot(...v); return v.map(x => x / l) as Vec3; };
  const cross = (a: Vec3, b: Vec3): Vec3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const b = unit(look.map(x => -x) as Vec3), r = unit(cross(up, b)), u = cross(b, r);
  const m = [r, u, b], q: number[] = [0, 0, 0, 0], t = m[0]![0]! + m[1]![1]! + m[2]![2]!;
  const pick = [m[0]![0]!, m[1]![1]!, m[2]![2]!, t], i = pick.indexOf(Math.max(...pick));
  if (i === 3) { q[3] = 1 + t; for (let k = 0; k < 3; k++) q[k] = m[(k + 1) % 3]![(k + 2) % 3]! - m[(k + 2) % 3]![(k + 1) % 3]!; }
  else { const j = (i + 1) % 3, k = (i + 2) % 3; q[i] = 1 + m[i]![i]! - m[j]![j]! - m[k]![k]!; q[j] = m[i]![j]! + m[j]![i]!; q[k] = m[i]![k]! + m[k]![i]!; q[3] = m[j]![k]! - m[k]![j]!; }
  const l = Math.hypot(...q);
  return q.map(x => x / l) as [number, number, number, number];
}
const key = (s: string) => { const i = SETTINGS.indexOf(s); if (i < 0) throw new Error(s); return i; };
const fromKept: Example[] = kept.map(s => {
  const at = s.at && { galaxy: s.at as Address };
  return { name: s.name, clearance: 2e4, record: { world: 1, seed, fov: s.fov, place: { at: {}, cell: s.camera.place.cell as Vec3, offset: s.camera.place.offset as Vec3 },
    turn: turnOf(s.camera.look as Vec3, s.camera.up as Vec3), time: { seconds: 0n, delay: s.clock.s ? 1 : 0 } },
    short: at ? { world: 1, seed, at, fov: s.fov, hours: 0, view: { kind: 'round', radii: 3, lat: 25, lon: 40 } } : undefined };
});
const galaxy = { level: 10, cell: [107, 334, 77] as Vec3, path: [0] }, entry = (id: string) => ({ entry: ENTRIES.indexOf(id) });
const look = turnOf([0.62, -0.71, -0.33], [0.1, 0.2, 0.97]);
const inner = { family: 'sunlike star', cell: [412, -388, 6] as Vec3, index: 3 } as const, star = { galaxy, inner }, world = { ...star, body: { planet: 2 } }, moon = { ...star, body: { planet: 4, moon: 1 } };
const made: Example[] = [
  { name: 'today: Milky Way from inside', clearance: 0.01, record: { world: 1, seed, fov: 55, place: { at: entry('milky_way'), offset: [-8.178, 0.0123, 0.0208] }, turn: look, time: { seconds: 0n },
    camera: { device: DEVICES.indexOf('human_eye') } }, short: { world: 1, seed, at: entry('milky_way'), fov: 55, hours: 0, view: { kind: 'round', radii: 0.6, lat: 0, lon: 180 } } },
  { name: 'today: barred spiral, 12 settings, film', clearance: 4, record: { world: 1, seed, fov: 24, place: { at: entry('barred'), offset: [14.22, -9.81, 21.4] }, turn: look, time: { seconds: 0n },
    camera: { device: DEVICES.indexOf('portra_lab'), size: [1890, 1260] }, light: { bands: BANDS.indexOf('sdss_gri'), exposure: 1.5 },
    settings: [[key('galaxy.arms'), 4], [key('galaxy.bar'), 0.62], [key('galaxy.dust'), 0.81], [key('galaxy.pitchDeg'), 14.5], [key('galaxy.warpStrength'), 0.3], [key('galaxy.seed'), 90412], [key('galaxy.liveEddies'), false],
      [key('view.enableDeepField'), true], [key('view.filmLeak'), 0.25], [key('view.filmAgeYears'), 12], [key('view.luptonQ'), 7.1], [key('view.spikeMode'), 'jwst_hex']] },
    short: { world: 1, seed, at: entry('barred'), fov: 24, hours: 0, view: { kind: 'round', radii: 2, lat: 55, lon: -30 } } },
  { name: 'planet from orbit', made: true, clearance: 9e3, record: { world: 1, seed, fov: 40, place: { at: world, offset: [11200.41, -8200.77, 6100.2] }, turn: look, time: { seconds: 5_403_122n } },
    short: { world: 1, seed, at: world, fov: 40, hours: 1501, view: { kind: 'round', radii: 2.5, lat: 24, lon: -36 } } },
  { name: 'river bank, eye level', made: true, clearance: 0.0012, record: { world: 1, seed, fov: 60, place: { at: world, offset: [3120.112233, -4410.998877, 3301.556644], height: 0.00171 }, turn: look, time: { seconds: 5_403_122n, parts: 1 << 30, rate: 0 }, light: { exposure: -0.5 } },
    short: { world: 1, seed, at: world, fov: 60, hours: 1501, view: { kind: 'ground', lat: 31.4, lon: -54.7, height: 0.0017, heading: 210, pitch: 4 } } },
  { name: 'moon, long lens, thermal infrared', made: true, clearance: 380, record: { world: 1, seed: home, fov: 1.2, place: { at: moon, offset: [1702.5, 330.25, -88.125] }, turn: look, time: { seconds: -81_233_004_551n }, camera: { focus: 380 }, light: { bands: [8.6, 10.8, 12], palette: 3, exposure: 2 } },
    short: { world: 1, seed: home, at: moon, fov: 1.2, hours: -22_564_723, view: { kind: 'round', radii: 1.5, lat: -3, lon: 11 } } },
  { name: 'journey to a star, half way', made: true, clearance: 5, record: { world: 1, seed, fov: 75, place: { at: star, offset: [18211.4, -90021.7, 410.2] }, turn: look, time: { seconds: 88_401_220n, delay: 1 },
    journey: { from: { at: world, offset: [7000.5, 10.25, -3] }, to: { galaxy, inner: { ...inner, cell: [413, -388, 6] as Vec3, index: 0 } }, start: 5_403_122n, law: 0, g: 1, aboard: 61_000_000 } },
    short: { world: 1, seed, at: star, fov: 75, hours: 24556, view: { kind: 'round', radii: 60000, lat: 0, lon: -78 } } },
];
const many = structuredClone(made[3]!);
export const EDITED: Example = { ...many, name: 'river bank with 40 edits', record: { ...many.record, edits: Array.from({ length: 40 }, (_, i) =>
  i % 4 === 0 ? { at: { ...star, body: { planet: i % 5 } }, rename: `Quiet water ${i}` } : i % 4 === 1 ? { at: { ...star, body: { planet: i } }, hide: true as const } : { at: world, setting: 30 + i, value: 0.37 + i }) } };
export const EXAMPLES: Example[] = [...fromKept, ...made, { ...many, name: 'river bank with 3 edits', record: { ...many.record, edits: EDITED.record.edits!.slice(0, 3) } }, EDITED];
