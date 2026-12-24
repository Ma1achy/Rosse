// A landform site seen with the planet's own light, air and materials: only the ground is ours.
import { type V3, cross, dot, len, mad, noise, scale, smooth, sub, unit } from '../planet-surfaces/core.ts';
import { AIR, Air, type AirKind } from '../planet-surfaces/air.ts';
import { Rocks } from '../planet-land/rocks.ts';
import { type Light, STATS, Scene, type View } from '../planet-surfaces/render.ts';
import { type Material } from '../planet-surfaces/materials.ts';
import { heading } from '../planet-surfaces/views.ts';
import { type Floor, floorAt, floorMost, top as T0 } from '../terrain/floor.ts';
import { type Rock, face as F0, faceMost, faceNormal, faceOut, faceTone, solidGap } from '../terrain/face.ts';
import { whiteCard } from '../terrain/exposure.ts';
import { type Kind, type World, WORLDS } from '../planet-surfaces/worlds.ts';

/** What the ground is made of at a point: materials put on in order, each over the last. */
export class Look { mats: Material[] = []; share: number[] = []; mul = 1; rough = 0.03; soil = false; /** share of the shared ground material still in sight, under drifts and the like */ loose = 1; put(m: Material, s: number) { if (s > 0.002) { this.mats.push(m); this.share.push(s > 1 ? 1 : s); } } clear() { this.mats.length = this.share.length = 0; this.mul = this.loose = 1; this.rough = 0.03; this.soil = false; } }
/** The shared ground material (../terrain) with this landform's numbers and names. */
export interface Dress { rock?: Rock; /** level the beds are counted from, m */ z0?: number; floor?: Floor; /** share of loose ground by fine slope and place */ loose(x: number, y: number, steep: number): number; /** slope at large, for sorting */ tilt?(x: number, y: number): number;
  sand?: [Material, number][]; stone?: [Material, number][]; shrub?: Material; tuft?: Material; pale?: Material; run?: Material }
