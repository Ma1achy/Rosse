/** One camera, two halves: the planet's job (body frame) and the galaxy's shot (galaxy frame), from one position in the nested frames. */
import { writeFileSync } from 'node:fs';
import { unit } from '../planet-surfaces/core';
import { heightAt } from '../planet-surfaces/height';
import { at, convert, convertVector, type FramePosition } from '../../../src/rosse-core/frames';
import { bodyFrame, galaxyFrame, latlon, orbitAt, type Place } from './address';
import { bandColour } from './colour';
import type { V3 } from './galaxy';
import { cross, lookAt, writeShot, type Region, type Shot } from './shots';
import { eastNorth, skyAt } from './site';

/** Albedo of the home planet as a lit ball, at 30 to 80 and at 120 degrees of phase. Measured on this planet; a phase curve from its maps would replace it. */
const HOME_PHASE: V3[] = [[0.219, 0.245, 0.312], [0.326, 0.376, 0.486]];
export interface Camera { name: string; eye: FramePosition; /** In the body frame at time t. */ fwd: V3; up: V3; fov: number; t: number; size: [number, number]; spp?: number; sub?: number; mag?: number; clouds?: boolean; list?: boolean; psf?: number; fine?: number; ground?: boolean; night?: number; airglow?: number }
export interface Kit { place: Place; tables: Float32Array; regions: Region[]; target: number; dir: string }
export interface Disc { dir: V3; radius: number; rgb: V3; sun: V3; what: string }

export const heading = (u: V3, az: number, el: number): V3 => { const [e, n] = eastNorth(u), a = az * Math.PI / 180, b = el * Math.PI / 180; return unit([0, 1, 2].map(i => Math.cos(b) * (e[i]! * Math.sin(a) + n[i]! * Math.cos(a)) + Math.sin(b) * u[i]!) as V3); };
/** A camera `up` metres over the ground at the place, by the same height function the ground is drawn with. */
export function over(k: Kit, t: number, up: number, lat = k.place.lat, lon = k.place.lon): FramePosition {
  const s = k.place.system, u = latlon(lat, lon), h = Math.max(0, heightAt(s.world, u, Math.max(up / 300, 0.05)).h); return at(bodyFrame(s, t), u.map(x => x * (s.world.R + h + up)) as V3);
}
/** E of the home star on its planet, in the sky's unit (1e6 Lsun per scene unit squared): sky light over this is the ground's unit. */
export const homeLight = (p: Place) => p.system.star.lum / (p.system.planets[p.system.home]!.orbit.a * p.system.frame.unitPc / p.galaxy.pc) ** 2;

