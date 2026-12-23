/** The journey's places and cameras. One address, one target; everything else follows. */
import { mkdirSync } from 'node:fs';
import { resolve } from './address';
import { skyAt, altAz } from './site';
import { latlon } from './address';
import { at, convert, convertVector, type FramePosition } from '../../../src/rosse-core/frames';
import { heading, over, writeView, type Camera, type Kit } from './view';
import { bodyFrame, galaxyFrame } from './address';
import type { V3 } from './galaxy';
import { unit } from '../planet-surfaces/core';
import type { Region } from './shots';

export const HOME = 'OW1:4711/15.467.-227.-9.9/2@-28.0753,85.9366', TARGET = 284, NIGHT = 18909475;
/** The mountain of the pictures: the highest summit of the range under the nebula. */
export const PEAK = { az: 213, d: 16200 };
const RAD = Math.PI / 180;
export function kit(d: { tables: Float32Array; regions: Region[] }, dir: string): Kit { mkdirSync(dir, { recursive: true }); return { place: resolve(HOME), ...d, target: TARGET, dir }; }
/** First time after NIGHT when the star stands at this height (degrees) at the site, rising or setting. */
export function whenSun(k: Kit, alt: number, rising: boolean, from = NIGHT): number {
  const s = k.place.system, u = latlon(k.place.lat, k.place.lon), f = (t: number) => altAz(u, skyAt(k.place.galaxy, s, t, [0, 0, 0]).sun)[0]; let a = f(from);
  for (let t = from + 120; t < from + 3e5; t += 120) { const b = f(t); if (rising ? a < alt && b >= alt : a > alt && b <= alt) return t; a = b; } throw new Error('the star never stands there');
}
export function cameras(k: Kit): Record<string, () => Camera> {
  const u = latlon(k.place.lat, k.place.lon), sky = skyAt(k.place.galaxy, k.place.system, NIGHT, k.regions[TARGET]!.centre), [alt, az] = altAz(u, sky.target);
  const size: [number, number] = [1600, 1000], day = whenSun(k, 27, false), R = k.place.system.world.R, b = bodyFrame(k.place.system, day), to = heading(u, PEAK.az, 0), peak = unit(u.map((x, i) => x + to[i]! * PEAK.d / R) as V3);
  // the same peak from `h` metres up and `back` metres short of it
  const pos = (h: number, back: number): V3 => { const f = heading(peak, PEAK.az, 0), q = unit(peak.map((x, i) => x * Math.cos(back / R) - f[i]! * Math.sin(back / R)) as V3); return q.map(x => x * (R + h)) as V3; }, up = (h: number, back: number) => at(b, pos(h, back)), aim = (h: number, back: number): V3 => { const p = pos(h, back); return unit(peak.map((x, i) => x * (R + 3600) - p[i]!) as V3); };
  return {
    night: () => ({ name: 'night', eye: over(k, NIGHT, 1.7), fwd: heading(u, az - 4, alt - 1), up: u, fov: 48 * RAD, t: NIGHT, size, mag: 9 }),
    standing: () => ({ name: 'standing', eye: over(k, day, 1.7), fwd: heading(u, az - 4, 8), up: u, fov: 48 * RAD, t: day, size }),
    plane: () => ({ name: 'plane', eye: up(1e4, 17e3), fwd: aim(1e4, 17e3), up: u, fov: 48 * RAD, t: day, size }),
    orbit: () => ({ name: 'orbit', eye: up(4e5, 3e5), fwd: aim(4e5, 3e5), up: u, fov: 24 * RAD, t: day, size }),
    globe: () => ({ name: 'globe', eye: up(1.6e7, 6e6), fwd: aim(1.6e7, 6e6), up: u, fov: 38 * RAD, t: day, size }),
  };
}
const M_PER_PC = 3.0856775814913673e16, ss = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** The line of flight: from the place on the ground to a point beside the nebula's stars. */
export function line(k: Kit) {
  const s = k.place.system, b = bodyFrame(s, NIGHT), G = galaxyFrame(k.place.galaxy), start = over(k, NIGHT, 1.7), u = latlon(k.place.lat, k.place.lon), here = convert(start, G).offset, c = k.regions[TARGET]!.centre;
  const v = c.map((x, i) => x - here[i]!) as V3, L = Math.hypot(...v), nG = v.map(x => x / L) as V3;
  return { b, G, S: s.frame, start, u, here, L, nG, nB: unit(convertVector(nG, G, b) as V3), nS: unit(convertVector(nG, G, s.frame) as V3), uS: unit(convertVector(u, b, s.frame) as V3), uG: unit(convertVector(u, b, G) as V3), total: L * G.unitPc * M_PER_PC };
}
export type Line = ReturnType<typeof line>;
/** D metres along the flight. It first climbs, then runs straight for the nebula; the sum is taken in the smallest frame that holds it. */
export function along(k: Kit, l: Line, D: number): FramePosition {
  const R = k.place.system.world.R, climb = 2.2 * D / (1 + D / (0.5 * R)), m = (f: typeof l.b) => 1 / (f.unitPc * M_PER_PC);
  const put = (f: typeof l.b, n: V3, u: V3): FramePosition => { const o = convert(l.start, f).offset, q = m(f); return at(f, o.map((x, i) => x + n[i]! * D * q + u[i]! * climb * q) as V3); };
  return D < 20 * R ? put(l.b, l.nB, l.u) : D < 1500 * 1.495978707e11 ? put(l.S, l.nS, l.uS) : put(l.G, l.nG, l.uG);
}
/** Flight clock: x in 0..1 to metres from the ground and metres left to the nebula's stars. Logarithmic at both ends. */
export const LEGS: [number, number][] = [[0, Math.log(0.02)], [0.05, Math.log(2)], [0.24, Math.log(2e6)], [0.40, Math.log(5e7)], [0.52, Math.log(3e14)], [0.60, Math.log(1e17)]];
export function distanceAt(l: Line, x: number, last = 14): number {
  const end = Math.log(l.total / (last * M_PER_PC)), knots: [number, number][] = [...LEGS.map(([a, q]) => [a, q - Math.log(l.total)] as [number, number]), [0.76, 1.2], [0.87, end], [1, end]];
  // monotone cubic through the knots, so the speed never jumps
  const n = knots.length, X = knots.map(q => q[0]), Y = knots.map(q => q[1]), d = X.slice(1).map((v, i) => (Y[i + 1]! - Y[i]!) / (v - X[i]!)), m = Y.map((_, i) => i === 0 ? 0.3 * d[0]! : i === n - 1 ? 0 : d[i - 1]! * d[i]! <= 0 ? 0 : 2 * d[i - 1]! * d[i]! / (d[i - 1]! + d[i]!));
  let i = 0; while (i < n - 2 && x > X[i + 1]!) i++; const h = X[i + 1]! - X[i]!, t = Math.min(1, Math.max(0, (x - X[i]!) / h)), t2 = t * t, t3 = t2 * t, q = Y[i]! * (2 * t3 - 3 * t2 + 1) + m[i]! * h * (t3 - 2 * t2 + t) + Y[i + 1]! * (3 * t2 - 2 * t3) + m[i + 1]! * h * (t3 - t2);
  return l.total * Math.exp(q) / (1 + Math.exp(q));
}
/** Camera of the clip at x: looks at the nebula, turns once to see the planet fall away, and at the end turns round for the home star. */
export function flight(k: Kit, l: Line, x: number, name: string, size: [number, number]): Camera {
  const D = distanceAt(l, x), eye = along(k, l, D), e = convert(eye, l.b).offset, d = Math.hypot(...e), down = e.map(q => -q / d) as V3, a = Math.log10(D + 1);
  const look = 0.97 * ss(0.15, 0.27, x) * (1 - ss(0.32, 0.45, x)), end = ss(0.87, 0.985, x), f0 = heading(l.u, altAz(l.u, l.nB)[1], altAz(l.u, l.nB)[0] - 5 * (1 - ss(2, 4.5, a)));
  // turns are made about one axis, so the picture never rolls over
  const turn = (p: V3, q: V3, t: number): V3 => { const c = Math.min(1, Math.max(-1, p[0] * q[0] + p[1] * q[1] + p[2] * q[2])), w = Math.acos(c); if (w < 1e-6 || t <= 0) return p; const s = Math.sin(w); if (s < 1e-3) { const side = unit([l.u[1] * p[2] - l.u[2] * p[1], l.u[2] * p[0] - l.u[0] * p[2], l.u[0] * p[1] - l.u[1] * p[0]]); return unit(p.map((v, i) => v * Math.cos(w * t) + side[i]! * Math.sin(w * t)) as V3); } return p.map((v, i) => v * Math.sin((1 - t) * w) / s + q[i]! * Math.sin(t * w) / s) as V3; };
  let f = turn(f0, down, look); if (end > 0) f = turn(f, f0.map(q => -q) as V3, end);
  return { name, eye, fwd: f, up: l.u, fov: 52 * RAD, t: NIGHT, size, clouds: true, ground: D < 300 * k.place.system.world.R };
}
/** Views of the nebula at five distances (pc from its stars), and back from inside. */
export function nebulaViews(k: Kit): Record<string, () => Camera> {
  const l = line(k), size: [number, number] = [1600, 1000], from = (left: number) => along(k, l, l.total - left * M_PER_PC), out: Record<string, () => Camera> = {};
  ([[445, 26], [220, 40], [100, 58], [45, 72], [12, 80]] as const).forEach(([pc, fov], i) => { out[`neb${i + 1}`] = () => ({ name: `neb${i + 1}`, eye: from(pc), fwd: l.nB, up: l.u, fov: fov * RAD, t: NIGHT, size, mag: 9.5, sub: i > 1 ? 1 : 2, ground: false }); });
  out.back = () => ({ name: 'back', eye: from(16), fwd: l.nB.map(q => -q) as V3, up: l.u, fov: 52 * RAD, t: NIGHT, size, mag: 9.5, ground: false });
  out.backzoom = () => ({ name: 'backzoom', eye: from(16), fwd: l.nB.map(q => -q) as V3, up: l.u, fov: 0.35 * RAD, t: NIGHT, size, mag: 17.5, sub: 4, ground: false });
  return out;
}
export function stills(d: { tables: Float32Array; regions: Region[] }, dir: string, names?: string, scale = 1) {
  const k = kit(d, dir), C = { ...cameras(k), ...nebulaViews(k) };
  for (const n of names ? names.split(',') : Object.keys(C)) { const c = C[n]!(); c.size = c.size.map(x => Math.round(x * scale)) as [number, number]; if (scale < 1) c.spp = 1; else { c.spp = 4; c.fine = 0.6; } console.log(n, JSON.stringify(writeView(k, c))); }
}

/** Frames a..b of n of the clip. */
export function clip(d: { tables: Float32Array; regions: Region[] }, dir: string, n: number, a: number, b: number, size: [number, number], step = 1) {
  const k = kit(d, dir), l = line(k); for (let i = a; i < b; i += step) { const c = flight(k, l, i / (n - 1), `c${String(i).padStart(4, '0')}`, size); c.spp = 1; c.mag = 8.5; writeView(k, c); }
}
