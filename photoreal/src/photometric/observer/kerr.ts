/**
 * A camera carried freely near and inside a black hole, in 64-bit numbers. Port of tools/objects/relativity-2/hole.py
 * (branch cloud/relativity-2). Units G = c = M = 1; spin a along +z of the hole's own frame.
 *
 * Coordinates are Kerr-Schild (g = eta + f l l), regular through the horizon. A state is five four-vectors: position,
 * velocity and three axes, moved together by parallel transport, so the sky neither jumps nor turns by itself.
 */
export type State = Float64Array; // 5 x 4
type V4 = [number, number, number, number];

export const horizon = (a: number) => 1 + Math.sqrt(1 - a * a);
export const innerHorizon = (a: number) => 1 - Math.sqrt(1 - a * a);

interface Metric { r: number; f: number; l: V4; df: number[]; dl: number[][]; dr: number[] }

export function metric(x: number, y: number, z: number, a: number): Metric {
  const b = x * x + y * y + z * z - a * a, S = Math.sqrt(b * b + 4 * a * a * z * z);
  const r2 = b >= 0 ? 0.5 * (b + S) : 2 * a * a * z * z / (S - b), r = Math.sqrt(r2), A = r2 + a * a;
  const dr = [x * r / S, y * r / S, z * A / (r * S)];
  const D = r2 * r2 + a * a * z * z, f = 2 * r2 * r / D;
  const l: V4 = [1, (r * x + a * y) / A, (r * y - a * x) / A, z / r];
  const df: number[] = [], dl: number[][] = [];
  for (let i = 0; i < 3; i++) {
    const e = [+(i === 0), +(i === 1), +(i === 2)], d = dr[i]!;
    const dD = 4 * r2 * r * d + 2 * a * a * z * e[2]!;
    df.push((6 * r2 * d - f * dD) / D);
    dl.push([0, (d * x + r * e[0]! + a * e[1]! - 2 * r * d * l[1]) / A, (d * y + r * e[1]! - a * e[0]! - 2 * r * d * l[2]) / A,
      e[2]! / r - z * d / r2]);
  }
  return { r, f, l, df, dl, dr };
}

const vec = (s: State, k: number) => s.subarray(4 * k, 4 * k + 4);
export function dot(v: ArrayLike<number>, w: ArrayLike<number>, m: Pick<Metric, 'f' | 'l'>): number {
  const l = m.l;
  return -v[0]! * w[0]! + v[1]! * w[1]! + v[2]! * w[2]! + v[3]! * w[3]! + m.f *
    (l[0] * v[0]! + l[1] * v[1]! + l[2] * v[2]! + l[3] * v[3]!) * (l[0] * w[0]! + l[1] * w[1]! + l[2] * w[2]! + l[3] * w[3]!);
}
const metricAt = (s: State, a: number) => metric(s[1]!, s[2]!, s[3]!, a);
export const radius = (s: State, a: number) => metricAt(s, a).r;

/** Slopes of a state: dx = u, dv = -Gamma(u, v) for the velocity and each axis. */
function slopes(s: State, a: number, o: State) {
  const { f, l, df, dl } = metricAt(s, a), u = vec(s, 1);
  o.set(u, 0);
  let lu = 0, udf = 0;
  const udl = [0, 0, 0, 0];
  for (let m = 0; m < 4; m++) lu += l[m]! * u[m]!;
  for (let i = 0; i < 3; i++) { udf += u[i + 1]! * df[i]!; for (let m = 0; m < 4; m++) udl[m]! += u[i + 1]! * dl[i]![m]!; }
  for (let k = 1; k < 5; k++) {
    const v = vec(s, k), vdl = [0, 0, 0, 0], dlu = [0, 0, 0], dlv = [0, 0, 0], G = [0, 0, 0, 0];
    let lv = 0, vdf = 0, ud = 0, vd = 0, g = 0;
    for (let m = 0; m < 4; m++) lv += l[m]! * v[m]!;
    for (let i = 0; i < 3; i++) {
      vdf += v[i + 1]! * df[i]!;
      for (let m = 0; m < 4; m++) { vdl[m]! += v[i + 1]! * dl[i]![m]!; dlu[i]! += dl[i]![m]! * u[m]!; dlv[i]! += dl[i]![m]! * v[m]!; }
    }
    for (let m = 0; m < 4; m++) { ud += udl[m]! * v[m]!; vd += vdl[m]! * u[m]!; }
    for (let m = 0; m < 4; m++) {
      G[m] = 0.5 * (udf * l[m]! * lv + f * (udl[m]! * lv + l[m]! * ud) + vdf * l[m]! * lu + f * (vdl[m]! * lu + l[m]! * vd));
      if (m) G[m]! -= 0.5 * (df[m - 1]! * lu * lv + f * (dlu[m - 1]! * lv + lu * dlv[m - 1]!));
    }
    for (let m = 0; m < 4; m++) g += (m ? l[m]! : -l[0]) * G[m]!;
    G[0] = -G[0]!;
    for (let m = 0; m < 4; m++) o[4 * k + m] = -(G[m]! - f * (m ? l[m]! : -l[0]) * g);
  }
}

