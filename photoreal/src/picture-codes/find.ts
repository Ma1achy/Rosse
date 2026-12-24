/** Finds scale, turn and mirror of a hidden mark from its pilots' peaks in the picture's power spectrum. */
import { fft2 } from './fft.ts';
import { clean, type Clean, type Planes } from './planes.ts';
import { layout, PILOTS } from './tile.ts';

/** `period`: pixels of this picture along one tile; `turn` in radians; the score is in standard deviations of noise. */
export interface Guess { period: number; turn: number; mirror: boolean; score: number }

/** Power over its surroundings on an n x n grid of frequencies, all planes together; 1 is ordinary. */
export function power(p: Planes, parts: Clean[], n: number): Float32Array {
  const hann = Float32Array.from({ length: n }, (_, i) => Math.sin(Math.PI * (i + .5) / n) ** 2);
  const starts = (len: number) => {
    if (len <= n) return [0];
    const k = Math.ceil((len - n) / (n / 2)); return Array.from({ length: k + 1 }, (_, i) => Math.round(i * (len - n) / k));
  };
  const yy = new Float32Array(n * n), cc = new Float32Array(n * n), yc = new Float32Array(n * n);
  const A = parts[0]!, B = parts[1]!, bw = Math.min(n, p.w), bh = Math.min(n, p.h);
  const wx = bw === n ? hann : Float32Array.from({ length: bw }, (_, i) => Math.sin(Math.PI * (i + .5) / bw) ** 2);
  const wy = bh === n ? hann : Float32Array.from({ length: bh }, (_, i) => Math.sin(Math.PI * (i + .5) / bh) ** 2);
  for (const oy of starts(p.h)) for (const ox of starts(p.w)) {
    const re = new Float32Array(n * n), im = new Float32Array(n * n);
    for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) {
      const s = (oy + y) * p.w + ox + x, g = wx[x]! * wy[y]!;
      re[y * n + x] = A.data[s]! * g; im[y * n + x] = B.data[s]! * g;
    }
    fft2(re, im, n, -1, bh);
    for (let v = 0; v <= n / 2; v++) for (let u = 0; u < n; u++) {
      const i = v * n + u, j = (n - v & n - 1) * n + (n - u & n - 1);
      const a = (re[i]! + re[j]!) / 2, b = (im[i]! - im[j]!) / 2, c = (im[i]! + im[j]!) / 2, d = (re[j]! - re[i]!) / 2;
      yy[i]! += a * a + b * b; cc[i]! += c * c + d * d; yc[i]! += a * c + b * d;
    }
  }
  // Surroundings: mean over 17 x 17 on the half plane.
  const half = n / 2 + 1, near = (s: Float32Array) => {
    const o = new Float32Array(n * half), r = 8, m = new Float32Array(n * half);
    for (let v = 0; v < half; v++) {
      let t = 0; for (let u = -r; u <= r; u++) t += s[v * n + (u + n) % n]!;
      for (let u = 0; u < n; u++) { m[v * n + u] = t; t += s[v * n + (u + r + 1) % n]! - s[v * n + (u - r + n) % n]!; }
    }
    for (let u = 0; u < n; u++) {
      const at = (v: number) => v < 0 ? m[-v * n + (n - u) % n]! : m[Math.min(half - 1, v) * n + u]!;
      let t = 0; for (let v = -r; v <= r; v++) t += at(v);
      for (let v = 0; v < half; v++) { o[v * n + u] = t / 289; t += at(v + r + 1) - at(v - r); }
    }
    return o;
  };
  const ny = near(yy), nc = near(cc), out = new Float32Array(n * n);
  const ga = A.gain ** 2, gb = B.gain ** 2;
  for (let v = 0; v < half; v++) for (let u = 0; u < n; u++) {
    const i = v * n + u, a = ny[i]!, b = nc[i]!;
    // Best sum of the two planes: each by its expected share over its noise.
    const p1 = a > 0 ? A.gain / a : 0, p2 = b > 0 ? B.gain / b : 0, base = (a > 0 ? ga / a : 0) + (b > 0 ? gb / b : 0);
    let s = base > 0 ? (p1 * p1 * yy[i]! + p2 * p2 * cc[i]! + 2 * p1 * p2 * yc[i]!) / base : 0;
    if (s > 10) s = 10;
    out[i] = s; out[(n - v & n - 1) * n + (n - u & n - 1)] = s;
  }
  return out;
}

/** Tries every scale and turn; `upright`: only pictures not turned, or by a quarter. */
export function search(S: Float32Array, n: number, from: number, to: number, keep: number, upright = false): Guess[] {
  const L = layout(), found: Guess[] = [];
  // Mean and spread over the band searched, so that the score is in standard deviations.
  let m = 0, q = 0, c = 0;
  for (let i = 0; i < S.length; i += 7) { m += S[i]!; q += S[i]! * S[i]!; c++; }
  m /= c; const sd = Math.sqrt(Math.max(1e-9, q / c - m * m));
  const most = Math.min(n * 44 / from, n * .48), step = .8 / most, scales = Math.ceil(Math.log(to / from) / step), turns = Math.ceil(Math.PI / step);
  for (let i = 0; i <= scales; i++) {
    const period = from * Math.exp(i * step), f = n / period, limit = n * .47;
    // Only as fine in angle as this scale needs.
    const reach = Math.min(44 * f, limit), ta = Math.min(turns, Math.ceil(Math.PI * reach / .8));
    for (const mirror of [false, true]) for (let j = 0; j < ta; j++) {
      if (upright) { const q = 2 * j / ta, off = Math.abs(q - Math.round(q)); if (off * ta > 2.1) continue; }
      const a = Math.PI * j / ta, cs = Math.cos(a) * f, sn = Math.sin(a) * f, e = mirror ? -1 : 1;
      let s = 0, k = 0;
      for (let z = 0; z < PILOTS; z++) {
        const x = L.pilotK[z]! * e, y = L.pilotL[z]!, u = x * cs - y * sn, v = x * sn + y * cs;
        if (u > limit || u < -limit || v > limit || v < -limit) continue;
        s += S[(Math.round(v) & n - 1) * n + (Math.round(u) & n - 1)]!; k++;
        // Most places are hopeless after a third of the pilots.
        if (z === 31 && s - k * m < sd * .8 * Math.sqrt(k)) { k = 0; break; }
      }
      if (k < 24) continue;
      const score = (s - k * m) / (sd * Math.sqrt(k));
      if (found.length < keep || score > found[found.length - 1]!.score) {
        const same = found.findIndex(g => g.mirror === mirror && Math.abs(Math.log(g.period / period)) < 4 * step && Math.abs(Math.sin(g.turn - a)) < 4 * step);
        if (same >= 0) { if (found[same]!.score >= score) continue; found.splice(same, 1); }
        found.push({ period, turn: a, mirror, score }); found.sort((x, y) => y.score - x.score); found.length = Math.min(found.length, keep);
      }
    }
  }
  return found;
}
export function cleanAll(p: Planes, period: number): Clean[] {
  const wide = Math.max(2, Math.round(period / 16));
  const out = [clean(p.y, p.y, p.w, p.h, wide, 'y'), clean(p.c, p.y, p.w, p.h, wide, 'c')];
  if (p.a) out.push(clean(p.a, p.y, p.w, p.h, wide, 'a'));
  return out;
}
