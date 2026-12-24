// The worlds of the imagined ones as places for ../../living-places. INVENTED, and only shown when the switch is on: imaginedLife. Load after ages.ts: node --import ./ages.ts --import ./elsewhere/worlds.ts ../animals-2/place.ts OUT NAME
// w34: 5.6 m/s2, air 1.14 of ours, 17 C with 9 between the seasons, 1.8 m of rain, a star of 4397 K. w30: 7.0 m/s2, air twice ours, 34 C, still, a star of 4569 K. Both come out of ../../alien-lands/worlds by their seeds.
import { type V3, hash4, noise, smooth } from '../../living-ground/kit.ts';
import { starColour } from '../../living-ground/light.ts';
import { people as plants } from '../../living-ground/invent.ts';
import { SPECIES } from '../../living-ground/species.ts';
import { PLACES } from '../../living-places/places.ts';
import { banked, river } from '../../living-places/more.ts';
import { country } from '../../living-places/land.ts';
import type { Placed } from '../../living-places/build.ts';
import { palette } from '../../other-peoples/dress.ts';
import { type Town, settle } from '../../other-peoples/grow.ts';
import { raise, spot, used } from '../../other-peoples/raise.ts';
import { FORMS, ossar, seat } from './houses.ts';
import { Mesh } from '../../other-peoples/shape.ts';
type Wide = Placed & { step?: number };
const A = { T: 17, swing: 9, wet: 0.85, g: 0.57, air: 1.14, star: 4397 }, B = { T: 34, swing: 6, wet: 0.40, g: 0.71, air: 2.05, star: 4569, wind: 0.1 };
const a = plants('w34', A, 5, 7), b = plants('w30', B, 4, 3), white = starColour(4397) as V3, white30 = starColour(4569) as V3;
for (const [l, w] of [[a, A], [b, B]] as const) for (const k of l) { const s = SPECIES[k]!; s.niche = { ...s.niche, T: w.T, dT: 9, wet: w.wet, dw: 0.35 }; }
const byHeight = [...a].sort((x, y) => SPECIES[y]!.H - SPECIES[x]!.H);
const ground = { cause: { T: 17, swing: 9, wet: 0.8, soil: 0.95, age: 300, to: 25 }, hummock: 0.04, water: 0 };
Object.assign(PLACES, {
  /** Wide wet valley of w34: tall thin trees far apart, a slow river, fern flats kept open by the large ones. */
  'w34-river': (): Wide => { const c = river(34, 16, 40, 0.2); return { ground: { ...ground, seed: 34, swell: 1.4, wide: 90, bank: c, shape: banked(c, { deep: 1.6, lip: 0.35, flat: 40, rise: 1.4 }) }, wood: { kinds: byHeight.slice(0, 3).map(name => ({ name, share: 1 / 3 })), first: [{ name: byHeight[2]!, share: 1 }], bushes: [{ name: byHeight[4]!, share: 1 }], young: 60, brush: 50, where: (x, y) => 0.03 + 0.85 * smooth(34, 95, c(x, y)) }, herbs: ['fern', 'bracken', 'horsetail', 'moss', 'seedling'], much: { fern: 10, bracken: 2, horsetail: 6, moss: 4 }, size: { fern: 0.42, bracken: 0.34, horsetail: 0.7 }, clear: 3, look: { star: 4397 }, eye: [0, 36], step: 0.6, high: 1.8, open: 10, to: [35, 4], fov: 52, trees: 420, end: 3000, near: [22, 75, 420, 1200], view: { sun: [95, 15], star: white, haze: 0.30, cloud: 0.4 }, carpet: { near: 20, far: 150 } }; },
  /** Hot still upland of w30: thin wood, stones, thick air that dims the far. */
  'w30-stones': (): Wide => ({ ground: { cause: { T: 30, swing: 6, wet: 0.42, soil: 0.6, age: 200, to: 25 }, seed: 30, swell: 2.4, wide: 70, hummock: 0.05 }, wood: { kinds: b.slice(0, 3).map(name => ({ name, share: 1 / 3 })), first: [{ name: b[3]!, share: 1 }], bushes: [{ name: b[3]!, share: 1 }], young: 40, brush: 60, where: (x, y) => 0.45 * smooth(26, 80, Math.hypot(x - 10, y - 14)) }, herbs: ['bracken', 'fern', 'seedling'], much: { bracken: 3, fern: 2 }, size: { bracken: 0.55, fern: 0.5 }, look: { star: 4569 }, soil: [0.27, 0.19, 0.115], clear: 5, stones: { much: 0.9, max: 1.1, col: [0.30, 0.24, 0.18] }, eye: [0, 0], step: 0.4, high: 1.7, open: 6, to: [55, 3], fov: 50, trees: 420, end: 2600, near: [22, 75, 420, 1200], view: { sun: [130, 22], star: white30, haze: 0.6, cloud: 0.15 }, carpet: { near: 18, far: 90 } }),
  'ossar-town': (): Wide => town(Number(process.env.LOTS ?? 22)),
});
const TOWN = { seed: 11, swell: 1.1, wide: 80 };
/** The settlement: grown by ../../other-peoples/grow.ts from ossar.json on this ground, drawn by raise.ts with the forms of houses.ts. */
export function grown(n: number): { t: Town; z: (x: number, y: number) => number; c: (x: number, y: number) => number; P: Pick<Placed, 'ground'> } {
  const c = river(11, 9, 30, 0.1), P = { ground: { ...ground, ...TOWN, bank: c, shape: banked(c, { deep: 1.2, lip: 0.35, flat: 30, rise: 1.6 }) } }, L = country(P.ground), z = (x: number, y: number) => L.high(x, y, 0.4), g = (x: number, y: number): number => Math.hypot(z(x + 2, y) - z(x - 2, y), z(x, y + 2) - z(x, y - 2)) / 4;
  const t = settle(ossar(), { n, ground: { reach: 60, from: -90, ways: 'worn', z, field: { high: (x, y) => y < 0 ? -3 : smooth(6, 26, c(x, y)) - 2 * smooth(8, 2, c(x, y)), near: (x, y) => Math.exp(-(((c(x, y) - 34) / 22) ** 2)), level: (x, y) => 1 - Math.min(1, 6 * g(x, y)) } } }); return { t, z, c, P }; }
