// The height function: large-scale maps plus every finer layer, for one page (or one point) at a time.
// `open` collects the craters, cracks, rivers and rocks that can touch a patch; `at` evaluates a point of it.
import { type V3, NOISE_G2, Rand, cell, cells, clamp, cross, dot, fbm, hash4, len, lost, mad, mix, ng, noise, sat, scale, shown, smooth, sub, unit } from './core.ts';
import { type Crater, type Ground, basins, exposure, gather, lostCraterSlope, secondaries, stamp } from './craters.ts';
import { Rivers, toSegment, type Node } from './network.ts';
import { type Ground as MapGround, ground } from '../planet-land/sample.ts';
import { Land } from '../planet-land/land.ts';
import { Store } from '../planet-land/store.ts';
import { earthSource } from '../planet-land/sources.ts';
import { windEast } from './climate.ts';
import { gullies, lostSlope } from '../planet-land/detail.ts';
import { lattice } from '../planet-land/rocks.ts';
import { bedAt, column, fold } from '../planet-land/beds.ts';
import { F, FIELDS, type World, macro, prepare, relief } from './worlds.ts';

/** Channels of a page texel beside the height. */
export const C = { slope: 0, a: 1, b: 2, c: 3, d: 4, e: 5, tint: 6, crystal: 7, ice: 8, fresh: 9, stone: 10, damp: 11 } as const;
export const CHANNELS = 12;
/** slope: variance of the slopes left out. Then by world:
 *  earth, ocean: a sea-level temperature, b rain, c river water, d sand, e rock or canopy (0..1, 2 = tree)
 *  mars, moon, rock: a flood or ice cap, b fresh ejecta, c rock, d sand, e exposure of the ground
 *  ice: a stain, b chaos, c smooth band, d frost, e -
 *  lava: a base temperature, b molten share, c age of the crust in hours (log10), d ash, e - */
export interface Out { h: number; c: Float64Array }

interface Arc { c: V3; pole: V3; e: V3; half: number; w: number; H: number; age: number; tint: number }
interface Bump { p: V3; r: number; h: number; id: number }
const rivers = new Map<World, Rivers>();
const big = new Map<World, Crater[]>();
const riverOf = (w: World) => {
  let r = rivers.get(w);
  if (!r) { const o = new Float64Array(FIELDS); r = new Rivers(w.R, w.seed + 5, w.kind === 'earth' ? 243e3 : 162e3, d => { macro(w, d, o); return o[0]!; }); rivers.set(w, r); }
  return r;
};
const lands = new Map<World, Land>();
/** The planet's land maps, made on first use and kept on disk. */
export const landOf = (w: World): Land => {
  let l = lands.get(w); if (!l) { l = new Land(earthSource(w), 384, () => {}, new Store(new URL('../planet-land/.cache', import.meta.url).pathname, w.name.toLowerCase().replace(/\W+/g, '-'))); lands.set(w, l); } return l;
};
const MG: MapGround = { h: 0, A: 0, water: 0, arm: 0, ice: 0, fresh: 0, Aw: 0, broad: 0, dx: 1, slope: 0, g: [0, 0, 0] };
const LEVELS = 6;
const RELIEF = [1500, 1300, 850, 520, 300, 170];                       // m of valley depth per level on full mountains at 1 g (ours)

/** Ridged octaves whose finer parts fade on steep ground: sharp crests, smooth valley floors. */
function ridges(p: V3, l0: number, a0: number, H: number, texel: number, seed: number, lmin: number): number {
  let s = 0, a = a0, l = l0, gx = 0, gy = 0, gz = 0;
  const q = 2 ** -H;
  for (let o = 0; o < 24 && l >= lmin; o++, l *= 0.49, a *= q) {
    const w = shown(l, texel), damp = 1 / (1 + 1.6 * (gx * gx + gy * gy + gz * gz));
    if (w > 0) {
      const f = 1 / l, n = noise(p[0] * f + o * 0.7, p[1] * f + o * 0.3, p[2] * f, seed + o * 57), r = Math.sqrt(n * n + 0.01), sg = -n / r * a / l;
      s += w * damp * a * (0.8 - r);
      gx += sg * ng[0]; gy += sg * ng[1]; gz += sg * ng[2];
    }
    if (w < 1) lost.v += (1 - w * w) * NOISE_G2 * (a / l) ** 2 * 0.45;
    if (w === 0 && l < texel / 8) break;
  }
  return s;
}

