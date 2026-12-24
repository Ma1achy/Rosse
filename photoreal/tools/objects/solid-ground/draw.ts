/**
 * A small picture maker for the clips: triangles into a depth buffer, one sun with shadows, sky, haze and water. It draws the very triangles and
 * shapes that stop a visitor, so what is seen is what is solid. Leaves and grass are drawn and stop nobody. A tool, not a proposal for the renderer.
 */
import { direction, faceOf } from '../../../src/photometric/body/land/cube';
import type { Shape } from '../../../src/solid/shapes';
import { boundOf, gap } from '../../../src/solid/shapes';
import type { Space } from '../../../src/solid/space';
import type { View } from '../../../src/solid/visitor';
import { add, along, aside, cross, dot, len, mul, sub, unit, type V3 } from '../../../src/solid/vec';
import { values, type Tree } from './worlds';

export type RGB = [number, number, number];
export interface Look {
  /** To the sun, ground axes. */ sun: V3; sunLight: RGB;
  /** Air: haze length at the ground, m, and its scale height; none: a black sky. */ haze?: { length: number; height: number; zenith: RGB; horizon: RGB };
  /** Colour of the ground at a place: height over the radius, steepness 0 flat to 1, noise. */ land: (p: V3, h: number, steep: number, n: number) => RGB;
  water?: boolean; grass?: boolean; gain: number;
  /** A lamp at the eye. */ lamp?: number;
  /** How fine the ground's own grain is drawn. */ bump: number;
}
const NEAR = 0.02;
export const MAT = { sky: 0, land: 1, bark: 2, leaf: 3, stone: 4, wall: 5, roof: 6, grass: 7, hide: 8 } as const;
const matOf: Record<string, number> = { trunk: MAT.bark, branch: MAT.bark, boulder: MAT.stone, wall: MAT.wall, floor: MAT.stone, roof: MAT.roof, isle: MAT.stone };

