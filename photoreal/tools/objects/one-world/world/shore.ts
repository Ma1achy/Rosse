// The coast as one record: how far a place is from the water's edge, how deep the water, how much of the shore is sand. Sea, sand and foam all read it.
// Bed: on sandy shores planet-ocean's own beach (surf.ts `bed`) close in, then the depth of a shore at balance, A s^(2/3) (Dean 1977; A for coarse sand
// about 0.15, PRIOR), and the land part's sea floor from 1.5 to 6 km out. Rocky shores drop faster.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { clamp, noise, sat, smooth } from '../../planet-surfaces/core.ts';
import { SPECTRA, sample } from '../../planet-surfaces/materials.ts';
import { type Beach, bed } from '../../planet-ocean/surf.ts';
import { type Rec, num } from './record.ts';
/** The beach every part means. Waves come in a little aslant, turning toward the shore as they slow. */
export const beachOf = (r: Rec): Beach => ({ at: 0, out: 0, slope: num(r, 'bedslope', 0.026), H: num(r, 'surfH', 1.2), T: num(r, 'surfT', 9), ang: num(r, 'surfang', 0.24), g: 9.81, seed: 21 });
/** Direction the surf's swell runs to, unit; and the coordinate across it, which surf.ts takes for the way along the shore: so crests cross a bending
 *  coast at changing angles instead of repeating its outline. */