/** The star, planets and moon as this camera sees them: direction (body frame), angular radius and light in the ground's unit. */
export function discs(k: Kit, cam: Camera): Disc[] {
  const s = k.place.system, b = bodyFrame(s, cam.t), eye = convert(cam.eye, s.frame).offset, out: Disc[] = [], home = s.planets[s.home]!, a0 = home.orbit.a, M = 1.495978707e11;
  const put = (p: V3, r: number, rgb: (d: number) => V3, what: string) => { const v = p.map((x, i) => x - eye[i]!) as V3, d = Math.hypot(...v), l = Math.hypot(...p) || 1; out.push({ dir: unit(convertVector(v, s.frame, b) as V3), radius: r / (d * M), rgb: rgb(d), sun: unit(convertVector(p.map(x => -x / l) as V3, s.frame, b) as V3), what }); };
  const c = bandColour(s.star.T), one = c.map(x => x / c[1]) as V3; void one;
  put([0, 0, 0], s.radiusAu * M, d => { void d; const q = a0 * a0 / (Math.PI * s.radiusAu ** 2); return [q, q, q]; }, 'star');
  // radiance of a lit matt surface: albedo E / pi, with E falling as 1 / r^2 from the star
  for (const p of s.planets) if (p !== home) { const o = orbitAt(p.orbit, cam.t), e = (a0 / Math.hypot(...o)) ** 2; put(o, p.radius, () => p.tint.map(x => x * p.albedo * e / Math.PI) as V3, `planet ${p.index} ${p.kind}`); }
  const near = cam.ground ?? true, hp = orbitAt(home.orbit, cam.t); if (!near) {
    // the light of the marched planet itself, at three phases, as the albedo of an evenly lit ball (hand.py): sea glint and air make it brighter from behind
    const v = eye.map((x, i) => x - hp[i]!), ph = Math.acos(-(v[0]! * hp[0] + v[1]! * hp[1] + v[2]! * hp[2]) / Math.hypot(...v) / Math.hypot(...hp)) * 57.29578, x = Math.min(1, Math.max(0, (ph - 80) / 40));
    put(hp, home.radius, () => HOME_PHASE[0]!.map((q, i) => (q + (HOME_PHASE[1]![i]! - q) * x) / Math.PI) as V3, 'home planet'); }
  const h = orbitAt(home.orbit, cam.t), m = orbitAt(s.moon.orbit, cam.t); put([h[0] + m[0], h[1] + m[1], h[2] + m[2]], s.moon.radius, () => [1.04, 1, 0.94].map(x => x * s.moon.albedo / Math.PI) as V3, 'moon');
  return out;
}
export function writeView(k: Kit, cam: Camera) {
  const p = k.place, s = p.system, g = p.galaxy, G = galaxyFrame(g), b = bodyFrame(s, cam.t), sky = skyAt(g, s, cam.t, k.regions[k.target]!.centre), L = lookAt(cam.fwd, cam.up);
  const turn = (v: V3) => unit(convertVector(v, b, G) as V3), f = turn(L.fwd), r = turn(L.right), eyeB = convert(cam.eye, b).offset, dist = Math.hypot(...eyeB), ground = cam.ground ?? dist < 400 * s.world.R;
  // past a tenth of a parsec the home star is one of the galaxy's stars, behind its dust like the others
  const away = dist * b.unitPc > 0.1, shot: Shot = { name: cam.name, eye: cam.eye, fwd: f, right: r, up: cross(r, f), fov: cam.fov, size: cam.size, sub: cam.sub ?? 2, spp: cam.spp ?? 2, mag: cam.mag ?? 9, skip: away ? undefined : s.star.id, list: cam.list, psf: cam.psf, fine: cam.fine };
  const n = writeShot(g, k.tables, k.regions, shot, k.dir), D = discs(k, { ...cam, ground }), moon = D[D.length - 1]!, u = unit(eyeB);
  // moonlight on the ground: the moon's lit share as a matt ball
  const phase = Math.acos(Math.max(-1, Math.min(1, -(moon.sun[0] * sky.sun[0] + moon.sun[1] * sky.sun[1] + moon.sun[2] * sky.sun[2])))); void phase;
  const cosPh = -(moon.dir[0] * moon.sun[0] + moon.dir[1] * moon.sun[1] + moon.dir[2] * moon.sun[2]), ph = Math.acos(Math.max(-1, Math.min(1, cosPh))), lit = 2 / 3 * s.moon.albedo * (Math.sin(ph) + (Math.PI - ph) * Math.cos(ph)) / Math.PI, lux = lit * moon.radius ** 2;
  if (ground) writeFileSync(`${k.dir}/${cam.name}.json`, JSON.stringify({ out: `${k.dir}/${cam.name}`, world: { ...s.world, rain: undefined, zonal: undefined, plates: undefined, shift: undefined }, eye: eyeB, fwd: L.fwd, up: cam.up, fov: cam.fov, size: cam.size, spp: cam.spp ?? 4, sun: sky.sun, time: cam.t % 1e6, night: cam.night ?? 8e-9, airglow: cam.airglow ?? 3.5e-10, clouds: cam.clouds ?? true, clear: latlon(p.lat, p.lon), extra: lux > 1e-9 ? [{ dir: moon.dir, radius: moon.radius, lux, T: 4600 }] : [] }));
  writeFileSync(`${k.dir}/${cam.name}.discs.json`, JSON.stringify({ unit: homeLight(p), fwd: L.fwd, right: L.right, up: L.up, fov: cam.fov, size: cam.size, ground, away, discs: D, target: (() => { const v = k.regions[k.target]!.centre.map((x, i) => x - convert(cam.eye, G).offset[i]!) as V3, d = Math.hypot(...v), w = unit(convertVector(v, G, b) as V3); return { dir: w, pc: d * g.pc }; })(), up0: u, moonLux: lux }));
  return n;
}
