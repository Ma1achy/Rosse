/**
 * Impact craters as a closed function of place, seed and surface age (from cloud/planet-land-2, planet-surfaces/craters.ts).
 *
 * Time is counted in impacts, not years: "exposure" is N1, the number of craters over 1 km a fresh surface would have
 * collected per km^2. Impacts are uniform in it, and so is the small-impact churning that wears craters down. One uniform
 * draw therefore gives a crater's age, its wear, and (because fully worn craters are never drawn) the balance between
 * making and erasing.
 */
import * as exact from './exact';
import { Rand, dot, hash4, len, mix, sat, scale, shown, smooth, value as noise } from './noise';
import type { V3 } from '../light';
/** N(>=1 km) per km^2 on a lunar surface t Gyr old. Constants: 2303.17736 (search text). */
export const exposure = (t: number) => 5.44e-14 * (exact.exp(6.93 * t) - 1) + 8.38e-4 * t;
// log10 N(>D) against log10 D (km), Ivanov, Neukum and Hartmann 2001. First three lunar terms seen in
// search text of a package that cites it; the rest from memory. The tests check them against counts.
const MOON = [-3.0876, -3.557528, 0.781027, 1.021521, -0.156012, -0.444058, 0.019977, 0.086850, -0.005874, -0.006809, 8.25e-4, 5.54e-5];
const MARS = [-3.384, -3.197, 1.257, 0.7915, -0.4861, -0.3630, 0.1016, 6.756e-2, -1.181e-2, -4.753e-3, 6.233e-4, 5.805e-5];
/** Cumulative number per km^2 of craters wider than D (km), for unit N1 of the Moon. */
export function production(D: number, mars = false): number {
  const c = mars ? MARS : MOON, x = exact.log10(Math.min(Math.max(D, 0.015), 300));
  let s = 0; for (let i = c.length - 1; i >= 0; i--) s = s * x + c[i]!;
  let n = exact.pow(10, s - MOON[0]!);
  if (D < 0.015) n *= exact.pow(D / 0.015, -3);           // below the fitted range: slope held at -3 (ours)
  if (D > 300) n *= exact.pow(D / 300, -2.2);
  return n;
}

export interface CraterLaw {
  g: number; mars: boolean;
  /** Wear relative to the Moon's: wind, dust and water are faster. */
  wear: number;
  /** Smallest crater an atmosphere lets through, m. */
  dmin: number;
  /** Exposures between which water still ran: craters older than the second are cut down and filled, those younger than the first are not. */
  wet?: [number, number];
}
/** Diameter in m where simple bowls give way to flat floors. The Moon's 18 km, moved with gravity (2309.03861). */
export const transition = (l: CraterLaw) => 18000 * 1.62 / l.g;
/** Rim-to-floor depth and rim height of a fresh crater, m. Pike's lunar fits, moved with the transition size. */
export function shape(D: number, l: CraterLaw): { depth: number; rim: number; complex: number } {
  const s = 18 / (transition(l) / 1000), d = D / 1000 * s;     // the lunar crater of the same type, km
  const depthS = 0.196 * exact.pow(d, 1.01), depthC = 1.044 * exact.pow(d, 0.301), rimS = 0.036 * exact.pow(d, 1.014), rimC = 0.236 * exact.pow(d, 0.399);
  const c = smooth(10, 25, d);
  return { depth: 1000 / s * (depthS + (Math.min(depthS, depthC) - depthS) * c), rim: 1000 / s * (rimS + (Math.min(rimS, rimC) - rimS) * c), complex: c };
}

/** Share of the depth left after wear x = diffusivity * time / radius^2.
 *  Fitted here to two published points: 1 km keeps 52 % and 300 m keeps 7 % after 3 Gyr at 5.5 m2/Myr. */
export const wearLeft = (x: number) => 1 / (1 + 18.7 * exact.pow(Math.max(x, 0), 1.108));
const KAPPA_1KM = 5.5e3;         // m^2 per Gyr of present-day exposure
const KAPPA_SLOPE = 0.9;         // diffusivity grows with size (Fassett et al. 2022 say it does; the power is ours, set by the balance slope)
const PER_GYR = 8.38e-4;
export function wear(n1: number, D: number, l: CraterLaw): number {
  return KAPPA_1KM * exact.pow(D / 1000, KAPPA_SLOPE) * l.wear * (n1 / PER_GYR) / (D * D / 4);
}
export const DEAD = 0.05;        // drawn no longer below this share of the depth
/** Exposure at which a crater of size D is gone. */
export const lifetime = (D: number, l: CraterLaw) => exact.pow((1 / DEAD - 1) / 18.7, 1 / 1.108) / wear(1, D, l);