const bitten = (n: number) => -Math.max(0, Math.abs(n) - 1.1);
/** Double ridge across its axis: two crests, a notch between them, a shallow moat outside. t in half widths. */
const twin = (t: number) => { const a = (t - 0.55) / 0.34, b = t / 0.2, c = (t - 1.75) / 0.45; return Math.exp(-a * a) - 0.4 * Math.exp(-b * b) - 0.1 * Math.exp(-c * c); };
const RIDGE_AXES: V3[] = Array.from({ length: 9 }, (_, i) => { const r = new Rand(3100 + i * 17); return r.dir(); });
/** One dune train: crests across `wind`, long windward side, lee side at the angle of rest. Mean height 0. */
function dunes(p: V3, wind: V3, l: number, texel: number, seed: number, lee = 0.62): number {
  const w = shown(l * 0.7, texel), H = l / 15;
  if (w < 1) lost.v += (1 - w * w) * 0.03;
  if (w <= 0) return 0;
  const f = 1 / (3.5 * l), bend = noise(p[0] * f, p[1] * f, p[2] * f, seed) * 0.55 + 0.22 * noise(p[0] * f * 2.3, p[1] * f * 2.3, p[2] * f * 2.3, seed + 1);
  const amp = sat(0.75 + 0.45 * noise(p[0] * f * 0.8, p[1] * f * 0.8, p[2] * f * 0.8, seed + 2));
  const x = dot(p, wind) / l + bend, t = x - Math.floor(x), L = Math.min(0.4, H * 1.0 / (lee * l));
  const z = t < 1 - L ? smooth(0, 1, t / (1 - L)) * 0.35 + 0.65 * t / (1 - L) : 1 - (t - 1 + L) / L;
  return w * H * amp * (z - 0.48);
}

/** A sand sea. Crests lie across the wind, bend and break into linked crescents, and are lower where they bulge ahead;
 *  smaller dunes ride the long side; ripples ride those. Where winds change through the year (`turn`) long symmetric
 *  ridges take over. Heights near a fifteenth of the spacing; lee faces at the angle of rest. Mean height near 0.
 *  The phase is taken from longitude and latitude, so crests follow the zonal wind without a break. */
function sandSea(p: V3, d: V3, R: number, east: number, l: number, turn: number, texel: number, seed: number): number {
  const lat = Math.asin(clamp(d[2], -1, 1)), lon = Math.atan2(d[1], d[0]); let h = 0;
  for (let o = 0; o < 4; o++) {
    const L = [l, l / 6.5, l / 41, 0.13][o]!, on = shown(L * 0.6, texel); if (on <= 0) { lost.v += o === 3 ? 0.004 : 0.02; continue; }
    const a = R * (0.94 * east * lon * Math.cos(lat) + 0.34 * lat + 0.12 * o * lat), q = 1 / L, b1 = noise(p[0] * q * 0.62, p[1] * q * 0.62, p[2] * q * 0.62, seed + o * 9), b2 = noise(p[0] * q * 0.17, p[1] * q * 0.17, p[2] * q * 0.17, seed + 1 + o * 9), x = a * q + 0.2 * b1 + 0.6 * b2, t = x - Math.floor(x), H = L / (o === 3 ? 22 : o ? 14 : 9.5), lee = Math.min(0.42, H / (0.62 * L)), amp = sat(0.72 - 0.3 * b1 + 0.22 * b2);
    const up = t / (1 - lee), z = t < 1 - lee ? up * up * (1.9 - 0.9 * up) : 1 - (t - 1 + lee) / lee; let v = Math.max(0, z * (0.3 + 0.7 * amp) - 0.14);
    if (o === 0 && turn > 0) { const y = R * (0.94 * lat - 0.3 * lon * east) * q * 0.8 + 0.5 * b2 + 0.12 * b1, s = Math.abs((y - Math.floor(y)) * 2 - 1); v = mix(v, Math.max(0, 1.25 * s ** 1.6 * (0.8 + 0.3 * b1) - 0.1), turn); }
    h += on * H * v * (o === 1 ? 0.42 : o === 2 ? 0.6 : 1);
  }
  return h - l / 9.5 * 0.25;
}

export class Patch {
  w: World; texel: number; craters: Crater[] = []; links: Node[][] = []; arcs: Arc[] = []; bumps: Bump[] = [];
  constructor(w: World, centre: V3, rad: number, texel: number) {
    prepare(w); this.w = w; this.texel = texel;
    const c = scale(centre, w.R / len(centre));
    if (w.craters) {
      let b = big.get(w); if (!b) { b = basins(w.R, exposure(w.age), w.craters, w.seed + 900); big.set(w, b); }
      for (const k of b) if (len(sub(k.c, c)) < rad + 3.1 * k.R) this.craters.push(k);
      gather(c, rad, w.R, exposure(w.age), w.craters, w.seed + 901, 2 * texel, this.craters);
      const many = this.craters.length; for (let i = 0; i < many; i++) secondaries(this.craters[i]!, w.craters, w.R, c, rad, 2 * texel, this.craters);
      this.craters.sort((x, y) => y.R - x.R);
    }
    if (w.kind === 'mars') {
      const r = riverOf(w), top = 4; void LEVELS;
      for (let n = 0; n < top; n++) this.links.push(r.spacing(n) > 2.5 * texel ? r.near(n, c, rad * 1.1 + r.spacing(n) * 0.3) : []);
    }
    if (w.kind === 'ice') this.cracks(c, rad);
    const o = new Float64Array(FIELDS); macro(w, unit(c), o);
    this.stones(c, rad, o);
  }

