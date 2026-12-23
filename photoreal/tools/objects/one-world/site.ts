/** Where to stand: a low place with a mountain in front of it, and a night hour when a given direction of the galaxy stands over that mountain. */
import { Rand, unit } from '../planet-surfaces/core';
import { F, FIELDS, macro, prepare } from '../planet-surfaces/worlds';
import { heightAt, landOf } from '../planet-surfaces/height';
import { at, convert, convertVector } from '../../../src/rosse-core/frames';
import { bodyFrame, latlon, orbitAt, type System } from './address';
import type { Galaxy, V3 } from './galaxy';

const DEG = 180 / Math.PI, dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const eastNorth = (u: V3): [V3, V3] => { const e = unit([-u[1], u[0], 1e-9]); return [e, [u[1] * e[2] - u[2] * e[1], u[2] * e[0] - u[0] * e[2], u[0] * e[1] - u[1] * e[0]]]; };
/** Altitude and azimuth (from north, clockwise), degrees, of a direction in the body's frame. */
export function altAz(u: V3, d: V3): [number, number] { const [e, n] = eastNorth(u); return [Math.asin(Math.max(-1, Math.min(1, dot(u, d)))) * DEG, (Math.atan2(dot(d, e), dot(d, n)) * DEG + 360) % 360]; }
/** Direction to the home star and to a galaxy point, in the turning body frame at time t. */
export function skyAt(g: Galaxy, s: System, t: number, target: V3) {
  const b = bodyFrame(s, t), sun = convert(at(s.frame, [0, 0, 0]), b).offset;
  const here = convert(at(b, [0, 0, 0]), s.frame.parent!).offset, v = target.map((x, i) => x - here[i]!) as V3; void g;
  const h = orbitAt(s.planets[s.home]!.orbit, t), m = orbitAt(s.moon.orbit, t), moon = convert(at(s.frame, [h[0] + m[0], h[1] + m[1], h[2] + m[2]]), b).offset;
  return { moon: unit(moon as V3), sun: unit(sun as V3), target: unit(convertVector(v, s.frame.parent!, b) as V3), frame: b };
}
export interface Site { lat: number; lon: number; az: number; ridge: number; h: number; peak: number; t: number; alt: number; sunAlt: number; score: number; dist?: number }
export function findSite(g: Galaxy, s: System, target: V3, tries = 6000, want = 3, check = 14): Site[] {
  const w = prepare(s.world), land = landOf(w), r = new Rand(s.seed ^ 77), m = new Float64Array(FIELDS), found: Site[] = [], pole = skyAt(g, s, 0, target).target[2], day = 2 * Math.PI / s.planets[s.home]!.spin;
  const along = (u: V3, az: number, d: number): V3 => { const [e, n] = eastNorth(u), c = Math.cos(az / DEG), q = Math.sin(az / DEG); return unit([0, 1, 2].map(k => u[k]! * Math.cos(d / w.R) + (e[k]! * q + n[k]! * c) * Math.sin(d / w.R)) as V3); };
  // on the globe map: low, mild, not dry, with high ground 25 to 60 km off
  for (let i = 0; i < tries; i++) {
    const u = r.dir(); if (Math.abs(u[2]) > 0.8) continue; const here = land.globe.height(u); if (here < 30 || here > 900) continue; macro(w, u, m); if (m[F.T]! - 273 < 5 || m[F.rain]! < 0.25) continue;
    const lat = Math.asin(u[2]) * DEG; if (90 - Math.abs(lat - Math.asin(pole) * DEG) < 16) continue;
    for (let az = 0; az < 360; az += 30) { let b = 0, peak = 0; for (const d of [28e3, 40e3, 55e3]) { const p = along(u, az, d), h = land.globe.height(p), a = (h - here) / d; if (a > b) { b = a; peak = h; } } if (b * DEG > 1.2) found.push({ lat, lon: Math.atan2(u[1], u[0]) * DEG, az, ridge: b * DEG, h: here, peak, t: 0, alt: 0, sunAlt: 0, score: b * DEG }); }
  }
  found.sort((a, b) => b.score - a.score); const out: Site[] = [], seen = new Set<string>(); let tested = 0;
  for (const f of found) {
    const u = latlon(f.lat, f.lon), key = f.lat.toFixed(1); if (seen.has(key)) continue; seen.add(key); if (++tested > check) break;
    // on the 3 km maps: the skyline as it stands
    const here = heightAt(w, u, 1600).h; if (here < 15) continue; let ridge = 0, peak = 0, dist = 0;
    for (let d = 2500; d < 6.5e4; d += 2500) { const h = heightAt(w, along(u, f.az, d), 1600).h, a = Math.atan((h - here - d * d / 2 / w.R) / d) * DEG; if (d < 5000 && a > 3) ridge = -99; if (a > ridge) { ridge = a; peak = h; dist = d; } }
    if (ridge < 1.5) continue;
    let best: Site | null = null;
    for (let d = 0; d < 360; d += 5) for (let h = 0; h < 36; h++) {
      const t = (d + h / 36) * day, k = skyAt(g, s, t, target), [sa] = altAz(u, k.sun); if (sa > -19) continue;
      const [a, z] = altAz(u, k.target), off = Math.abs((z - f.az + 540) % 360 - 180); if (a < ridge + 5 || a > ridge + 30 || off > 20 || altAz(u, k.moon)[0] > -6) continue;
      const score = ridge - 0.05 * off - 0.05 * Math.abs(a - ridge - 13); if (!best || score > best.score) best = { ...f, t, alt: a, sunAlt: sa, az: z, ridge, peak, h: here, score, dist };
    }
    if (best) out.push(best); if (out.length >= want) break;
  }
  return out.sort((a, b) => b.score - a.score);
}
