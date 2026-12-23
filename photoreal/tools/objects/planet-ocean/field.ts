// The moving surface. Several tiles, each a Fourier sum of some 34,000 waves in its own range of sizes (at 512 squared), hold height,
// sideways displacement, slopes and their spread in mip levels. The sea is not the repeated tile: every place reads three
// patches of it, each with its own offset, mirror and turn toward the local wind, blended so that the variance is kept.
// For Gaussian waves that blend is exact in histogram. Strength follows the local wind per band.
import { clamp, hash4, Rand, smooth } from '../planet-surfaces/core.ts';
import { fft2 } from './fft.ts';
import { type Liquid, type SeaState, type Swell, bandOf, cosine2s, curvature, omega, shape, spreading, swellB } from './spectrum.ts';
import { type Winds, readWind, wr } from './winds.ts';

export interface Band {
  n: number; /** tile side, m */ L: number; k0: number; k1: number; /** patch lattice, m */ S: number; swell: number; seed: number; /** 0: follows the slow wind only; 1: every gust */ quick: number;
  /** slope variance along and across the wind when the tile is seen whole, at the reference wind */ up: number; cross: number;
  /** per level: offsets into geo (4 a texel: h, Dx, Dy, -) and light (8: sx, sy, Dxx, Dyy, Dxy, qxx, qxy, qyy) */ lv: { n: number; g: number; l: number }[]; geo: Float32Array; light: Float32Array; /** strength over the reference at wind i/2 m/s */ gain: Float32Array;
}
export interface Sea { state: SeaState; swells: Swell[]; dir: number; seed: number; bands: Band[]; depth: number; /** slope variance of waves finer than all tiles, by wind i/2 */ tail: Float32Array; /** share of the variance along the wind */ along: number; choppy: number; Hs: number; kp: number }
export const NU = 141;
const shared = (n: number) => new Float32Array(new SharedArrayBuffer(4 * n));