  /** Arcs of every size: a few that cross the globe, then lattice cells down to small cracks. Youngest last. */
  cracks(c: V3, rad: number): void {
    const { w, texel } = this, put = (p: V3, r: Rand, L: number, W: number, H: number) => {
      const n = unit(p), t = unit(cross(n, r.dir()));
      const bend = unit(mad(cross(n, t), n, 0.5 * r.n()));               // a small circle, not always a great one
      const a: Arc = { c: p, pole: bend, e: t, half: L * (0.6 + 0.8 * r.u()) / 2, w: W * (0.5 + r.u()), H: H * (0.5 + r.u()), age: r.u(), tint: r.u() };
      if (len(sub(p, c)) < rad + a.half + 4 * a.w) this.arcs.push(a);
    };
    const r = new Rand(w.seed + 300);
    for (let i = 0; i < 150; i++) put(scale(r.dir(), w.R), r, w.R * (0.35 + 1.5 * r.u()), 350 + 2600 * r.u() ** 3, 0);
    for (const q of this.arcs) q.H = Math.min(260, 0.075 * q.w + 30) * (0.7 + 0.6 * q.age);       // ridges stand higher where they are wider
    this.arcs.sort((a, b) => b.w - a.w || a.age - b.age);
  }

  /** Rocks, blocks and tree crowns: domes from the lattice, by size octave. */
  stones(c: V3, rad: number, o: Float64Array): void {
    const { w, texel } = this; if (texel > 3 || w.kind === 'ocean') return;
    void o; if (w.kind === 'ice' && o[F.aux]! < 0.02) return;
    for (let D = 4; D > Math.max(0.014, 2.5 * texel); D /= 2) lattice(w.kind, w.R, w.seed, D, c, rad + D, s => this.bumps.push(s));
  }

