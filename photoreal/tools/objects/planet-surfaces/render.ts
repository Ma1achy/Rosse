// The picture: march the height function along the ray, light the ground, put air and cloud in front.
import { type V3, Rand, add, basis, cell, cells, clamp, cross, dot, len, mad, mix, noise, sat, scale, shown, smooth, sub, unit } from './core.ts';
import { AIR, Air } from './air.ts';
import { type DayTable, crustT, dayTable, lookup } from './heat.ts';
import { C, CHANNELS } from './height.ts';
import { SPECTRA, SIGMA, VISIBLE, eye, hapke, hapkeWFast, planck, rough, sample, type Material } from './materials.ts';
import { Surface, levelFor } from './pages.ts';
import * as S from './sea.ts';
import { Rocks } from '../planet-land/rocks.ts';
import { ICE, ROCKS, SLOPE, carve, face, gap, lean, locate } from '../planet-land/walls.ts';
import type { Rock } from '../terrain/face.ts';
import { type World } from './worlds.ts';

export interface Light { dir: V3; E: Float64Array; radius: number }
export interface View {
  world: World; eye: V3; fwd: V3; up: V3; fov: number;                 // vertical angle, rad
  sun: V3; width: number; height: number; spp: number; time: number; seed: number;
  um?: number[]; clouds: boolean; stars: boolean;
  extra?: { dir: V3; radius: number; lux: number; T: number }[];         // moons, parent planet: share of starlight, colour temperature
  /** Other spectra for some materials, at the twelve wavelengths of SPECTRA: plants of another world. Left out: nothing changes. */ cover?: Partial<Record<Material, readonly number[]>>; day?: number; subsolar?: boolean; detail?: number; airless?: boolean; seaSeed?: number; heatOnly?: boolean;
}
export const STATS = { steps: 0, rays: 0, shadow: 0, hits: 0 };
const PIXEL = { fp: 0 };