function town(n: number): Wide { const { t, z, c, P } = grown(n), W = used({ seed: 1, cover: 0, at: (x, y) => ({ z: z(x, y), gx: 0, gy: 0, T: 17, wet: 0.8, soil: 0.9 }) }, t, { margin: 1.2 });
  const clear = (x: number, y: number, m: number): boolean => t.lots.every(l => l.form === 'sleepers' ? true : Math.hypot(l.x - x, l.y - y) > Math.max(l.len, l.wide) / 2 + m), inside = (x: number, y: number): boolean => t.lots.some(l => l.form !== 'sleepers' && Math.hypot(l.x - x, l.y - y) < Math.max(l.len, l.wide) / 2 + 0.3), path = (x: number, y: number): number => inside(x, y) ? 1 : Math.min(1, W.worn(x, y) * (0.55 + 0.45 * noise(x / 2.1, y / 2.1, 5, 3)));
  if (process.env.TELL) for (const l of t.lots) console.log(l.id, l.form, l.x.toFixed(1), l.y.toFixed(1), l.yaw.toFixed(0), l.size.toFixed(1), l.year, l.why);
  // the floor of every house and of the hall's court is laid level; the bank outside falls back to the old ground within three metres
  const old = P.ground.shape!, level = (x: number, y: number): number => { let k = 0, dz = 0; for (const l of t.lots) { if (l.form === 'sleepers') continue; const r = Math.max(l.len, l.wide) / 2, q = smooth(r + 3, r, Math.hypot(l.x - x, l.y - y)); if (q > k) { k = q; dz = l.z - z(x, y); } } return k * dz; };
  return { ground: { ...P.ground, shape: (x, y) => old(x, y) + level(x, y) }, wood: { kinds: byHeight.slice(0, 3).map(name => ({ name, share: 1 / 3 })), first: [{ name: byHeight[2]!, share: 1 }], bushes: [{ name: byHeight[4]!, share: 1 }], young: 80, brush: 40, where: (x, y) => 0.10 + 0.8 * smooth(60, 110, Math.hypot(x, y - 40)) * smooth(10, 30, c(x, y)) }, keep: s => clear(s.x, s.y, s.age > 0.35 ? 1.5 : s.R + 0.5), path, herbs: ['fern', 'bracken', 'horsetail', 'moss', 'seedling'], much: { fern: 4, bracken: 2, horsetail: 3, moss: 4 }, size: { fern: 0.6, bracken: 0.5 }, moss: 0.5, look: { star: 4397 }, eye: [0, 0], step: 0.7, high: 1.7, open: 0, to: [60, 0], fov: 52, trees: 420, end: 2600, near: [22, 75, 420, 1200], view: { sun: [150, 20], star: white, haze: 0.25, cloud: 0.35 }, carpet: { near: 18, far: 120 },
    extra: (sc, _L, _W, eye) => { const Q = palette(sc, 'ossar', { stone: [0.27, 0.25, 0.22], clay: [0.34, 0.255, 0.17], pale: [0.60, 0.57, 0.50] }); console.log('houses', t.lots.length, 'triangles', raise(sc, t, Q, { eye, pix: 2 * Math.tan(26 * Math.PI / 180) / 1600, fine: Number(process.env.FINE ?? 1) })); const M = new Mesh(); void M; void seat; void FORMS; void hash4; void spot; } }; }