  /** Narrow the lists to what can touch a ball inside the patch. Links are kept if within one valley of the nearest one. */
  all: { craters: Crater[]; links: Node[][]; arcs: Arc[]; bumps: Bump[] } | null = null;
  focus(d: V3, rad: number): void {
    const a = this.all ??= { craters: this.craters, links: this.links, arcs: this.arcs, bumps: this.bumps }, w = this.w, p = scale(d, w.R), far = (q: V3) => Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]);
    this.craters = a.craters.filter(k => far(k.c) < rad + 3 * k.R);
    this.arcs = a.arcs.filter(k => { const l = far(k.c); if (l > rad + k.half + 5 * k.w) return false; const q0 = dot(k.c, k.pole) / w.R; return Math.abs(dot(d, k.pole) - q0) * w.R / Math.sqrt(Math.max(1 - q0 * q0, 0.05)) < rad * 3 + 5 * k.w + 0.12 * Math.min(k.half, 3e5); });
    this.bumps = a.bumps.filter(k => far(k.p) < rad + 1.8 * k.r);
    if (a.links.length) { const r = riverOf(w); this.links = a.links.map((L, n) => { const reach = rad + 0.45 * r.spacing(n) + 14000 * Math.min(1, r.spacing(n) / 3e4) + 0.25 * r.spacing(n); return L.filter(k => toSegment(p, k) < reach); }); }
  }

  /** Height and channels at direction d (unit), given the large-scale fields there. */
  at(d: V3, m: Float64Array, out: Out): void {
    const { w, texel } = this, p = scale(d, w.R), s = w.seed, c = out.c, G = relief(w.g);
    let h = m[F.h]!; const rel = m[F.relief]!; lost.v = 0; c.fill(0);
    const V: V3 = [0, 0, 0];
    if (this.links.length) {
      // the same bent coordinates for every level, so that tributaries meet their rivers
      let k = 0;
      for (let l = 9e4; l > 700; l /= 3.1, k++) { const u = shown(l, texel) * l * 0.055, f = 1 / l; if (u > 0) { V[0] += u * noise(p[0] * f, p[1] * f, p[2] * f, s + 200 + k); V[1] += u * noise(p[0] * f + 9, p[1] * f, p[2] * f, s + 220 + k); V[2] += u * noise(p[0] * f, p[1] * f + 9, p[2] * f, s + 240 + k); } }
    }
    const g: Ground = { h: 0, n1: m[F.n1]!, fresh: 0, cover: [] };
    const plainAge = w.kind === 'moon' && m[F.flood]! > 0.001 ? m[F.aux]! : 0, hit = (from: number, to: number) => { for (const k of this.craters) { if (k.n1 <= from || k.n1 > to) continue;
      const dx = p[0] - k.c[0], dy = p[1] - k.c[1], dz = p[2] - k.c[2], q = dx * dx + dy * dy + dz * dz;
      if (q < 9 * k.R * k.R) stamp(k, Math.sqrt(q), [dx, dy, dz], texel, g, m[F.n1]!);
    } };
    hit(plainAge, 1e30);
    let stone = 0;
    const valley = (amp: number, top: number, wet: boolean) => {
      const r = riverOf(w), q: V3 = [p[0] + V[0], p[1] + V[1], p[2] + V[2]];
      let v = 0, water = 0;
      for (let n = 0; n < top; n++) {
        const L = this.links[n]!, S = r.spacing(n), half = 0.42 * S, wide = 2.6 * (S / 1000) ** 1.25;
        const A = RELIEF[n]! * G * amp; let t = 0.62;
        if (S > 2.5 * texel) {
          let dd = 1e30; for (const k of L) { const e = toSegment(q, k); if (e < dd) dd = e; }
          const x = Math.max(0, dd - wide * 3) / half; t = x >= 1 ? 1 : x ** 0.85 * (1.35 - 0.35 * x);
          if (wet && dd < wide * 1.5 + texel) water = Math.max(water, sat((wide - dd) / Math.max(texel, 0.2 * wide) + 0.5) * Math.min(1, wide / texel * 1.5));
        } else lost.v += (A / half) ** 2 * 0.5;
        v += A * (t - 0.62);
      }
      c[C.c] = water; return v;
    };
    switch (w.kind) {
      case 'earth': {
        // Making a map runs the same noise, which counts into `lost`: only this place's own share may stay.
        const kept = lost.v, land = landOf(w), g = ground(land, d, texel, MG), slope = len(g.g), sand = m[F.sand]!; h = g.h;
        const inp = land.inputs(d); lost.v = kept;
        if (h > 0) {
          const icy = smooth(2, 25, g.ice), sharp = (1 - 0.85 * sand) * (1 - icy), wet = g.water;
          h += gullies(p, d, g.g, Math.min(4.5 * g.dx, 260), texel, 1.2, s + 100, sharp * (1 - wet) * (1 + 0.9 * inp.arid) * smooth(0.06, 0.3, g.broad)); lost.v += lostSlope;
          // beds: hard ones stand out of steep ground
          const col = column(s), y = h - fold(p, inp.along, inp.strain, s), b = col.beds[bedAt(col, y)]!, soft = 1 - inp.crystal, on = shown(30, texel) * smooth(0.45, 0.8, slope) * smooth(0.12, 0.4, g.broad) * soft * (1 - icy); if (on > 0) h += on * 9 * (b.hard - 0.6) * smooth(0, 3, Math.min(b.top - ((y % 3072) + 3072) % 3072, ((y % 3072) + 3072) % 3072 - b.top + b.thick));
          c[C.tint] = b.tint; c[C.crystal] = inp.crystal;
          h += fbm(p, 22, 0.06 + 1.9 * smooth(0.35, 1.0, slope) * smooth(0.05, 0.3, g.broad) * sharp, 0.8, texel, s + 130, 0.01);
          { const rocky = smooth(0.3, 0.7, g.broad) * smooth(0.2, 0.5, slope) * sharp * (1 - 0.7 * wet) * (0.35 + 0.65 * Math.max(inp.crystal, 0.6 * inp.arid)); if (rocky > 0.02) h += rocky * ridges(p, 210, 15, 0.82, texel, s + 170, 3); }      // buttresses and chutes of bare rock
          if (sand > 0) { h += smooth(0.05, 0.6, sand) * 1.25 * sandSea(p, d, w.R, windEast(d[2], 1), 1150, smooth(0.3, 0.9, noise(p[0] / 1.3e5, p[1] / 1.3e5, p[2] / 1.3e5, s + 147)), texel, s + 140); }
          if (icy > 0) h += icy * (ridges(p, 420, 5, 0.8, texel, s + 160, 8) + 0.6 * gullies(p, d, cross(d, g.g), 90, texel, 20, s + 161, 0.35 * smooth(0.05, 0.25, slope)));      // swells, and crevasses across the flow
          c[C.c] = wet; c[C.ice] = icy; c[C.fresh] = g.fresh; c[C.damp] = g.A > 0 ? smooth(6.5, 15, 0.35 * g.A + 0.65 * g.Aw - Math.log2(g.dx) - Math.log2(Math.max(slope, 0.03))) : 0.35;      // topographic wetness: water gathered per width over slope
        } else { h += fbm(p, 9000, 40, 0.8, Math.max(texel, 50), s + 100, 100) * smooth(0, -200, h); lost.v = 0; }
        stone = (smooth(0.2, 0.6, slope) + 0.12 + 0.6 * sat(c[C.fresh]!)) * (1 - sand) * (1 - sat(c[C.c]!)) * (1 - sat(c[C.ice]!));
        if (h > 0 && texel < 0.6) h += (1 - sand) * (1 - sat(c[C.c]!)) * (1 - sat(c[C.ice]!)) * (0.045 * noise(p[0] / 0.42, p[1] / 0.42, p[2] / 0.42, s + 861) * shown(0.42, texel) + 0.02 * noise(p[0] / 0.13, p[1] / 0.13, p[2] / 0.13, s + 862) * shown(0.13, texel) + 0.09 * noise(p[0] / 2.6, p[1] / 2.6, p[2] / 2.6, s + 863));      // tussocks and clods
        c[C.a] = m[F.T]!; c[C.b] = m[F.rain]!; c[C.d] = sand; break;
      }
      case 'mars': {
        const cap = m[F.flood]!, sand = m[F.sand]!, cut = m[F.aux]!;
        h += g.h;
        if (this.links.length && rel > 0.05) h += 0.55 * valley(rel * 0.16 * (1 - cut) + 0.8 * cut * smooth(1, 0.8, cut), 4, false);
        c[C.c] = 0;
        h += ridges(p, 12000, 260 * Math.max(rel, 0.03), 0.9, texel, s + 100, 40) + fbm(p, 40, 0.5 * (0.35 + rel), 0.8, texel, s + 130, 0.01);
        if (sand > 0) { h += smooth(0.5, 0.8, sand) * sandSea(p, d, w.R, 1, 520, 0, texel, s + 140) + sand * 0.22 * sandSea(p, d, w.R, 1, 3.1, 0, texel, s + 143); }
        if (cap > 0) { const L = 260; h += cap * (L * 0.12 * Math.sin((h + 300 * noise(p[0] / 9e4, p[1] / 9e4, p[2] / 9e4, s + 61)) / L * 6.283)); }
        lost.v += lostCraterSlope(texel, g.n1, w.craters!) * (1 - cap);
        { const v = shown(0.05, texel) * (1 - sand); if (v > 0) h += v * 0.012 * smooth(0.9, 1.7, noise(p[0] / 0.03, p[1] / 0.03, p[2] / 0.03, s + 851)) * smooth(-0.6, 0.9, noise(p[0] / 2.3, p[1] / 2.3, p[2] / 2.3, s + 850)); }
        stone = 1 - 0.85 * sand; c[C.a] = cap; c[C.b] = sat(g.fresh); c[C.d] = sand; c[C.e] = g.n1; break;
      }
      case 'moon': case 'rock': {
        let mare = 0; h += g.h;
        if (plainAge > 0) {
          // lava stood at one level: it fills what lies lower, older craters with it, and leaves their rims as islands
          const lv = m[F.sand]!, soft = Math.max(12, texel * 0.05); mare = smooth(-soft, soft, lv - h) * smooth(0.02, 0.1, m[F.flood]!); const sunk = 45 * (1 - Math.exp(-Math.max(0, lv - h) / 900)) * mare;     // settled over deep fill
          h = mix(h, lv - sunk, mare); if (mare > 0) h += mare * 120 * smooth(0.5, 0, Math.abs(noise(p[0] / 1.6e5, p[1] / 1.6e5, p[2] / 1.6e5, s + 70)) * 4) * (1 + 0.4 * noise(p[0] / 9000, p[1] / 9000, p[2] / 9000, s + 72)) * shown(2e4, texel);      // wrinkle ridges
          g.h = 0; g.fresh *= 1 - mare; g.cover.length = 0; g.n1 = mix(g.n1, plainAge, mare); hit(-1, plainAge); h += g.h;
        }
        h += fbm(p, w.kind === 'rock' ? 900 : 9000, w.kind === 'rock' ? 14 : mix(60, 7, mare), 0.92, texel, s + 100, 1) + fbm(p, 1, 0.012, 0.75, texel, s + 130, 0.004);
        lost.v += lostCraterSlope(texel, g.n1, w.craters!);
        stone = w.kind === 'rock' ? 1 : 0.25 + 3 * sat(g.fresh); c[C.a] = mare; c[C.b] = sat(g.fresh); c[C.e] = g.n1; break;
      }
      case 'ice': {
        let chaos = m[F.aux]!; if (chaos > 0 && chaos < 1) { // the edge follows the plates: each one has gone or has not
          cells(p[0] / 7600, p[1] / 7600, p[2] / 7600, s + 412); const whole = smooth(-0.12, 0.12, chaos - 0.15 - 0.7 * ((cell.id >>> 5) & 255) / 255); chaos = mix(chaos, whole, shown(7600 * 0.7, texel)); }
        h += g.h; let stain = 0.05 + 0.3 * m[F.flood]!, band = 0;
        const slow = (l: number, k: number) => noise(p[0] / l, p[1] / l, p[2] / l, s + k);
        // ridged plains: families of long lines, each family one direction and one time; the later cut the earlier
        const bendA = slow(6e5, 440), bendB = slow(1.7e5, 441), bendC = slow(4.1e4, 442);
        for (let k = 0; k < 9; k++) {
          const l = [5200, 760, 3100, 1500, 430, 2300, 980, 4100, 620][k]!, r = shown(l * 0.45, texel); if (r <= 0) { lost.v += 0.0016; continue; }
          const N = RIDGE_AXES[k]!, x = (p[0] * N[0] + p[1] * N[1] + p[2] * N[2] + (46000 * bendA * Math.cos(k * 2.1) + 5000 * bendB * Math.cos(k * 1.3 + 1) + 1500 * bendC * Math.sin(k * 1.7))) / l, area = smooth(-0.5, 0.15, noise(p[0] / 9e4 + k * 3.1, p[1] / 9e4, p[2] / 9e4, s + 450 + k)); if (area <= 0) continue;
          const i = Math.floor(x); let v = 0, st = 0, cov = 0;
          for (let j = i - 1; j <= i + 1; j++) {
            const id = hash4(j, k, 3, s + 460); if ((id & 255) / 255 > 0.88) continue; const c = j + 0.5 + 0.5 * (((id >>> 8) & 255) / 255 - 0.5), wd = 0.1 + 0.2 * ((id >>> 16) & 255) / 255, t = Math.abs(x - c) / wd; if (t > 2.2) continue;
            const run = smooth(-0.55, -0.1, noise(p[0] / (22 * l) + j * 0.77, p[1] / (22 * l), p[2] / (22 * l), s + 470 + k)); if (run <= 0) continue;
            const H = 0.21 * wd * l * (0.6 + 0.8 * (id >>> 24) / 255); v += run * H * twin(t); cov = Math.max(cov, run * smooth(1.4, 0.7, t)); st = Math.max(st, run * smooth(1.7, 0.4, t) * ((id >>> 12) & 15) / 15);
          }
          h = mix(h, m[F.h]! + 0.45 * (h - m[F.h]!), cov * area * r) + v * area * r; stain = Math.max(stain * (1 - 0.35 * cov * area * r), 0.75 * st * area * r + 0.14 * area * (1 - r));
        }
        const wob = [1, 0.35, 0.12].map((q, i) => q * slow(3e5 * q, 400 + i));
        for (const a of this.arcs) {
          const x = p[0] - a.c[0], y = p[1] - a.c[1], z = p[2] - a.c[2], u = x * a.e[0] + y * a.e[1] + z * a.e[2];
          if (Math.abs(u) > a.half) continue;
          const taper = smooth(1, 0.85, Math.abs(u) / a.half), q = d[0] * a.pole[0] + d[1] * a.pole[1] + d[2] * a.pole[2], q0 = (a.c[0] * a.pole[0] + a.c[1] * a.pole[1] + a.c[2] * a.pole[2]) / w.R;
          const cusp = a.tint > 0.55 ? 5000 * Math.abs(Math.sin(u / 26000 + a.age * 6)) : 0, bend = (wob[0]! * 0.02 + wob[1]! * 0.02 + wob[2]! * 0.02) * Math.min(a.half, 3e5) + cusp;       // some lines are chains of arcs (daily tides)
          const off = Math.abs((q - q0) * w.R / Math.sqrt(Math.max(1 - q0 * q0, 0.05)) + bend), t = off / a.w; if (t > 7) continue;
          const v = shown(a.w * 2, texel) * taper, old = m[F.h]!, over = v * smooth(1.5, 0.8, t);
          const along = 1 + 0.18 * noise(u / a.w * 0.7, t * 1.5, a.age * 9, s + 480) * shown(a.w * 0.8, texel);
          h = mix(h, old + 0.3 * (h - old), over) + v * a.H * twin(t * 0.95) * along;
          stain = Math.max(stain * (1 - over * 0.4), taper * Math.min(1, a.w * 3 / texel) * (0.55 + 0.45 * a.tint) * (0.75 * smooth(3.2, 0.9, t) + 0.25 * smooth(7, 2, t)) * (0.75 + 0.25 * slow(9000, 483))); band = Math.max(band * (1 - over), over * (a.tint < 0.25 ? 1 : 0));
        }
        if (chaos > 0) {
          // broken ground: angular plates of the old plains, tilted and turned, in rubble that froze again
          let raft = 0, lift = 0; const edgeWob = 0.05 * slow(900, 414) * shown(900, texel);
          for (const [S, k, keep] of [[7600, 0, 0.42], [2900, 1, 0.3]] as const) {
            const v = shown(S * 0.7, texel); if (v <= 0 || raft > 0.5) continue; cells(p[0] / S + k * 7.3, p[1] / S, p[2] / S, s + 412 + k); const id = cell.id, e = cell.edge + edgeWob; if ((id & 255) / 255 > keep + 0.35 * smooth(0.9, 0.3, chaos)) continue;
            const on = smooth(0.045, 0.075, e) * v, q = unit(cross(d, new Rand(id).dir())), ti = dot(p, q); raft = on; const cx2 = ti / S - Math.floor(ti / S) - 0.5; lift = 45 + 95 * ((id >>> 8) & 255) / 255 + 0.02 * S * cx2 * (((id >>> 16) & 255) / 255) + (0.02 * S) * smooth(0.075, 0.04, e) * -0.5;
          }
          const mat = -70 + 0.75 * ridges(p, 1500, 55, 0.62, texel, s + 415, 4) + 40 * Math.max(0, slow(3800, 416)) * shown(3800, texel);
          const plain = h - m[F.h]!; h = mix(h, m[F.h]! + mix(mat, lift + plain, raft), chaos); stain = mix(stain, mix(0.8 + 0.12 * slow(2500, 417), stain, raft), chaos); if (raft === 0 && texel > 3000) lost.v += 0.03 * chaos;
        }
        h += ridges(p, 260, 2.2, 0.85, texel, s + 420, 2) * (1 - 0.7 * band) + fbm(p, 2, 0.016, 0.8, texel, s + 430, 0.01);
        lost.v += 0.004; stone = 0.35; c[C.a] = sat(stain * (0.82 + 0.18 * slow(4e4, 425))); c[C.b] = chaos; c[C.c] = band; break;
      }
      case 'lava': {
        const T0 = m[F.T]!; let melt = m[F.flood]!;
        // open lakes in pits, one per 45 km cell at most, commoner where the ground is young
        const LS = 45e3; cells(p[0] / LS, p[1] / LS, p[2] / LS, s + 90); const lid = cell.id, lr = LS * (0.035 + 0.075 * ((lid >>> 8) & 255) / 255), ld = cell.f1 * LS * (1 + 0.13 * noise(p[0] / 5000, p[1] / 5000, p[2] / 5000, s + 91)) / lr, chance = Math.min(1, 0.15 + 0.9 * rel), sv0 = shown(lr * 1.5, texel), has = (lid & 255) / 255 < chance ? sv0 : 0;
        const pool = has * smooth(1.03, 0.97, ld);
        const fv = shown(6e4, texel), flow = fv * noise(p[0] / 6e4, p[1] / 6e4, p[2] / 6e4, s + 80), lobe = noise(p[0] / 2100 + flow, p[1] / 2100, p[2] / 2100, s + 81);
        h += (1 - melt) * (ridges(p, 26000, 420 * rel, 0.85, texel, s + 100, 50) + fbm(p, 30, 0.22, 0.8, texel, s + 130, 0.01) + 6 * smooth(0, 0.35, lobe) * shown(700, texel));
        // cold crust close up: toes that swelled and stopped against each other, split along their tops, with skin dragged into ropes
        if (melt < 0.99) for (const [S, k] of [[95, 0], [19, 1], [4.2, 2], [1.05, 3]] as const) {
          const v = shown(S * 0.5, texel) * (1 - melt); if (v <= 0) { lost.v += 0.012; continue; }
          const j = 0.22 * noise(p[0] / S * 1.7, p[1] / S * 1.7, p[2] / S * 1.7, s + 185 + k); cells(p[0] / S + j, p[1] / S - j, p[2] / S + 0.5 * j, s + 190 + k); const e = Math.min(cell.edge / 0.32, 1), id = cell.id, f1 = cell.f1, high = 0.6 + 0.8 * (id & 255) / 255;
          h += v * S * [0.014, 0.035, 0.085, 0.1][k]! * high * (Math.sqrt(e * (2 - e)) - 0.7);
          if (k === 1 || k === 2) { const crack = Math.abs(noise(p[0] / S * 1.3, p[1] / S * 1.3, p[2] / S * 1.3, s + 195 + k)), w2 = 0.035; if ((id >>> 8 & 255) / 255 > 0.45) h -= v * S * 0.05 * smooth(w2 * 1.6, w2 * 0.4, crack) * smooth(0.25, 0.6, e); }
          if (k >= 2) { const rope = shown(S * 0.07, texel); if (rope > 0 && (id >>> 16 & 255) / 255 > 0.35) { const x = f1 * 13 + 1.4 * noise(p[0] / S * 3, p[1] / S * 3, p[2] / S * 3, s + 199), t = x - Math.floor(x); h += v * rope * S * 0.011 * (Math.sqrt(Math.max(0, 4 * t * (1 - t))) - 0.7) * smooth(0.1, 0.5, e); } }
        }
        h += (1 - melt) * (fbm(p, 0.9, 0.022, 0.62, texel, s + 131, 0.004) + 0.03 * bitten(noise(p[0] / 0.55, p[1] / 0.55, p[2] / 0.55, s + 132)) * shown(0.4, texel));
        if (has > 0) { h += has * (1 - melt) * (ld < 1.03 ? 0 : 160 * ld ** -2.2 * smooth(6, 2, ld)); h = mix(h, m[F.h]! - 240, pool); melt = Math.max(melt, pool); }
        // crust in plates of three sizes; walls between plates are where the melt shows
        let gap = 0, old = 0, wsum = 0, mean = 0;
        for (const [S, wd, sh] of [[2600, 0.03, 1], [240, 0.035, 0.75], [17, 0.045, 0.5]] as [number, number, number][]) {
          const v = shown(S * 0.35, texel), whole = 1.7 * wd * sh; mean = 1 - (1 - mean) * (1 - whole);
          if (v > 0) {
            const j = 0.17 * noise(p[0] / S * 1.4, p[1] / S * 1.4, p[2] / S * 1.4, s + 84) + 0.03 * noise(p[0] / S * 6, p[1] / S * 6, p[2] / S * 6, s + 83); cells(p[0] / S + j, p[1] / S - j, p[2] / S, s + 85 + (S | 0));
            const open2 = ((cell.id >>> 4) & 255) / 255 < sh ? 1 : 0.15, x = cell.edge / (wd * open2 + 1e-6), soft = Math.max(0.35, texel / (S * wd));
            const e = smooth(1 + soft, 1 - Math.min(soft, 0.9), x); gap = Math.max(gap, mix(whole, e, v)); old += v * (cell.id & 255) / 255; wsum += v;
            h += melt * v * Math.min(1.2, S * 0.002) * (smooth(0, 3, x) - 0.6);
          } else gap = Math.max(gap, whole);
        }
        const active = Math.max(melt, smooth(0.55, 0.9, m[F.aux]!), 0.5 * mix(0.03, smooth(1.6, 2.0, flow) * smooth(0.1, 0.5, lobe), fv * shown(4e3, texel)));
        // Lakes too small to draw: a slice through the 3D cells holds 4/3 pi <r^3> of its area in lakes, r their radius in cells.
        const hidden = (1 - melt) * (1 - sv0) * chance * 4.18879 * 4.83e-4;
        c[C.a] = T0; c[C.b] = gap * active + hidden * mean; c[C.c] = active > 0.02 ? mix(4.5, -0.6 + 2.2 * (wsum > 0 ? old / wsum : 0.5), smooth(0, 0.35, active)) : hidden > 0 ? 5.5 : 6; c[C.d] = smooth(0.3, 2.2, 1.1 * noise(p[0] / 1.5e6, p[1] / 1.5e6, p[2] / 1.5e6, s + 87) + 0.6 * fbm(p, 4e5, 1, 0.6, texel, s + 88, 2e4)); lost.v = Math.min(lost.v, 0.3); stone = 1 - melt; break;
      }
      case 'ocean': c[C.a] = m[F.T]!; c[C.b] = m[F.rain]!; break;
    }
    // stones: blunt blocks with worn faces and edges, longer than wide, part buried, soil banked against them
    if (this.bumps.length && stone > 0.02) {
      let top = 0, bank = 0;
      for (const b of this.bumps) {
        const dx = p[0] - b.p[0], dy = p[1] - b.p[1], dz = p[2] - b.p[2], q = dx * dx + dy * dy + dz * dz, R2 = b.r * 1.75; if (q > R2 * R2) continue;
        if (((b.id >>> 9) & 255) / 255 > stone) continue;
        const f = 1 / b.r, X = dx * f, Y = dy * f, Z = dz * f, r = new Rand(b.id), ax = r.dir(), lng = 0.55 + 0.4 * r.u(), k0 = X * ax[0] + Y * ax[1] + Z * ax[2], wob = shown(b.r * 1.1, texel) * 0.13 * noise(X * 1.6, Y * 1.6, Z * 1.6, b.id), t = Math.sqrt(Math.max(0, q * f * f + (1 / (lng * lng) - 1) * (q * f * f - k0 * k0))) * (1 + wob);
        if (t < 1.75) bank = Math.max(bank, 0.16 * b.h * smooth(1.75, 0.9, t)); if (t >= 1.02) continue; const far = 1 - smooth(3.5, 6.5, 2 * b.r / texel); if (far <= 0) continue;      // nearer, the stone is a solid (planet-land/rocks.ts)
        // smooth least of a dome and four to seven faces
        const K = 11; let e = Math.exp(-K * Math.max(0, 1 - t ** 5) ** 0.45); const faces = 4 + (b.id & 3), worn = 0.7 + 0.25 * r.u();
        for (let i = 0; i < faces; i++) { const v = r.dir(), steep = 0.25 + 1.15 * r.u() ** 1.5; e += Math.exp(-K * (worn + 0.25 * r.u() + steep * (0.22 - (X * v[0] + Y * v[1] + Z * v[2])))); }
        const skin = 0.05 * noise(X * 3.1, Y * 3.1, Z * 3.1, b.id + 1) * shown(b.r * 0.6, texel) + 0.028 * noise(X * 7.3, Y * 7.3, Z * 7.3, b.id + 2) * shown(b.r * 0.27, texel) + 0.014 * noise(X * 17, Y * 17, Z * 17, b.id + 3) * shown(b.r * 0.12, texel);
        const z = far * b.h * (Math.max(0, -Math.log(e) / K) + skin * smooth(1.02, 0.8, t)); if (z > top) top = z;
      }
      const on = shown(0.12, texel * 0.8); if (top > bank || bank > 0) { h += Math.max(top, bank) * on; const i = w.kind === 'earth' ? C.e : C.c; if (w.kind !== 'ice' && w.kind !== 'lava') c[i] = Math.max(c[i]!, smooth(0, 0.012, top - bank) * on); }
    }
    c[C.stone] = stone; c[C.slope] = Math.min(lost.v, 0.6); out.h = clamp(h, w.bottom, w.top);
  }
}

/** Height at one place alone, at a given texel. Slow; for tests and statistics. */
export function heightAt(w: World, d: V3, texel: number, out: Out = { h: 0, c: new Float64Array(CHANNELS) }): Out {
  const m = new Float64Array(FIELDS); prepare(w); macro(w, d, m); new Patch(w, d, texel, texel).at(d, m, out); return out;
}