/** Unit length and right angles, to rounding. */
export function tidy(s: State, a: number) {
  const m = metricAt(s, a), u = vec(s, 1), n = Math.sqrt(-dot(u, u, m));
  for (let i = 0; i < 4; i++) u[i]! /= n;
  for (let k = 2; k < 5; k++) {
    const v = vec(s, k), p = dot(v, u, m);
    for (let i = 0; i < 4; i++) v[i]! += p * u[i]!;
    for (let j = 2; j < k; j++) { const w = vec(s, j), q = dot(v, w, m); for (let i = 0; i < 4; i++) v[i]! -= q * w[i]!; }
    const z = Math.sqrt(dot(v, v, m));
    for (let i = 0; i < 4; i++) v[i]! /= z;
  }
}

/** A free camera at (r, theta, phi) with energy E and axial angular momentum L per mass. Axes: 0 out, 1 south, 2 round with the spin. */
export function freeCamera(r: number, theta: number, a = 0, { E = 1, L = 0, phi = 0, inward = true } = {}): State {
  const c = Math.cos(theta), s = Math.sin(theta), Sg = r * r + a * a * c * c, D = r * r - 2 * r + a * a;
  const P = E * (r * r + a * a) - a * L, K = (a * E * s - L / s) ** 2 + a * a * c * c;
  const rr = -Math.sqrt(Math.max(P * P - D * (K + r * r), 0)) * (inward ? 1 : -1);
  const q = (K + r * r) / (P - rr), vd = a * (L - a * E * s * s) + (r * r + a * a) * q, pd = L / (s * s) - a * E + a * q;
  const cp = Math.cos(phi), sp = Math.sin(phi);
  const push = (rd: number, td: number, fd: number, tk: number): V4 => {
    const re = rd * s + r * c * td - a * s * fd, im = a * c * td + r * s * fd;
    return [tk, re * cp - im * sp, re * sp + im * cp, rd * c - r * s * td];
  };
  const out = new Float64Array(20);
  out.set([0, s * (r * cp - a * sp), s * (r * sp + a * cp), r * c], 0);
  out.set(push(rr / Sg, 0, pd / Sg, (vd - rr) / Sg), 4);
  out.set(push(1, 0, 0, 0), 8);
  out.set(push(0, 1 / r, 0, 0), 12);
  out.set(push(0, 0, 1 / (r * s), 0), 16);
  tidy(out, a);
  return out;
}

/** Carry a state for proper time `span`, stopping at radius `stop`. Returns the time used. */
export function carry(s: State, a: number, span: number, stop = 0.05, eps = 0.02): number {
  const k = Array.from({ length: 4 }, () => new Float64Array(20)), q = new Float64Array(20);
  let t = 0;
  for (let n = 0; n < 400000 && t < span; n++) {
    const { r, dr } = metricAt(s, a);
    if (r <= stop * (1 + 1e-9)) break;
    const w = r * r + a * a * (s[3]! / r) ** 2;
    let top = 1e-9;
    for (let i = 4; i < 8; i++) top = Math.max(top, Math.abs(s[i]!));
    let h = Math.min(span - t, eps * Math.min(w ** 0.75, w ** 0.5 / top));
    const rd = dr[0]! * s[5]! + dr[1]! * s[6]! + dr[2]! * s[7]!;
    if (rd < 0 && r + rd * h < stop) h = (stop - r) / rd;
    slopes(s, a, k[0]!);
    for (const [i, c] of [[1, 0.5], [2, 0.5], [3, 1]] as const) {
      for (let j = 0; j < 20; j++) q[j] = s[j]! + c * h * k[i - 1]![j]!;
      slopes(q, a, k[i]!);
    }
    for (let j = 0; j < 20; j++) s[j]! += h / 6 * (k[0]![j]! + 2 * k[1]![j]! + 2 * k[2]![j]! + k[3]![j]!);
    tidy(s, a);
    t += h;
  }
  return t;
}