/** Lays out the tiles for a sea. `dir`: direction the wind blows to, rad from local x. */
export function planSea(state: SeaState, dir: number, seed: number, swells: Swell[] = [], o: { bands?: number; n?: number; finest?: number; choppy?: number } = {}): Sea {
  const q = shape(state), N = o.bands ?? 5, n = o.n ?? 512, kA = 0.36 * q.kp, kB = 2 * Math.PI / (o.finest ?? 0.014), r = (kB / kA) ** (1 / N), bands: Band[] = [], U0 = Math.max(state.U, 0.5);
  const make = (L: number, a: number, b: number, m: number, sw: number): Band => { const lv: Band['lv'] = []; let g = 0, l = 0; for (let s = m; s >= 8; s >>= 1) { lv.push({ n: s, g, l }); g += 4 * s * s; l += 8 * s * s; } return { n: m, L, k0: a, k1: b, S: sw < 0 ? 3.6 * 2 * Math.PI / a : 0.55 * L, swell: sw, seed: hash4(seed, bands.length, sw, 9), quick: 0, up: 0, cross: 0, lv, geo: shared(g), light: shared(l), gain: shared(NU).fill(1) }; };
  for (let i = 0; i < N; i++) { const a = kA * r ** i, b = a * r, B = make((n >= 512 ? 16 : n >= 256 ? 8 : 5) * 2 * Math.PI / a, a, b, n, -1), m = bandOf(shape({ ...state, U: U0 }), a, b).m2; B.quick = clamp(1 - Math.log(2 * Math.PI / Math.sqrt(a * b) / 0.5) / Math.log(60), 0, 1); for (let u = 0; u < NU; u++) B.gain[u] = Math.min(Math.sqrt(bandOf(shape({ ...state, U: Math.max(u / 2, 0.2) }), a, b).m2 / Math.max(m, 1e-12)), 8); bands.push(B); }
  swells.forEach((w, i) => { const ks = 2 * Math.PI / w.L; bands.push(make(9.3 * w.L, ks * 0.45, ks * 2.2, Math.min(n, 256), i)); });
  const tail = shared(NU); for (let u = 0; u < NU; u++) tail[u] = bandOf(shape({ ...state, U: Math.max(u / 2, 0.2) }), kB, q.km * 8).m2 + 1e-5;
  const e = bandOf(q, kA, kB); let hs2 = e.m0; for (const w of swells) hs2 += w.Hs * w.Hs / 16; return { state, swells, dir, seed, bands, depth: state.depth, tail, along: 0.56, choppy: o.choppy ?? 1, Hs: 4 * Math.sqrt(hs2), kp: q.kp };
}
/** Fills the tiles for time t. Pool task: one index is one band. */
export function fillBand(a: { sea: Sea; t: number }, i0: number, i1: number): void { for (let i = i0; i < i1; i++) fill(a.sea, a.sea.bands[i]!, a.t); }
/** Short waves ride on long ones and lose part of their own sharpening; without this their crests turn to wire. */
const soft = (k: number) => 1 - 0.62 * smooth(1.2, 10, k);
const amps = new Map<number, Float64Array>();
/** Random amplitudes c_k of waves running along +k; depend on seed and place in the spectrum only. */
function amplitudes(s: Sea, b: Band): Float64Array {
  const key = b.seed; let A = amps.get(key); if (A) return A; const n = b.n, q = shape(s.state), dk = 2 * Math.PI / b.L, r = new Rand(b.seed); A = new Float64Array(2 * n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const g1 = r.n(), g2 = r.n(), kx = dk * (i < n / 2 ? i : i - n), ky = dk * (j < n / 2 ? j : j - n), k = Math.hypot(kx, ky); if (k < b.k0 || k >= b.k1) continue; const th = Math.atan2(ky, kx), B = b.swell < 0 ? curvature(q, k) * cosine2s(spreading(q, k), th) : swellB({ ...s.swells[b.swell]!, dir: 0 }, k, th), sd = Math.sqrt(B / k ** 4) * dk; A[2 * (j * n + i)] = sd * g1; A[2 * (j * n + i) + 1] = sd * g2; }
  if (amps.size > 24) amps.clear(); amps.set(key, A); return A;
}
function fill(s: Sea, b: Band, t: number): void {
  const n = b.n, A = amplitudes(s, b), N = n * n, dk = 2 * Math.PI / b.L, P = Array.from({ length: 4 }, () => [new Float64Array(N), new Float64Array(N)] as const), lam = s.choppy;
  let used = 0; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const o = j * n + i, m = ((n - j) % n) * n + (n - i) % n; const a0 = A[2 * o]!, a1 = A[2 * o + 1]!, c0 = A[2 * m]!, c1 = -A[2 * m + 1]!; if (!a0 && !c0) continue; const fj = j < n / 2 ? j : j - n, kx = dk * (i < n / 2 ? i : i - n), ky = dk * fj, k = Math.hypot(kx, ky), w = omega(s.state.liquid, k, s.depth), c = Math.cos(w * t), d = Math.sin(w * t); used = Math.max(used, Math.abs(fj));
    // h(k) = (c_k e^-iwt + conj(c_-k) e^iwt) / 2
    const hr = 0.5 * (a0 * c + a1 * d + c0 * c - c1 * d), hi = 0.5 * (a1 * c - a0 * d + c1 * c + c0 * d), th = Math.tanh(Math.min(k * s.depth, 20)), e = lam * soft(k) / (k * th);
    // pairs X + iY of real fields: X = (Xr, Xi), so sum = (Xr - Yi, Xi + Yr)
    const put = (p: number, xr: number, xi: number, yr: number, yi: number) => { P[p]![0][o] = xr - yi; P[p]![1][o] = xi + yr; };
    put(0, hr, hi, -kx * e * hi, kx * e * hr); put(1, -ky * e * hi, ky * e * hr, -kx * hi, kx * hr); put(2, -ky * hi, ky * hr, -kx * kx * e * hr, -kx * kx * e * hi); put(3, -ky * ky * e * hr, -ky * ky * e * hi, -kx * ky * e * hr, -kx * ky * e * hi);
  }
  for (const p of P) fft2(p[0], p[1], n, 1, used); const G = b.geo, Q = b.light, [p0, p1, p2, p3] = P;
  for (let o = 0; o < N; o++) { const g = 4 * o, l = 8 * o, sx = p1![1][o]!, sy = p2![0][o]!; G[g] = p0![0][o]!; G[g + 1] = p0![1][o]!; G[g + 2] = p1![0][o]!; Q[l] = sx; Q[l + 1] = sy; Q[l + 2] = p2![1][o]!; Q[l + 3] = p3![0][o]!; Q[l + 4] = p3![1][o]!; Q[l + 5] = sx * sx; Q[l + 6] = sx * sy; Q[l + 7] = sy * sy; }
  for (let v = 1; v < b.lv.length; v++) { const a = b.lv[v - 1]!, c = b.lv[v]!; for (const [M, st, oa, oc] of [[G, 4, a.g, c.g], [Q, 8, a.l, c.l]] as const) for (let j = 0; j < c.n; j++) for (let i = 0; i < c.n; i++) for (let x = 0; x < st; x++) { const r = oa + (2 * j * a.n + 2 * i) * st + x; M[oc + (j * c.n + i) * st + x] = 0.25 * (M[r]! + M[r + st]! + M[r + a.n * st]! + M[r + a.n * st + st]!); } }
}
/** Fills `up` and `cross` once from the finished tiles. */
export function measure(s: Sea): void { for (const b of s.bands) { const l = b.lv[b.lv.length - 1]!, N = l.n * l.n; let a = 0, c = 0; for (let i = 0; i < N; i++) { a += b.light[l.l + 8 * i + 5]!; c += b.light[l.l + 8 * i + 7]!; } b.up = a / N; b.cross = c / N; } }