/** Depth, way it faces and what it is, a picture's worth. */
export class Sheet {
  z: Float32Array; n: Float32Array; m: Uint8Array; tint: Float32Array;
  constructor(readonly w: number, readonly h: number, readonly bare = false) { const k = w * h; this.z = new Float32Array(k); this.n = new Float32Array(bare ? 0 : 3 * k); this.m = new Uint8Array(bare ? 0 : k); this.tint = new Float32Array(bare ? 0 : k); }
  clear() { this.z.fill(0); this.m.fill(0); }
}
/** Eye and lens; `flat`: a sun's view, straight down its light. */
export interface Lens { eye: V3; x: V3; y: V3; f: V3; sx: number; sy: number; flat?: number }
/** Asked of a pixel's place before it is drawn: hollows are cut out of the ground this way. */
let cut: ((p: V3) => boolean) | undefined;
const P = new Float64Array(8 * 6), Q = new Float64Array(8 * 6);
function triangle(s: Sheet, L: Lens, a: V3, b: V3, c: V3, na: V3, nb: V3, nc: V3, mat: number, tint: number, bias = 1): void {
  const put = (o: number, p: V3, n: V3) => { const x = p[0] - L.eye[0], y = p[1] - L.eye[1], z = p[2] - L.eye[2]; P[o] = x * L.x[0] + y * L.x[1] + z * L.x[2]; P[o + 1] = x * L.y[0] + y * L.y[1] + z * L.y[2]; P[o + 2] = x * L.f[0] + y * L.f[1] + z * L.f[2]; P[o + 3] = n[0]; P[o + 4] = n[1]; P[o + 5] = n[2]; };
  put(0, a, na); put(6, b, nb); put(12, c, nc);
  let k = 3, V = P;
  if (L.flat === undefined) {
    const za = P[2]!, zb = P[8]!, zc = P[14]!;
    if (za < NEAR && zb < NEAR && zc < NEAR) return;
    // Beside the picture altogether.
    const ax = s.w / 2 / L.sx, ay = s.h / 2 / L.sy;
    if (P[0]! > ax * za && P[6]! > ax * zb && P[12]! > ax * zc || -P[0]! > ax * za && -P[6]! > ax * zb && -P[12]! > ax * zc || P[1]! > ay * za && P[7]! > ay * zb && P[13]! > ay * zc || -P[1]! > ay * za && -P[7]! > ay * zb && -P[13]! > ay * zc) return;
    if (za < NEAR || zb < NEAR || zc < NEAR) {
      let m = 0;
      for (let i = 0; i < 3; i++) { const o = 6 * i, p = 6 * ((i + 1) % 3), u = P[o + 2]! - NEAR, v = P[p + 2]! - NEAR; if (u >= 0) { for (let q = 0; q < 6; q++) Q[6 * m + q] = P[o + q]!; m++; } if (u >= 0 !== v >= 0) { const t = u / (u - v); for (let q = 0; q < 6; q++) Q[6 * m + q] = P[o + q]! + (P[p + q]! - P[o + q]!) * t; m++; } }
      k = m; V = Q;
    }
  }
  for (let i = 1; i + 1 < k; i++) fill(s, L, V, 0, 6 * i, 6 * (i + 1), mat, tint, bias);
}
function fill(s: Sheet, L: Lens, V: Float64Array, a: number, b: number, c: number, mat: number, tint: number, bias: number): void {
  const flat = L.flat, wa = flat === undefined ? 1 / V[a + 2]! : 1, wb = flat === undefined ? 1 / V[b + 2]! : 1, wc = flat === undefined ? 1 / V[c + 2]! : 1;
  const ax = s.w / 2 + V[a]! * L.sx * wa, ay = s.h / 2 - V[a + 1]! * L.sy * wa, bx = s.w / 2 + V[b]! * L.sx * wb, by = s.h / 2 - V[b + 1]! * L.sy * wb, cx = s.w / 2 + V[c]! * L.sx * wc, cy = s.h / 2 - V[c + 1]! * L.sy * wc;
  const D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (!(Math.abs(D) > 1e-9)) return;
  // Depth: 1 over the distance ahead; for the sun, greater is nearer to it.
  const da = flat === undefined ? wa * bias : flat - V[a + 2]!, db = flat === undefined ? wb * bias : flat - V[b + 2]!, dc = flat === undefined ? wc * bias : flat - V[c + 2]!;
  const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(s.w - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(s.h - 1, Math.floor(Math.max(ay, by, cy) - 0.5));
  if (x1 < x0 || y1 < y0) return;
  const ux = (cy - ay) / D, uy = -(cx - ax) / D, vx = -(by - ay) / D, vy = (bx - ax) / D, bare = s.bare, Z = s.z, N = s.n;
  for (let y = y0; y <= y1; y++) {
    let u = (x0 + 0.5 - ax) * ux + (y + 0.5 - ay) * uy, v = (x0 + 0.5 - ax) * vx + (y + 0.5 - ay) * vy;
    for (let x = x0, o = y * s.w + x0; x <= x1; x++, o++, u += ux, v += vx) {
      if (u < -1e-5 || v < -1e-5 || u + v > 1.00001) continue;
      const t = 1 - u - v, d = t * da + u * db + v * dc; if (d <= Z[o]!) continue;
      if (cut) { const X = (x + 0.5 - s.w / 2) / L.sx, Y = -(y + 0.5 - s.h / 2) / L.sy, k = flat === undefined ? bias / d : 1, a = flat === undefined ? X * k : X, b = flat === undefined ? Y * k : Y, f = flat === undefined ? k : flat - d; if (cut([L.eye[0] + a * L.x[0] + b * L.y[0] + f * L.f[0], L.eye[1] + a * L.x[1] + b * L.y[1] + f * L.f[1], L.eye[2] + a * L.x[2] + b * L.y[2] + f * L.f[2]])) continue; }
      Z[o] = d; if (bare) continue;
      const p = t * wa, q = u * wb, r = v * wc, k = 3 * o; s.m[o] = mat; s.tint[o] = tint;
      N[k] = p * V[a + 3]! + q * V[b + 3]! + r * V[c + 3]!; N[k + 1] = p * V[a + 4]! + q * V[b + 4]! + r * V[c + 4]!; N[k + 2] = p * V[a + 5]! + q * V[b + 5]! + r * V[c + 5]!;
    }
  }
}

function shape(s: Sheet, L: Lens, q: Shape, mat: number, tint: number, fine: number): void {
  if (q.form === 'box') {
    const [x, y, z] = [0, 1, 2].map(k => mul(q.turn[k]!, q.half[k]!)) as [V3, V3, V3];
    for (const [a, b, c] of [[x, y, z], [y, z, x], [z, x, y]] as [V3, V3, V3][]) for (const g of [1, -1]) { const m = add(q.c, mul(c, g)), n = unit(mul(c, g)), A = sub(sub(m, a), b), B = sub(add(m, a), b), C = add(add(m, a), b), D = add(sub(m, a), b); triangle(s, L, A, B, C, n, n, n, mat, tint); triangle(s, L, A, C, D, n, n, n, mat, tint); }
    return;
  }
  if (q.form === 'cone') {
    const u = unit(sub(q.b, q.a)), x = aside(u), y = cross(u, x), k = Math.max(5, Math.round(12 * fine)); let A!: V3, B!: V3, N!: V3;
    for (let i = 0; i <= k; i++) { const t = i / k * 2 * Math.PI, n = add(mul(x, Math.cos(t)), mul(y, Math.sin(t))), a = along(q.a, n, q.ra), b = along(q.b, n, q.rb); if (i) { triangle(s, L, A, a, b, N, n, n, mat, tint); triangle(s, L, A, b, B, N, n, N, mat, tint); } A = a; B = b; N = n; }
    return;
  }
  const half: V3 = q.form === 'ball' ? [q.r, q.r, q.r] : q.half, T = q.form === 'ball' ? [[1, 0, 0], [0, 1, 0], [0, 0, 1]] as [V3, V3, V3] : q.turn, m = Math.max(5, Math.round(12 * fine)), at = (i: number, j: number): [V3, V3] => { const a = i / m * Math.PI, b = j / m * Math.PI, d: V3 = [Math.sin(a) * Math.cos(b), Math.sin(a) * Math.sin(b), Math.cos(a)]; const w = (v: V3) => add(add(mul(T[0], v[0]), mul(T[1], v[1])), mul(T[2], v[2])); return [add(q.c, w([d[0] * half[0], d[1] * half[1], d[2] * half[2]])), unit(w([d[0] / half[0], d[1] / half[1], d[2] / half[2]]))]; };
  const ring = (i: number) => Array.from({ length: 2 * m + 1 }, (_, j) => at(i, j)); let last = ring(0);
  for (let i = 1; i <= m; i++) { const now = ring(i); for (let j = 0; j < 2 * m; j++) { const a = last[j]!, b = now[j]!, c = now[j + 1]!, d = last[j + 1]!; triangle(s, L, a[0], b[0], c[0], a[1], b[1], c[1], mat, tint); triangle(s, L, a[0], c[0], d[0], a[1], c[1], d[1], mat, tint); } last = now; }
}

const u01 = (h: number, k: number) => { let x = Math.imul(h ^ Math.imul(k, 0x9e3779b1), 0x2c1b3c6d); x = Math.imul(x ^ (x >>> 13), 0x297a2d39); return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };

export interface Props { trees?: (d: V3, reach: number) => Tree[]; stones?: (d: V3, reach: number) => Shape[]; more?: (step: number) => { shape: Shape; mat?: number; tint?: number }[]; soft?: (step: number, eye: V3) => { a: V3; b: V3; c: V3; n: V3; mat: number; tint: number }[] }
export class Painter {
  private nodes = new Map<number, Float64Array>();
  private readonly g: Sheet; private readonly suns: Sheet[]; private readonly reach = [22, 190];
  constructor(readonly space: Space, readonly look: Look, readonly props: Props, readonly w: number, readonly h: number) { this.g = new Sheet(w, h); this.suns = [new Sheet(1536, 1536, true), new Sheet(1536, 1536, true)]; }
  /** Heights and ways of a page of 16 cells of one level, five numbers a node: place and the height. */
  private page(face: number, k: number, a: number, b: number): Float64Array {
    const n = this.space.ground.n / 2 ** k, key = ((k * 6 + face) * 2 ** 22 + a) * 2 ** 21 + b, old = this.nodes.get(key); if (old) return old;
    const M = 16, t = new Float64Array(7 * (M + 1) ** 2), R = this.space.contents.relief.radiusM, g = this.space.ground, P3: V3[] = [], h = g.relief.heights(face, g.level - k, a * M - 1, b * M - 1, M + 2);
    for (let j = -1; j <= M + 1; j++) for (let i = -1; i <= M + 1; i++) P3.push(mul(direction(face, 2 * (a * M + i) / n - 1, 2 * (b * M + j) / n - 1), R + h[(j + 1) * (M + 3) + i + 1]!));
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) { const o = (j + 1) * (M + 3) + i + 1, p = P3[o]!; let m = unit(cross(sub(P3[o + 1]!, P3[o - 1]!), sub(P3[o + M + 3]!, P3[o - M - 3]!))); if (dot(m, p) < 0) m = mul(m, -1); t.set([...p, len(p) - R, ...m], 7 * (j * (M + 1) + i)); }
    if (this.nodes.size > 6000) this.nodes.delete(this.nodes.keys().next().value!);
    this.nodes.set(key, t); return t;
  }
  private land(s: Sheet, L: Lens, eye: V3, from = 0, most = 99, wide = 4): void {
    const { face, u, v } = faceOf(eye), N = this.space.ground.n, R = this.space.contents.relief.radiusM, alt = Math.max(len(eye) - R - this.space.contents.relief.top(unit(eye), 0), 0.5), M = 16;
    // From the finest wanted at this height outward, each twice as wide.
    let k0 = Math.max(0, Math.floor(Math.log2(Math.max(alt, 1) / 60))) + from; const top = Math.round(Math.log2(N)) - 5;
    k0 = Math.min(k0, top);
    let hole: [number, number, number, number] | undefined;
    for (let k = k0; k <= top && k < k0 + most; k++) {
      const n = N / 2 ** k, pages = n / M, x = (u + 1) / 2 * pages, y = (v + 1) / 2 * pages, a0 = Math.max(0, Math.floor(x) - wide + 1), a1 = Math.min(pages - 1, Math.floor(x) + wide), b0 = Math.max(0, Math.floor(y) - wide + 1), b1 = Math.min(pages - 1, Math.floor(y) + wide), size = 2 / pages;
      // Beyond the horizon nothing is seen.
      const e: [number, number, number, number] = [a0 * size, (a1 + 1) * size, b0 * size, (b1 + 1) * size];
      for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) {
        if (hole && a * size >= hole[0] && (a + 1) * size <= hole[1] && b * size >= hole[2] && (b + 1) * size <= hole[3]) continue;
        const skirt = (a === a0 || a === a1 || b === b0 || b === b1) && k < top;
        const t = this.page(face, k, a, b), A: V3 = [0, 0, 0], B: V3 = [0, 0, 0], C: V3 = [0, 0, 0], D: V3 = [0, 0, 0], na: V3 = [0, 0, 0], nb: V3 = [0, 0, 0], nc: V3 = [0, 0, 0], nd: V3 = [0, 0, 0];
        const get = (i: number, j: number, p: V3, m: V3) => { const o = 7 * (j * (M + 1) + i); p[0] = t[o]!; p[1] = t[o + 1]!; p[2] = t[o + 2]!; m[0] = t[o + 4]!; m[1] = t[o + 5]!; m[2] = t[o + 6]!; };
        // A little lower where a finer sheet lies over it.
        const bias = 1 - 0.0004 * Math.min(k - k0, 1);
        for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
          let rim = false;
          if (hole) { const X = a * size + (i + 0.5) / M * size, Y = b * size + (j + 0.5) / M * size, d = size / M * 1.2; if (X > hole[0] + d && X < hole[1] - d && Y > hole[2] + d && Y < hole[3] - d) continue; rim = X > hole[0] - d && X < hole[1] + d && Y > hole[2] - d && Y < hole[3] + d; }
          get(i, j, A, na); get(i + 1, j, B, nb); get(i + 1, j + 1, C, nc); get(i, j + 1, D, nd);
          triangle(s, L, A, B, C, na, nb, nc, MAT.land, 0, bias); triangle(s, L, A, C, D, na, nc, nd, MAT.land, 0, bias);
          // A hem under the outer edge, so that no sky shows where a coarser sheet lies lower.
          if (skirt || rim) { const low = 1 - 0.5 * size / M, hem = (p: V3, q: V3, m: V3, n: V3) => { const P1 = mul(p, low), Q1 = mul(q, low); triangle(s, L, p, q, Q1, m, n, n, MAT.land, 0, bias); triangle(s, L, p, Q1, P1, m, n, m, MAT.land, 0, bias); }; if (rim || a === a0 && i === 0) hem(A, D, na, nd); if (rim || a === a1 && i === M - 1) hem(B, C, nb, nc); if (rim || b === b0 && j === 0) hem(A, B, na, nb); if (rim || b === b1 && j === M - 1) hem(D, C, nd, nc); }
        }
      }
      hole = e; if (e[0] <= 0 && e[1] >= 2 && e[2] <= 0 && e[3] >= 2) break;
    }
  }
  /** The ground with its hollows cut out, and the walls of the hollows where they lie under the ground. */
  private all(s: Sheet, L: Lens, eye: V3, from = 0, most = 99, wide = 4): void {
    const caves = this.space.contents.caves ?? [], R = this.space.contents.relief.radiusM;
    if (!caves.length) return this.land(s, L, eye, from, most, wide);
    cut = p => caves.some(c => len(sub(p, c.c)) < c.r && c.hollows.some(h => gap(h, p) < 0)); this.land(s, L, eye, from, most, wide);
    for (const c of caves) c.hollows.forEach((h, n) => { cut = p => len(p) > R + this.space.ground.height(unit(p)) || c.hollows.some((q, m) => m !== n && gap(q, p) < -0.01 * q.ra);
      const u = unit(sub(h.b, h.a)), x = aside(u), y = cross(u, x), K = 28, M = 12, P = (i: number, j: number): V3 => { const t = i / K * 2 * Math.PI; return along(add(mul(h.a, 1 - j / M), mul(h.b, j / M)), add(mul(x, Math.cos(t)), mul(y, Math.sin(t))), h.ra + (h.rb - h.ra) * j / M); }, N = (i: number): V3 => { const t = i / K * 2 * Math.PI; return mul(add(mul(x, Math.cos(t)), mul(y, Math.sin(t))), -1); };
      for (let j = 0; j < M; j++) for (let i = 0; i < K; i++) { triangle(s, L, P(i, j), P(i + 1, j), P(i + 1, j + 1), N(i), N(i + 1), N(i + 1), MAT.stone, 1); triangle(s, L, P(i, j), P(i + 1, j + 1), P(i, j + 1), N(i), N(i + 1), N(i), MAT.stone, 1); }
      // The round ends, where one hollow turns into the next.
      cut = p => len(p) > R + this.space.ground.height(unit(p)) || c.hollows.some(q => gap(q, p) < -0.02 * q.ra); shape(s, L, { form: 'ball', what: 'cave', c: h.a, r: h.ra }, MAT.stone, 1, 2); shape(s, L, { form: 'ball', what: 'cave', c: h.b, r: h.rb }, MAT.stone, 1, 2); });
    cut = undefined;
  }
  private things(s: Sheet, L: Lens, eye: V3, step: number, reach: number, shade: boolean): void {
    const d = unit(eye), R = this.space.contents.relief.radiusM;
    if (len(eye) - R - this.space.contents.relief.top(d, 0) > 3 * reach) return;
    const far = (c: V3) => len(sub(c, eye)), seen = (c: V3, r: number) => { if (shade) return far(c) < reach + r; const q = sub(c, eye), z = dot(q, L.f); return z > -r && Math.abs(dot(q, L.x)) < z * s.w / 2 / L.sx + 1.4 * r && Math.abs(dot(q, L.y)) < z * s.h / 2 / L.sy + 1.4 * r; };
    for (const t of this.props.trees?.(d, reach) ?? []) {
      const top = along(t.foot, t.up, t.high), l = far(t.foot); if (!seen(along(t.foot, t.up, t.high * 0.55), t.high * 0.65)) continue;
      const fine = l < 20 ? 1 : l < 60 ? 0.6 : 0.4;
      for (const q of t.shapes) if (q.form === 'cone' && (l < 90 || q.what === 'trunk')) shape(s, L, q, MAT.bark, t.seed & 1023, fine);
      // Leaves at the ends of the branches and about the crown: soft, and fewer and larger from afar.
      const each = l < 25 ? 60 : l < 70 ? 24 : 9, big = l < 25 ? 0.3 : l < 70 ? 0.48 : 0.85; let q = 0;
      const tuft = (c: V3, r: number) => { for (let i = 0; i < each; i++) { q++; const e: V3 = [u01(t.seed, 7 * q) - 0.5, u01(t.seed, 7 * q + 1) - 0.5, u01(t.seed, 7 * q + 2) - 0.5], o = unit(e), p = along(c, o, r * (0.45 + 0.55 * u01(t.seed, 7 * q + 3))), x = unit([u01(t.seed, 7 * q + 4) - 0.5, u01(t.seed, 7 * q + 5) - 0.5, u01(t.seed, 7 * q + 6) - 0.5]), y = unit(cross(x, add(o, mul(t.up, 0.6)))), m = unit(add(add(o, mul(t.up, 0.7)), mul(cross(x, y), 0.5))); triangle(s, L, along(p, x, big), along(p, y, big * 0.42), along(p, x, -big), m, m, m, MAT.leaf, t.seed & 1023); triangle(s, L, along(p, x, big), along(p, x, -big), along(p, y, -big * 0.42), m, m, m, MAT.leaf, t.seed & 1023); } };
      for (const b of t.shapes) if (b.form === 'cone' && b.what === 'branch') tuft(b.b, 0.075 * t.high);
      tuft(along(top, t.up, -0.08 * t.high), 0.1 * t.high); tuft(along(top, t.up, -0.2 * t.high), 0.12 * t.high);
    }
    for (const q of this.props.stones?.(d, reach) ?? []) { const b = boundOf(q), l = far(b.c); if (l < reach && b.r / l > 0.002 && seen(b.c, b.r)) shape(s, L, q, MAT.stone, 1, l < 15 * b.r ? 1.6 : 0.7); }
    for (const g of this.space.contents.groups ?? []) if (seen(g.c, g.r)) for (const q of g.shapes) shape(s, L, q, matOf[q.what] ?? MAT.stone, g.name.length * 37, 1);
    for (const m of this.props.more?.(step) ?? []) shape(s, L, m.shape, m.mat ?? MAT.hide, m.tint ?? 1, 1.6);
    for (const t of this.props.soft?.(step, eye) ?? []) triangle(s, L, t.a, t.b, t.c, t.n, t.n, t.n, t.mat, t.tint);
    if (this.look.grass && reach < 1e3) this.grass(s, L, eye, shade);
  }
  /** Blades about the eye, on a lattice of the ground, bending a little. */
  private grass(s: Sheet, L: Lens, eye: V3, shade: boolean): void {
    const g = this.space.ground, near = shade ? 9 : 26, R = g.relief.radiusM; if (len(eye) - R - g.height(unit(eye)) > 14) return;
    g.cells(unit(eye), near, (face, i, j) => {
      const m = direction(face, 2 * (i + 0.5) / g.n - 1, 2 * (j + 0.5) / g.n - 1), l = len(sub(mul(m, len(eye)), eye)); if (l > near) return;
      const seed = Math.imul(i, 73856093) ^ Math.imul(j, 19349663), much = Math.round((l < 7 ? 26 : l < 14 ? 13 : 6) * Math.max(0, 0.6 + 1.1 * values(m[0] * R / 6, m[1] * R / 6, m[2] * R / 6, 5)));
      for (let b = 0; b < much; b++) {
        const d = direction(face, 2 * (i + u01(seed, 5 * b)) / g.n - 1, 2 * (j + u01(seed, 5 * b + 1)) / g.n - 1), foot = mul(d, R + g.height(d) - 0.01), z = sub(foot, eye); if (!shade && dot(z, L.f) < -0.3) continue;
        const level = g.relief.water?.(d); if (level !== undefined && len(foot) - R < level + 0.25 || dot(g.faces(d), d) < 0.78) continue;
        const x = aside(d), y = cross(d, x), a = 6.28 * u01(seed, 5 * b + 2), side = add(mul(x, Math.cos(a)), mul(y, Math.sin(a))), h = (0.1 + 0.26 * u01(seed, 5 * b + 3)) * (l < 14 ? 1 : 1.25), wide = l < 7 ? 0.006 : l < 14 ? 0.012 : 0.026, lean = add(mul(cross(side, d), h * (0.2 + 0.5 * u01(seed, 5 * b + 4))), mul(d, h)), n = unit(add(mul(d, 1.4), cross(side, d)));
        triangle(s, L, along(foot, side, -wide), along(foot, side, wide), add(foot, lean), n, n, n, MAT.grass, seed & 1023);
      }
    });
  }

  paint(v: View, fovY: number, step: number, out: Uint8Array): void {
    const { w, h, g, look, space } = this, f = h / 2 / Math.tan(fovY / 2), side = unit(cross(v.ahead, v.top)), L: Lens = { eye: v.eye, x: side, y: v.top, f: v.ahead, sx: f, sy: f }, R = space.contents.relief.radiusM, up = unit(v.eye), alt = len(v.eye) - R;
    g.clear(); this.all(g, L, v.eye); this.things(g, L, v.eye, step, 260, false);
    const sx = aside(look.sun), sy = cross(look.sun, sx), low = alt - space.contents.relief.top(up, 0) < 600;
    // The sun's own two views, their middles kept to whole texels so that shadows do not crawl.
    const views = this.suns.map((s, i): Lens => { const r = this.reach[i]!, c = along(v.eye, flatTo(v.ahead, up), 0.6 * r), t = 2 * r / s.w, X = dot(c, sx), Y = dot(c, sy), e = add(c, add(mul(sx, Math.round(X / t) * t - X), mul(sy, Math.round(Y / t) * t - Y))); return { eye: e, x: sx, y: sy, f: mul(look.sun, -1), sx: 1 / t, sy: 1 / t, flat: 0 }; });
    if (low) this.suns.forEach((s, i) => { s.z.fill(-1e9); this.all(s, views[i]!, v.eye, 0, i ? 4 : 2, i ? 4 : 3); this.things(s, views[i]!, views[i]!.eye, step, this.reach[i]! * 1.5, true); });
    const lit = (p: V3, n: V3): number => {
      if (!low) return 1;
      for (let i = 0; i < 2; i++) {
        const V = views[i]!, s = this.suns[i]!, t = 1 / V.sx, q = along(sub(p, V.eye), n, 1.5 * t), x = s.w / 2 + dot(q, V.x) * V.sx, y = s.h / 2 - dot(q, V.y) * V.sy, d = dot(q, look.sun) + 1.2 * t; if (x < 2 || y < 2 || x > s.w - 3 || y > s.h - 3) continue;
        let sum = 0; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (s.z[Math.floor(y + b * 0.9) * s.w + Math.floor(x + a * 0.9)]! < d) sum++;
        return sum / 9;
      }
      return 1;
    };
    const level = look.water ? space.contents.relief.water?.(up) : undefined, sunk = level !== undefined && alt < level, S = look.sunLight, air = look.haze, zen = air?.zenith ?? [0, 0, 0], hor = air?.horizon ?? [0, 0, 0], sunUp = Math.max(dot(look.sun, up), 0);
    const thin = air ? Math.exp(-Math.max(alt, 0) / air.height) : 0;
    const sky = (d: V3): RGB => { const c = Math.max(dot(d, up), -0.02), k = Math.exp(-5.5 * Math.max(c, 0)), s = Math.max(dot(d, look.sun), 0), glow = air ? 0.22 * s ** 6 + 0.9 * s ** 60 : 0, disc = s > 0.99996 ? 60 : air ? 0 : s ** 20000 * 3; const q = air ? Math.min(1, thin * 1.02) : 0; return [0, 1, 2].map(i => ((zen[i]! + (hor[i]! - zen[i]!) * k) * (1 - 0.35 * glow) + hor[i]! * glow * 1.6) * q + S[i]! * disc) as RGB; };
    // Haze summed along the way, thinner with height, lit by the sky and towards the sun.
    const hazed = (c: RGB, d: V3, l: number): RGB => { if (!air) return c; const rise = dot(d, up), H = air.height, e = Math.abs(rise * l) > 1e-3 * H ? H / rise * (1 - Math.exp(Math.max(-30, Math.min(30, -rise * l / H)))) : l, T = Math.exp(-Math.max(thin * e, 0) / air.length), k = sky([d[0], d[1], d[2]].map((x, i) => x + (rise < 0.04 ? (0.04 - rise) * up[i]! : 0)) as V3); return [c[0] * T + k[0] * (1 - T), c[1] * T + k[1] * (1 - T), c[2] * T + k[2] * (1 - T)]; };
    const under = (c: RGB, l: number, deep: number): RGB => { const K: RGB = [0.24, 0.055, 0.045], G: RGB = [0.012, 0.075, 0.082]; return [0, 1, 2].map(i => { const T = Math.exp(-K[i]! * l), d = Math.exp(-K[i]! * Math.max(deep, 0)); return c[i]! * T + G[i]! * S[1]! * sunUp * d * (1 - T); }) as RGB; };
    const amb: RGB = air ? [0, 1, 2].map(i => 0.62 * zen[i]! + 0.38 * hor[i]!) as RGB : [0.004, 0.004, 0.005];
    const shadeAt = (x: number, y: number): { c: RGB; l: number; d: V3 } => {
      const o = y * w + x, a = (x + 0.5 - w / 2) / f, b = -(y + 0.5 - h / 2) / f, ray: V3 = [v.ahead[0] + side[0] * a + v.top[0] * b, v.ahead[1] + side[1] * a + v.top[1] * b, v.ahead[2] + side[2] * a + v.top[2] * b], q = len(ray), d: V3 = [ray[0] / q, ray[1] / q, ray[2] / q], z = g.z[o]!;
      if (!(z > 0)) return { c: sky(d), l: Infinity, d };
      const l = q / z, p = along(v.eye, d, l), m = g.m[o]!, r = len(p), P1: V3 = [p[0] / r, p[1] / r, p[2] / r], hh = r - R; let n = unit([g.n[3 * o]!, g.n[3 * o + 1]!, g.n[3 * o + 2]!]); if (dot(n, d) > 0 && m !== MAT.land) n = mul(n, -1);
      const nl0 = dot(n, look.sun), steep = 1 - dot(n, P1), px = l / f; let c: RGB;
      const grain = (s: number, seed: number) => px < s * 0.7 ? values(p[0] / s, p[1] / s, p[2] / s, seed) * Math.min(1, 1.4 - 2 * px / s) : 0;
      if (m === MAT.land || m === MAT.stone) {
        const nn = 0.5 * grain(9, 1) + 0.35 * grain(1.7, 2) + 0.3 * grain(0.35, 3) + 0.22 * grain(0.07, 4) + 0.6 * values(p[0] / 160, p[1] / 160, p[2] / 160, 6);
        // Small relief, read as a turn of the surface.
        for (const [s, k] of [[1.1, 0.16], [0.24, 0.2], [0.055, 0.2]] as const) if (px < 0.6 * s) { const e = 0.35 * s, v0 = values(p[0] / s, p[1] / s, p[2] / s, 9), k2 = look.bump * k * Math.min(1, 1.6 - 2.4 * px / s) * 2; n = unit(sub(n, mul(flatTo2([values((p[0] + e) / s, p[1] / s, p[2] / s, 9) - v0, values(p[0] / s, (p[1] + e) / s, p[2] / s, 9) - v0, values(p[0] / s, p[1] / s, (p[2] + e) / s, 9) - v0], n), k2))); }
        c = m === MAT.stone ? mixed(look.land(p, hh, 0.9, nn), [0.3, 0.29, 0.27], 0.5) : look.land(p, hh, steep, nn);
        if (level !== undefined && hh < level + 0.35) { const wet = Math.min(1, (level + 0.35 - hh) / 0.35); c = mul(c, 1 - 0.45 * wet) as RGB; }
      } else { const t = g.tint[o]! / 1023, e = m === MAT.leaf ? 0.8 + 0.5 * t : 1 + 0.35 * grain(0.12, 7); const base: Record<number, RGB> = { [MAT.bark]: [0.115 + 0.05 * t, 0.085 + 0.03 * t, 0.06], [MAT.leaf]: [0.05 + 0.05 * t, 0.105 + 0.025 * t, 0.022], [MAT.grass]: [0.085 + 0.05 * t, 0.125 + 0.02 * t, 0.03], [MAT.wall]: [0.46, 0.41, 0.33], [MAT.roof]: [0.28, 0.12, 0.075], [MAT.hide]: [0.2, 0.17, 0.14] }; c = mul(base[m] ?? [0.3, 0.3, 0.3], e) as RGB; }
      const nl = dot(n, look.sun), thinLeaf = m === MAT.leaf || m === MAT.grass, sh = nl0 > 0 || thinLeaf ? (sunk ? 1 : lit(p, dot(n, look.sun) < 0 ? mul(n, -1) : n)) : 0, day = Math.max(0, Math.min(1, (dot(P1, look.sun) + 0.03) / 0.08));
      let light = Math.max(nl, 0) * Math.min(1, Math.max(nl0 * 6, 0)) * sh * day; if (thinLeaf) light = (0.55 * Math.max(nl, 0) + 0.45 * Math.abs(nl0) * 0.8 + (nl0 < 0 ? 0.35 * -nl0 : 0)) * sh * day;
      const open = 0.5 + 0.5 * dot(n, P1), close = (m === MAT.land && this.props.trees ? 0.55 : 1) * (space.contents.caves && m === MAT.stone ? 0.05 + 0.95 * Math.exp(-Math.max(space.ground.height(P1) - hh, 0) / 3.5) : 1), torch = look.lamp ? look.lamp * Math.max(-dot(n, d), 0) / (1 + l * l * 0.06) * Math.max(dot(d, v.ahead), 0) ** 6 : 0, C: RGB = [0, 1, 2].map(i => c[i]! * (S[i]! * light * (thinLeaf && i === 0 ? 1.15 : 1) + (amb[i]! * open + 0.12 * S[i]! * sunUp * day * (1 - open) * 0.35) * close + torch)) as RGB;
      return { c: C, l, d };
    };
    const film = (x: number) => { x *= look.gain; const y = x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14); return Math.round(255 * Math.min(1, Math.max(0, y)) ** (1 / 2.2)); };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let { c, l, d } = shadeAt(x, y);
      if (level !== undefined) {
        // Where the way meets the still water's ball.
        const b = dot(v.eye, d), r2 = (R + level) ** 2, q = b * b - (len(v.eye) - R - level) * (len(v.eye) + R + level), t = q > 0 ? (sunk ? -b + Math.sqrt(q) : b < 0 ? ((len(v.eye) - R - level) * (len(v.eye) + R + level)) / (-b + Math.sqrt(q)) : -1) : -1; void r2;
        if (sunk) { const deep = R + level - len(v.eye); if (t > 0 && t < l) { const p = along(v.eye, d, t), n = wave(p, unit(p), step, t / f); const c1 = Math.abs(dot(d, n)); c = c1 > 0.66 ? mul(sky(unit(add(d, mul(n, 0.35)))), 0.9) as RGB : [0.01 * S[1]!, 0.035 * S[1]!, 0.04 * S[1]!]; l = t; } c = under(c, Math.min(l, 400), deep); }
        else if (t > 0 && t < l) { const p = along(v.eye, d, t), P1 = unit(p), n = wave(p, P1, step, t / f), cosi = Math.max(-dot(d, n), 0.02), F = 0.02 + 0.98 * (1 - cosi) ** 5, bounce = sub(d, mul(n, 2 * dot(d, n))), R2 = sky(dot(bounce, P1) < 0.01 ? unit(along(bounce, P1, 0.02)) : bounce), H = unit(sub(look.sun, d)), spark = Math.max(dot(n, H), 0) ** 900 * 24, way = l === Infinity ? 200 : l - t, body = under(l === Infinity ? [0, 0, 0] : c, way * 1.2, 0); c = [0, 1, 2].map(i => body[i]! * (1 - F) + Math.min(R2[i]!, 4) * F + S[i]! * spark * F * 3) as RGB; const foam = Math.max(0, 1 - way * 3) * 0.25; c = [0, 1, 2].map(i => c[i]! + foam * S[i]! * sunUp * 0.5) as RGB; c = hazed(c, d, t); }
        else if (l < Infinity) c = hazed(c, d, l);
      } else if (l < Infinity) c = hazed(c, d, l);
      const o = 3 * (y * w + x); out[o] = film(c[0]); out[o + 1] = film(c[1]); out[o + 2] = film(c[2]);
    }
  }
}
const mixed = (a: RGB, b: RGB, t: number): RGB => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const flatTo = (a: V3, n: V3): V3 => { const q = along(a, n, -dot(a, n)), l = len(q); return l > 0.05 ? mul(q, 1 / l) : [0, 0, 0]; };
const flatTo2 = (a: V3, n: V3): V3 => along(a, n, -dot(a, n));
/** Small ripples: way of the water's face, a function of the step. */
function wave(p: V3, up: V3, step: number, px: number): V3 {
  let n = up; const t = step / 120;
  for (const [l, a, s] of [[3.1, 0.045, 0.9], [0.9, 0.05, 0.6], [0.31, 0.045, 0.35]] as const) { if (px > 0.5 * l) continue; const q = [p[0] / l + t * s / l, p[1] / l, p[2] / l - t * s * 0.6 / l] as V3, e = 0.3, v0 = values(q[0], q[1], q[2], 21); n = sub(n, mul(flatTo2([values(q[0] + e, q[1], q[2], 21) - v0, values(q[0], q[1] + e, q[2], 21) - v0, values(q[0], q[1], q[2] + e, 21) - v0], up), a * 2.4 * Math.min(1, 2 - 4 * px / l))); }
  return unit(n);
}