/** Mean number per m^2 with diameter in [D, 2D] that a surface of this exposure shows. */
export function density(D: number, n1: number, l: CraterLaw): number {
  if (2 * D <= l.dmin) return 0;
  const N = (production(D / 1000, l.mars) - production(2 * D / 1000, l.mars)) * 1e-6;
  return N * Math.min(n1, lifetime(D * 1.35, l));
}

const bite = (n: number) => { const q = Math.sqrt(n * n + 0.03); return 0.45 - 0.9 * q / (0.45 + 0.5 * q) * 0.95; };
export interface Crater {
  /** width in km of the lunar crater of the same type */ size: number;
  c: V3; R: number; n1: number; depth: number; rim: number; complex: number; left: number; /** share of the depth filled in the wet age */ fill: number; fresh: number; id: number; ph: number;
}
export const REACH = 3;          // ejecta drawn to three radii

/** `bare`: without its rays, which the height does not ask for. */
export function make(c: V3, D: number, n1: number, l: CraterLaw, id: number, bare = false): Crater {
  const s = shape(D, l);
  return { size: D / 1000 * 18 / (transition(l) / 1000), c, R: D / 2, n1, depth: s.depth, rim: s.rim, complex: s.complex, left: wearLeft(wear(n1, D, l)), fill: l.wet ? smooth(l.wet[0], l.wet[1], n1) * (0.35 + 0.5 * ((id >>> 10) & 1023) / 1023) : 0,
    fresh: bare ? 0 : exact.exp(-n1 / Math.min(PER_GYR * 0.7, 0.06 * lifetime(D, l))) * smooth(30, 1500, D), id, ph: (id & 1023) / 163 };
}

/** Diameter with the production law's own slope inside an octave. */
function draw(D: number, u: number, l: CraterLaw): number {
  const a = production(D / 1000, l.mars), b = production(2 * D / 1000, l.mars), k = exact.log2(a / b);
  return D * exact.pow(1 - u * (1 - exact.pow(2, -k)), -1 / k);
}

export const TOP = exact.two(18);      // octaves from 262 km up are one list for the whole body
/** The large craters and basins of a body. */
export function basins(R: number, n1: number, l: CraterLaw, seed: number, dmax = 0.8 * R): Crater[] {
  const out: Crater[] = [], area = 4 * Math.PI * R * R;
  for (let D = TOP, o = 0; D < dmax; D *= 2, o++) {
    const r = new Rand(hash4(o, 77, 5, seed));
    for (let k = r.poisson(density(D, n1, l) * area); k > 0; k--) {
      const d = draw(D, r.u(), l); if (d > dmax) continue;
      out.push(make(scale(r.dir(), R), d, r.u() * Math.min(n1, lifetime(D * 1.35, l)), l, hash4(k, o, 9, seed)));
    }
  }
  return out;
}

