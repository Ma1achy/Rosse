// Every picture of the image branch.
import { type V3, cross, unit } from './core.ts';
import { type View } from './render.ts';
import { C, CHANNELS } from './height.ts';
import { Surface } from './pages.ts';
import { WORLDS } from './worlds.ts';
import { F, facing, find, globe, heading, stand } from './views.ts';

export interface Sheet { view: () => View; exposure?: number; pct?: number; colour?: (light: Float32Array, n: number, rgb: Float32Array) => void; note: string }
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
const byLake = (): { u: V3; az: number } => { const u0 = dusk(44, 46), s = new Surface(WORLDS.lava), c = new Float64Array(CHANNELS); for (let i = 1; i < 6000; i++) { const r = 900 * Math.sqrt(i) * 1.6, a = i * 137.508, h = heading(u0, a % 360, 0), q = unit([u0[0] + h[0] * r / 8e6, u0[1] + h[1] * r / 8e6, u0[2] + h[2] * r / 8e6]); s.channels([q[0] * 8e6, q[1] * 8e6, q[2] * 8e6], 300, c); if (c[C.c]! < 2.5 && c[C.b]! > 0.02) { const b = heading(q, 270, 0), e = 5200 / 8e6; return { u: unit([q[0] + b[0] * e, q[1] + b[1] * e, q[2] + b[2] * e]), az: 88 }; } } return { u: u0, az: 90 }; };
export const SHEETS: Record<string, Sheet> = {
  'earth-globe': { view: () => globe('earth', 22, 185, 32, { clouds: true }), note: '' },
  'mars-globe': { view: () => globe('mars', -2, 262, 48), note: '' },
  'moon-globe': { view: () => globe('moon', 8, -35, 55), note: '' },
  'ice-globe': { view: () => globe('ice', 10, 20, 40), note: '' },
  'lava-globe': { view: () => globe('lava', 12, 72, 72), pct: 0.985, note: '' },
  'ocean-globe': { view: () => globe('ocean', 15, 40, 45, { clouds: true }), note: '' },
  'rock-globe': { view: () => globe('rock', 20, 60, 50), note: '' },
  'earth-orbit': { view: () => stand('earth', range(), 120e3, 90, -30, 45, 235, 26), note: '' },
  'mars-orbit': { view: () => { const u = rift(); return stand('mars', u, 90e3, intoRift(u) + 50, -30, 50, intoRift(u) + 150, 18); }, note: '' },
  'moon-orbit': { view: () => stand('moon', shore(), 70e3, 0, -22, 50, 250, 14), note: '' },
  'ice-orbit': { view: () => stand('ice', chaosEdge(), 60e3, 0, -28, 50, 235, 16), note: '' },
  'lava-orbit': { view: () => stand('lava', dusk(300, 700), 110e3, 90, -28, 50, 270, 2), pct: 0.97, note: '' },
  'ocean-orbit': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 200e3, 90, -20, 50, 60, 32, { clouds: true }), note: '' },
  'earth-ground': { view: () => { const u = coast(); return stand('earth', u, 350, seaward(u), -9, 55, seaward(u) + 75, 24); }, pct: 0.8, note: '' },
  'earth-dunes': { view: () => { const u = erg(); return stand('earth', u, 130, windAz(u) + 60, -9, 55, windAz(u) + 178, 14); }, note: '' },
  'earth-peaks': { view: () => stand('earth', range(), 1500, 0, -8, 50, 285, 20), pct: 0.85, note: '' },
  'mars-rim': { view: () => { const u = rift(), a = intoRift(u); return stand('mars', u, 1800, a + 25, -10, 55, a + 115, 16); }, note: '' },
  'mars-ground': { view: () => stand('mars', plain(), 2.2, 40, -7, 60, 320, 20), note: '' },
  'moon-ground': { view: () => stand('moon', highland(), 2.2, 0, -7, 60, 285, 14), note: '' },
  'ice-ground': { view: () => stand('ice', chaosEdge(), 25, 0, -6, 60, 285, 14), note: '' },
  'lava-ground': { view: () => { const q = byLake(); return stand('lava', q.u, 420, q.az, -8, 55, 270, -4, { stars: true }); }, pct: 0.99, note: '' },
  'ocean-ground': { view: () => stand('ocean', heading([0.8, 0.5, 0.35], 0, 0), 9, 75, -4, 60, 78, 12), note: '' },
};
