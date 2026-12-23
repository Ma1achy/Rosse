/** The sea part at the service of the march. `node sea.ts SHOT`, then one line `time ASKFILE ANSWERFILE` a picture on standard input.
 *  Ask, 6 float32 a sample: place x, y m, footprint m, level direction of sight x, y, cosine to the upright.
 *  Answer, 15: slopes along x and y; spread left out xx, xy, yy; foam cover, freshness, bubbles under it, tone, light on its lumps; depth m; -; share of water here; wetness of the sand; height over the wave height.
 *  Waves, foam and surf are planet-ocean's; the wind is planet-wind's, over the winds planet-clouds simulated; the bed is shore.ts's. Nothing is drawn here. */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { type V3, clamp, noise, sat, smooth } from '../../planet-surfaces/core.ts';
import { waterOptics } from '../../planet-surfaces/sea.ts';
import { BODIES, Wind, windOut } from '../../planet-wind/wind.ts';
import { MapWeather } from '../../planet-wind/weather.ts';
import { type Sea, geoOut, geometry, lightOut, measure, planSea, slopes } from '../../planet-ocean/field.ts';
import { type Foam, STEPS, WINDOW, foam, foamOut, lace, planFoam, rank } from '../../planet-ocean/foam.ts';
import { done, parfor, shared } from '../../planet-ocean/pool.ts';
import { WATER } from '../../planet-ocean/spectrum.ts';
import { type Beach, surf, surfOut } from '../../planet-ocean/surf.ts';
import type { Winds } from '../../planet-ocean/winds.ts';
import { along, beachOf, surfTo } from './shore.ts';
import { eastNorth, lonlat, num, place, readRec } from './record.ts';
export const ASK = 6, SEA = 15;
interface Grid { n: number; t: number; cx: number; cy: number; d: Float32Array }
interface Job { q: Float32Array; o: Float32Array; sea: Sea; winds: Winds; foam: Foam; beach: Beach; t: number; sd: Grid[]; h: Grid[]; b: { n: number; t: number; cx: number; cy: number; d: Uint8Array }[]; to: [number, number] }
const M = (f: string) => new URL(f, import.meta.url).href;
/** Pool task: the shared wind over this sea, level by level. */
export function windPages(a: { w: Winds; u: Float32Array; v: Float32Array; breeze: [number, number] }, i0: number, i1: number): void {
  const b = { ...BODIES.earth!, }, BR = [0, 0], Q = new MapWeather(b, { nx: 360, ny: 180, nt: 1, dt: 1e9, u: a.u, v: a.v } as never), W = new Wind(b, a.w.src.seed, { at: (d, t, s) => { Q.at(d, t, s); for (let k = 0; k < 3; k++) s.v[k] = s.v[k]! + BR[0]! * a.w.ax[k]! + BR[1]! * a.w.ay[k]!; return s; } }), o = windOut(), P = (p: V3, q: V3) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
  for (let r = i0; r < i1; r++) { let q = 0, j = r; while (j >= a.w.lv[q]!.n) { j -= a.w.lv[q]!.n; q++; } const L = a.w.lv[q]!, n = L.n, dx = 2 * L.half / n; for (let i = 0; i < n; i++) { const X = (i + 0.5) * dx - L.half + L.cx, Y = (j + 0.5) * dx - L.half + L.cy, d = place(a.w.c, a.w.ax, a.w.ay, b.R, X, Y), z = 1 - smooth(4e4, 1.2e5, Math.hypot(X, Y)); BR[0] = a.breeze[0] * z; BR[1] = a.breeze[1] * z; W.at(d, 10, a.w.t, dx, o); const p = 6 * (j * n + i), k = 0.275; L.d[p] = Math.hypot(...o.mean); L.d[p + 1] = Math.hypot(P(o.mean, a.w.ax) + P(o.gust, a.w.ax), P(o.mean, a.w.ay) + P(o.gust, a.w.ay)); L.d[p + 2] = P(o.mean, a.w.ax) + k * P(o.gust, a.w.ax); L.d[p + 3] = P(o.mean, a.w.ay) + k * P(o.gust, a.w.ay); L.d[p + 4] = 0; L.d[p + 5] = o.pool; } }
}
const rd = (G: { n: number; t: number; cx: number; cy: number; d: ArrayLike<number> }[], x: number, y: number, fp: number, off: number): number => { let g = G[0]; for (const k of G) { g = k; if (k.t >= fp * 0.7 && Math.max(Math.abs(x - k.cx), Math.abs(y - k.cy)) < 0.48 * k.n * k.t) break; } if (!g) return off; const u = (x - g.cx) / g.t + g.n / 2 - 0.5, v = (y - g.cy) / g.t + g.n / 2 - 0.5; if (u < 0 || v < 0 || u > g.n - 1.01 || v > g.n - 1.01) return off; const i = u | 0, j = v | 0, p = u - i, q = v - j, o = j * g.n + i, D = g.d; return (D[o]! * (1 - p) + D[o + 1]! * p) * (1 - q) + (D[o + g.n]! * (1 - p) + D[o + g.n + 1]! * p) * q; };
/** Pool task: samples i0..i1. */
export function answer(a: Job, i0: number, i1: number): void {
  const { q, o: out, sea, winds: W, beach: B } = a, S = surfOut, L = lightOut;
  for (let z = i0; z < i1; z++) {
    const k = ASK * z, w = SEA * z, x = q[k]!, y = q[k + 1]!, fp = Math.max(q[k + 2]!, 0.004), ex = q[k + 3]!, ey = q[k + 4]!, cm = q[k + 5]!, long = Math.min(fp / Math.max(cm, 0.02), 40 * fp), n = clamp(Math.ceil(long / (1.8 * fp)), 1, fp > 40 ? 1 : 4), f = Math.max(fp, long / n) * 1.05; let sx = 0, sy = 0, xx = 0, xy = 0, yy = 0, qx = 0, qxy = 0, qy = 0, U = 0;
    // a long, thin patch of sea in one pixel: some places along it, their mean slope, and their spread added to what was left out
    for (let e = 0; e < n; e++) { const u = ((e + 0.5) / n - 0.5) * long; slopes(sea, W, x + ex * u, y + ey * u, f); sx += L.sx / n; sy += L.sy / n; qx += L.sx * L.sx / n; qxy += L.sx * L.sy / n; qy += L.sy * L.sy / n; xx += L.vxx / n; xy += L.vxy / n; yy += L.vyy / n; U += L.G / n; }
    xx += Math.max(qx - sx * sx, 0); yy += Math.max(qy - sy * sy, 0); xy += qxy - sx * sy; const sd = rd(a.sd, x, y, fp, 1e6), depth0 = -rd(a.h, x, y, fp, -4000); let cover = 1, wet = 0, dep = Math.max(depth0, 0.02), hs = 0, bf = 0, bo = 0;
    if (fp < 0.4 * sea.Hs + 1) { geometry(sea, W, x, y, fp); hs = geoOut.h / Math.max(sea.Hs, 0.05); }
    // sheltered and shoaling water: short waves die in the last metres, long ones are the surf's. Behind land that stands in the swell's way the sea is quieter
    let open = 1; if (sd < 5000 && fp < 40) { open = 0; for (const [L, w] of [[250, 0.2], [700, 0.25], [1800, 0.3], [4500, 0.25]] as const) open += w * smooth(-60, 160, rd(a.sd, x - a.to[0] * L, y - a.to[1] * L, Math.max(fp, 0.05 * L), 1e6)); open = Math.max(open, smooth(3500, 5000, sd)); }
    const calm = (0.25 + 0.75 * smooth(0.15, 5, depth0)) * (0.35 + 0.65 * open); sx *= calm; sy *= calm; xx *= calm * calm; xy *= calm * calm; yy *= calm * calm;
    foam(a.foam, x, y, U, Math.max(fp, Math.min(long, 3 * fp))); out[w + 5] = foamOut.cover * (sd < 400 ? smooth(0, 3, depth0) : 1); out[w + 6] = foamOut.fresh; out[w + 7] = foamOut.deep; out[w + 8] = foamOut.tex; out[w + 9] = foamOut.lit;
    if (sd < 420 && fp < 25) {
      const be = rd(a.b, x, y, fp, 255) / 255, l = along(x, y, a.to), at = (s: number, m: number) => { surf(B, s, m, a.t); return Math.max(S.h, -S.depth); }, e = Math.max(0.6 * fp, 0.12), g = Math.max(2 * fp, 3), nx = (rd(a.sd, x + g, y, fp, sd) - rd(a.sd, x - g, y, fp, sd)) / (2 * g), ny = (rd(a.sd, x, y + g, fp, sd) - rd(a.sd, x, y - g, fp, sd)) / (2 * g), nl = Math.hypot(nx, ny) || 1;
      // how much swell this piece of shore gets, and where along it a wave stands up: no wave breaks along a whole coast at once
      const face = sat(0.25 - (nx * a.to[0] + ny * a.to[1]) / nl), E = open * open * (0.2 + 0.8 * face), some = smooth(-0.55, 0.5, noise(l / 70, sd / 60, a.t / 14, 611) + 0.6 * noise(l / 23, sd / 35, a.t / 9, 612) + 1.3 * E - 0.7);
      const sw = sd > 6 ? sd + (rd(a.sd, x, y, Math.max(fp, 0.45 * sd), sd) - sd) * smooth(6, 40, sd) : sd;      // far out a crest does not know every corner of the shore
      const h1 = at(sw + e, l), h2 = at(sw - e, l), gs = clamp((h1 - h2) / (2 * e), -0.9, 0.9) * smooth(25, 6, fp) * smooth(230, 90, sd) * E * (0.25 + 0.75 * some); at(sw, l); sx += gs * nx / nl; sy += gs * ny / nl; bf = S.foam * E ** 0.5 * some; bo = S.old * E ** 0.5 * (0.4 + 0.6 * some);
      const bare = S.h <= -S.depth + 1e-3; wet = S.wet * be; if (sd < 0.5 || depth0 < 0.05) cover = bare ? 0 : 1; if (cover > 0) dep = Math.max(S.depth + S.h, 0.02) * be + dep * (1 - be); if (be < 0.5 && sd < 0) { cover = 0; wet = smooth(-7, -1, sd); }
      // foam of the breakers; on rock it hugs the shore in a ragged band. Beyond a few metres of footprint its share alone is kept
      const no = fp < 1.2 ? lace(x, y, Math.max(fp, 0.05), 5) : 0.62, rag = smooth(16, 3, sd + 7 * noise(x / 19, y / 19, a.t / 8, 613) + 4 * no) * (1 - be) * E * (0.6 + 0.4 * noise(x / 30, y / 30, a.t / 5, 614)); bf = Math.max(bf * (0.35 + 0.65 * be), 0.8 * rag); bo = Math.max(bo * be, 0.6 * rag); const F1 = smooth(0.25, 0.75, bf + 0.35 * (no - 0.6) * (1 - bf)), F2 = bo * smooth(0.95 - 0.8 * bo, 1.35 - 0.8 * bo, no) * 0.9;
      out[w + 5] = Math.max(out[w + 5]!, F1, F2); out[w + 6] = Math.max(out[w + 6]!, F1, 0.55 * F2); out[w + 7] = Math.max(out[w + 7]!, 0.9 * bo);
    } else if (sd < 0) cover = 0; else if (sd < 90) { const s = smooth(90, 20, sd) * Math.min(1, 45 / fp) * 0.22; out[w + 5] = Math.max(out[w + 5]!, s); out[w + 7] = Math.max(out[w + 7]!, s); }
    out[w] = sx; out[w + 1] = sy; out[w + 2] = xx; out[w + 3] = xy; out[w + 4] = yy; out[w + 10] = dep; out[w + 11] = sd; out[w + 12] = cover; out[w + 13] = sat(wet); out[w + 14] = hs;
  }
}
if (process.argv[1]?.endsWith('sea.ts') && process.argv[2]) {
  const r = readRec(process.argv[2]), c = lonlat(num(r, 'lon'), num(r, 'lat')), [e, n] = eastNorth(c), seed = num(r, 'seaseed', 7) , dir = r.pages!, w0 = r.weather ? readFileSync(`${r.weather}/${r.wind ?? "wind10.f32"}`) : null, uv = w0 ? new Float32Array(w0.buffer.slice(w0.byteOffset, w0.byteOffset + w0.byteLength)) : new Float32Array(2 * 64800), u = shared(64800), v = shared(64800); if (w0) { u.set(uv.subarray(0, 64800)); v.set(uv.subarray(64800)); } else { u.fill(num(r, 'U', 6) * Math.sin(num(r, 'Uto', 90) / 57.2958)); v.fill(num(r, 'U', 6) * Math.cos(num(r, 'Uto', 90) / 57.2958)); }
  const fx = num(r, 'seax', num(r, 'ax', 0)), fy = num(r, 'seay', num(r, 'ay', 0)), t0 = num(r, 'time', 0), winds: Winds = { src: { body: BODIES.earth!, seed, film: 0 }, c, ax: e, ay: n, t: 5e5 + t0, lv: [4000, 40000, 5e5, 6e6].map((half, i) => ({ cx: i < 2 ? fx : 0, cy: i < 2 ? fy : 0, half, n: 192, d: shared(6 * 192 * 192) })) };
  const [bs, ba] = (r.breeze ?? '0:0').split(':').map(Number) as [number, number], breeze: [number, number] = [bs * Math.sin(ba / 57.2958), bs * Math.cos(ba / 57.2958)];
  await parfor(M('sea.ts'), 'windPages', { w: winds, u, v, breeze }, 4 * 192, 8);
  // the sea state follows the simulated wind at the place looked at
  let ux = 0, uy = 0, U = 0; { const D = winds.lv[1]!.d, m = D.length / 6; for (let i = 0; i < m; i++) { U += D[6 * i]! / m; ux += D[6 * i + 2]! / m; uy += D[6 * i + 3]! / m; } } const wd = Math.atan2(uy, ux), st = { liquid: { ...WATER, g: 9.81 }, U: num(r, 'seaU', U), fetch: num(r, 'fetch', 3e5), duration: 36 * 3600, depth: 1e9 }, swells = r.swell ? r.swell.split(',').map(s => { const [Hs, L, a] = s.split(':').map(Number) as [number, number, number]; return { Hs, L, dir: a / 57.2958, spread: 0.15, width: 0.11 }; }) : [], sea = planSea(st, wd, seed, swells, { n: 512 }), past = planSea(st, wd, seed, swells, { n: 512 }); past.bands = past.bands.filter(b => b.swell >= 0 || 2 * Math.PI / b.k1 > 0.35);
  const fo = planFoam(seed + 11, wd, st.U, (r.foams ?? '350,1500,7000').split(',').map(Number), [0, 0], 512); for (const l of fo.lv) { l.cx = fx; l.cy = fy; } console.error(`sea: wind ${U.toFixed(1)} m/s toward ${(90 - wd * 57.2958).toFixed(0)} deg, Hs ${sea.Hs.toFixed(1)} m`);
  const grid = (f: string, o: number, m: number): Grid => { const b = readFileSync(f), H = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + 64)), k = H[0]! ** 2, d = shared(k); d.set(new Float32Array(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + 4 * k))); void m; return { n: H[0]!, t: H[1]!, cx: H[3]!, cy: H[4]!, d }; }, sd: Grid[] = [], h: Grid[] = [], be: Job['b'] = [];
  for (let l = 24; l >= 3; l--) { if (2 * num(r, 'R', 6.371e6) / (2 ** l * 64) < num(r, 'finest', 0)) continue; const f = `${dir}/L${l}`; if (!existsSync(f + '.sd') || !existsSync(f + '.pg')) continue; sd.push(grid(f + '.sd', 64, 0)); const g = grid(f + '.pg', 64, 0); h.push(g); const b = readFileSync(f + '.pg'), k = g.n * g.n, q = new Uint8Array(new SharedArrayBuffer(k)); for (let i = 0; i < k; i++) q[i] = b[64 + 20 * k + 4 * i + 3]!; be.push({ ...g, d: q }); }
  const C = num(r, 'chl', 0.35), silt = num(r, 'silt', 0.1), iron = num(r, 'iron', 0), tab: number[][] = [[], [], []]; for (let i = 0; i < 16; i++) { const l = 0.385 + 0.33 * i / 15, q = waterOptics(l, C), bb = q.bb + silt * 0.02, a = q.a + silt * 0.05 * Math.exp(-9 * (l - 0.44)) + iron * Math.exp(-14 * (l - 0.42)) + iron * 0.02, f = (x: number) => { const v = 0.33 * (bb + x) / (a + bb + x); return 0.52 * v / (1 - 0.48 * v); }; tab[0]!.push(f(0)); tab[1]!.push(a + bb); tab[2]!.push(f(0.12)); } console.log('water ' + tab.flat().map(x => x.toPrecision(6)).join(' '));
  let foamT = NaN; const fill = (s: Sea, t: number) => parfor(new URL('../../planet-ocean/field.ts', import.meta.url).href, 'fillBand', { sea: s, t }, s.bands.length, 1), rows = fo.lv.reduce((a, l) => a + l.n, 0);
  for await (const line of createInterface({ input: process.stdin })) {
    const [ts, a, b] = line.trim().split(' ') as [string, string, string]; if (!b) continue; const t = +ts, f = readFileSync(a), q = shared(f.length / 4); q.set(new Float32Array(f.buffer.slice(f.byteOffset, f.byteOffset + f.length))); const N = q.length / ASK, o = shared(N * SEA);
    await fill(sea, t); measure(sea); { let s = 0; for (const b2 of past.bands) { const k = sea.bands.find(c2 => c2.seed === b2.seed)!; b2.up = k.up; b2.cross = k.cross; if (2 * Math.PI / b2.k0 > 2) s += b2.up + b2.cross; } fo.sg = Math.sqrt(s); }
    let near = 1e9; for (let i = 2; i < q.length; i += ASK * 7) near = Math.min(near, q[i]!); if (fo.on && near < 12) { const step = async (at: number, dt: number, first: boolean) => { await fill(past, at); await parfor(new URL('../../planet-ocean/foam.ts', import.meta.url).href, 'stepFoam', { f: fo, s: past, w: winds, dt, first }, rows, 16); }; if (t > foamT && t - foamT < 1) await step(t, t - foamT, false); else for (let k = STEPS - 1; k >= 0; k--) await step(t - k * WINDOW / STEPS, WINDOW / STEPS, k === STEPS - 1); rank(fo); foamT = t; }
    await parfor(M('sea.ts'), 'answer', { q, o, sea, winds, foam: fo, beach: beachOf(r), t, sd, h, b: be, to: surfTo(r) } satisfies Job, N, 4096); writeFileSync(b, new Uint8Array(o.buffer)); console.log('ok');
  }
  done();
}
