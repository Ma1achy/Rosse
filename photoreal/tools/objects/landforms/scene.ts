// A landform site seen with the planet's own light, air and materials: only the ground is ours.
import { type V3, cross, dot, len, noise, scale, sub, unit } from '../planet-surfaces/core.ts';
import { AIR, Air, type AirKind } from '../planet-surfaces/air.ts';
import { Scene, type View } from '../planet-surfaces/render.ts';
import { type Material } from '../planet-surfaces/materials.ts';
import { heading } from '../planet-surfaces/views.ts';
import { type Kind, type World, WORLDS } from '../planet-surfaces/worlds.ts';

/** What the ground is made of at a point: materials put on in order, each over the last. */
export class Look { mats: Material[] = []; share: number[] = []; mul = 1; rough = 0.03; soil = false; put(m: Material, s: number) { if (s > 0.002) { this.mats.push(m); this.share.push(s > 1 ? 1 : s); } } clear() { this.mats.length = this.share.length = 0; this.mul = 1; this.rough = 0.03; this.soil = false; } }
/** A finished landform, in metres on its own plane: x east, y north, height over the datum. */
export interface Ground { /** air other than the planet's usual */ air?: AirKind; top: number; low?: number; height(x: number, y: number, fp: number): number; look(x: number, y: number, z: number, steep: number, fp: number, out: Look): void }
export interface Cam { x: number; y: number; /** over the ground */ up: number; az: number; el: number; fov: number; sunAz: number; sunEl: number; width?: number; height?: number; time?: number }
/** Desert air: mineral dust, optical depth 0.17 at 0.55 micron, taking up blue more than red (PRIOR; 0.1 to 0.4 is usual over sand seas). */
export const DUSTY: AirKind = { ...AIR.earth!, mie: 8.5e-5, hm: 2000, mieSlope: 0.4, ssa: um => Math.min(0.985, 0.86 + 0.25 * (um - 0.4)), g: 0.72, ground: 0.3 };
export const PLACE: V3 = unit([0.88, 0.2, 0.4]);
export function view(kind: Kind, g: Ground, c: Cam): View {
  const w: World = { ...WORLDS[kind], top: g.top + 2, sea: false } as World, u0 = PLACE, e = unit(cross([0, 0, 1], u0)), n = cross(u0, e), u = unit([0, 1, 2].map(i => u0[i]! + (c.x * e[i]! + c.y * n[i]!) / w.R) as V3), h = g.height(c.x, c.y, Math.max(c.up / 300, 0.02));
  return { world: w, eye: scale(u, w.R + h + c.up), fwd: heading(u, c.az, c.el), up: u, fov: c.fov * Math.PI / 180, sun: heading(u, c.sunAz, c.sunEl), width: c.width ?? 1600, height: c.height ?? 1000, spp: 4, time: c.time ?? 0, seed: 1, clouds: false, stars: false, detail: 1 };
}
export class SiteScene extends Scene {
  g: Ground; e: V3; no: V3; o: V3; lk = new Look();
  constructor(v: View, g: Ground) { super(v); this.g = g; this.o = scale(PLACE, this.w.R); this.e = unit(cross([0, 0, 1], PLACE)); this.no = cross(PLACE, this.e); this.sea = null; if (g.air && this.air) this.air = new Air(g.air, this.w.R, this.um); this.surf.channels = (_p, _t, out) => { out.fill(0); }; }
  override h(p: V3, fp: number): number { const k = this.w.R / len(p), x = (p[0] * this.e[0] + p[1] * this.e[1] + p[2] * this.e[2]) * k, y = (p[0] * this.no[0] + p[1] * this.no[1] + p[2] * this.no[2]) * k; return this.g.height(x, y, fp); }
  override ground(p: V3, u: V3, alt: number, tan: number, ch: Float64Array, fp: number, alb: Float64Array) {
    const q = sub(p, this.o), k = this.lk, n = this.n; void u; void ch; k.clear(); this.g.look(dot(q, this.e), dot(q, this.no), alt, tan, fp, k); alb.fill(0);
    for (let i = 0; i < k.mats.length; i++) { const m = this.mats[k.mats[i]!]!, s = k.share[i]!; for (let j = 0; j < n; j++) alb[j]! += (m[j]! - alb[j]!) * s; } for (let j = 0; j < n; j++) alb[j] = Math.min(0.97, Math.max(0.004, alb[j]! * k.mul));
    return { rough: k.rough, soil: k.soil, surge: 0.8, width: 0.06 };
  }
}
/** Smooth value noise in the plane with octaves down to fp; unit-ish variance. */
export function mottle(x: number, y: number, l: number, fp: number, seed: number, oct = 6, fall = 0.7): number { let s = 0, a = 1, v = 0; for (let o = 0; o < oct; o++, l *= 0.43, a *= fall) { v += a * a; if (l > 2 * fp) s += a * noise(x / l, y / l, o * 3.7 + 0.5, seed + o); } return s / Math.sqrt(v); }
