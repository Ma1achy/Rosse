/**
 * What crosses the lens and not the sky: a satellite's trail and cosmic rays, as the first engine drew them (model/stars.ts ownCtxPicks and starJobs, kernels/star-marks.ts starMarkOf there),
 * draw for draw. They keep their place and size on the page. The trail lies on the line that the engine's own light has (sky-and-lensing/scene-light.wgsl satellite_trail).
 */
import { PLATE, UNIT_SCALE, viewScale } from './camera';
import { dotWidth, FIRST } from './dots';
import { cosF, sinF } from './f32math';
import { NoiseSalt, packNoise, vnoise } from './noise';
import type { Stamp } from './placed';
import { Draws, randF32 } from './rng';
import { Stream } from './streams';
import type { DrawingsMeta, Variation } from './variation';

const f = Math.fround, TAU = 2 * Math.PI, KNOT_POOL = 24, OV_ART = 2;
const round = (x: number) => Math.floor(x + 0.5);
/** Stream indices of the descriptors: above the marks' (bit 31), one range per context. */
const descIndex = (ctx: number, k: number) => (0x80000000 | (ctx << 16) | k) >>> 0;
/** sky-and-lensing/hash.wgsl pcg3d_sky. */
function pcg3dSky(a: number, b: number, c: number): number[] {
  let [x, y, z] = [a, b, c].map(v => (Math.imul(v, 1664525) + 1013904223) >>> 0) as [number, number, number]; const mix = () => { x = (x + Math.imul(y, z)) >>> 0; y = (y + Math.imul(z, x)) >>> 0; z = (z + Math.imul(x, y)) >>> 0; };
  mix(); x = (x ^ x >>> 16) >>> 0; y = (y ^ y >>> 16) >>> 0; z = (z ^ z >>> 16) >>> 0; mix(); return [x, y, z];
}
/** The engine's trail: its direction, and a point of it as shares of the page. */
export function trailLine(seed: number) { const h = pcg3dSky((seed + 401) >>> 0, 19, 73).map(v => v / 4294967296); return { angle: .42 + .75 * h[0]!, at: [.39 + .22 * h[1]!, .39 + .22 * h[2]!] as const }; }

interface Mark { /** Middle of the line or of the hit, and the mark from there. */ cx: number; cy: number; x: number; y: number; k: number; rot: number; tile: number; knot: boolean }
/** The old marks in px of its page, from the middle of the line or of the page. `ta`: the trail's angle in place of its own. */
export function lensMarks(kind: 'trail' | 'cosmic', key: number, V: Pick<Variation, 'knotPool' | 'dotPool'>, ta?: number): Mark[] {
  const out: Mark[] = [], at = (k: number) => new Draws(key, Stream.stars, descIndex(OV_ART, k)), UA = f(viewScale(1)), noise = packNoise();
  const base = (k: number) => ((OV_ART << 25) | (k << 15)) >>> 0, nDot = V.dotPool.length;
  let mid = [0, 0]; const slot = (idx: number) => { const r = (d: number) => randF32(key, Stream.stars, idx, d), dot = (x: number, y: number, k: number, dTile: number, dRot: number) => { out.push({ cx: mid[0]!, cy: mid[1]!, x: x - mid[0]!, y: y - mid[1]!, k, tile: V.dotPool[Math.floor(f(r(dTile) * nDot))] ?? 0, rot: f(r(dRot) * f(6.28)), knot: false }); }; return { r, dot }; };
  if (kind === 'trail') {
    const r = at(2);
    const own = f(r.f32() * f(Math.PI));
    const off = f(f(r.f32() - f(0.5)) * f(0.8));
    const dbl = r.f32() < f(0.4);
    const sep = f(f(7) + f(f(5) * r.f32()));
    const p0 = f(ta ?? own), half = f(UA * f(3.2)), away = f(off * UA), cx = ta === undefined ? -f(Math.sin(p0) * away) : 0, cy = ta === undefined ? f(Math.cos(p0) * away) : 0;
    mid = [cx, cy]; [0, dbl ? sep : null].forEach((gap, q) => {
      if (gap === null) return; const a = half, b = f(gap), n = round(half * 2.2 * (q ? 0.55 : 1));
      for (let i = 0; i < n; i++) { const { r, dot } = slot((base(q) + i) >>> 0);
        const tt = f(f(f(r(0) * 2) - 1) * a);
        const flick = f(f(0.6) + f(f(0.4) * vnoise(f(f(tt * f(0.04)) + f(q * 9)), 0, key, NoiseSalt.starTrail, noise)));
        const w = f(f(r(1) - f(0.5)) * f(f(2.2) + f(f(1.5) * flick)));
        if (r(2) > flick) continue;
        const ca = cosF(p0), sa = sinF(p0), wb = f(w + b);
        dot(f(f(cx + f(ca * tt)) - f(sa * wb)), f(f(cy + f(sa * tt)) + f(ca * wb)), f(f(0.9) + f(f(0.3) * flick)), 3, 4); }
    });
    return out;
  }
  // ADR 0078: 40 to 70 hits, anywhere on the plate
  const nSpread = 40 + Math.floor(at(5).f32() * 31), reach = f(f(PLATE) / f(UNIT_SCALE));
  for (let c = 0; c < nSpread; c++) {
    const q = at(1000 + c);
    const ux = f(f(q.f32() - f(0.5)) * reach);
    const uy = f(f(q.f32() - f(0.5)) * reach);
    const ha = f(q.f32() * f(TAU));
    const u = q.f32();
    const hl = f(f(3) + f(f(u * u) * f(30)));
    const knot = q.f32() < f(0.15), cx = f(ux * UA), cy = f(uy * UA), n = Math.max(2, round(hl / 1.5)), b = f(Math.max(1, hl / 1.5));
    mid = [cx, cy]; for (let i = 0; i <= n; i++) { const { r, dot } = slot((base(c) + i) >>> 0);
      if (i < n) { const hd = f(f(f(i / b) - f(0.5)) * hl); dot(f(cx + f(cosF(ha) * hd)), f(cy + f(sinF(ha) * hd)), f(1.05), 0, 1); }
      else if (knot) out.push({ cx, cy, x: 0, y: 0, k: f(f(3) + f(f(2) * r(0))), tile: V.knotPool[Math.floor(f(r(1) * KNOT_POOL))] ?? 0, rot: f(r(2) * f(6.28)), knot: true }); }
  }
  return out;
}
/** Both, for placed.ts. `centre`: shares of the page, so that hits lie all over a wide one too; what hangs from it is in px of a page of 800. */
export function lensStamps(seed: number, V: Variation, meta: Pick<DrawingsMeta, 'dots'>): Stamp[] {
  const line = trailLine(seed), of = (group: 'trail' | 'cosmic', from: readonly [number, number], list: Mark[]) => list.map((m): Stamp => ({ group, fades: false, alpha: 1, board: 'page', centre: [from[0] + m.cx / PLATE, from[1] + m.cy / PLATE, 0], normal: [0, 0, 0], least: 1, at: [m.x, m.y, 0], u: [Math.cos(m.rot), Math.sin(m.rot), 0], v: [-Math.sin(m.rot), Math.cos(m.rot), 0], sheet: m.knot ? 'knots' : 'dots', tile: m.tile, wide: m.knot ? m.k * FIRST.pen : dotWidth(meta.dots.size[m.tile] ?? 8, m.k), grow: 0 }));
  return [...of('trail', line.at, lensMarks('trail', seed, V, line.angle)), ...of('cosmic', [.5, .5], lensMarks('cosmic', seed, V))];
}
