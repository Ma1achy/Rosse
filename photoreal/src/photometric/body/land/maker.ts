/**
 * Blocks of the ground that decides (footing.ts), 8 x 8 cells each: `sheet` of relief.ts, heights alone, with what neighbours share kept
 * between them. Every bit is that of `sheet`; tests/unit/exact-ground.test.ts holds the two side by side. Nothing kept changes an answer,
 * only its cost, so blocks may be made in any order and on any worker.
 */
import { CELLS, direction, texelM } from './cube';
import { REACH, cell, exposure, make, makeThrown, octaves, stamp, thrown, throws, type Crater, type Ground, type Octave, type Strewn } from './craters';
import * as exact from './exact';
import { Wave, hash4, shown } from './noise';
import { COARSE, cubic, macro, type Firm } from './relief';
import type { V3 } from '../light';

/** Cells and nodes a side of a block. */
export const BLOCK = 8, NODES = BLOCK + 1;
const COUNT = NODES * NODES, FIELDS = 6, SLOTS = 256, KEEP = 4096, /** m round a place for which thrown blocks are kept */ ROUND = 2000;
/** Weights of the 4 x 4 coarse nodes about each node of a block, and the first of them. */
const WEIGHT = new Float64Array(COUNT * 16), FIRST = new Uint8Array(COUNT);
for (let y = 0; y < NODES; y++) for (let x = 0; x < NODES; x++) {
  const X = x / COARSE, Y = y / COARSE, a = Math.floor(X), b = Math.floor(Y), wx = cubic(X - a), wy = cubic(Y - b), i = y * NODES + x;
  FIRST[i] = b * 5 + a;
  for (let q = 0; q < 4; q++) for (let p = 0; p < 4; p++) WEIGHT[i * 16 + q * 4 + p] = wx[p]! * wy[q]!;
}

/** One octave of craters, the cells looked at lately, and the list for the last range of them. */
interface Layer { q: Octave; at: Int32Array; held: (Strewn[] | undefined)[]; range: number[]; list: Strewn[]; /** wide enough to throw blocks */ parents: boolean }
interface Octaves { l: number; w: number; wave: Wave }

export class Maker {
  /** Blocks made, for whoever measures. */
  made = 0;
  private readonly R: number; private readonly n: number; private readonly dmin: number; private readonly smooth: boolean; private readonly oldest: number;
  private readonly layers: Layer[]; private readonly folds: Octaves[] = []; private readonly rough: Octaves[] = [];
  private readonly q = exact.pow(2, -0.8);
  private readonly coarse = new Map<number, Float64Array>();
  /** What each wide crater threw near a place, for as long as blocks are asked for near there. */
  private readonly threw = new Map<number, { c: V3; near: Strewn[] }>();
  private readonly p = new Float64Array(COUNT * 3); private readonly m = new Float64Array(COUNT * 3);
  private readonly g: Ground = { h: 0, n1: 0, fresh: 0, rubble: 0, cover: [], bare: true };

  constructor(private readonly w: Firm, level: number) {
    const R = this.R = w.radiusM, texel = texelM(R, level);
    this.n = CELLS / 2 * exact.two(level); this.dmin = 2 * texel; this.smooth = !(texel * CELLS > R / 160); this.oldest = exposure(w.oldestGyr);
    this.layers = octaves(R, this.oldest, w.law, this.dmin).map(q => ({ q, at: new Int32Array(SLOTS * 3), held: [], range: [], list: [], parents: !(2.001 * q.D / 1000 * 18 / (18000 * 1.62 / w.law.g / 1000) < 25) }));
    // The waves of `ridges` and `fbm`, as far down as the cells show them.
    for (let o = 0, l = 48000; l >= 40; o++, l *= 0.49) this.folds.push({ l, w: shown(l, texel), wave: new Wave(w.seed + 100 + o * 57) });
    for (let o = 0, l = 40; l >= 0.01 && shown(l, texel) > 0; o++, l /= 2) this.rough.push({ l, w: shown(l, texel), wave: new Wave(w.seed + 130 + o * 131) });
  }