/** One octave of the lattice that craters are strewn on: what is the same for all its cells. The cell is 2 REACH radii of the octave's largest crater, so at most 8 cells hold one point. */
export interface Octave { D: number; o: number; S: number; h: number; mean: number; /** exposure of the oldest that still shows */ oldest: number; share: number; power: number }
export function octaves(R: number, n1: number, l: CraterLaw, dmin: number): Octave[] {
  const out: Octave[] = [];
  for (let D = TOP / 2, o = 18; D >= Math.max(dmin, l.dmin) && D > 0.01; D /= 2, o--) {
    if (D > R) continue;
    const S = Math.min(2 * (REACH * D), R / 2), h = S / 2;
    // The shell |r - R| < h/... of the cells is flattened onto the sphere: uniform in area when thin.
    const mean = density(D, n1, l) * S * S * S / (2 * h);
    if (mean <= 0) continue;
    const k = exact.log2(production(D / 1000, l.mars) / production(2 * D / 1000, l.mars));
    out.push({ D, o, S, h, mean, oldest: Math.min(n1, lifetime(D * 1.35, l)), share: 1 - exact.pow(2, -k), power: -1 / k });
  }
  return out;
}
/** A crater by place, width, exposure and name, before its shape is worked out. */
export interface Strewn { v: V3; d: number; n1: number; id: number; made?: Crater }
/** The craters of one cell. */
export function cell(q: Octave, x: number, y: number, z: number, R: number, l: CraterLaw, seed: number): Strewn[] {
  const out: Strewn[] = [], { S, h } = q, mr = exact.hypot((x + 0.5) * S, (y + 0.5) * S, (z + 0.5) * S);
  if (Math.abs(mr - R) > h + 0.87 * S) return out;
  const id = hash4(x, y, z, seed + q.o * 7919), r = new Rand(id);
  for (let k = r.poisson(q.mean); k > 0; k--) {
    const p: V3 = [(x + r.u()) * S, (y + r.u()) * S, (z + r.u()) * S], u = r.u(), a = r.u();
    const pr = len(p); if (Math.abs(pr - R) > h) continue;
    const d = q.D * exact.pow(1 - u * q.share, q.power);
    if (d >= l.dmin) out.push({ v: scale(p, R / pr), d, n1: a * q.oldest, id: hash4(id | 0, k, q.o, 3) });
  }
  return out;
}
/** Every crater from TOP down to dmin whose ejecta touch the ball (c, rad) on a sphere of radius R. */
export function gather(c: V3, rad: number, R: number, n1: number, l: CraterLaw, seed: number, dmin: number, out: Crater[], reaches = REACH): void {
  for (const t of octaves(R, n1, l, dmin)) {
    const { D, S, h } = t, q = rad + reaches * D;
    const x0 = Math.floor((c[0] - q - h) / S), x1 = Math.floor((c[0] + q + h) / S), y0 = Math.floor((c[1] - q - h) / S), y1 = Math.floor((c[1] + q + h) / S), z0 = Math.floor((c[2] - q - h) / S), z1 = Math.floor((c[2] + q + h) / S);
    for (let z = z0; z <= z1; z++) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++)
      for (const k of cell(t, x, y, z, R, l, seed)) if (!(exact.hypot(k.v[0] - c[0], k.v[1] - c[1], k.v[2] - c[2]) > q)) out.push(make(k.v, k.d, k.n1, l, k.id));
  }
}

/** Craters dug by blocks thrown out of a larger one: chains and clusters along rays, 2 to 6 radii out. Shallow, and of
 *  the parent's age. Numbers and sizes: largest about 4 % of the parent (Allen 1979, PRIOR); slope -4 (PRIOR). */
export function secondaries(k: Crater, l: CraterLaw, R: number, c: V3, rad: number, dmin: number, out: Crater[]): void {
  if (throws(k, dmin)) for (const t of thrown(k, R, dmin, c, rad)) if (!(exact.hypot(t.v[0] - c[0], t.v[1] - c[1], t.v[2] - c[2]) > rad + 1.5 * t.d)) { const s = makeThrown(t, l); s.fresh *= 0.3; out.push(s); }
}
export const throws = (k: Crater, dmin: number) => !(k.left < 0.35 || k.size < 25 || 0.04 * (2 * k.R) < dmin);
/** Their shape: shallower than what falls from the sky. */
export function makeThrown(t: Strewn, l: CraterLaw, bare = false): Crater { const s = make(t.v, t.d, t.n1, l, t.id, bare); s.depth *= 0.6; s.rim *= 0.7; return s; }
/** Those of one crater whose ground may touch the ball (c, rad), and some more. Of a cluster that cannot, the draws are taken and nothing is worked out. */
export function thrown(k: Crater, R: number, dmin: number, c: V3, rad: number): Strewn[] {
  const D = 2 * k.R, out: Strewn[] = [], r = new Rand(hash4(k.id | 0, 5, 5, 77)), n = scale(k.c, 1 / len(k.c)), e = exact.hypot(n[0], n[1]) || 1, E: V3 = [-n[1] / e, n[0] / e, 0], N: V3 = [-n[2] * n[0] / e, -n[2] * n[1] / e, e];
  for (let q = 0; q < 90; q++) {
    const a = 6.2832 * r.u(), r0 = 2 + 3.8 * exact.pow(r.u(), 1.3), m = 4 + Math.floor(14 * r.u()), run = 0.05 + 0.5 * exact.sq(r.u()), turn = 0.25 * r.n(), big = 0.014 + 0.026 * exact.sq(r.u());
    // Distances on the plane at the crater only shrink on the sphere. A normal draw is never over 6.67: its first number is 2^-32 at least.
    const tm = r0 + run / 2, xm = k.R * tm * exact.cos(a) / R, ym = k.R * tm * exact.sin(a) / R, mid: V3 = [n[0] + E[0] * xm + N[0] * ym, n[1] + E[1] * xm + N[1] * ym, n[2] + E[2] * xm + N[2] * ym], ml = R / len(mid);
    const most = k.R * (run / 2 + 0.134 + (r0 + run + 0.134) * (0.2 * Math.abs(turn) + 0.081 / r0)) + 1.5 * D * big * Math.sqrt(3 / r0) + rad + 1;
    if (exact.hypot(mid[0] * ml - c[0], mid[1] * ml - c[1], mid[2] * ml - c[2]) > most) { r.skip(5 * m); continue; }
    for (let i = 0; i < m; i++) {
      const d = D * big * exact.pow(1 - r.u() * 0.75, 1.2) * Math.sqrt(3 / r0), t = r0 + run * i / m + 0.02 * r.n(), b = a + turn * 0.2 * i / m + 0.012 * r.n() / r0; if (d < dmin) continue;
      const x = k.R * t * exact.cos(b) / R, y = k.R * t * exact.sin(b) / R, p: V3 = [n[0] + E[0] * x + N[0] * y, n[1] + E[1] * x + N[1] * y, n[2] + E[2] * x + N[2] * y];
      out.push({ v: scale(p, R / len(p)), d, n1: k.n1 * 0.999, id: hash4(q, i, 6, k.id | 0) });
    }
  }
  return out;
}

