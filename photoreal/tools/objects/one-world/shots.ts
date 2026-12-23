/** Cameras for the CPU sky: the stars that camera can see, the noise anchor of its place, and the region maps it wants. */
import { writeFileSync } from 'node:fs';
import { convert, type FramePosition } from '../../../src/rosse-core/frames';
import { systemAnchor } from '../../../src/photometric/volume/origin';
import { VT_FRAME_ROWS, VT_SYSTEM_ROWS, VtSysRow } from '../../../src/photometric/volume/layout';
import { shellVolume } from '../../../src/photometric/physics/nebular/front';
import { TAU_PER_H } from '../../../src/photometric/physics/dust/gas-maps';
import { galaxyFrame } from './address';
import { bandColour } from './colour';
import type { Galaxy, V3 } from './galaxy';
import { lumOf, shownAt, starsFrom } from './ladder';

export interface Region { i: number; id: string; centre: V3; q49: number; age: number; rMax: number; radius: number; d2g: number; at: V3; sigma: number; peak: number; giantAt: V3; giantPeak: number; wide: number; cloudPc: number; core: number; stars: number; mass: number }
export interface Shot { name: string; eye: FramePosition; right: V3; up: V3; fwd: V3; fov: number; size: [number, number]; sub?: number; spp?: number; /** Faintest star, magnitudes. */ mag: number; fine?: number; psf?: number; skip?: string; list?: boolean; tau?: boolean }
const SIZES = [[512, 2, 220], [256, 10, 80], [128, 40, 20], [64, 100, 3]] as const, AW = 2048;

export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const norm = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };
export function lookAt(fwd: V3, up: V3) { const f = norm(fwd), r = norm(cross(f, up)); return { fwd: f, right: r, up: cross(r, f) }; }
/** Colour temperature of a catalogue star from its age (PRIOR): hot young stars, one red supergiant in five, old giants. */
export const brightT = (age: number, i: number) => age < 6.8 ? 27000 : age < 7.6 ? (i % 5 ? 16000 : 3650) : age < 8.2 ? 9500 : 4300;

export function writeShot(g: Galaxy, tables: Float32Array, regions: Region[], s: Shot, dir: string) {
  const eye = convert(s.eye, galaxyFrame(g)).offset, [W, H] = s.size, px = 2 * Math.tan(s.fov / 2) / H, limit = lumOf(s.mag) / (10 / g.pc) ** 2;
  const f = 4 * VT_FRAME_ROWS; writeFileSync(`${dir}/${s.name}.anchor.f32`, Buffer.from(systemAnchor(tables.subarray(f, f + 4 * VT_SYSTEM_ROWS), eye).buffer));
  // stars in a cone round the picture
  const half = Math.atan(Math.hypot(W, H) / 2 * px) + Math.min(0.01, 2 * s.fov), c = Math.cos(half), sn = Math.sin(half);
  const keep = (d: V3, dist: number, r: number) => { if (dist < 1.2 * r) return true; const a = d[0] * s.fwd[0] + d[1] * s.fwd[1] + d[2] * s.fwd[2], b = Math.sqrt(Math.max(0, dist * dist - a * a)); return half > 1.5 ? true : b * c - a * sn < r; };
  const out: number[] = [];
  const add = (at: V3, lum: number, col: V3, id: number) => { const d: V3 = [at[0] - eye[0], at[1] - eye[1], at[2] - eye[2]], e = lum / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2); out.push(...d, e * col[0], e * col[1], e * col[2], id); };
  let n = 0; for (const q of starsFrom(g, eye, limit, keep, { axis: s.fwd, half })) { n++; if (q.id === s.skip) continue; const d2 = (q.at[0] - eye[0]) ** 2 + (q.at[1] - eye[1]) ** 2 + (q.at[2] - eye[2]) ** 2; add(q.at, q.lum * shownAt(q.lum / (limit * d2)), bandColour(q.T), 1); }
  g.bright.forEach((b, i) => { const d: V3 = [b.at[0] - eye[0], b.at[1] - eye[1], b.at[2] - eye[2]]; if (keep(d, Math.hypot(...d), 0)) add(b.at, b.lum, bandColour(brightT(b.age, i)), 2); });
  writeFileSync(`${dir}/${s.name}.stars.f32`, Buffer.from(Float32Array.from(out).buffer));
  // maps, by size on the screen (VtHii.encode)
  const seen = regions.map(r => { const d = r.centre.map((x, a) => x - eye[a]!) as V3, dist = Math.hypot(...d); return { r, px: r.radius / g.pc / Math.max(px * dist, 1e-12), ok: keep(d, dist, 1.5 * r.rMax / g.pc) }; }).filter(q => q.ok && q.px > 3).sort((a, b) => b.px - a.px);
  const used = [0, 0, 0, 0], y0: number[] = []; { let y = 0; for (const [m, k] of SIZES) { y0.push(y); y += (m + 8) * Math.ceil(k / Math.floor(AW / (m + m / 2 + 4))); } }
  const lines: string[] = [], V = shellVolume(-4, 0);
  for (const { r, px: p } of seen) for (let k = 0; k < 4; k++) {
    const [m, count, want] = SIZES[k]!; if (p < want || used[k]! >= count) continue; const w = m + m / 2 + 4, across = Math.floor(AW / w), j = used[k]!++, tau = TAU_PER_H * r.d2g;
    lines.push(['map', r.i, m, w * (j % across), y0[k]! + (m + 8) * Math.floor(j / across), ...r.centre, g.pc, ...r.at, r.sigma, r.q49, r.age, r.rMax, r.d2g, r.peak * tau, tau, (1 - 3 * V) / -4 / V, r.giantPeak * tau, ...r.giantAt, r.cloudPc, r.wide].join(' ')); break;
  }
  const v = (k: string, a: readonly number[]) => `${k} ${a.join(' ')}`;
  writeFileSync(`${dir}/${s.name}.txt`, [v('eye', eye), v('right', s.right), v('up', s.up), v('fwd', s.fwd), `fov ${s.fov}`, v('size', s.size), `sub ${s.sub ?? 2}`, `spp ${s.spp ?? 1}`, `limit ${limit}`, `anchorRow ${VtSysRow.anchor}`, `fine ${s.fine ?? 1}`, `psf ${s.psf ?? 0.6}`, ...(s.list ? ['list 1'] : []), ...(s.tau ? ['tau 1'] : []), ...lines].join('\n') + '\n');
  return { stars: n, maps: lines.length };
}