  /** Heights of its 9 x 9 nodes, m, along u first. */
  block(face: number, a: number, b: number): Float64Array {
    const { n, R, p, m, g } = this, out = new Float64Array(COUNT), x0 = a * BLOCK, y0 = b * BLOCK;
    this.made++;
    for (let y = 0, i = 0; y < NODES; y++) for (let x = 0; x < NODES; x++, i++) {
      const d = direction(face, (x0 + x) / n - 1, (y0 + y) / n - 1);
      p[3 * i] = d[0] * R; p[3 * i + 1] = d[1] * R; p[3 * i + 2] = d[2] * R;
    }
    this.wide(face, a, b);
    const some = this.craters();
    for (let i = 0; i < COUNT; i++) {
      const x = p[3 * i]!, y = p[3 * i + 1]!, z = p[3 * i + 2]!, age = m[3 * i + 2]!, rough = m[3 * i + 1]!;
      g.h = 0; g.n1 = age; g.cover.length = 0;
      for (let k = 0; k < some.length; k++) {
        const c = some[k]!, e = x - c.c[0], f = y - c.c[1], h = z - c.c[2], q = e * e + f * f + h * h;
        if (q < REACH * REACH * c.R * c.R) stamp(c, Math.sqrt(q), [e, f, h], this.dmin / 2, g, age);
      }
      out[i] = m[3 * i]! + g.h + this.ridges(x, y, z, 700 * Math.max(rough, 0.03)) + this.fbm(x, y, z, 0.5 * (0.35 + rough));
    }
    return out;
  }
  private ridges(x: number, y: number, z: number, a: number): number {
    let s = 0, gx = 0, gy = 0, gz = 0;
    for (let o = 0; o < this.folds.length; o++, a *= this.q) {
      const { l, w, wave } = this.folds[o]!, damp = 1 / (1 + 1.6 * (gx * gx + gy * gy + gz * gz));
      if (!(w > 0)) continue;
      const n = wave.at(x / l + o * 0.7, y / l + o * 0.3, z / l, true), r = Math.sqrt(n * n + 0.01), g = -n / r * a / l;
      s += w * damp * a * (0.8 - r);
      gx += g * wave.gx; gy += g * wave.gy; gz += g * wave.gz;
    }
    return s;
  }
  private fbm(x: number, y: number, z: number, a: number): number {
    let s = 0;
    for (let o = 0; o < this.rough.length; o++, a *= this.q) { const { l, w, wave } = this.rough[o]!; s += w * a * wave.at(x / l + 0.37 * o, y / l + 0.71 * o, z / l + 0.13 * o, false); }
    return s;
  }
  /** What varies over kilometres: height, relief and age at every node, from every eighth node of the face. */
  private wide(face: number, a: number, b: number): void {
    const { m, n } = this;
    if (!this.smooth) {
      const o = new Float64Array(FIELDS);
      for (let i = 0; i < COUNT; i++) { macro(this.w, direction(face, (a * BLOCK + i % NODES) / n - 1, (b * BLOCK + Math.floor(i / NODES)) / n - 1), o, 0, true); m[3 * i] = o[0]!; m[3 * i + 1] = o[1]!; m[3 * i + 2] = o[2]!; }
      return;
    }
    const g: Float64Array[] = [];
    for (let y = 0; y < 5; y++) for (let x = 0; x < 5; x++) g.push(this.node(face, a - 1 + x, b - 1 + y));
    for (let i = 0; i < COUNT; i++) {
      let h = 0, relief = 0, age = 0;
      for (let q = 0; q < 16; q++) { const z = WEIGHT[i * 16 + q]!, k = g[FIRST[i]! + (q >> 2) * 5 + (q & 3)]!; h += z * k[0]!; relief += z * k[1]!; age += z * k[2]!; }
      m[3 * i] = h; m[3 * i + 1] = Math.max(relief, 0); m[3 * i + 2] = Math.max(age, 0);
    }
  }
  private node(face: number, x: number, y: number): Float64Array {
    const key = ((x + 2) * 33554432 + y + 2) * 6 + face, old = this.coarse.get(key);
    if (old) return old;
    const o = new Float64Array(FIELDS);
    macro(this.w, direction(face, x * COARSE / this.n - 1, y * COARSE / this.n - 1), o, 0, true);
    if (this.coarse.size >= KEEP) this.coarse.delete(this.coarse.keys().next().value!);
    this.coarse.set(key, o);
    return o;
  }
  /** Those that reach the block, largest first. Which wide craters count, and so whose blocks fell here, is asked of the block's own ball, as `sheet` asks it. */
  private craters(): Crater[] {
    const { p, R, w } = this, c: V3 = [p[120]!, p[121]!, p[122]!];
    let r = 0;
    for (const i of [0, BLOCK, COUNT - NODES, COUNT - 1]) r = Math.max(r, exact.hypot(p[3 * i]! - c[0], p[3 * i + 1]! - c[1], p[3 * i + 2]! - c[2]));
    r *= 1.02;
    const out: Crater[] = [], wide: Crater[] = [];
    for (const k of w.basins) if (off(k.c, c) < r + REACH * k.R) { out.push(k); if (throws(k, this.dmin)) wide.push(k); }
    for (const t of this.layers) {
      const q = r + REACH * t.q.D;
      for (const k of this.strewn(t, c, q)) {
        const far = off(k.v, c), near = far < r + REACH * (k.d / 2);
        if (far > q || !(near || t.parents)) continue;
        const made = k.made ??= make(k.v, k.d, k.n1, w.law, k.id, true);
        if (near) out.push(made);
        if (t.parents && throws(made, this.dmin)) wide.push(made);
      }
    }
    for (const k of wide) for (const t of this.near(k, R, c, r)) {
      const far = off(t.v, c);
      if (!(far > r + 1.5 * t.d) && far < r + REACH * (t.d / 2)) out.push(t.made ??= makeThrown(t, w.law, true));
    }
    return out.sort((a, b) => b.R - a.R || a.id - b.id);
  }
  private near(k: Crater, R: number, c: V3, r: number): Strewn[] {
    const key = k.id + k.R / 1e8;
    let t = this.threw.get(key);
    if (!t || off(t.c, c) > 0.9 * ROUND) {
      if (!t && this.threw.size >= 256) this.threw.delete(this.threw.keys().next().value!);
      this.threw.set(key, t = { c, near: thrown(k, R, this.dmin, c, r + ROUND).filter(s => off(s.v, c) < r + 1.5 * s.d + ROUND) });
    }
    return t.near;
  }
  private strewn(t: Layer, c: V3, q: number): Strewn[] {
    const { S, h } = t.q, e = t.range, x0 = Math.floor((c[0] - q - h) / S), x1 = Math.floor((c[0] + q + h) / S), y0 = Math.floor((c[1] - q - h) / S), y1 = Math.floor((c[1] + q + h) / S), z0 = Math.floor((c[2] - q - h) / S), z1 = Math.floor((c[2] + q + h) / S);
    if (e[0] === x0 && e[1] === x1 && e[2] === y0 && e[3] === y1 && e[4] === z0 && e[5] === z1) return t.list;
    t.range = [x0, x1, y0, y1, z0, z1];
    const list: Strewn[] = t.list = [];
    for (let z = z0; z <= z1; z++) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const s = hash4(x, y, z, 0) & SLOTS - 1, at = t.at;
      let k = t.held[s];
      if (!k || at[3 * s] !== x || at[3 * s + 1] !== y || at[3 * s + 2] !== z) { k = t.held[s] = cell(t.q, x, y, z, this.R, this.w.law, this.w.seed + 901); at[3 * s] = x; at[3 * s + 1] = y; at[3 * s + 2] = z; }
      for (const one of k) list.push(one);
    }
    return list;
  }
}
const off = (a: V3, b: V3) => exact.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