// ---- reading. One patch corner: turn, mirror and offset, kept in a small table.
const TAB = 4096, tabs = new Map<number, { id: Int32Array; v: Float64Array; stamp: number }>();
export function forget(): void { tabs.clear(); }
const pc = new Float64Array(18), pw = new Float64Array(3);
/** Three corners of the triangle lattice around x, y: pc = cos, sin, mirror, offset x, y (tile units), -; pw = weights with sum of squares 1. */
function corners(s: Sea, b: Band, W: Winds, x: number, y: number): void {
  let T = tabs.get(b.seed); if (!T) { T = { id: new Int32Array(2 * TAB).fill(0x7fffffff), v: new Float64Array(6 * TAB), stamp: 0 }; tabs.set(b.seed, T); }
  const S = b.S, v = y / (S * 0.8660254037844386), u = x / S - 0.5 * v, i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, up = f + g < 1; let sum = 0;
  for (let c = 0; c < 3; c++) {
    const I = i + (c === 0 ? (up ? 0 : 1) : c === 1 ? (up ? 1 : 0) : 0) , J = j + (c === 0 ? (up ? 0 : 1) : c === 1 ? (up ? 0 : 1) : (up ? 1 : 0)), II = c === 2 && !up ? i + 1 : I;
    let w = c === 0 ? (up ? 1 - f - g : f + g - 1) : c === 1 ? (up ? f : 1 - f) : up ? g : 1 - g; w = w * w * (3 - 2 * w); pw[c] = w; sum += w * w;
    const h = hash4(II, J, b.seed, 5), q = h & (TAB - 1); if (T.id[2 * q] !== II || T.id[2 * q + 1] !== J) {
      T.id[2 * q] = II; T.id[2 * q + 1] = J; const cx = (II + 0.5 * J) * S, cy = J * S * 0.8660254037844386, r = new Rand(h); let a = s.dir; if (b.swell >= 0) a = s.swells[b.swell]!.dir; else { readWind(W, cx, cy); a = Math.atan2(wr.y, wr.x); } a += 0.10 * r.n() * (b.swell < 0 ? 1 : 0.5); const mir = r.u() < 0.5 ? -1 : 1, z = 6 * q;
      const co = Math.cos(a), si = Math.sin(a), qx = co * cx + si * cy, qy = mir * (-si * cx + co * cy); T.v[z] = co; T.v[z + 1] = si; T.v[z + 2] = mir; T.v[z + 3] = r.u() - qx / b.L; T.v[z + 4] = r.u() - qy / b.L;
    }
    for (let z = 0; z < 5; z++) pc[6 * c + z] = T.v[6 * q + z]!;
  }
  const k = 1 / Math.sqrt(sum); pw[0] = pw[0]! * k; pw[1] = pw[1]! * k; pw[2] = pw[2]! * k;
}
const gainAt = (b: Band) => { if (b.swell >= 0) return 1; const U = wr.U + (wr.G - wr.U) * b.quick, u = clamp(U * 2, 0, NU - 1.001), i = u | 0; const g = b.gain[i]! + (b.gain[i + 1]! - b.gain[i]!) * (u - i); return g * (1 - (1 - 0.35) * wr.film * b.quick); };
export const geoOut = { h: 0, x: 0, y: 0 };
/** Height and sideways displacement at rest place x, y, leaving out what is finer than fp. Wind must have been read into `wr` for x, y; it is read here. */
export function geometry(s: Sea, W: Winds, x: number, y: number, fp: number): void {
  let h = 0, X = 0, Y = 0; readWind(W, x, y); const U = wr.U, Gu = wr.G, fl = wr.film; for (const b of s.bands) {
    const tx = b.L / b.n, lod = Math.log2(Math.max(fp / tx, 1)), top = b.lv.length - 1; if (2 * Math.PI / b.k0 < 1.5 * fp) continue; if (lod >= top) continue; wr.U = U; wr.G = Gu; wr.film = fl; const g = gainAt(b); if (g * g * (b.up + b.cross) / (b.k0 * b.k0) < 1e-10) continue; corners(s, b, W, x, y);
    const v0 = lod | 0, f = lod - v0; for (let c = 0; c < 3; c++) {
      const w0 = pw[c]! * g; if (w0 < 1e-4) continue; const o = 6 * c, co = pc[o]!, si = pc[o + 1]!, m = pc[o + 2]!, tu = (co * x + si * y) / b.L + pc[o + 3]!, tv = m * (-si * x + co * y) / b.L + pc[o + 4]!; let H = 0, A = 0, B = 0;
      for (let z = 0; z < 2; z++) { const wz = z ? f : 1 - f; if (wz <= 0) continue; const l = b.lv[v0 + z]!, n = l.n, px = (tu - Math.floor(tu)) * n - (v0 + z ? 0.5 - 0.5 / (1 << (v0 + z)) : 0) + n, py = (tv - Math.floor(tv)) * n - (v0 + z ? 0.5 - 0.5 / (1 << (v0 + z)) : 0) + n, i = px | 0, j = py | 0, p = px - i, q = py - j, i0 = i & (n - 1), i1 = (i + 1) & (n - 1), j0 = (j & (n - 1)) * n, j1 = ((j + 1) & (n - 1)) * n, D = b.geo, a = l.g + 4 * (j0 + i0), bb = l.g + 4 * (j0 + i1), cc = l.g + 4 * (j1 + i0), d = l.g + 4 * (j1 + i1), wa = wz * (1 - p) * (1 - q), wb = wz * p * (1 - q), wc = wz * (1 - p) * q, wd = wz * p * q;
        H += D[a]! * wa + D[bb]! * wb + D[cc]! * wc + D[d]! * wd; A += D[a + 1]! * wa + D[bb + 1]! * wb + D[cc + 1]! * wc + D[d + 1]! * wd; B += D[a + 2]! * wa + D[bb + 2]! * wb + D[cc + 2]! * wc + D[d + 2]! * wd; }
      B *= m; h += w0 * H; X += w0 * (co * A - si * B); Y += w0 * (si * A + co * B);
    }
  }
  geoOut.h = h; geoOut.x = X; geoOut.y = Y; wr.U = U; wr.G = Gu; wr.film = fl;
}
/** Slopes, stretch and the slope spread left out: sx, sy; xx, yy, xy of the displacement gradient; vxx, vxy, vyy. steep: stretch of the drawn long and middle waves only. */
export const lightOut = { sx: 0, sy: 0, xx: 0, yy: 0, xy: 0, vxx: 0, vxy: 0, vyy: 0, U: 0, G: 0, film: 0, dx: 1, dy: 0 };
export function slopes(s: Sea, W: Winds, x: number, y: number, fp: number): void {
  readWind(W, x, y); const U = wr.U, Gu = wr.G, fl = wr.film, wx = wr.x, wy = wr.y, O = lightOut; O.sx = O.sy = O.xx = O.yy = O.xy = O.vxx = O.vxy = O.vyy = 0; O.U = U; O.G = Gu; O.film = fl; const wl = Math.hypot(wx, wy) || 1, cw = wx / wl, sw = wy / wl; O.dx = cw; O.dy = sw;
  const plain = (a: number, c: number, co: number, si: number) => { O.vxx += a * co * co + c * si * si; O.vyy += a * si * si + c * co * co; O.vxy += (a - c) * co * si; };
  for (const b of s.bands) {
    wr.U = U; wr.G = Gu; wr.film = fl; const g = gainAt(b), g2 = g * g; if (g2 * (b.up + b.cross) < 1e-9) continue; const tx = b.L / b.n, lod = Math.log2(Math.max(fp / tx, 1)), top = b.lv.length - 1;
    if (2 * Math.PI / b.k0 < 1.2 * fp || lod >= top) { if (b.swell < 0) plain(b.up * g2, b.cross * g2, cw, sw); else { const a = s.swells[b.swell]!.dir; plain(b.up, b.cross, Math.cos(a), Math.sin(a)); } continue; }
    corners(s, b, W, x, y); const v0 = lod | 0, f = lod - v0;
    for (let c = 0; c < 3; c++) {
      const w0 = pw[c]! * g; if (w0 < 1e-4) continue; const o = 6 * c, co = pc[o]!, si = pc[o + 1]!, m = pc[o + 2]!, tu = (co * x + si * y) / b.L + pc[o + 3]!, tv = m * (-si * x + co * y) / b.L + pc[o + 4]!; let a0 = 0, a1 = 0, a2 = 0, a3 = 0, a4 = 0, a5 = 0, a6 = 0, a7 = 0;
      for (let z = 0; z < 2; z++) { const wz = z ? f : 1 - f; if (wz <= 0) continue; const l = b.lv[v0 + z]!, n = l.n, sh = v0 + z ? 0.5 - 0.5 / (1 << (v0 + z)) : 0, px = (tu - Math.floor(tu)) * n - sh + n, py = (tv - Math.floor(tv)) * n - sh + n, i = px | 0, j = py | 0, p = px - i, q = py - j, i0 = i & (n - 1), i1 = (i + 1) & (n - 1), j0 = (j & (n - 1)) * n, j1 = ((j + 1) & (n - 1)) * n, D = b.light;
        for (let t = 0; t < 4; t++) { const r = l.l + 8 * ((t & 2 ? j1 : j0) + (t & 1 ? i1 : i0)), w = wz * (t & 1 ? p : 1 - p) * (t & 2 ? q : 1 - q); a0 += w * D[r]!; a1 += w * D[r + 1]!; a2 += w * D[r + 2]!; a3 += w * D[r + 3]!; a4 += w * D[r + 4]!; a5 += w * D[r + 5]!; a6 += w * D[r + 6]!; a7 += w * D[r + 7]!; } }
      // spread left out = mean of squares less square of mean, then mirror and turn back
      let v1 = Math.max(a5 - a0 * a0, 0), v2 = (a6 - a0 * a1) * m, v3 = Math.max(a7 - a1 * a1, 0); a1 *= m; a4 *= m; const cc = co * co, ss = si * si, cs = co * si, w2 = w0 * w0;
      O.sx += w0 * (co * a0 - si * a1); O.sy += w0 * (si * a0 + co * a1); O.xx += w0 * (cc * a2 - 2 * cs * a4 + ss * a3); O.yy += w0 * (ss * a2 + 2 * cs * a4 + cc * a3); O.xy += w0 * (cs * (a2 - a3) + (cc - ss) * a4);
      O.vxx += w2 * (cc * v1 - 2 * cs * v2 + ss * v3); O.vyy += w2 * (ss * v1 + 2 * cs * v2 + cc * v3); O.vxy += w2 * (cs * (v1 - v3) + (cc - ss) * v2);
    }
  }
  const u = clamp(Gu * 2, 0, NU - 1.001), i = u | 0, tl = (s.tail[i]! + (s.tail[i + 1]! - s.tail[i]!) * (u - i)) * (1 - 0.75 * fl); plain(tl * s.along, tl * (1 - s.along), cw, sw); wr.U = U; wr.G = Gu; wr.film = fl;
}
void ({} as Liquid);