/** Running state at one point: height, exposure of the ground, ray brightness, and the younger craters covering it. */
export interface Ground { h: number; n1: number; fresh: number; /** broken rock of rims and the ground next to them, 0 to 1 */ rubble: number; cover: number[]; /** only height and cover are wanted: the rest is not worked out */ bare?: boolean }

/** Adds one crater to a point at distance d. Craters come largest first, so what is already there is broader. */
export function stamp(k: Crater, d: number, along: V3, texel: number, g: Ground, base: number): void {
  let r = d / k.R;
  if (r >= REACH) return;
  // Ground remade since this crater formed does not show it. Continuous, so no cliffs along the younger edge.
  let w = shown(k.R * 2, texel) * (1 - smooth(0.92, 1.08, k.n1 / base));
  for (let i = 0; i < g.cover.length && w > 0; i += 2) if (g.cover[i + 1]! < k.n1) w *= 1 - g.cover[i]!;
  if (w <= 0) return;
  // Directions round the crater as a point on a circle, so nothing jumps where an angle would wrap.
  const f = k.left, D = k.depth, H = k.rim, cx = k.complex, I = k.id | 0, det = shown(k.R * 0.12, texel) * (1 - k.fill), r0 = r;
  const big = smooth(130, 230, k.size), basin = smooth(300, 500, k.size), worn = sat((1 - f) * 1.25);
  if (r < 1.7 || basin > 0 || k.fill > 0 || (det > 0 && r < 2.4) || !g.bare) exact.turn(angle(k, along) / 6.283185307179586, ROUND);
  const ca = ROUND.c, sa = ROUND.s;
  // outline: broad bends, and in large craters bites where the wall slid
  const inner = 1 - smooth(1.15, 1.7, r), outer = smooth(0.25, 0.7, r);
  if (inner > 0 && outer > 0) {
    let bend = 0.03 * noise(ca * 1.1, sa * 1.1, k.ph, I) + 0.02 * noise(ca * 2.6, sa * 2.6, k.ph, I + 1);
    if (cx * det > 0) bend += cx * det * (1 - 0.75 * big) * (0.05 * bite(noise(ca * 5, sa * 5, k.ph, I + 2)) + 0.022 * bite(noise(ca * 12, sa * 12, k.ph, I + 3)));
    r /= 1 + bend * inner * outer;
  }
  let z: number;
  // Worn to the plain bowl: nothing of the sharp shape is left in the height.
  if (worn === 1) z = 0;
  else if (r < 1) {
    const floor = 0.6 * cx + 0.12 * big, t = r <= floor ? 0 : (r - floor) / (1 - floor);
    let wall = cx > 0 ? mix(t * t, 0.72 * t + 0.28 * t * t * t, cx) : t * t;
    if (cx > 0.02 && t > 0) {
      // terraces: slid blocks, three to five deep, each only part of the way round, treads leaning back
      const u = t + 0.1 * noise(ca * 3.2, sa * 3.2, t * 1.6 + k.ph, I + 5) + 0.045 * noise(ca * 9, sa * 9, t * 3 + k.ph, I + 6), n = 4, v = Math.max(u, 0) * n, i = Math.floor(v), g = v - i, step = (i + (g < 0.6 ? -0.1 * g / 0.6 : -0.1 + 1.1 * smooth(0.6, 1, g))) / n, there = sat(0.75 + 0.5 * noise(ca * 2.5, sa * 2.5, i * 3.7 + k.ph, I + 7));
      wall = mix(wall, Math.min(step, 1), cx * there * 0.85 * (1 - big) * det * smooth(0, 0.12, t) * smooth(1, 0.9, t));
    }
    z = H - D + D * wall; if (big > 0 && det > 0 && t > 0) z += D * 0.1 * big * det * smooth(0, 0.2, t) * smooth(1.02, 0.85, t) * (noise(r * ca * 7, r * sa * 7, k.ph, I + 21) + 0.5 * noise(r * ca * 17, r * sa * 17, k.ph, I + 22));      // basin walls: slumped massifs, not neat steps
    if (cx > 0.02) {
      const X = r * ca, Y = r * sa, on = cx * shown(k.R * 0.3, texel) * (1 - k.fill);
      // middle: a cluster of blocks heaved up, which opens into a ring in the largest
      const rough = 0.5 + 0.5 * noise(X * 9, Y * 9, k.ph, I + 8) * det, ringR = 0.5, ring = exact.exp(-(exact.sq((r - ringR - 0.05 * noise(ca * 2, sa * 2, k.ph, I + 9)) / 0.075))) * sat(0.6 + 0.7 * noise(ca * 6, sa * 6, k.ph, I + 10));
      let pk = 0; for (let q = 0; q < 5; q++) { const h = hash4(q, 1, 2, I), px = ((h & 255) / 255 - 0.5) * 0.26, py = (((h >>> 8) & 255) / 255 - 0.5) * 0.26, w2 = 0.055 + 0.05 * ((h >>> 16) & 255) / 255, d = Math.sqrt(exact.sq(X - px) + exact.sq(Y - py)) / w2; if (d < 2.4) pk = Math.max(pk, exact.pow(Math.max(0, 1 - d / 2.4), 1.25) * (q ? 0.45 + 0.4 * (h >>> 24) / 255 : 1)); }
      z += D * on * (0.42 * (1 - big) * pk * (0.7 + 0.45 * rough) + 0.26 * big * ring * (0.6 + 0.6 * rough));
      // floor: smooth melt in the low parts, hummocks of broken rock near the walls and on one side
      const hum = smooth(0.18, 0.6, r + 0.25 * noise(X * 2.2, Y * 2.2, k.ph, I + 11)) * smooth(0.9, 0.7, r);
      if (det > 0) z += D * det * cx * hum * (0.011 * noise(X * 16, Y * 16, k.ph, I + 12) + 0.007 * noise(X * 37, Y * 37, k.ph, I + 13));
    } else if (det > 0) z += D * det * 0.02 * noise(ca * 7, sa * 7, r * 1.5, I + 14) * smooth(0.2, 0.7, r) * smooth(1, 0.9, r);
  } else {
    z = H * (1 / (r * r * r) - 1 / 27) / (1 - 1 / 27);
    // blanket: hummocks close in, then ridges that run outward
    if (det > 0 && r < 2.4) { const l = exact.log2(r); z += H * det * (1 - smooth(1.6, 2.4, r)) * smooth(1, 1.12, r) * (0.12 * noise(ca * 9, sa * 9, l * 5 + k.ph, I + 15) + 0.08 * noise(ca * 21, sa * 21, l * 7, I + 16)) / r; }
    if (basin > 0) z += basin * H * 0.55 * exact.exp(-(exact.sq((r - 1.42 - 0.05 * noise(ca * 2, sa * 2, k.ph, I + 17)) / 0.07))) * sat(0.6 + 0.5 * noise(ca * 5, sa * 5, k.ph, I + 18));
  }
  if (k.fill > 0 && worn < 1) {
    // Rain and rivers cut the rim down and lay it out on the floor, level: what is left is a shallow pan with a low, broken edge.
    const level = H - D * (1 - k.fill), q = 0.06 * D;
    z = 0.5 * (z + level + Math.sqrt(exact.sq(z - level) + q * q)) - 0.5 * q;
    if (z > 0) z *= 1 - k.fill * sat(0.8 + 0.6 * noise(ca * 2.2, sa * 2.2, k.ph, I + 23) + 0.35 * noise(ca * 6, sa * 6, k.ph, I + 24));
  }
  // fully worn shape: a bowl that has lost no volume, z = -(1 - s) exp(-s), s = (r / 0.8)^2
  const s = exact.sq(r / 0.8), old = -(1 - s) * exact.exp(-s) * D * (1 - 0.35 * k.complex);
  g.h += w * f * (z * (1 - worn) + old * worn);
  if (r > 0.8 && !g.bare) g.rubble = Math.max(g.rubble, w * f * (1 - k.fill) * smooth(0.8, 0.97, r) * smooth(2, 1.05, r + 0.25 * noise(ca * 5, sa * 5, k.ph, I + 25) * (r - 0.8)));
  if (r < 1.6) { const c = (1 - smooth(1.0, 1.6, r)) * w; g.cover.push(c, k.n1); g.n1 = g.n1 + (Math.min(g.n1, k.n1) - g.n1) * c; }
  // bright rays: fresh rock from below the churned soil, so only from craters deep enough, and only while young
  if (k.fresh > 0.02 && !g.bare) {
    r = r0; const ray = r < 1.1 ? 1 : 0.5 + 0.5 * noise(ca * 6, sa * 6, k.ph + r * 0.25, I) + 0.2 * noise(ca * 17, sa * 17, k.ph + r * 0.6, I + 20);
    g.fresh += w * k.fresh * (r < 1 ? 1 : (r < 1.1 ? 1 : mix(0.25, 1, smooth(0.35, 0.8, ray))) * exact.pow(r, -2.2) * (1 - smooth(2.2, REACH, r)));
  }
}
const ROUND = { s: 0, c: 0 };
let ax: V3 = [0, 0, 0], lastA = 0; let lastK: Crater | null = null, lx = 0, ly = 0, lz = 0;
function angle(k: Crater, v: V3): number {
  if (k === lastK && v[0] === lx && v[1] === ly && v[2] === lz) return lastA;
  lastK = k; lx = v[0]; ly = v[1]; lz = v[2];
  const n = k.c, rl = len(n);
  // east and north at the crater
  const e = exact.hypot(n[0], n[1]) || 1; ax = [-n[1] / e, n[0] / e, 0];
  const ny: V3 = [-n[2] * n[0] / (e * rl), -n[2] * n[1] / (e * rl), e / rl];
  lastA = exact.atan2(dot(v, ny), dot(v, ax));
  return lastA;
}