export class Scene {
  v: View; w: World; surf: Surface; um: number[]; n: number; air: Air | null; lights: Light[] = []; mats: Record<string, Float64Array> = {}; M: Float64Array;
  sea: S.Sea | null = null; waves: S.Wave[] = []; anchor: V3 = [0, 0, 0]; ax: V3 = [1, 0, 0]; ay: V3 = [0, 1, 0]; water: Float64Array[] = []; day: DayTable | null = null; hot: boolean; alb = 0.12; shell: number;
  constructor(v: View) {
    this.v = v; this.w = v.world; this.surf = new Surface(v.world); this.um = v.um ?? VISIBLE; this.n = this.um.length; const n = this.n;
    const star = v.world.star, solid = star.flux / (SIGMA * star.T ** 4), one = (x: number) => planck(x, star.T) * solid;
    this.lights.push({ dir: v.sun, E: Float64Array.from(this.um, one), radius: star.radius });
    for (const e of v.extra ?? []) { const m = planck(0.55, e.T); this.lights.push({ dir: e.dir, radius: e.radius, E: Float64Array.from(this.um, x => one(0.55) * e.lux * planck(x, e.T) / m) }); }
    this.M = eye(one);
    for (const k of Object.keys(SPECTRA) as Material[]) this.mats[k] = Float64Array.from(this.um, x => sample(v.cover?.[k] ?? SPECTRA[k], x));
    const kind = AIR[v.world.kind]; this.air = kind && !v.airless ? new Air(kind, v.world.R, this.um) : null;
    if (this.w.sea) {
      this.sea = S.makeSea(this.w.wind, { ...S.WATER, g: this.w.g }); this.waves = S.waves(this.sea, v.seaSeed ?? 5, 110);
      const u = unit(v.eye); this.anchor = scale(u, this.w.R); this.ax = unit(cross([0.12, 0.2, 1], u)); this.ay = cross(u, this.ax);
      for (const pig of [0.05, 0.4, 3]) for (const _ of [0]) { void _; this.water.push(Float64Array.from(this.um, x => S.waterColour(x, pig, 1e4, 0))); }
    }
    if (this.w.kind === 'moon' || this.w.kind === 'ice') this.day = dayTable(star.flux, this.w.kind === 'moon' ? 0.11 : 0.62, v.day ?? 2.55e6);
    this.hot = this.um.some(x => x > 2.5) || this.w.kind === 'lava'; this.shell = this.w.sea ? Math.max(this.w.top, 40) : this.w.top;
    this.w = v.world; const wk = v.world.kind; this.solid = wk === 'earth' || wk === 'mars' || wk === 'lava'; if (wk !== 'earth') this.rock = wk === 'mars' ? ROCKS.mars! : ROCKS.lava!; if (wk === 'lava') this.fine = 0.12; this.wallAt = Math.round(Math.log2(2 * v.world.R / (64 * (wk === 'lava' ? 0.6 : 5))));
    if (v.world.kind !== 'ocean' && len(v.eye) - v.world.R - this.surf.height(v.eye, 1) < 300) { const D = new Float64Array(CHANNELS); this.rocks = new Rocks(v.world.kind, v.world.R, v.world.seed, v.eye, 2 * Math.tan(v.fov / 2) / v.height, (p, t) => this.surf.height(p, t), p => { this.surf.channels(p, 1.5, D); return D[C.stone]!; }); }
  }
  rocks: Rocks | null = null;
  /** Drawn height: land, or sea where land is lower. Sets `wet`. */
  wet = false;
  h(p: V3, fp: number): number {
    const g = this.w.kind === 'ocean' ? -1e4 : this.surf.height(p, fp);
    if (!this.sea || g > 6) { this.wet = false; return g; }
    let s = 0; if (fp < 60) { const q = sub(p, this.anchor); S.surface(this.waves, this.sea, dot(q, this.ax), dot(q, this.ay), this.v.time, fp); s = S.at.h * smooth(0, 6, -g); }
    this.wet = g <= s; return Math.max(g, s);
  }
  /** Slope, over some metres, of ground near enough for its walls to have a shape of their own; 0 elsewhere. Sets `rock`. */
  rock: Rock = ROCKS.bedded!; wallAt = -1; solid: boolean; /** pixel size, m, above which walls are plain */ fine = 3.2;
  wall(p: V3, fp: number): number {
    if (!this.solid || fp > this.fine) return 0; let s = this.surf.slope(p, this.wallAt); if (s <= SLOPE[0]) return 0; if (this.w.kind === 'lava') s = Math.min(s - 0.1, 1.1);
    if (this.w.kind === 'earth') { this.surf.channels(p, 8, WC); this.rock = WC[C.ice]! > 0.5 ? ROCKS.ice! : WC[C.crystal]! > 0.5 ? ROCKS.massive! : ROCKS.bedded!; if (WC[C.d]! > 0.3) return 0; s -= ICE * sat(2 * WC[C.ice]!); } return s <= SLOPE[0] ? 0 : s;
  }
  /** Clearance c of a point, with the rock's own shape where it is steep. */
  clear(p: V3, r: number, c: number, fp: number): number { if (c > 0 || !this.solid || fp > this.fine) return c; const s = this.wall(p, fp); if (s <= 0) return c; locate(p, r, this.w.R); return gap(this.rock, c, s, fp); }
  /** Reference reads both page levels for shadow and sky light; the default reads the nearer one, since what is asked there is already coarse; cheap also takes
   *  longer shadow steps and looks four ways, not five. */
  care: 'reference' | 'default' | 'cheap' = 'default';
  far(p: V3, fp: number): number { if (this.care === 'reference') return this.h(p, fp); const g = this.w.kind === 'ocean' ? -1e4 : this.surf.read(p, clamp(Math.round(levelFor(this.w, fp)), 0, 24)); return this.sea ? Math.max(g, 0) : g; }
  /** First crossing along the ray, or -1. rate: pixel size per metre. */
  trace(o: V3, d: V3, tmin: number, tmax: number, fp0: number, rate: number, pace = 1.2): number {
    const R = this.w.R, rt = R + this.shell, b = dot(o, d), c = dot(o, o) - rt * rt, q = b * b - c; if (q <= 0) return -1;
    const s = Math.sqrt(q); let t = Math.max(tmin, -b - s); const end = Math.min(tmax, -b + s); if (t >= end) return -1; STATS.rays++;
    let last = t, lastC = 1, graze = -1;
    for (let i = 0; i < 1100 && t < end; i++) {
      STATS.steps++; const p = mad(o, d, t), r = len(p), fp = fp0 + rate * t, c2 = this.clear(p, r, r - R - this.h(p, fp), fp);
      // where the two clearances say the ground is, not half-way; the end that stays put counts half (Illinois rule). Three or four looks instead of nine
      if (c2 <= 0) { let a = last, e = t, A = lastC, E = c2, was = 0; for (let k = 0; k < 8 && e - a > 0.04 * fp; k++) { const m = a + (e - a) * clamp(A / (A - E), 0.05, 0.95), pm = mad(o, d, m), rm = len(pm), fm = fp0 + rate * m, v = this.clear(pm, rm, rm - R - this.h(pm, fm), fm); STATS.steps++; if (Math.abs(v) < 0.03 * fm) return m; if (v > 0) { a = m; A = v; if (was > 0) E *= 0.5; was = 1; } else { e = m; E = v; if (was < 0) A *= 0.5; was = -1; } } return e; }
      if (graze < 0 && c2 < 0.5 * fp && t > 50) graze = t;
      last = t; lastC = Math.max(c2, 1e-9); const fall = -dot(p, d) / r; t += Math.max(c2 * pace / Math.max(fall, 0.55), (i < 250 ? 0.5 : i < 500 ? 1 : 2.5) * fp);
    }
    // out of steps while skimming the ground, not out of the shell: this is ground, not sky (the old white specks on the horizon)
    return t < end && dot(mad(o, d, t), d) < 0 ? t : graze;      // passed within half a pixel of a crest: that is the crest
  }
  /** The same crossing by walking the ground's own ladder of maxima (Tevs, Ihrke and Seidel 2008, SEARCH): each block of 2^k texels knows its
   *  highest point, so a ray above it goes straight to the block's far side; one that dips below is asked about the four smaller blocks.
   *  One level of page for a step, the one whose texel fits the pixel there; the last texel is solved on the blended height. */
  quick(o: V3, d: V3, tmin: number, tmax: number, rate: number): number {
    const R = this.w.R, rt = R + this.shell, b = dot(o, d), c = dot(o, o) - rt * rt, q = b * b - c; if (q <= 0) return -1; const s = Math.sqrt(q); let t = Math.max(tmin, -b - s); const end = Math.min(tmax, -b + s); if (t >= end) return -1; STATS.rays++;
    const lad = this.surf, sea = this.sea ? 6 : -1e9; let k = 11, x = o[0] + d[0] * t, y = o[1] + d[1] * t, z = o[2] + d[2] * t, r = Math.sqrt(x * x + y * y + z * z);
    for (let i = 0; i < 700 && t < end; i++) {
      STATS.steps++; const fp = rate * t, L = Math.min(24, Math.max(0, Math.round(levelFor(this.w, fp)))), top = lad.block([x, y, z], r, d, L, k), H = r - R; let go = lad.span; const max = Math.max(top, sea);
      const fall = -(x * d[0] + y * d[1] + z * d[2]) / r; let t1 = t + go; const X = o[0] + d[0] * t1, Y = o[1] + d[1] * t1, Z = o[2] + d[2] * t1, r1 = Math.sqrt(X * X + Y * Y + Z * Z), low = Math.min(H, r1 - R) - (fall > 0 && r1 > r ? go * go / (2 * R) : 0);
      if (low > max || k === 0) {
        if (low <= max) {      // one texel left: is the ground itself crossed here?
          const at = (u: number) => { STATS.steps++; const p = mad(o, d, u), rr = len(p), f = rate * u; return this.clear(p, rr, rr - R - this.h(p, f), f); }; const e = at(t1 = t + go); if (e <= 0) { let a = Math.max(tmin, t - 0.5 * go), z2 = t1, A = at(a), E = e; if (A <= 0) return a; for (let n = 0; n < 4; n++) { const m = a + (z2 - a) * clamp(A / (A - E), 0.05, 0.95), v = at(m); if (Math.abs(v) < 0.03 * fp) return m; if (v > 0) { a = m; A = v; } else { z2 = m; E = v; } } return z2; }
          go = Math.max(go, 0.6 * e / Math.max(fall, 0.55)); }
t += go + 1e-3 * fp; x = o[0] + d[0] * t; y = o[1] + d[1] * t; z = o[2] + d[2] * t; r = Math.sqrt(x * x + y * y + z * z); k = Math.min(16, k + Math.max(1, Math.min(4, Math.round(Math.log2(Math.max(low - max, 1e-3) / (fp * (1 << Math.min(k, 20)) * Math.max(fall, 0.1)))))));
      } else k = Math.max(0, k - (k > 7 ? 2 : 1));
    }
    return -1;
  }
  /** Share of a light's disc seen from p. */
  seen(p: V3, l: Light, fp: number, stone = false): number {
    let left = 1; if (this.rocks) { left = this.rocks.cast(mad(p, unit(p), stone ? 0 : fp * 0.3), l.dir, stone ? fp * 2.5 : fp, 1e9, 0.001, l.radius); if (left <= 0) return 0; }
    const R = this.w.R, u = scale(p, 1 / len(p)), mu = dot(u, l.dir); if (mu < -0.25) return 0;
    let t = fp * 1.5, best = 1; const pace = this.care === 'cheap' ? 0.09 : 0.045, h0 = len(p) - R;
    for (let i = 0; i < 90; i++) {
      STATS.shadow++; const q = mad(p, l.dir, t), r = len(q); if (r > R + this.shell && dot(q, l.dir) > 0) break;
      const f = Math.max(fp, t * Math.max(l.radius * 0.5, 0.004)), c = this.clear(q, r, r - R - (i < 3 ? this.h(q, f) : this.far(q, f)), f) + (i < 4 ? fp * 0.15 : 0) + 0.7 * (f - fp);      // coarser reads differ a little from the ground they stand for: without the margin they shade it in bands
      best = Math.min(best, c / (t * l.radius * 2) + 0.5); if (best <= 0) return 0;
      t += Math.max(c * 0.8, fp, t * pace); if (t > 3 * R) break;
    }
    void h0; return smooth(0, 1, best) * left;
  }
  /** Share of the sky over the surface plane not blocked by land, cosine weighted. */
  open(p: V3, n: V3, fp: number, turn: number): number {
    const R = this.w.R, [a, b] = basis(n), ways = this.care === 'cheap' ? 4 : 5; let s = 0;
    for (let k = 0; k < ways; k++) {
      const x = (k + turn) * 6.2832 / ways, dir: V3 = add(scale(a, Math.cos(x)), scale(b, Math.sin(x))); let hi = 0;
      for (let t = 2.5 * fp, i = 0; i < 5; i++, t *= 4) { const q = mad(p, dir, t), r = len(q), c = this.far(q, Math.max(fp, t * 0.25)) - (r - R); if (c > 0) hi = Math.max(hi, c / Math.hypot(c, t)); }
      s += 1 - hi * hi;
    }
    return s / ways;
  }
  cloud(d: V3, fp: number): number {
    const w = this.w, T = w.zonal ? 0 : 0, s = w.seed + 500; void T; const lat = Math.asin(clamp(d[2], -1, 1)) * 57.3, tm = this.v.time * 1e-6;
    const sw: V3 = [d[0] + 0.035 * noise(d[0] * 5, d[1] * 5, d[2] * 5 + tm, s) + 0.006 * noise(d[0] * 17, d[1] * 17, d[2] * 17, s + 1), d[1] + 0.035 * noise(d[0] * 5 + 7, d[1] * 5, d[2] * 5 + tm, s + 2) + 0.006 * noise(d[0] * 17, d[1] * 17 + 5, d[2] * 17, s + 3), d[2]];
    let v = 0.75 * noise(sw[0] * 4, sw[1] * 4, sw[2] * 8, s + 4) + 0.55 * noise(sw[0] * 11, sw[1] * 11, sw[2] * 15, s + 5), l = 1 / 26, a = 0.42;
    for (let o = 0; o < 9; o++, l *= 0.47, a *= 0.76) { const k = shown(l * w.R, fp); if (k <= 0) break; v += k * a * noise(sw[0] / l, sw[1] / l, sw[2] / l, s + 10 + o); }
    const belt = 0.55 * Math.exp(-(((lat - 6) / 9) ** 2)) + 0.75 * Math.exp(-(((Math.abs(lat) - 55) / 17) ** 2)) - 0.75 * Math.exp(-(((Math.abs(lat) - 24) / 10) ** 2));
    const c = Math.max(0, v + belt - 0.16); return 1.1 * c + 5.5 * c ** 3;
  }
  /** Light leaving the ground at p toward -d. */
  shade(p: V3, d: V3, fp: number, out: Float64Array, rnd: Rand, stone: { n: V3; id: number } | null = null): void {
    STATS.hits++; const w = this.w, n = this.n, R = w.R, u = scale(p, 1 / len(p)), [t1, t2] = basis(u), e = fp * 0.8, hc = len(p) - R; void hc;
    this.h(p, fp); const wet = this.wet && !stone;
    out.fill(0); const v = scale(d, -1), mv = dot(u, v);
    if (wet) { this.shadeSea(p, u, d, fp, out, rnd); return; }
    const foot = stone ? scale(u, R + this.h(p, fp)) : p, h = (a: V3, k: number) => this.h(mad(foot, a, k), fp), gx = (h(t1, e) - h(t1, -e)) / (2 * e), gy = (h(t2, e) - h(t2, -e)) / (2 * e); let nn = stone ? stone.n : this.face(p, u, unit([u[0] - gx * t1[0] - gy * t2[0], u[1] - gx * t1[1] - gy * t2[1], u[2] - gx * t1[2] - gy * t2[2]]), fp);
    const ws = stone ? 0 : this.wall(p, fp), wl = ws > 0 ? Math.min(1, lean(ws) / 0.9) : 0; if (wl > 0) nn = carve(this.rock, p, nn, len(p), R, fp, wl);
    const ch = CH; this.surf.channels(p, fp, ch); const alt = len(p) - R, tan = Math.hypot(gx, gy);
    const alb = ALB, k = this.ground(p, u, alt, tan, ch, fp, alb); if (stone) this.stoneColour(p, stone.n, u, stone.id, alb, k); else if (wl > 0) { const t = clamp(1 + wl * (0.3 * face.tone + 0.16 * face.pale) - wl * (0.55 * face.crack + 0.45 * face.run), 0.25, 1.6); for (let i = 0; i < this.n; i++) alb[i]! *= t; } let var_ = Math.min(ch[C.slope]! + k.rough, 0.5);
    const [b1, b2] = basis(nn), vis = stone ? 0.5 + 0.5 * dot(nn, u) : this.open(p, nn, fp, rnd.u()) * (this.rocks ? this.rocks.shade(p) : 1); void mv;
    let bounce = 0;
    for (const l of this.lights) {
      const mu = dot(u, l.dir); if (mu < -0.2) continue;
      const sh = dot(nn, l.dir) > -0.35 ? this.seen(mad(p, stone ? nn : u, fp * (stone ? 1 : 0.05)), l, fp, !!stone) : 0;
      if (this.air) this.air.sun(R + Math.max(alt, 0), mu, TS, l.radius); else TS.fill(1, 0, n);
      const cl = this.v.clouds ? this.cloudShade(p, l.dir, fp) : 1;
      if (sh > 0) {
        const g = Math.acos(clamp(dot(l.dir, v), -1, 1));
        if (k.soil) for (let i = 0; i < n; i++) out[i]! += l.E[i]! * TS[i]! * sh * cl * rough(nn, b1, b2, l.dir, v, var_, (a, b) => hapke(hapkeWFast(alb[i]!), a, b, g, k.surge, k.width)) / Math.PI;
        else { const f = rough(nn, b1, b2, l.dir, v, var_, a => a); for (let i = 0; i < n; i++) out[i]! += l.E[i]! * TS[i]! * sh * cl * alb[i]! * f / Math.PI; }
        bounce += 0;
      }
      if (this.air) { this.air.skyE(mu, SK); const dim = this.v.clouds ? 0.4 + 0.6 * cl : 1; for (let i = 0; i < n; i++) out[i]! += alb[i]! * l.E[i]! * (SK[i]! * dim * vis + (1 - vis) * alb[i]! * (Math.max(mu, 0) * TS[i]! * cl * 0.6 + SK[i]! * 0.5)) / Math.PI; }
      else for (let i = 0; i < n; i++) out[i]! += alb[i]! * l.E[i]! * (1 - vis) * alb[i]! * Math.max(mu, 0) * 0.6 / Math.PI;
    }
    void bounce; var_ = 0;
    // starlight and airglow, so that night ground is not black (3e-10 of sunlight on level ground; OURS)
    if (this.v.stars) for (let i = 0; i < n; i++) out[i]! += alb[i]! * this.lights[0]!.E[i]! * 3e-10 * vis / Math.PI;
    if (this.hot) this.glow(p, u, ch, k, out);
  }
  /** Normal with detail a height map cannot hold, such as on walls; plain worlds keep the one from the height. */
  face(_p: V3, _u: V3, n: V3, _fp: number): V3 { return n; }
  cloudShade(p: V3, l: V3, fp: number): number {
    const R = this.w.R + 4000, b = dot(p, l), c = dot(p, p) - R * R, q = b * b - c; if (q <= 0) return 1; const t = -b + Math.sqrt(q); if (t < 0) return 1;
    const tau = this.cloud(unit(mad(p, l, t)), Math.max(fp, 300)); return Math.exp(-tau * 0.9) + (1 - Math.exp(-tau * 0.9)) * 0.35 * 2 / (2 + tau * 0.15);
  }
  temperature(u: V3, ch: Float64Array): number {
    const w = this.w;
    if (this.day) { const lat = Math.asin(clamp(u[2], -1, 1)), s = this.v.sun, h = Math.atan2(u[1], u[0]) - Math.atan2(s[1], s[0]); return lookup(this.day, lat, h); }
    if (w.kind === 'lava') return ch[C.a]!;
    if (w.kind === 'earth' || w.kind === 'ocean') return ch[C.a]!;
    const mu = Math.max(dot(u, this.v.sun), 0); return ((0.75 * w.star.flux * mu) / SIGMA + 165 ** 4) ** 0.25;
  }
  glow(p: V3, u: V3, ch: Float64Array, k: Ground, out: Float64Array): void {
    void p; const T0 = this.temperature(u, ch), n = this.n; void k;
    if (this.w.kind === 'lava' && ch[C.c]! < 5.9) { const f = sat(ch[C.b]!), Tc = crustT(10 ** ch[C.c]!, T0), Th = crustT(10 ** -3.3, T0); for (let i = 0; i < n; i++) out[i]! += 0.93 * (f * planck(this.um[i]!, Th) + (1 - f) * planck(this.um[i]!, Tc)); }
    else for (let i = 0; i < n; i++) out[i]! += 0.95 * planck(this.um[i]!, T0);
  }
  /** Stone over the colour of the ground: bare on steep faces, dusted on top, each a little different. */
  stoneColour(p: V3, n: V3, u: V3, id: number, alb: Float64Array, k: Ground): void {
    const m = this.mats, w = this.w.kind, up = dot(n, u), v = 0.8 + 0.4 * ((id >>> 3) & 255) / 255, q = (id >>> 13) & 255, base = w === 'mars' ? m.marsRock! : w === 'earth' ? (q < 90 ? m.shale! : q < 170 ? m.granite! : m.basalt!) : w === 'ice' ? m.oldIce! : w === 'lava' ? m.lavaRock! : null, grain = noise(p[0] * 9, p[1] * 9, p[2] * 9, id) * 0.5 + noise(p[0] * 40, p[1] * 40, p[2] * 40, id) * 0.4;
    const dust = w === 'mars' ? 0.15 + (0.3 + 0.4 * ((id >>> 9) & 255) / 255) * smooth(0.6, 0.95, up + 0.2 * grain) : w === 'earth' ? 0.12 * smooth(0.7, 1, up) : 0.25;
    if (base) for (let i = 0; i < this.n; i++) alb[i] = mix(base[i]! * v * (1 + 0.1 * grain), alb[i]!, dust); else for (let i = 0; i < this.n; i++) alb[i]! *= 1.25 * v; k.rough = 0.05; if (w === 'earth') k.soil = false;
  }
  /** Reflectance of the ground at this place, and how rough and soil-like it is. */
  ground(p: V3, u: V3, alt: number, tan: number, ch: Float64Array, fp: number, alb: Float64Array): Ground {
    const w = this.w, m = this.mats, n = this.n, k = GROUND, s = w.seed + 800; k.soil = false; k.rough = 0.02; k.surge = 1.6; k.width = 0.06;
    let mot = 0; { let l = 1.44e6, a = 0.55; for (let o = 0; o < 14; o++, l /= 3.1, a *= 0.92) { const q = shown(l, fp); if (q <= 0) break; mot += q * a * noise(p[0] / l, p[1] / l, p[2] / l, s + o); } }
    const put = (x: Float64Array, q: number) => { for (let i = 0; i < n; i++) alb[i] = alb[i]! + (x[i]! - alb[i]!) * q; }, set = (x: Float64Array) => { for (let i = 0; i < n; i++) alb[i] = x[i]!; }, mul = (q: number) => { for (let i = 0; i < n; i++) alb[i]! *= q; };
    switch (w.kind) {
      case 'earth': {
        const T = ch[C.a]! - 273.15 - 0.0065 * Math.max(alt, 0) + 0.8 * mot, damp = sat(ch[C.damp]!), r = ch[C.b]! * (1 + 0.05 * mot) * (0.72 + 0.9 * damp), steep = smooth(0.62, 1.0, tan + 0.09 * mot), soft = 1 - steep;
        const tint = sat(ch[C.tint]!), crys = sat(ch[C.crystal]!);
        set(m.limestone!); put(m.redRock!, smooth(0.25, 0.8, tint)); put(m.shale!, 0.75 * smooth(0.35, 0.55, tint) * smooth(0.72, 0.58, tint)); put(m.granite!, crys); put(m.basalt!, smooth(1.1, 1.7, ch[C.tint]!)); put(m.basalt!, crys * sat(0.3 + 0.35 * noise(p[0] / 8e4, p[1] / 8e4, p[2] / 8e4, s + 20))); mul(0.85 + 0.1 * mot); put(m.soil!, 0.12 + 0.4 * soft * smooth(0.5, 0.15, tan));
        const clump = noise(p[0] / 420, p[1] / 420, p[2] / 420, s + 43) * shown(420, fp) + 0.6 * noise(p[0] / 95, p[1] / 95, p[2] / 95, s + 44) * shown(95, fp), dry = smooth(0.5, 0.15, r), grow = smooth(-3, 5, T);
        const bare = smooth(0.12, 0.42, tan + 0.06 * mot); put(m.sand!, soft * dry * (0.5 - 0.42 * bare)); put(m.dryGrass!, soft * grow * smooth(0.12, 0.3, r) * 0.85); put(m.grass!, soft * grow * smooth(0.26, 0.55, r + 0.04 * mot) * 0.9);
        const wood = soft * smooth(1, 7, T) * smooth(0.48, 0.85, r + 0.05 * mot + 0.1 * clump) * smooth(3, 25, alt); put(m.forest!, wood * 0.93); k.rough = 0.02 + 0.22 * wood;
        put(m.sand!, Math.max(sat(ch[C.d]!) * dry, 0.9 * smooth(3.4, 1.2, alt + 0.5 * mot) * smooth(0.09, 0.03, tan) * smooth(-0.1, 0.7, noise(p[0] / 7000, p[1] / 7000, p[2] / 7000, s + 41) + 0.4 * noise(p[0] / 1500, p[1] / 1500, p[2] / 1500, s + 42)) * Math.min(1, 60 / fp))); const stone = sat(ch[C.e]!); put(m.granite!, stone * 0.9);
        if (fp < 9) { let v = 0; for (const [l, a, e] of [[11, 0.16, 0], [2.6, 0.17, 63], [0.42, 0.17, 61], [0.13, 0.14, 62], [0.04, 0.12, 64]] as const) { const q = shown(l, fp); if (q > 0) v += q * a * noise(p[0] / l, p[1] / l, p[2] / l, s + e); } v *= grow * smooth(0.1, 0.3, r) * (1 - sat(ch[C.d]!)); mul(Math.max(0.35, 1 + v)); put(m.dryGrass!, soft * grow * smooth(0.05, 0.4, v) * 0.3); put(m.soil!, soft * smooth(0.12, 0.42, -v) * 0.5); }      // tufts, dead leaves, bare patches
        const riv = sat(ch[C.c]!); if (riv > 0) { for (let i = 0; i < n; i++) alb[i] = mix(alb[i]!, 0.03 + 0.6 * this.water[2]![i]!, riv); k.rough *= 1 - riv; }
        const bar = sat(ch[C.fresh]!) * (1 - sat(ch[C.c]!)); put(m.gravel!, bar * 0.85); const ice = sat(ch[C.ice]!); if (ice > 0) { put(m.oldSnow!, ice * 0.9); put(m.blueIce!, ice * smooth(-3, 1, T) * 0.35); put(m.shale!, ice * 0.55 * smooth(0.2, 1.4, noise(p[0] / 160, p[1] / 160, p[2] / 160, s + 40) + 0.6 * smooth(-4, 2, T)) * smooth(-6, -1, T)); } const snow = smooth(-3.5, -8.5, T + 2.5 * tan) * smooth(1.05, 0.6, tan) * smooth(0.02, 0.12, r + 0.1); put(m.snow!, snow * 0.97); k.rough = mix(k.rough, 0.015, snow); void ice; break;
      }
      case 'mars': {
        const dust = sat(0.72 + this.albedoMap(u, fp) + 0.05 * mot - 0.85 * smooth(0.5, 1.1, tan + 0.05 * mot));
        set(m.marsRock!); put(m.marsDust!, dust); put(m.marsSand!, sat(ch[C.d]!) * smooth(0.95, 0.55, dust)); put(m.marsRock!, sat(ch[C.c]!) * (0.45 + 0.45 * smooth(0.25, 0.9, tan))); { const b = sat(ch[C.tint]!); const patch = shown(11, fp) * 0.5 * noise(p[0] / 11, p[1] / 11, p[2] / 11, s + 53) + shown(2.3, fp) * 0.35 * noise(p[0] / 2.3, p[1] / 2.3, p[2] / 2.3, s + 54); put(m.marsSand!, 0.55 * sat(ch[C.damp]! + 0.3 * patch * (1 - b)) * (1 - b)); put(m.shale!, 0.55 * b); put(m.redRock!, 0.3 * b); mul(1 + 0.07 * patch); } const f = sat(ch[C.b]!); mul(1.12 - 0.18 * f);
        const cap = sat(ch[C.a]! * 1.3 - 0.4 * smooth(0.12, 0.3, tan)); put(m.co2Ice!, cap); k.soil = true; k.surge = 0.9; k.width = 0.07; k.rough = 0.05; break;
      }
      case 'moon': case 'rock': {
        set(m.highland!); put(m.mare!, sat(ch[C.a]!)); mul((w.kind === 'rock' ? 0.36 : 0.5) * (1 + 0.06 * mot + 0.09 * noise(u[0] * 5, u[1] * 5, u[2] * 5, s + 30))); put(m.fresh!, 0.6 * sat(ch[C.b]! * 0.65 + 0.3 * smooth(0.5, 0.75, tan) + 0.2 * sat(ch[C.c]!))); k.soil = true; k.rough = 0.06; break;
      }
      case 'ice': {
        set(m.oldIce!); mul(0.9 + 0.05 * mot); put(m.stain!, sat(ch[C.a]! * 0.95)); put(m.blueIce!, 0.25 * smooth(0.3, 0.7, tan)); const f = sat(ch[C.b]!); void f; k.soil = true; k.surge = 0.5; k.width = 0.02; k.rough = 0.03; break;
      }
      // rust on what has lain broken longest, a silvery skin on fresh ropes
      case 'lava': set(m.lavaRock!); { const old = sat(ch[C.stone]! * 1.3), glass = sat(1 - 2.2 * ch[C.stone]!) * sat(0.55 + 0.5 * shown(3, fp) * noise(p[0] / 3, p[1] / 3, p[2] / 3, s + 55) + 0.4 * shown(17, fp) * noise(p[0] / 17, p[1] / 17, p[2] / 17, s + 56)); const spot = 0.5 * shown(6, fp) * noise(p[0] / 6, p[1] / 6, p[2] / 6, s + 57) + 0.6 * noise(p[0] / 41, p[1] / 41, p[2] / 41, s + 58); put(m.redRock!, 0.015 + 0.06 * sat(0.35 + 0.5 * old + 0.7 * spot) * (0.4 + 0.6 * old)); put(m.gravel!, 0.09 * glass); } put(m.ash!, sat(ch[C.d]!) * smooth(0.5, 0.2, tan) * (1 - sat(ch[C.c]! < 4 ? 1 : 0)) * 0.55 * (1 - sat(ch[C.b]! * 20))); mul((1 + 0.12 * mot) * (1 + 0.55 * ch[C.tint]!) * (1 - 0.45 * sat(ch[C.damp]!))); k.rough = 0.08; break;
      case 'ocean': set(m.seaIce!); break;
    }
    for (let i = 0; i < n; i++) alb[i] = clamp(alb[i]!, 0.005, 0.985);
    return k;
  }
  /** Dark plains and bright dust, streaked along the wind (east-west). */
  albedoMap(u: V3, fp: number): number {
    const s = this.w.seed + 821, x = u[0] + 0.12 * noise(u[0] * 4, u[1] * 4, u[2] * 9, s + 1), y = u[1] + 0.12 * noise(u[0] * 4, u[1] * 4 + 5, u[2] * 9, s + 2), z = u[2] + 0.03 * noise(u[0] * 6, u[1] * 6, u[2] * 6, s + 3);
    let v = 0.34 * noise(x * 1.4, y * 1.4, z * 2.6, s + 4), a = 0.085, f = 5; for (let o = 0; o < 6; o++, f *= 2.6, a *= 0.62) { const q = shown(this.w.R / f, fp); if (q <= 0) break; v += q * a * noise(x * f, y * f, z * f * 2, s + 5 + o); }
    return smooth(-0.6, 0.3, v) * 0.62 - 0.42;
  }
  shadeSea(p: V3, u: V3, d: V3, fp: number, out: Float64Array, rnd: Rand): void {
    const sea = this.sea!, n = this.n, w = this.w, q = sub(p, this.anchor), far = fp > 60, v = scale(d, -1), mv = Math.max(dot(u, v), 0.01);
    let ax = this.ax, ay = this.ay; if (len(q) > 2e4) { ax = unit(cross([0.12, 0.2, 1], u)); ay = cross(u, ax); }
    const x = dot(q, this.ax), y = dot(q, this.ay);
    if (far) { S.at.sx = S.at.sy = 0; S.at.left = sea.mss; S.at.crest = 0; } else S.surface(this.waves, sea, x, y, this.v.time, fp);
    const depth = w.kind === 'ocean' ? 1e4 : -this.surf.read(p, Math.min(20, Math.max(0, Math.floor(Math.log2(2 * w.R / (64 * Math.max(fp, 2)))))));
    const calm = smooth(0.2, 8, depth), sx = S.at.sx * calm, sy = S.at.sy * calm, left = S.at.left * mix(0.25, 1, calm), drawn = 1 - S.at.left / sea.mss, vx = left * 0.62, vy = left * 0.38;
    const ch = CH; if (w.kind === 'ocean') { this.surf.channels(p, Math.max(fp, 2000), ch); } else this.surf.channels(p, fp, ch);
    const T = ch[C.a]! - 273.15, lit = this.v.clouds;
    // sea ice: floes of three sizes, leads between; share of the area falls smoothly through the melting range
    const cover = smooth(-3, -13, T + 1.2 * noise(p[0] / 9e4, p[1] / 9e4, p[2] / 9e4, 91)) * 0.97; let ice = cover;
    if (cover > 0.005 && cover < 0.999 || cover > 0.5 && fp < 2000) { ice = 0; let left2 = 1; for (const [s, k] of [[7000, 0.5], [900, 0.3], [120, 0.2]] as const) { const c = shown(s * 0.4, fp); if (c > 0) { cells(p[0] / s + 0.2 * noise(p[0] / s * 2, p[1] / s * 2, p[2] / s * 2, 93), p[1] / s, p[2] / s, 94); const gap = 0.32 * (1 - cover) + 0.004, on = smooth(gap - 0.02 - fp / s, gap + 0.02 + fp / s, cell.edge) * ((cell.id & 255) / 255 < cover ** 0.5 * 1.04 ? 1 : 0); ice = Math.max(ice, k > 0.4 ? 0 : 0); left2 *= 1 - c * (1 - on); } } const whole = cover; ice = mix(whole, sat(left2) , shown(3000, fp)); }
    const f = S.foam(S.foamShare(w.wind) * calm + 0.16 * smooth(1.8, 0.2, depth) * Math.min(1, 25 / fp) * (w.kind === 'earth' ? 1 : 0), x, y, fp, drawn) * (1 - ice);
    const pig = w.kind === 'ocean' ? 0.35 : 0.9, W0 = this.water[0]!, W1 = this.water[1]!, shallow = w.kind !== 'ocean' && depth < 60, nm = unit([u[0] - sx * ax[0] - sy * ay[0], u[1] - sx * ax[1] - sy * ay[1], u[2] - sx * ax[2] - sy * ay[2]]);
    const sandy = 0.75 * smooth(0.2, 1.1, noise(p[0] / 9000, p[1] / 9000, p[2] / 9000, 96)), silt = 1 + 1.6 * smooth(-0.2, 1, noise(p[0] / 2.1e4, p[1] / 2.1e4, p[2] / 2.1e4, 97)); const mix1 = sat(pig + 0.25 * noise(p[0] / 3e5, p[1] / 3e5, p[2] / 3e5, 95)), a1 = Math.sqrt(vx), a2 = Math.sqrt(vy);
    for (const l of this.lights) {
      const mu = dot(u, l.dir); if (mu < -0.2) continue; const sh = w.kind === 'earth' && depth < 4000 ? this.seen(mad(p, u, 0.3 * fp), l, fp) : mu > 0 ? 1 : 0, cl = lit ? this.cloudShade(p, l.dir, fp) : 1;
      if (this.air) { this.air.sun(w.R + 1, mu, TS, l.radius); this.air.skyE(mu, SK); } else { TS.fill(1, 0, n); SK.fill(0); }
      const Fd = S.fresnel(mu, 1.34);
      for (let i = 0; i < n; i++) {
        const down = Math.max(mu, 0) * TS[i]! * sh * cl * (1 - Fd) + SK[i]! * 0.94 * (lit ? 0.4 + 0.6 * cl : 1);
        const col = shallow ? S.waterColour(this.um[i]!, 1.3 * silt, depth, mix(this.mats.soil![i]! * 0.55, this.mats.sand![i]! * 0.7, sandy)) : mix(W0[i]!, W1[i]!, mix1), iceA = this.mats.snow![i]! * 0.8 + 0.15 * this.mats.seaIce![i]!, level = Math.max(mu, 0) * TS[i]! * sh * cl + SK[i]!;
        out[i]! += l.E[i]! / Math.PI * ((1 - ice) * ((1 - f) * down * col * (1 - S.fresnel(mv, 1.34)) + f * this.mats.foam![i]! * level) + ice * iceA * level);
      }
      // mirrored star
      if (sh > 0 && mu > 0) { const hv = unit(add(l.dir, v)), hz = dot(hv, u); if (hz > 0.05) { const zx = -dot(hv, ax) / hz - sx, zy = -dot(hv, ay) / hz - sy, wid = (l.radius / 2) ** 2, G = S.glint(zx, zy, vx + wid, vy + wid, dot(hv, v), mv, 1.34), sm = 1 / (1 + S_lambda(mu, left) + S_lambda(mv, left)); for (let i = 0; i < n; i++) out[i]! += (1 - ice) * (1 - f) * l.E[i]! * TS[i]! * sh * cl * G * sm; } }
      // mirrored sky, averaged over the slopes left out
      if (this.air) {
        const sd = unit(sub(l.dir, scale(u, mu))); let ws = 0; ACC.fill(0);
        for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const X = sx + a * 1.732 * a1, Y = sy + b * 1.732 * a2, m = unit([u[0] - X * ax[0] - Y * ay[0], u[1] - X * ax[1] - Y * ay[1], u[2] - X * ax[2] - Y * ay[2]]), c = dot(m, v); if (c <= 0) continue; const wt = (a ? 1 / 6 : 2 / 3) * (b ? 1 / 6 : 2 / 3) * c * Math.hypot(1, X, Y), rf = sub(scale(m, 2 * c), v), rz = Math.max(dot(rf, u), 0.015), hh = unit(sub(rf, scale(u, dot(rf, u)))); this.air.sky(mu, rz, dot(hh, sd), SL); const F = S.fresnel(c, 1.34); ws += wt; for (let i = 0; i < n; i++) ACC[i]! += wt * F * SL[i]!; }
        const cs = lit ? 0.4 + 0.6 * cl : 1; if (ws > 0) for (let i = 0; i < n; i++) out[i]! += (1 - ice) * (1 - f) * l.E[i]! * ACC[i]! / ws * cs;
      }
    }
    void nm; void rnd; if (this.hot) for (let i = 0; i < n; i++) out[i]! += 0.98 * planck(this.um[i]!, Math.max(ch[C.a]!, 265));
  }
  /** Radiance along a camera ray at each wavelength. */
  ray(o: V3, d: V3, alpha: number, out: Float64Array, rnd: Rand): number {
    const n = this.n, w = this.w; let t = this.trace(o, d, 0.05, 1e12, 0, alpha * (this.v.detail ?? 1)), stone: { n: V3; id: number } | null = null; if (this.rocks) { const q = this.rocks.cast(o, d, 0.05, t > 0 ? t : 1e9, alpha); if (q > 0) { t = q; stone = { n: this.rocks.hit.n, id: this.rocks.hit.s!.id }; } } PIXEL.fp = alpha * t; const L = LS; L.fill(0);
    if (t > 0) this.shade(mad(o, d, t), d, Math.max(alpha * t * (this.v.detail ?? 1), stone ? 0.0015 : 0.004), L, rnd, stone); else this.behind(d, alpha, L);
    const end = t > 0 ? t : 1e12, sun = this.lights[0]!, E = sun.E; let tc = -1, tau = 0;
    if (this.v.clouds) { const R = w.R + 4500, b = dot(o, d), c = dot(o, o) - R * R, q = b * b - c; if (q > 0) { const s = Math.sqrt(q), a = c > 0 ? -b - s : -b + s; if (a > 0 && a < end) { tc = a; tau = this.cloud(unit(mad(o, d, a)), alpha * a); } } }
    if (!this.air) { for (let i = 0; i < n; i++) out[i] = L[i]!; return t; }
    const hazeOver = (t0: number, t1: number) => { AC.fill(0); TC.fill(1); let first = true; for (const l of this.lights) { this.air!.segment(o, d, t0, t1, l.dir, HZ, HT, 24); for (let i = 0; i < n; i++) { AC[i]! += HZ[i]! * l.E[i]!; if (first) TC[i] = HT[i]!; } first = false; } for (let i = 0; i < n; i++) L[i] = AC[i]! + TC[i]! * L[i]!; };
    if (tc > 0 && tau > 0.01) {
      hazeOver(tc, end); const p = mad(o, d, tc), u = unit(p), mu = dot(u, sun.dir), below = len(o) < w.R + 4500, g = tau * 0.15; let refl = g / (1.6 + g); const cov = 1 - Math.exp(-tau * 1.2 / Math.max(Math.abs(dot(u, d)), 0.25));
      const slope = tau - this.cloud(unit(mad(p, sun.dir, 9000 + 2 * alpha * tc)), Math.max(alpha * tc, 1500)); refl *= clamp(1 + 0.018 * slope, 0.8, 1.12); if (below) refl = Math.max(0.12, 1 - refl) * 0.55;
      this.air.sun(w.R + 6000, mu, TS, sun.radius); this.air.skyE(mu, SK); for (let i = 0; i < n; i++) L[i] = L[i]! * (1 - cov) + cov * E[i]! / Math.PI * (Math.max(mu, 0) * TS[i]! * refl * 1.6 + SK[i]! * 0.6); hazeOver(0, tc);
    } else hazeOver(0, end);
    for (let i = 0; i < n; i++) out[i] = L[i]!; return t;
  }
  behind(d: V3, alpha: number, L: Float64Array): void {
    const s = this.lights[0]!; const c = dot(d, s.dir), a = Math.acos(clamp(c, -1, 1));
    if (a < s.radius * 1.02 && !this.v.heatOnly) { const m = Math.sqrt(Math.max(0, 1 - (a / s.radius) ** 2)); for (let i = 0; i < this.n; i++) L[i]! += planck(this.um[i]!, this.w.star.T) * (0.4 + 0.6 * m) * smooth(s.radius + alpha, s.radius - alpha, a); }
    if (this.v.stars) {   // a plain random star field: background, not one of this job's results
      const g = 1 / 0.012, x = Math.floor(d[0] * g), y = Math.floor(d[1] * g), z = Math.floor(d[2] * g), r = new Rand((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)); const p = unit([(x + r.u()) / g, (y + r.u()) / g, (z + r.u()) / g]), m = (r.u() + 1e-3) ** -1.1 * 6e-14, q = len(sub(p, d)) / (1.2 * alpha), T = 3500 + 9000 * r.u() ** 2, f = Math.exp(-q * q) / (Math.PI * 1.44 * alpha * alpha), b = planck(0.55, T);
      const E = s.E; if (q < 4) for (let i = 0; i < this.n; i++) L[i]! += f * m * E[4 % this.n]! * planck(this.um[i]!, T) / b;
    }
    for (let k = 1; k < this.lights.length; k++) { const l = this.lights[k]!; if (Math.acos(clamp(dot(d, l.dir), -1, 1)) < l.radius) { const [a1, b1] = basis(l.dir), x = dot(d, a1) / l.radius, y = dot(d, b1) / l.radius, z = Math.sqrt(Math.max(0, 1 - x * x - y * y)), nn = add(add(scale(a1, x), scale(b1, y)), scale(l.dir, -z)), m = Math.max(0, dot(nn, s.dir)); for (let i = 0; i < this.n; i++) L[i] = l.E[i]! / (Math.PI * l.radius ** 2) * m * 1.6; } }
  }
}
interface Ground { rough: number; soil: boolean; surge: number; width: number }
const GROUND: Ground = { rough: 0, soil: false, surge: 0, width: 0 }, B = () => new Float64Array(32), CH = new Float64Array(CHANNELS), WC = new Float64Array(CHANNELS), ALB = B(), TS = B(), SK = B(), SL = B(), ACC = B(), LS = B(), AC = B(), TC = B(), HZ = B(), HT = B();
import { lambda as S_lam } from './materials.ts';
const S_lambda = (mu: number, v: number) => S_lam(mu, Math.sqrt(v));
void crustT;

