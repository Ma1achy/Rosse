// Every picture of the image branch.
import { type V3, cross, fromSector, noise, sector, su, sv, unit } from './core.ts';
import { type View } from './render.ts';
import { C, CHANNELS, landOf } from './height.ts';
import { type Map2, SIDE } from '../planet-land/land.ts';
import { Surface } from './pages.ts';
import { FIELDS, WORLDS, macro, prepare } from './worlds.ts';
import { crust, plain as lavaPlain } from '../planet-land/lavafield.ts';
import { type Crater, exposure, gather } from './craters.ts';
import { whiteCard } from '../terrain/exposure.ts';
import { volcanoes } from '../planet-land/forms.ts';
import { at, F, facing, find, globe, heading, stand } from './views.ts';

export interface Sheet { view: () => View; exposure?: number; pct?: number; colour?: (light: Float32Array, n: number, rgb: Float32Array) => void; note: string }
/** Exposure for bare dark ground under a sun some 27 degrees high: the light that falls is metered (terrain/exposure.ts), a stop and a half up, as one would for black rock. Starlight on a facing surface is 1 here. */
const DARK = 2.6 / whiteCard(1, 0.45, 0);
const coast = () => find('earth', (m, u, near) => { if (m[F.h]! < 40 || m[F.h]! > 900 || m[F.T]! < 284 || m[F.rain]! < 0.6) return -9; let sea = 0; for (const a of [0, 90, 180, 270]) sea = Math.max(sea, (near(9e3, a)[F.h]! < -5 ? 1 : 0) + (near(5e4, a)[F.h]! < -200 ? 1 : 0)); return sea + 3 * m[F.relief]!; }, 12000);
const seaward = (u: V3) => facing('earth', u, near => -Math.max(-150, near(9e3)[F.h]!) - Math.max(-900, near(4e4)[F.h]!) * 0.3) + 35;
const range = () => find('earth', (m, u, near) => m[F.h]! < 0 || m[F.T]! < 290 || m[F.rain]! < 0.5 ? -9 : 2 * m[F.relief]! + near(1e5, 90)[F.relief]! + near(1e5, 0)[F.relief]!, 6000);
const erg = () => find('earth', (m, u, near) => m[F.sand]! + near(2e4, 0)[F.sand]! + near(2e4, 90)[F.sand]!, 6000);
/** Azimuth the dune wind blows to (height.ts). */
const windAz = (u: V3) => { const w = unit(cross(u, [0.3, 0.2, 1])); let b = -9, a = 0; for (let i = 0; i < 360; i += 5) { const h = heading(u, i, 0), c = h[0] * w[0] + h[1] * w[1] + h[2] * w[2]; if (c > b) { b = c; a = i; } } return a; };
const rift = () => find('mars', (m, u, near) => { let a = 0; for (const z of [0, 180]) a = Math.max(a, near(2.5e4, z)[F.aux]!); return m[F.aux]! < 0.02 ? a + 0.5 * near(6e4, 0)[F.aux]! + 0.5 * near(6e4, 180)[F.aux]! : -1; }, 9000);
const intoRift = (u: V3) => facing('mars', u, near => near(1.5e4)[F.aux]! + near(3e4)[F.aux]! + near(6e4)[F.aux]!);
const plain = () => find('mars', (m, u, near) => (m[F.sand]! > 0.35 && m[F.sand]! < 0.6 ? 1 : 0) + (m[F.aux]! < 0.01 && m[F.flood]! < 0.01 ? 1 : 0) + (m[F.relief]! < 0.05 ? 1 : 0) + near(2e4, 0)[F.sand]! * 0.3, 4000);
const shore = () => find('moon', (m, u, near) => (m[F.flood]! > 0.9 ? 1 : 0) + (near(6e4, 0)[F.flood]! < 0.1 ? 1 : 0) + (Math.abs(u[2]) < 0.6 ? 0.5 : 0), 3000);
const highland = () => find('moon', (m, u) => m[F.relief]! + (Math.abs(u[2]) < 0.6 ? 0.5 : 0), 40);
const chaosEdge = () => find('ice', (m, u, near) => (m[F.aux]! < 0.05 ? 1 : 0) + near(2e4, 0)[F.aux]! + near(4e4, 0)[F.aux]!, 4000);
const dusk = (T0: number, T1: number) => find('lava', (m, u, near) => (m[F.T]! >= T0 && m[F.T]! < T1 && m[F.flood]! < 0.02 && near(9e4, 90)[F.flood]! < 0.1 ? 1 : -2) + 2 * m[F.relief]! + near(8e4, 90)[F.relief]!, 6000);
/** Camera beside the nearest lava lake: steps along a spiral until the page says melt. */
const byLake = (): { u: V3; az: number } => { const u0 = dusk(44, 46), s = new Surface(WORLDS.lava), c = new Float64Array(CHANNELS); for (let i = 1; i < 6000; i++) { const r = 900 * Math.sqrt(i) * 1.6, a = i * 137.508, h = heading(u0, a % 360, 0), q = unit([u0[0] + h[0] * r / 8e6, u0[1] + h[1] * r / 8e6, u0[2] + h[2] * r / 8e6]); s.channels([q[0] * 8e6, q[1] * 8e6, q[2] * 8e6], 300, c); if (c[C.c]! < 2.5 && c[C.b]! > 0.02) { const b = heading(q, 270, 0), e = 3600 / 8e6; return { u: unit([q[0] + b[0] * e, q[1] + b[1] * e, q[2] + b[2] * e]), az: 88 }; } } return { u: u0, az: 90 }; };
/** A crater whose ejecta flowed, young and alone, on the low plains. */
const rampart = (): { u: V3; R: number } => { const w = prepare(WORLDS.mars), l: Crater[] = []; let best = -99, o = { u: at(0, 0), R: 1e4 }; for (const c of [[40, 30], [120, 45], [200, 35], [300, 50], [80, 20], [160, 25], [20, 55], [70, 45], [150, 50], [240, 40], [340, 35], [10, 30]] as const) { const p = at(c[0], c[1]); l.length = 0; gather([p[0] * w.R, p[1] * w.R, p[2] * w.R], 6e5, w.R, exposure(w.age), w.craters!, w.seed + 901, 8000, l); const m = new Float64Array(FIELDS); for (const k of l) { if (!k.sheets || k.R < 6e3 || k.R > 2.3e4 || k.n1 > 0.45 * exposure(3.25)) continue; const u = unit(k.c); macro(w, u, m); const s = 3 * k.left + (k.sheets - 1) * 0.3 - 6 * m[F.relief]! - (k.n1 / m[F.n1]! > 0.5 ? 20 : 0) - l.filter(q => q !== k && q.R > 5e3 && Math.hypot(q.c[0] - k.c[0], q.c[1] - k.c[1], q.c[2] - k.c[2]) < 4 * k.R && q.left > 0.2).length * 0.25; if (s > best) { best = s; o = { u, R: k.R }; } } } return o; };
/** The end of a volcano chain with most company: arc (shield false) or hot-spot track. */
const chain = (shield: boolean): { u: V3; az: number } => { const l = volcanoes(prepare(WORLDS.earth)).filter(k => k.shield === shield), R = WORLDS.earth.R; let best = -9, o = { u: at(0, 0), az: 0 }; for (const k of l) { const u = unit(k.c), e = heading(u, 90, 0), n = heading(u, 0, 0); let x = 0, y = 0, c = 0; for (const q of l) { const d: V3 = [q.c[0] - k.c[0], q.c[1] - k.c[1], q.c[2] - k.c[2]], g = Math.hypot(...d); if (q === k || g > 3.2e5) continue; c++; x += (d[0] * e[0] + d[1] * e[1] + d[2] * e[2]) / g; y += (d[0] * n[0] + d[1] * n[1] + d[2] * n[2]) / g; } const s = Math.hypot(x, y) + (Math.abs(u[2]) < 0.75 ? 1 : -3) - (shield ? 0 : 0) + c * 0.01; if (s > best) { best = s; const az = Math.atan2(x, y) * 57.29578, b = heading(u, az + 180, 0), t = 9e4 / R; o = { u: unit([u[0] + b[0] * t, u[1] + b[1] * t, u[2] + b[2] * t]), az }; } } return o; };
/** Where wind-cut hulls stand on the Mars-like world. */
const hulls = () => find('mars', (m, u) => { const R = WORLDS.mars.R, s = WORLDS.mars.seed; return Math.min(noise(u[0] * R / 5.5e4, u[1] * R / 5.5e4, u[2] * R / 5.5e4, s + 148), 1.6) - 9 * m[F.relief]! - 4 * m[F.flood]! - 3 * m[F.aux]! - 2 * m[F.sand]! - (m[F.h]! > 500 ? 5 : 0); }, 5000);
/** On ropy crust, looking to where slabs and rubble begin, sun to one side. */
const onCrust = (): { u: V3; az: number } => {
  const u0 = find('lava', m => (m[F.T]! > 1230 && m[F.T]! < 1290 && m[F.flood]! < 0.02 ? 1 : -2) - 2 * m[F.relief]!, 6000), R = 8e6, read = (u: V3) => { sector(u); lavaPlain(su * R, sv * R, 0.3, 30 + 185); return crust; }, go = (u: V3, az: number, l: number): V3 => { const h = heading(u, az, 0); return unit([u[0] + h[0] * l / R, u[1] + h[1] * l / R, u[2] + h[2] * l / R]); }; let best = -9, out = { u: u0, az: 90 };
  for (let i = 0; i < 700; i++) { const u = go(u0, i * 137.508 % 360, 14 * Math.sqrt(i)); if (read(u).ropy < 0.9) continue; for (let az = 0; az < 360; az += 30) { let s = 0; for (const [l, k] of [[4, 'ropy'], [8, 'ropy'], [16, 'slab'], [26, 'slab'], [40, 'block'], [60, 'block']] as const) for (const t of [-14, 0, 14]) s += read(go(u, az + t, l))[k] / 18; const h = heading(u, az, 0), c = Math.abs(h[0]); s -= 0.25 * c; if (s > best) { best = s; out = { u, az }; } } }
  return out;
};
/** Brightness temperature on a dark-to-light scale. */
const heatMap = (T0: number, T1: number, um: number) => (light: Float32Array, n: number, rgb: Float32Array) => {
  const ramp: V3[] = [[0.001, 0, 0.01], [0.06, 0.01, 0.16], [0.35, 0.03, 0.14], [0.8, 0.16, 0.03], [1, 0.55, 0.05], [1, 0.95, 0.6]];
  for (let p = 0; p < light.length / n; p++) { const L = light[p * n]!; if (L <= 0) continue; const T = 14387.77 / (um * Math.log1p(1.191043e8 / (um ** 5 * L))), x = Math.min(Math.max((T - T0) / (T1 - T0), 0), 0.9999) * 5, i = Math.floor(x), f = x - i; for (let j = 0; j < 3; j++) rgb[p * 3 + j] = ramp[i]![j]! * (1 - f) + ramp[i + 1]![j]! * f; }
};
/** Over the largest river of the maps near a place: `back` cells upstream of its middle, and the way it runs. */
const byRiver = (lon: number, lat: number, back = 45, L = 9): { u: V3; az: number } => {
  const l = landOf(WORLDS.earth), put = (m: Map2, i: number) => fromSector(m.f, m.u0 + (i % SIDE) * m.step, m.v0 + ((i / SIDE) | 0) * m.step), trunk = (m: Map2, d: V3, r: number) => { sector(d); const X = Math.round((su - m.u0) / m.step), Y = Math.round((sv - m.v0) / m.step); let b = Y * SIDE + X; for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) { const xx = X + x, yy = Y + y, i = yy * SIDE + xx; if (xx > 100 && yy > 100 && xx < SIDE - 100 && yy < SIDE - 100 && m.h[i]! > 3 && m.A[i]! > m.A[b]!) b = i; } return b; };
  const of = (d: V3, q: number): Map2 => { const f = sector(d), k = 2 ** q / 2; return l.map(q, f, Math.floor((su + 1) * k), Math.floor((sv + 1) * k)); };
  let d = at(lon, lat), m = of(d, 6), i = trunk(m, d, 80); if (L === 9) { d = put(m, i); m = of(d, 9); i = trunk(m, d, 170); }
  const up = new Map<number, number>(); for (let c = 0; c < m.rec.length; c++) { const r = m.rec[c]!; if (r !== c && (up.get(r) === undefined || m.A[c]! > m.A[up.get(r)!]!)) up.set(r, c); }
  let a = i, z = i; for (let k = 0; k < back; k++) a = up.get(a) ?? a; for (let k = 0; k < back; k++) z = m.rec[z]!; const p = put(m, a), q = put(m, z), n = heading(p, 0, 0), e = heading(p, 90, 0), v: V3 = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], dt = (x: V3) => v[0] * x[0] + v[1] * x[1] + v[2] * x[2];
  return { u: p, az: Math.atan2(dt(e), dt(n)) * 57.29578 };
};
export const SHEETS: Record<string, Sheet> = {
  'land-river': { view: () => { const q = byRiver(175.9, -21.16); return stand('earth', q.u, 1100, q.az, -15, 55, q.az + 105, 27); }, pct: 0.9, note: '' },
  'land-meanders': { view: () => { const q = byRiver(-0.42, -30.31); return stand('earth', q.u, 4500, q.az, -27, 50, q.az + 115, 27); }, pct: 0.9, note: '' },
  'land-glacier': { view: () => stand('earth', at(-4.43, -37.395), 900, 309, -11, 55, 30, 28), note: '' },
  'land-coast': { view: () => stand('earth', at(-52.5, 4.1), 60000, 30, -38, 50, 290, 28), note: '' },
  'land-range': { view: () => stand('earth', at(-4.35, -37.3), 7000, 35, -16, 50, 300, 24), note: '' },
  'land-dunes': { view: () => { const u = erg(); return stand('earth', u, 190, 35, -9, 50, 285, 15); }, note: '' },
  'lava-field': { view: () => { const q = onCrust(); return stand('lava', q.u, 2.6, q.az, -9, 58, 0, 0); }, exposure: DARK, note: '' },
  'lava-air': { view: () => { const q = onCrust(); return stand('lava', q.u, 75, q.az, -24, 52, 0, 0); }, exposure: DARK, note: '' },
  'mars-rampart': { view: () => { const q = rampart(), b = heading(q.u, 200, 0), t = 5.2 * q.R / WORLDS.mars.R; return stand('mars', unit([q.u[0] + b[0] * t, q.u[1] + b[1] * t, q.u[2] + b[2] * t]), 3.4 * q.R, 20, -36, 48, 285, 17); }, note: '' },
  'mars-yardangs': { view: () => stand('mars', hulls(), 60, 62, -13, 55, 330, 20), note: '' },
  'mars-yardangs-ground': { view: () => stand('mars', hulls(), 2.2, 75, -2, 60, 330, 20), note: '' },
  'land-chain': { view: () => { const q = chain(false); return stand('earth', q.u, 26000, q.az, -17, 50, q.az + 95, 24); }, note: '' },
  'land-islands': { view: () => { const q = chain(true); return stand('earth', q.u, 60000, q.az, -28, 50, q.az + 100, 26); }, note: '' },
  'land-scree': { view: () => { const m = landOf(WORLDS.earth).map(12, 0, 1929, 810); return stand('earth', fromSector(0, m.u0 + 455 * m.step, m.v0 + 440 * m.step), 60, 350, 9, 55, 235, 33); }, note: '' },
  'land-dunes-ground': { view: () => { const u = erg(); return stand('earth', u, 1.8, 35, -6, 60, 285, 17); }, note: '' },
  'land-delta': { view: () => stand('earth', at(-89.825, 42.735), 12500, 180, -46, 50, 95, 36), exposure: 7.5, note: '' },
  'land-valley': { view: () => { const q = byRiver(-4.35, -37.0, 30); return stand('earth', q.u, 24, q.az + 180, 7, 55, q.az + 100, 26); }, pct: 0.9, note: '' },
  'ice-ridges': { view: () => stand('ice', chaosEdge(), 26e3, 250, -30, 50, 150, 13), note: '' },
  'moon-mare': { view: () => stand('moon', shore(), 24e3, 200, -16, 50, 110, 9), note: '' },
  'land-canyon': { view: () => stand('earth', at(101.2, 23.45), 4000, 25, -20, 50, 290, 26), note: '' },
  /** Worlds of alien-lands from orbit: same planet model, plants by their own pigments and star. */
  'holm-globe': { view: () => orbit('holm', 6, 42), note: '' }, 'vesper-globe': { view: () => orbit('vesper', 8, 55), note: '' },
  'earth-globe': { view: () => globe('earth', 22, 185, 32, { clouds: true }), note: '' },
  'mars-globe': { view: () => globe('mars', 2, 252, 62), note: '' },
  'moon-globe': { view: () => globe('moon', 8, -35, 55), note: '' },
  'ice-globe': { view: () => globe('ice', 10, 20, 40), note: '' },
  'lava-globe': { view: () => globe('lava', 12, 62, 0), pct: 0.95, note: '' },
  'ocean-globe': { view: () => globe('ocean', 15, 40, 45, { clouds: true }), note: '' },
  'rock-globe': { view: () => globe('rock', 20, 60, 50), note: '' },
  'earth-orbit': { view: () => stand('earth', range(), 120e3, 90, -48, 50, 235, 32), note: '' },
  'mars-orbit': { view: () => { const u = rift(); return stand('mars', u, 90e3, intoRift(u) + 50, -30, 50, intoRift(u) + 150, 18); }, note: '' },
  'moon-orbit': { view: () => stand('moon', shore(), 70e3, 0, -22, 50, 250, 14), note: '' },
  'ice-orbit': { view: () => stand('ice', chaosEdge(), 60e3, 0, -28, 50, 235, 16), note: '' },
  'lava-orbit': { view: () => stand('lava', dusk(300, 700), 110e3, 90, -28, 50, 270, 2), pct: 0.97, note: '' },
  'ocean-orbit': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 200e3, 90, -20, 50, 60, 32, { clouds: true }), note: '' },
  'earth-ground': { view: () => { const u = coast(); return stand('earth', u, 350, seaward(u), -9, 55, seaward(u) + 75, 24); }, pct: 0.8, note: '' },
  'earth-dunes': { view: () => { const u = erg(); return stand('earth', u, 130, windAz(u) + 60, -9, 55, windAz(u) + 178, 14); }, note: '' },
  'earth-peaks': { view: () => stand('earth', range(), 1500, 0, -8, 50, 285, 20), pct: 0.85, note: '' },
  'lava-night': { view: () => globe('lava', 12, 158, 0), exposure: 2e5, note: '' },
  'earth-moonlight': { view: () => { const u = coast(), a = seaward(u); return stand('earth', u, 350, a, -9, 55, a + 180, -32, { stars: true, extra: [{ dir: heading(u, a + 25, 28), radius: 0.0045, lux: 2.2e-6, T: 4700 }] }); }, pct: 0.9, note: '' },
  'ice-planetshine': { view: () => { const u = chaosEdge(); return stand('ice', u, 60, 0, 4, 60, 100, -14, { stars: true, extra: [{ dir: heading(u, 12, 20), radius: 0.105, lux: 0.105 ** 2 * 0.52 * 0.45, T: 5300 }] }); }, pct: 0.9, note: '' },
  'ocean-ice': { view: () => stand('ocean', find('ocean', m => -Math.abs(m[F.T]! - 265.6), 3000), 700, 20, -14, 55, 60, 14), pct: 0.9, note: '' },
  'ocean-storm': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 14, 200, -5, 55, 260, 35, { world: { ...WORLDS.ocean, wind: 20 } }), note: '' },
  'glint-far': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 3000, 75, -12, 60, 78, 25), note: '' },
  'glint-1ray': { view: () => ({ ...stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 300, 78, -12, 40, 78, 22), width: 640, height: 480, spp: 1 }), exposure: 1.6, note: '' },
  'glint-truth': { view: () => ({ ...stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 300, 78, -12, 40, 78, 22), width: 640, height: 480, spp: 64, detail: 0.12 }), exposure: 1.6, note: '' },
  'moon-heat': { view: () => ({ ...globe('moon', 5, -40, 95), um: [10] }), exposure: 1, colour: heatMap(90, 400, 10), note: '' },
  'lava-heat': { view: () => ({ ...globe('lava', 12, 118, 0), um: [4] }), exposure: 1, colour: heatMap(120, 1500, 4), note: '' },
  ...Object.fromEntries([1.2e7, 1.2e6, 1.2e5, 1.2e4, 1200, 120, 12, 2].map((h, i) => ['mars-down-' + i, { view: () => ({ ...stand('mars', plain(), h, 40, h > 1e6 ? -89.9 : h > 1e5 ? -70 : h > 5e3 ? -45 : h > 500 ? -25 : h > 50 ? -14 : -8, 50, 320, 26), width: 800, height: 500 }), note: '' } satisfies Sheet])),
  'mars-rim': { view: () => { const u = rift(), a = intoRift(u); return stand('mars', u, 1800, a + 25, -10, 55, a + 115, 16); }, note: '' },
  'mars-ground': { view: () => stand('mars', plain(), 2.2, 40, -7, 60, 320, 20), note: '' },
  'moon-ground': { view: () => stand('moon', highland(), 2.2, 0, -7, 60, 285, 14), note: '' },
  'ice-ground': { view: () => stand('ice', chaosEdge(), 25, 0, -6, 60, 285, 14), note: '' },
  'lava-ground': { view: () => { const q = byLake(); return stand('lava', q.u, 1100, q.az + 6, -14, 38, 270, -4, { stars: true }); }, pct: 0.99, note: '' },
  'ocean-ground': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 9, 75, -4, 60, 78, 12), note: '' },
};
import { orbit } from '../alien-lands/orbit.ts';