export const surfTo = (r: Rec): [number, number] => { const a = num(r, 'surfto', 60) / 57.2958; return [Math.sin(a), Math.cos(a)]; };
export const along = (x: number, y: number, to: readonly [number, number] = [0.866, 0.5]) => x * to[1] - y * to[0];
const INF = 1e12;
function edt(f: Float32Array, n: number): Float32Array { // exact squared distance to the nearest zero, in cells (Felzenszwalb and Huttenlocher)
  const d = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1), g = new Float64Array(n), pass = (o: number, s: number) => {
    for (let q = 0; q < n; q++) g[q] = f[o + q * s]!; let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF;
    for (let q = 1; q < n; q++) { let s2 = 0; for (;;) { const p = v[k]!; s2 = (g[q]! + q * q - g[p]! - p * p) / (2 * q - 2 * p); if (s2 <= z[k]! && k > 0) k--; else break; } k++; v[k] = q; z[k] = s2; z[k + 1] = INF; }
    k = 0; for (let q = 0; q < n; q++) { while (z[k + 1]! < q) k++; d[q] = (q - v[k]!) ** 2 + g[v[k]!]!; } for (let q = 0; q < n; q++) f[o + q * s] = d[q]!; };
  for (let i = 0; i < n; i++) pass(i, n); for (let j = 0; j < n; j++) pass(j * n, 1); return f;
}
const box = (a: Float32Array, n: number, r: number): Float32Array => { const b = new Float32Array(n * n), c = new Float32Array(n * n); for (let j = 0; j < n; j++) { let s = 0; for (let i = -r; i < n; i++) { if (i + r < n) s += a[j * n + i + r]!; if (i - r - 1 >= 0) s -= a[j * n + i - r - 1]!; if (i >= 0) b[j * n + i] = s; } } for (let i = 0; i < n; i++) { let s = 0; for (let j = -r; j < n; j++) { if (j + r < n) s += b[(j + r) * n + i]!; if (j - r - 1 >= 0) s -= b[(j - r - 1) * n + i]!; if (j >= 0) c[j * n + i] = s; } } return c; };
/** Changes a page in place and leaves L<level>.sd beside it: signed distance to the shore, metres, positive at sea. */
export function shore(r: Rec, T: number, n: number, cx: number, cy: number, h: Float32Array, a: Uint8Array, m: Uint8Array, dir: string, level: number): void {
  if (r.sea === '0' || T > 260) return; const N2 = n * n, A = new Float32Array(N2), B = new Float32Array(N2); let wet = 0; for (let o = 0; o < N2; o++) { const s = h[o]! < 0; if (s) wet++; A[o] = s ? 0 : INF; B[o] = s ? INF : 0; }
  const sd = new Float32Array(N2); if (wet && wet < N2) { edt(A, n); edt(B, n); for (let o = 0; o < N2; o++) sd[o] = (Math.sqrt(B[o]!) - Math.sqrt(A[o]!)) * T; } else sd.fill(wet ? 1e6 : -1e6);
  // beyond what this square can see, the coarser one knows better
  const up = `${dir}/L${level - 1}.sd`; if (existsSync(up)) { const b = readFileSync(up), H = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + 64)), D = new Float32Array(b.buffer.slice(b.byteOffset + 64)), nn = H[0]!, t = H[1]!; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = j * n + i, e = Math.min(i, j, n - 1 - i, n - 1 - j) * T; if (Math.abs(sd[o]!) < 0.8 * e) continue; const u = clamp(((i + 0.5 - n / 2) * T + cx - H[3]!) / t + nn / 2 - 0.5, 0, nn - 1.001), v = clamp(((j + 0.5 - n / 2) * T + cy - H[4]!) / t + nn / 2 - 0.5, 0, nn - 1.001), p = u | 0, q = v | 0, x = u - p, y = v - q, k = q * nn + p; sd[o] = (D[k]! * (1 - x) + D[k + 1]! * x) * (1 - y) + (D[k + nn]! * (1 - x) + D[k + nn + 1]! * x) * y; } }
  writeFileSync(`${dir}/L${level}.sd`, Buffer.concat([Buffer.from(Float64Array.of(n, T, level, cx, cy, 0, 0, 0).buffer), new Uint8Array(sd.buffer)]));
  // sand gathers where the land behind is low, rock stands where it is steep
  const R = Math.max(1, Math.min(Math.round(90 / T), 160)), land = new Float32Array(N2), is = new Float32Array(N2); for (let o = 0; o < N2; o++) { is[o] = h[o]! > 0 ? 1 : 0; land[o] = h[o]! > 0 ? Math.min(h[o]! - m[4 * o + 2]! / 255 * 9, 200) : 0; } const s1 = box(land, n, R), s2 = box(is, n, R), b = beachOf(r), K = Array.from({ length: 16 }, (_, i) => 0.385 + 0.33 * i / 15), sand = K.map(l => { const q = sample(r.beachsand === 'black' ? SPECTRA.basalt : SPECTRA.sand, l); return r.beachsand === 'black' ? q : 0.45 * q + 0.55 * (0.36 + 0.3 * (l - 0.4)); }), rock = K.map(l => 0.55 * sample(SPECTRA.shale, l));
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const o = j * n + i, s = sd[o]!; if (s < -130 - T || s > 6200) continue; const x = (i + 0.5 - n / 2) * T + cx, y = (j + 0.5 - n / 2) * T + cy, mean = s2[o]! > 0 ? s1[o]! / s2[o]! : 0, wob = 5 * noise(x / 300, y / 300, 0.3, 501), be = s2[o]! > 0 ? smooth(17, 7, mean + wob) : Math.min(1, 0.9), w = m[4 * o + 1]! / 255, l = along(x, y);
    if (s > 0) { const dean = 0.15 * s ** (2 / 3) * (1 + 2.2 * (1 - be)), near = bed(b, s, l), deep = Math.max(-h[o]!, 12), rocky = Math.min(0.12 * s + 0.6 * Math.abs(noise(x / 9, y / 9, 0.2, 77)) * smooth(60, 5, s), dean * 1.6), d0 = near + (dean - near) * smooth(120, 420, s), d1 = rocky + (dean * 1.6 - rocky) * smooth(80, 500, s), d = Math.max(d1 + (d0 - d1) * be, 0.02); h[o] = -(d + (deep - d) * smooth(1500, 6000, s)); for (let k = 0; k < 16; k++) a[16 * o + k] = Math.round(255 * Math.sqrt(sat(sand[k]! * be + rock[k]! * (1 - be)))); m[4 * o + 3] = Math.round(255 * be); continue; }
    // the beach: from the water's edge up to a low rise, narrower and broken toward rock
    const wide = 34 * (0.9 + 0.3 * noise(x / 210, y / 210, 0.7, 502)), sh = Math.min(1, 1.2 * wide / T), on = be * smooth(-wide * 1.35, -wide * 0.8, s) * (1 - w) * (T > wide ? sh : 1), lift = -bed(b, Math.min(s, 0), l), dune = 1.1 * smooth(-wide * 0.6, -wide * 1.1, s) * (0.5 + 0.5 * noise(x / 13, y / 13, 0.3, 503));
    if (on > 0.003) { const flat = Math.min(h[o]!, lift + dune * 0.6 + 0.02); h[o] = Math.max(h[o]! + (Math.max(flat, 0.02 + 0.026 * -s) - h[o]!) * on, 0.02); for (let k = 0; k < 16; k++) { const v = (a[16 * o + k]! / 255) ** 2; a[16 * o + k] = Math.round(255 * Math.sqrt(sat(v + (sand[k]! * (1 + 0.06 * noise(x / 3, y / 3, 0.1, 504)) - v) * on))); } m[4 * o + 2] = Math.round(m[4 * o + 2]! * (1 - on)); m[4 * o] = Math.round(m[4 * o]! * (1 - 0.7 * on)); }
    else if (be < 0.5 && s > -14) { const f = smooth(-14, -5, s) * (1 - be) * Math.min(1, 14 / T); for (let k = 0; k < 16; k++) { const v = (a[16 * o + k]! / 255) ** 2; a[16 * o + k] = Math.round(255 * Math.sqrt(sat(v + (rock[k]! - v) * f * 0.85))); } }
    void w;
  }
}
