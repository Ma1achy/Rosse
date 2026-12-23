/** Where to stand: a low place with a mountain in front of it, and a night hour when a given direction of the galaxy stands over that mountain. */
import { Rand, unit } from '../planet-surfaces/core';
import { F, FIELDS, macro, prepare } from '../planet-surfaces/worlds';
import { heightAt } from '../planet-surfaces/height';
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
  const v = target.map((x, i) => x - s.star.at[i]!) as V3; void g;
  const h = orbitAt(s.planets[s.home]!.orbit, t), m = orbitAt(s.moon.orbit, t), moon = convert(at(s.frame, [h[0] + m[0], h[1] + m[1], h[2] + m[2]]), b).offset;
  return { moon: unit(moon as V3), sun: unit(sun as V3), target: unit(convertVector(v, s.frame.parent!, b) as V3), frame: b };
}
export interface Site { lat: number; lon: number; az: number; ridge: number; h: number; peak: number; t: number; alt: number; sunAlt: number; score: number }
export function findSite(g: Galaxy, s: System, target: V3, tries = 30000): Site[] {
  const w = prepare(s.world), r = new Rand(s.seed ^ 77), m = new Float64Array(FIELDS), found: Site[] = [], pole = skyAt(g, s, 0, target).target[2], day = 2 * Math.PI / s.planets[s.home]!.spin;
  for (let i = 0; i < tries; i++) {
    const u = r.dir(); if (Math.abs(u[2]) > 0.8) continue; macro(w, u, m);
    const T = m[F.T]! - 273, rain = m[F.rain]!; if (m[F.h]! < 60 || m[F.h]! > 900 || m[F.relief]! > 0.2 || T < 6 || rain < 0.25) continue;
    const lat = Math.asin(u[2]) * DEG, top = 90 - Math.abs(lat - Math.asin(pole) * DEG); if (top < 14) continue;           // the target never climbs high enough
    const [e, n] = eastNorth(u), here = m[F.h]!;
    for (let az = 0; az < 360; az += 30) {
      const c = Math.cos(az / DEG), q = Math.sin(az / DEG); let best = 0, peak = 0;
      for (const d of [9e3, 13e3, 19e3, 28e3, 42e3]) { const p = unit([0, 1, 2].map(k => u[k]! * Math.cos(d / w.R) + (e[k]! * q + n[k]! * c) * Math.sin(d / w.R)) as V3); macro(w, p, m); const a = (m[F.h]! + 1700 * m[F.relief]! - here) / d; if (a > best) { best = a; peak = m[F.h]!; } }
      if (best * DEG < 2) continue;
      found.push({ lat, lon: Math.atan2(u[1], u[0]) * DEG, az, ridge: best * DEG, h: here, peak, t: 0, alt: 0, sunAlt: 0, score: best * DEG });
    }
  }
  found.sort((a, b) => b.score - a.score); const out: Site[] = [], seen = new Set<string>();
  for (const f of found.slice(0, 400)) {
    const u = latlon(f.lat, f.lon), key = `${f.lat.toFixed(1)}`; if (seen.has(key)) continue;
    // the drawn heights along the way, every 1.5 km: a mountain, not a wall where two plates meet
    const [e, n] = eastNorth(u), line = (az: number) => { const c = Math.cos(az / DEG), q = Math.sin(az / DEG); return Array.from({ length: 28 }, (_, i) => { const d = 1500 * (i + 1), p = unit([0, 1, 2].map(k => u[k]! * Math.cos(d / w.R) + (e[k]! * q + n[k]! * c) * Math.sin(d / w.R)) as V3); macro(w, p, m); return { d, macro: m[F.h]!, h: heightAt(w, p, 400).h }; }); };
    const L = line(f.az); if (L.some((x, i) => i > 0 && Math.abs(x.macro - L[i - 1]!.macro) > 400) || L.some(x => x.h < 1)) continue;
    const here = heightAt(w, u, 30).h; if (here < 20) continue; let ridge = 0, peak = 0, dist = 0; for (const x of L) { const a = Math.atan((x.h - here) / x.d) * DEG; if (a > ridge) { ridge = a; peak = x.h; dist = x.d; } }
    if (ridge < 2.4 || dist < 4000 || Math.atan((L[0]!.h - here) / 1500) * DEG > 2.5) continue; seen.add(key);
    let best: Site | null = null;
    for (let d = 0; d < 360; d += 5) for (let h = 0; h < 36; h++) {
      const t = (d + h / 36) * day, k = skyAt(g, s, t, target), [sa] = altAz(u, k.sun); if (sa > -19) continue;
      const [a, z] = altAz(u, k.target), off = Math.abs((z - f.az + 540) % 360 - 180); if (a < ridge + 5 || a > ridge + 30 || off > 18 || altAz(u, k.moon)[0] > -6) continue;
      const score = ridge - 0.08 * off - 0.06 * Math.abs(a - ridge - 13); if (!best || score > best.score) best = { ...f, t, alt: a, sunAlt: sa, az: z, ridge, peak, h: here, score };
    }
    if (best) out.push(best); if (out.length >= 5) break;
  }
  return out.sort((a, b) => b.score - a.score);
}