/** Mean square slope of craters too small for the texel, on ground of this exposure. */
export function lostCraterSlope(texel: number, n1: number, l: CraterLaw): number {
  // it changes slowly with exposure: kept at steps of 3 %, read between them
  if (n1 <= 1e-9) return 0;
  let memo = slopeMemo.get(l); if (!memo) slopeMemo.set(l, memo = new Map());
  let row = memo.get(texel); if (!row) memo.set(texel, row = new Map());
  const x = exact.log(n1) / 0.03, i = Math.floor(x), at = (k: number) => { let v = row!.get(k); if (v === undefined) row!.set(k, v = lostSlope(texel, exact.exp(k * 0.03), l)); return v; };
  return mix(at(i), at(i + 1), x - i);
}
const slopeMemo = new Map<CraterLaw, Map<number, Map<number, number>>>();
function lostSlope(texel: number, n1: number, l: CraterLaw): number {
  let s = 0;
  for (let D = exact.two(Math.floor(exact.log2(texel * 4))); D >= Math.max(l.dmin, 0.02); D /= 2) {
    const w = shown(1.35 * D, texel), n = density(D, n1, l);
    const sh = shape(1.35 * D, l), sl = sh.depth / (0.68 * D);       // depth over radius
    s += (1 - w * w) * Math.min(1, n * Math.PI * exact.sq(0.68 * D)) * 0.35 * sl * sl;
  }
  return s;
}