/** Render columns x0..x1 of a view into linear light, one row of n values per pixel. */
export function strip(sc: Scene, x0: number, x1: number, out: Float32Array, depth?: Float32Array): void {
  const v = sc.v, W = v.width, H = v.height, n = sc.n, f = unit(v.fwd), r = unit(cross(f, v.up)), up = cross(r, f), k = Math.tan(v.fov / 2) / (H / 2), alpha = k * Math.max(0.6, 1 / Math.sqrt(1)), g = Math.max(1, Math.round(Math.sqrt(v.spp))), one = new Float64Array(32);
  const cast = (x: number, y: number, s: number, m: number, rnd: Rand) => { const a = (x + (s % m + 0.3 + 0.4 * rnd.u()) / m - W / 2) * k, b = (H / 2 - y - ((s / m | 0) + 0.3 + 0.4 * rnd.u()) / m) * k, d = unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]]); return sc.ray(v.eye, d, alpha, one, rnd); };
  if (g > 1 && v.spp < 100) {                                              // one ray a pixel, then g x g where the picture changes
    const w = x1 - x0, Y = new Float32Array(w * H);
    for (let x = x0; x < x1; x++) for (let y = 0; y < H; y++) { const o = ((x - x0) * H + y) * n, t = cast(x, y, 0, 1, new Rand((x * 7919) ^ (y * 104729) ^ v.seed)); let z = 0; for (let i = 0; i < n; i++) { out[o + i] = one[i]!; z += one[i]!; } Y[(x - x0) * H + y] = z; if (depth) depth[(x - x0) * H + y] = t; }
    for (let x = 0; x < w; x++) for (let y = 0; y < H; y++) {
      const q = Y[x * H + y]!; let hi = q, lo = q; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const X = x + a, Z = y + b; if (X < 0 || Z < 0 || X >= w || Z >= H) continue; const z = Y[X * H + Z]!; hi = Math.max(hi, z); lo = Math.min(lo, z); }
      if (hi - lo < 0.16 * (hi + lo) / 2 || hi <= 0) continue; const rnd = new Rand(((x + x0) * 6101) ^ (y * 88969) ^ v.seed), o = (x * H + y) * n; for (let i = 0; i < n; i++) out[o + i]! /= g * g + 1; for (let s = 0; s < g * g; s++) { cast(x + x0, y, s, g, rnd); for (let i = 0; i < n; i++) out[o + i]! += one[i]! / (g * g + 1); }
    }
    return;
  }
  for (let x = x0; x < x1; x++) for (let y = 0; y < H; y++) {
    const rnd = new Rand((x * 7919) ^ (y * 104729) ^ v.seed), o = ((x - x0) * H + y) * n;
    for (let s = 0; s < g * g; s++) { const a = (x + (s % g + 0.3 + 0.4 * rnd.u()) / g - W / 2) * k, b = (H / 2 - y - ((s / g | 0) + 0.3 + 0.4 * rnd.u()) / g) * k, d = unit([f[0] + a * r[0] + b * up[0], f[1] + a * r[1] + b * up[1], f[2] + a * r[2] + b * up[2]]), t = sc.ray(v.eye, d, alpha, one, rnd); for (let i = 0; i < n; i++) out[o + i]! += one[i]! / (g * g); if (depth && !s) depth[(x - x0) * H + y] = t; }
  }
}