export { floorMost };
/** A finished landform, in metres on its own plane: x east, y north, height over the datum. */
export interface Ground { /** air other than the planet's usual */ air?: AirKind; top: number; low?: number; /** has cliffs: march in shorter steps */ steep?: boolean; /** share of the clearance that is safe to step, for walls */ stride?: number; /** distance from a point in the air within which there is surely no ground */ clear?(x: number, y: number, z: number): number; /** distance to rock that overhangs, m: never more than the true one */ solid?(x: number, y: number, z: number, fine: number): number; /** how many loose stones, 1 = the usual count for this world */ stones?(x: number, y: number): number; height(x: number, y: number, fp: number): number; look(x: number, y: number, z: number, steep: number, fp: number, out: Look): void; dress?: Dress; /** level distance within which the ground is surely gentle (slope under 0.15), for long steps over plains */ reach?(x: number, y: number): number; /** clearance in space, where the landform knows it better than its height map does */ gap?(x: number, y: number, z: number, fp: number): number }
export interface Cam { x: number; y: number; /** over the ground */ up: number; az: number; el: number; fov: number; sunAz: number; sunEl: number; width?: number; height?: number; time?: number }
/** Desert air: mineral dust, optical depth 0.10 at 0.55 micron, taking up blue more than red (PRIOR; 0.1 to 0.4 is usual over sand seas). */
export const DUSTY: AirKind = { ...AIR.earth!, mie: 5e-5, hm: 2000, mieSlope: 0.4, ssa: um => Math.min(0.985, 0.86 + 0.25 * (um - 0.4)), g: 0.72, ground: 0.3 };
export const PLACE: V3 = unit([0.88, 0.2, 0.4]);
export function view(kind: Kind, g: Ground, c: Cam): View {
  const w: World = { ...WORLDS[kind], top: g.top + 2, sea: false } as World, u0 = PLACE, e = unit(cross([0, 0, 1], u0)), n = cross(u0, e), u = unit([0, 1, 2].map(i => u0[i]! + (c.x * e[i]! + c.y * n[i]!) / w.R) as V3), h = g.height(c.x, c.y, Math.max(c.up / 300, 0.02));
  return { world: w, eye: scale(u, w.R + h + c.up), fwd: heading(u, c.az, c.el), up: u, fov: c.fov * Math.PI / 180, sun: heading(u, c.sunAz, c.sunEl), width: c.width ?? 1600, height: c.height ?? 1000, spp: 4, time: c.time ?? 0, seed: 1, clouds: false, stars: false, detail: 1 };
}
const ROCK = 0x7ffffff0;
/** Overhanging rock and loose stones behind one door: the calls the renderer makes for stones. */
class Solids {
  hit: { t: number; n: V3; s: { id: number } | null } = { t: 0, n: [0, 0, 1], s: null }; g: Ground; near: Rocks | null; flat: (p: V3) => V3; far = 2500;
  constructor(g: Ground, near: Rocks | null, flat: (p: V3) => V3) { this.g = g; this.near = near; this.flat = flat; }
  cast(o: V3, d: V3, tmin: number, tmax: number, alpha: number, soft = 0): number {
    let light = 1, best = tmax; this.hit.s = null; if (this.near) { const q = this.near.cast(o, d, tmin, tmax, alpha, soft); if (soft) { light = q; if (q <= 0) return 0; } else if (q > 0) { best = q; this.hit = { t: q, n: this.near.hit.n, s: this.near.hit.s }; } }
    const g = this.g, end = Math.min(best, this.far); let t = tmin; for (let i = 0; i < 400 && t < end; i++) { const [x, y, z] = this.flat(mad(o, d, t)); if (z > g.top + 8 && i && t > 1) { const [, , w] = this.flat(mad(o, d, t + 1)); if (w > z) break; } const f = g.solid!(x, y, z, alpha * t); if (soft) light = Math.min(light, Math.max(0, Math.min(1, f * 1.7 / (t * soft * 2 + 1e-9) + 0.5))); if (light <= 0) return 0; if (f < Math.max(alpha * t * 0.2, 5e-4)) { if (soft) return 0; best = t; const e = Math.max(alpha * t * 0.7, 1e-3), k = (v: V3) => { const a = this.flat(mad(mad(o, d, t), v, e)), b = this.flat(mad(mad(o, d, t), v, -e)); return g.solid!(a[0], a[1], a[2], alpha * t) - g.solid!(b[0], b[1], b[2], alpha * t); }; this.hit = { t, n: unit([k([1, 0, 0]), k([0, 1, 0]), k([0, 0, 1])]), s: { id: ROCK } }; break; } t += Math.max(f, alpha * t * 0.3); }
    return soft ? light : this.hit.s ? best : -1;
  }
  /** Sky light left beside rock: how close it stands at three distances up. */
  shade(p: V3): number { const [x, y, z] = this.flat(p); let a = this.near ? this.near.shade(p) : 1; for (const h of [0.8, 2.5, 6]) a *= 0.62 + 0.38 * Math.max(0, Math.min(1, this.g.solid!(x, y, z + h, 1) * 1.7 / h)); return a; }
}
export class SiteScene extends Scene {
  g: Ground; e: V3; no: V3; o: V3; lk = new Look();
  constructor(v: View, g: Ground) { super({ ...v, eye: scale(v.eye, 1.2) }); this.v = v; this.rocks = null; this.g = g; this.o = scale(PLACE, this.w.R); this.e = unit(cross([0, 0, 1], PLACE)); this.no = cross(PLACE, this.e); this.sea = null; if (g.air && this.air) this.air = new Air(g.air, this.w.R, this.um); this.surf.channels = (_p, _t, out) => { out.fill(0); };
    if (g.stones && !g.dress?.floor && len(v.eye) - this.w.R - this.h(v.eye, 1) < 60) this.rocks = new Rocks(v.world.kind, this.w.R, v.world.seed, v.eye, 2 * Math.tan(v.fov / 2) / v.height, (p, t) => this.h(p, t), p => { const q = sub(p, this.o); return g.stones!(dot(q, this.e), dot(q, this.no)); }); if (g.solid) this.rocks = new Solids(g, this.rocks, p => this.flat(p)) as unknown as Rocks; }
  override stoneColour(p: V3, n: V3, u: V3, id: number, alb: Float64Array, k: Parameters<Scene['stoneColour']>[5]): void { if (id !== ROCK) { if (this.w.kind !== 'earth') { super.stoneColour(p, n, u, id, alb, k); return; } const [x, y, z] = this.flat(p); this.paint(x, y, z + ((id >>> 5) & 31) * 0.6, 3, 0.02, alb); const v = 0.8 + 0.35 * ((id >>> 11) & 255) / 255; for (let i = 0; i < this.n; i++) alb[i]! *= v; k.rough = 0.05; k.soil = false; return; } const up = Math.max(0.02, dot(n, u)), [x, y, z] = this.flat(p); this.paint(x, y, z, Math.sqrt(Math.max(0, 1 - up * up)) / up, 0.02, alb); k.rough = 0.05; k.soil = false; }
  private flat(p: V3): [number, number, number] { const r = len(p), k = this.w.R / r; return [dot(p, this.e) * k, dot(p, this.no) * k, r - this.w.R]; }
  /** Length that surely meets nothing, from the landform's own bound where it has one; else a careful guess from the clearance. */
  private stride(p: V3, fp: number, c: number, d: V3): number { const g = this.g; if (g.reach) { const near = Math.max((g.stride ?? 0.35) * c, 0.6 * fp); if (c < 0.9) return near; const [x, y] = this.flat(p), fall = -dot(d, p) / len(p); return Math.max(near, Math.min(g.reach(x, y), 0.8 * (c - 0.4) / (0.2 + Math.max(0, fall)))); } if (!g.clear) return Math.max((g.stride ?? 0.35) * c, 0.6 * fp); const [x, y, z] = this.flat(p); return Math.max(g.clear(x, y, z), Math.min(0.4 * c, 2.5), 0.6 * fp); }
  override trace(o: V3, d: V3, tmin: number, tmax: number, fp0: number, rate: number): number {
    if (!this.g.steep) return super.trace(o, d, tmin, tmax, fp0, rate); const R = this.w.R, rt = R + this.shell, b = dot(o, d), q = b * b - dot(o, o) + rt * rt; if (q <= 0) return -1; const s = Math.sqrt(q), end = Math.min(tmax, -b + s); let t = Math.max(tmin, -b - s), last = t; if (t >= end) return -1; STATS.rays++;
    for (let i = 0; i < 1500 && t < end; i++) { STATS.steps++; const p = mad(o, d, t), fp = fp0 + rate * t, c = this.air0(p, fp); if (c <= 0) { let a = last, e = t; for (let k = 0; k < 9; k++) { const m = (a + e) / 2, w = mad(o, d, m); if (this.air0(w, fp0 + rate * m) > 0) a = m; else e = m; } return e; } last = t; t += this.stride(p, fp, c, d); }
    return t < end && dot(mad(o, d, t), d) < 0 ? t : -1;
  }
  override seen(p: V3, l: Light, fp: number, stone = false): number {
    if (!this.g.steep || stone) return super.seen(p, l, fp, stone); const R = this.w.R, u = unit(p); if (dot(u, l.dir) < -0.1) return 0; let left = 1; if (this.rocks) { left = this.rocks.cast(mad(p, u, fp * 0.3), l.dir, fp, 1e9, 0.001, l.radius); if (left <= 0) return 0; }
    let t = 1.2 * fp, best = 1; const s0 = mad(p, u, 0.3 * fp);
    for (let i = 0; i < 260; i++) { STATS.shadow++; const q = mad(s0, l.dir, t), r = len(q); if (r > R + this.shell) break; const c = this.air0(q, fp) + 0.1 * fp; best = Math.min(best, c / (t * l.radius * 2 + 0.3 * fp) + 0.5); if (best <= 0) return 0; t += this.stride(q, fp, Math.max(c, 0), l.dir); }
    return left * best * best * (3 - 2 * best);
  }
  /** Luminance of a white card at the site, for the one exposure rule (terrain/exposure.ts). */
  card(): number { const l = this.lights[0]!, mu = dot(PLACE, l.dir), n = this.n, T = new Float64Array(32).fill(1), K = new Float64Array(32); if (this.air) { this.air.sun(this.w.R + 2, mu, T, l.radius); this.air.skyE(mu, K); } const lum = (f: (i: number) => number) => { let y = 0; for (let j = 0; j < 3; j++) for (let i = 0; i < n; i++) y += [0.2126, 0.7152, 0.0722][j]! * this.M[j * n + i]! * f(i); return y; }; return whiteCard(lum(i => l.E[i]! * T[i]!), mu, lum(i => l.E[i]! * K[i]!)); }
  override h(p: V3, fp: number): number { const k = this.w.R / len(p), x = (p[0] * this.e[0] + p[1] * this.e[1] + p[2] * this.e[2]) * k, y = (p[0] * this.no[0] + p[1] * this.no[1] + p[2] * this.no[2]) * k; return this.g.height(x, y, fp); }
  /** Beds, joints and run-off on faces; stones, sand, cracks and plants on open ground: the same for every landform. */
  private over(x: number, y: number, z: number, steep: number, fp: number): void {
    const k = this.lk, D = this.g.dress!, q = k.loose, L = D.floor ? D.loose(x, y, steep) * q : 0; if (q < 0.02) return;
    if (D.rock && L < 0.98) { const R = D.rock, w = z - (D.z0 ?? 0), on = q - L; faceOut(R, x, y, w, Math.max(fp, 0.02)); faceTone(R, x, y, w, fp, 1 / Math.hypot(1, steep)); k.put(D.pale ?? 'limestone', on * 0.22 * Math.max(0, F0.pale)); k.put(D.run ?? 'basalt', on * 0.62 * F0.run); k.mul *= 1 + on * (0.20 * F0.tone - 0.32 * F0.crack); }
    if (L > 0.02) { floorAt(D.floor!, x, y, D.tilt?.(x, y) ?? 0, 0, fp); const o = T0; for (const [m, s] of D.sand ?? [['sand', 0.55]] as [Material, number][]) k.put(m, L * o.sand * s); for (const [m, s] of D.stone ?? [['shale', 0.7]] as [Material, number][]) k.put(m, L * o.stone * s); k.put(D.tuft ?? 'dryGrass', L * o.tuft * 0.9); k.put(D.shrub ?? 'forest', L * o.plant * 0.88); k.mul *= 1 + L * (0.55 * o.tone * (1 - o.plant) + o.plant * 0.7 * (0.55 + o.leaf) - 0.45 * o.crack - 0.3 * (1 - o.occ)); k.rough = 0.02 + 0.05 * (1 - L); }
  }
  private paint(x: number, y: number, z: number, steep: number, fp: number, alb: Float64Array): void {
    const k = this.lk, n = this.n; k.clear(); this.g.look(x, y, z, steep, fp, k); if (this.g.dress) this.over(x, y, z, steep, fp); alb.fill(0);
    for (let i = 0; i < k.mats.length; i++) { const m = this.mats[k.mats[i]!]!, s = k.share[i]!; for (let j = 0; j < n; j++) alb[j]! += (m[j]! - alb[j]!) * s; } for (let j = 0; j < n; j++) alb[j] = Math.min(0.97, Math.max(0.004, alb[j]! * k.mul));
  }
  /** Clearance of a point over the drawn ground; near walls the rock itself is asked. */
  private air0(p: V3, fp: number): number {
    const g = this.g, R = g.dress?.rock; if (!R) return len(p) - this.w.R - this.h(p, fp); const [x, y, z] = this.flat(p); if (z > g.top + 1) return z - g.top; if (g.gap) return g.gap(x, y, z, fp); const M = faceMost(R), level = g.reach ? g.reach(x, y) > 5 : false; if (fp < 1.6 && g.dress!.floor) { const a = z - g.height(x, y, 1.6); if (a > 1.7 && (level || a > 4 * M + 1.7)) return level ? a - 0.9 : a - 3.9 * M; }      // well above stones and plants: they need not be read
    const h = g.height(x, y, fp), c = z - h; if (level) return c; if (Math.abs(c) > 4 * M) return c > 0 ? c - 3.9 * M : c;
    if (R.bed * 0.75 < 2 * fp) return c; const e = Math.max(4, 2 * fp), k = this.sl; if (Math.abs(x - k.x) + Math.abs(y - k.y) > 0.25 * e || k.e !== e) { const q = g.height(x, y, e); k.x = x; k.y = y; k.e = e; k.s = Math.hypot(g.height(x + e, y, e) - q, g.height(x, y + e, e) - q) / e; } const s = k.s; return solidGap(R, c, s, x, y, z - (g.dress!.z0 ?? 0), fp);
  }
  /** The slope at large changes little over a metre: kept from one step to the next. */
  private sl = { x: 1e30, y: 0, e: 0, s: 0 };
  private lift = 1;
  /** Walls are lit by the solid's own gradient (terrain/face.ts), not by a height map seen from above. */
  override face(p: V3, u: V3, n: V3, fp: number): V3 {
    const R = this.g.dress?.rock; this.lift = -1; if (!R) return n; const [x, y, z] = this.flat(p); { const q = Math.max(0.8 * fp, 0.03), c = this.air0(p, fp), d = (v: V3) => this.air0(mad(p, v, q), fp) - c; n = unit([0, 1, 2].map(i => d(this.e) * this.e[i]! + d(this.no) * this.no[i]! + d(u) * u[i]!) as V3); } const up = dot(n, u); this.lift = up; if (up > 0.8) return n; const e = Math.max(4, 3 * fp), g = this.g, a = (g.height(x + e, y, e) - g.height(x - e, y, e)) / (2 * e), b = (g.height(x, y + e, e) - g.height(x, y - e, e)) / (2 * e), l = 1 / Math.hypot(a, b, 1), w = smooth(0.8, 0.62, up), m: V3 = [dot(n, this.e) * (1 - w) - a * l * w, dot(n, this.no) * (1 - w) - b * l * w, up * (1 - w) + l * w];
    faceNormal(R, x, y, z - (g.dress!.z0 ?? 0), fp, m, 0, w); return unit([0, 1, 2].map(i => m[0] * this.e[i]! + m[1] * this.no[i]! + m[2] * u[i]!) as V3);
  }
  override ground(p: V3, u: V3, alt: number, tan: number, ch: Float64Array, fp: number, alb: Float64Array) {
    const q = sub(p, this.o), k = this.lk; void u; void ch; if (this.lift > -1) tan = Math.min(9, Math.sqrt(Math.max(0, 1 - this.lift ** 2)) / Math.max(0.05, this.lift)); this.paint(dot(q, this.e), dot(q, this.no), alt, tan, fp, alb);
    return { rough: k.rough, soil: k.soil, surge: 0.8, width: 0.06 };
  }
}
/** Smooth value noise in the plane with octaves down to fp; unit-ish variance. */
export function mottle(x: number, y: number, l: number, fp: number, seed: number, oct = 6, fall = 0.7): number { let s = 0, a = 1, v = 0; for (let o = 0; o < oct; o++, l *= 0.43, a *= fall) { v += a * a; if (l > 2 * fp) s += a * noise(x / l, y / l, o * 3.7 + 0.5, seed + o); const t = 0.8 * x - 0.6 * y; y = 0.6 * x + 0.8 * y; x = t; } return s / Math.sqrt(v); }