/** A new state with velocity and axes boosted: rapidity `eta` along the unit direction `n` (components on the state's axes). */
export function boosted(s: State, n: readonly number[], eta: number): State {
  const o = Float64Array.from(s), e = [0, 0, 0, 0], ch = Math.cosh(eta), sh = Math.sinh(eta);
  for (let i = 0; i < 3; i++) for (let m = 0; m < 4; m++) e[m]! += n[i]! * s[8 + 4 * i + m]!;
  for (let m = 0; m < 4; m++) {
    o[4 + m] = ch * s[4 + m]! + sh * e[m]!;
    for (let i = 0; i < 3; i++) o[8 + 4 * i + m] = s[8 + 4 * i + m]! + n[i]! * ((ch - 1) * e[m]! + sh * s[4 + m]!);
  }
  return o;
}

/** Speed (on the state's axes) of the observer who hovers, dragged round with the hole but not falling. Outside the horizon only. */
export function hoverSpeed(s: State, a: number): number[] {
  const m = metricAt(s, a), { r, f, l, dr } = m, D = r * r - 2 * r + a * a;
  // Normal to Boyer-Lindquist time, raised with eta - f l l.
  const cov = [-1, ...dr.map(d => 2 * r / D * d)], L = [-l[0], l[1], l[2], l[3]];
  let p = 0;
  for (let i = 0; i < 4; i++) p += L[i]! * cov[i]!;
  const n = cov.map((c, i) => (i ? c : -c) - f * L[i]! * p), z = Math.sqrt(-dot(n, n, m));
  const g = -dot(vec(s, 1), n, m) / z;
  return [2, 3, 4].map(k => dot(vec(s, k), n, m) / z / g);
}

/**
 * The camera with its own motion taken away. keep = 1 returns the state; keep = 0 the hovering observer outside about 1.9
 * horizon radii, sliding to the falling frame at 1.02: inside nothing hovers, so the falling directions stay.
 */
export function settle(s: State, a: number, keep: number): State {
  const x = Math.min(Math.max((radius(s, a) / horizon(a) - 1.02) / 0.9, 0), 1), w = x * x * (3 - 2 * x) * (1 - keep);
  if (w <= 0) return s;
  const v = hoverSpeed(s, a), sp = Math.hypot(...v);
  return sp < 1e-14 ? s : boosted(s, v.map(c => c / sp), Math.atanh(Math.min(sp, 1 - 1e-15)) * w);
}

/** The four rows of a frame (observer.wgsl Hole): E, L, S theta', S r' of light seen along d (on the axes), each x.w + x.xyz . d. */
export function rows(s: State, a: number) {
  const { r, f, l, dr } = metricAt(s, a), [x, y, z] = [s[1]!, s[2]!, s[3]!], c = z / r, sn = Math.sqrt(Math.max(1 - c * c, 1e-18));
  const Sg = r * r + a * a * c * c, out: number[][] = [[], [], [], []];
  // Light p = u - d_i e_i, so each row is the four-vector's value for the axes (negated), then for the velocity.
  for (const [k, sign] of [[2, -1], [3, -1], [4, -1], [1, 1]] as const) {
    const p = vec(s, k), lp = f * (p[0]! + l[1] * p[1]! + l[2] * p[2]! + l[3] * p[3]!);
    const rr = Sg * (dr[0]! * p[1]! + dr[1]! * p[2]! + dr[2]! * p[3]!);
    out[0]!.push(sign * (p[0]! - lp));
    out[1]!.push(sign * (x * (p[2]! + lp * l[2]) - y * (p[1]! + lp * l[1])));
    out[2]!.push(sign * -(Sg * p[3]! / r - c * rr / r) / sn);
    out[3]!.push(sign * rr);
  }
  const w = Math.hypot(x, y) * Math.hypot(r, a) + 1e-300;
  return { e: out[0]!, l: out[1]!, t: out[2]!, r: out[3]!, at: [1 / r, sn, c, a], way: [(x * r + y * a) / w, (y * r - x * a) / w, 1 / horizon(a)] };
}
