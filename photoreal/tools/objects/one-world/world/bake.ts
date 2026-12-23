/** Pages of one place: node bake.ts SHOT [levels=4-18]. Height, reflectance at the shared 16 wavelengths and four masks, square by square, coarse to fine.
 *  Nothing here invents ground: height and channels are planet-surfaces' and planet-land's, colour is planet-surfaces' `ground`, trees and open
 *  ground are terrain-shared's `forest` and `floor`, the last metres before the sea come from `shore.ts`.
 *  File, little-endian: 8 float64 (n, texel m, level, centre x y m, -, -, -), n*n float32 height, n*n*16 uint8 reflectance (255 q^0.5), n*n*4 uint8 (slope spread, fresh water, wood, wet or beach). */
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { existsSync, mkdirSync, renameSync, writeFileSync } from 'node:fs';
import { type V3, fbm, noise, scale, sat, smooth, shown } from '../../planet-surfaces/core.ts';
import { C, CHANNELS } from '../../planet-surfaces/height.ts';
import { Scene, type View } from '../../planet-surfaces/render.ts';
import { prepare } from '../../planet-surfaces/worlds.ts';
import { type Wood, canopy, leafTint, stand, tree, treeGap } from '../../terrain/forest.ts';
import { type Floor, floorAt, top } from '../../terrain/floor.ts';
import { sample, SPECTRA } from '../../planet-surfaces/materials.ts';
import { eastNorth, lonlat, num, place, readRec, worldOf } from './record.ts';
import { keepPages } from './pagefile.ts';
import { gullies } from '../../planet-land/detail.ts';
import { ROCKS, face, lean, locate, place as spot } from '../../planet-land/walls.ts';
import { faceOut, faceTone } from '../../terrain/face.ts';
import { shore } from './shore.ts';
import { ahead } from '../../planet-land/ahead.ts';
import { CORE, LEVELS, closure } from '../../planet-land/land.ts';
import { levelOf } from '../../planet-land/sample.ts';
import { landOf } from '../../planet-surfaces/height.ts';
import { fromSector, sector, su, sv } from '../../planet-surfaces/core.ts';
export const LAM = Array.from({ length: 16 }, (_, i) => 0.385 + 0.33 * i / 15);          // planet-air's
const N = 2048, BL = 64;
interface Job { shot: string; level: number; cx: number; cy: number; h: SharedArrayBuffer; a: SharedArrayBuffer; m: SharedArrayBuffer }
const u8 = (q: number) => Math.round(255 * Math.sqrt(sat(q)));
const tint3 = (t: number[], l: number) => l < 0.46 ? t[2]! : l < 0.55 ? t[2]! + (t[1]! - t[2]!) * (l - 0.46) / 0.09 : l < 0.62 ? t[1]! + (t[0]! - t[1]!) * (l - 0.55) / 0.07 : t[0]!;
/** Middle of a square: the site for wide ones, `fx, fy` under 60 km, `gx, gy` under 30 km, `hx, hy` under 8 km. */
const focus = (r: ReturnType<typeof readRec>, T: number): [number, number] => { const W = T * N, k = W < 8e3 && r.hx ? ['hx', 'hy'] : W < 3e4 && r.gx ? ['gx', 'gy'] : W < 6e4 ? ['fx', 'fy'] : null; return k ? [num(r, k[0]!, 0), num(r, k[1]!, 0)] : [0, 0]; };
export const texelOf = (R: number, level: number) => 2 * R / (2 ** level * 64);

if (!isMainThread) {
  const r = readRec(workerData.shot), w = prepare(worldOf(r)), c = lonlat(num(r, 'lon'), num(r, 'lat')), [e, n] = eastNorth(c), R = w.R;
  const sc = new Scene({ world: w, eye: scale(c, R + 5e5), detail: 1, fwd: scale(c, -1), up: n, fov: 1, sun: c, width: 8, height: 8, spp: 1, time: 0, seed: 1, um: LAM, clouds: false, stars: false } as View); keepPages(sc.surf, `${workerData.dir}/pages`);
  if (w.kind === 'earth') landOf(w).keep = 14;      // four workers share one machine's memory
  const alb = new Float64Array(16), ch = new Float64Array(CHANNELS), wood: Wood = { H: num(r, 'trees', 17), spire: num(r, 'spire', 0.45), seed: 77 }, shaleA = LAM.map(l => 0.95 * sample(SPECTRA.shale, l)), stoneA = LAM.map(l => sample(w.kind === 'mars' ? SPECTRA.marsRock : SPECTRA.gravel, l)), sandA = LAM.map(l => sample(w.kind === 'mars' ? SPECTRA.marsSand : SPECTRA.gravel, l)), dry = LAM.map(l => sample(SPECTRA.dryGrass, l)), bush = LAM.map(l => sample(SPECTRA.forest, l) * 1.4);
  const fl: Floor = { stone: num(r, 'stone', 0.5), cover: num(r, 'stones', 0.10), sharp: 0.5, wash: 14, shrub: num(r, 'shrub', 0.8), shrubs: num(r, 'shrubs', 0.16), tuft: num(r, 'tuft', 0.35), rough: 0.05, seed: 31 }, tone: number[] = [1, 1, 1], bare = r.bare === '1' || w.kind === 'mars', dark = r.dark ? +r.dark : 0;
  parentPort!.on('message', (q: Job & { b: number }) => {
    const T = texelOf(R, q.level), H = new Float32Array(q.h), A = new Uint8Array(q.a), M = new Uint8Array(q.m), nb = N / BL, bx = (q.b % nb) * BL, by = Math.floor(q.b / nb) * BL, W = BL + 2, hh = new Float64Array(W * W), P: V3[] = [];
    const at = (i: number, j: number): [number, number] => [(i + 0.5 - N / 2) * T + q.cx, (j + 0.5 - N / 2) * T + q.cy], back = T * N / 2 > 1.9 * R;
    if (back) { const [x, y] = at(bx + BL / 2, by + BL / 2); if (Math.hypot(x, y) > 3.3 * R) { H.fill(-4000, 0, 0); parentPort!.postMessage(0); return; } }
    for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) { const [x, y] = at(bx + i - 1, by + j - 1), p = scale(place(c, e, n, R, x, y), R); P.push(p); hh[j * W + i] = sc.surf.read(p, q.level); }
    for (let j = 0; j < BL; j++) for (let i = 0; i < BL; i++) {
      const o = (by + j) * N + bx + i, k = (j + 1) * W + i + 1, p = P[k]!, h0 = hh[k]!, gx = (hh[k + 1]! - hh[k - 1]!) / (2 * T), gy = (hh[k + W]! - hh[k - W]!) / (2 * T), tan = Math.hypot(gx, gy), u = scale(p, 1 / R), [x, y] = at(bx + i, by + j); let h = h0;
      sc.surf.channels(p, T, ch); if (bare && w.kind === 'earth') { ch[C.b] = 0; ch[C.d] = 0; } const g = sc.ground(p, u, h0, tan, ch, T, alb); let rough = Math.min(ch[C.slope]! + g.rough, 0.5), wood_ = 0, wet = 0, occ = 1; const river = w.kind === 'earth' ? sat(ch[C.c]!) : 0;
      if (dark) for (let z = 0; z < 16; z++) alb[z] = alb[z]! + (sample(SPECTRA.basalt, LAM[z]!) * (1 + 0.35 * noise(p[0] / 900, p[1] / 900, p[2] / 900, 71) + 0.25 * noise(p[0] / 140, p[1] / 140, p[2] / 140, 72)) - alb[z]!) * dark * (1 - smooth(0.45, 0.8, alb[12]!));
      if (w.kind === 'earth' && h0 > 0.5 && T < 60 && !bare) {
        // woods: how much forest colour the land gave this place says how dense they are; its paint is then swapped for real crowns
        const T0 = ch[C.a]! - 273.15 - 0.0065 * h0, damp = sat(ch[C.damp]!), rain = ch[C.b]! * (0.72 + 0.9 * damp), want = smooth(1, 7, T0) * smooth(0.42, 0.85, rain) * smooth(1.05, 0.62, tan) * smooth(3, 14, h0) * (1 - river) * (1 - sat(ch[C.ice]!)), d = stand(want * (0.80 + 0.12 * noise(x / 900, y / 900, 0.4, 511)), x, y, tan, 5, T); wood_ = d;
        // stands differ: age, kind, soil. Light and a little yellow go together
        const kindOf = shown(400, T) * noise(x / 420, y / 420, 0.5, 512) + 0.7 * shown(110, T) * noise(x / 115, y / 115, 0.5, 513), age = Math.exp(0.17 * kindOf), warm = 0.05 * kindOf;
        if (T < 0.21 * wood.H * 2 * 0.5) { let z = 1.14 * wood.H; for (let s = 0; s < 34 && z > 0.05; s++) { const gap = treeGap(wood, x, y, z, d, T); if (gap < 0.12 * T + 0.05) break; z -= Math.max(gap, 0.35 * T); } if (z > 0.3 && tree.kind) { leafTint(tone); h += z; const K = age; for (let q2 = 0; q2 < 16; q2++) alb[q2] = sample(SPECTRA.forest, LAM[q2]!) * tint3(tone, LAM[q2]!) * K * 1.12 * (1 + warm * smooth(0.5, 0.6, LAM[q2]!)); rough = 0.16; } else { canopy(wood, x, y, d, T); for (let q2 = 0; q2 < 16; q2++) alb[q2]! *= tree.floor; } }
        else { canopy(wood, x, y, d, T); if (tree.kind) { leafTint(tone); h += tree.h; for (let q2 = 0; q2 < 16; q2++) alb[q2] = sample(SPECTRA.forest, LAM[q2]!) * tint3(tone, LAM[q2]!) * 1.05 * age * (1 + warm * smooth(0.5, 0.6, LAM[q2]!)); rough = 0.2; } else for (let q2 = 0; q2 < 16; q2++) alb[q2]! *= tree.floor; }
      }
      // ground with no roots to hold it is cut by every rain: planet-land's gullies again, wider, deeper and on gentler slopes; and broken stone between them
      if (bare && w.kind === 'earth' && h0 > 1) { const dry = smooth(1, 12, h0) * (1 - river) * (1 - sat(ch[C.ice]!)), k = 2.3, cut = gullies(p, u, [0, 1, 2].map(q => k * (e[q]! * gx + n[q]! * gy)) as V3, 460, T, 3, 641, 1.25 * dry); h += cut; const lump = dry * fbm(p, 70, 1.5, 0.75, T, 642, 0.3); h += lump; const d = Math.exp(sat(Math.abs(cut) / 14) * (cut > 0 ? 0.22 : -0.4) + 0.10 * lump); for (let z = 0; z < 16; z++) alb[z] = alb[z]! * d; }
      // steep ground is the shared rock: its beds and joints, asked for in space, stand out of the slope; bare stone wears a coat of weather and lichen
      if ((bare || h === h0) && tan > 0.45 && !(h0 < 0.5 && w.sea) && river < 0.5) {
        const ice = sat(ch[C.ice]!), stony = smooth(0.45, 0.85, tan) * (1 - wood_) * (1 - ice) * (1 - smooth(0.45, 0.7, alb[8]!)), coat = w.kind === 'earth' ? 0.55 * stony * (0.8 + 0.3 * noise(p[0] / 60, p[1] / 60, p[2] / 60, 521)) : 0; if (coat > 0) for (let z = 0; z < 16; z++) alb[z] = alb[z]! + (shaleA[z]! * (1 + 0.3 * noise(p[0] / 17, p[1] / 17, p[2] / 17, 522)) - alb[z]!) * sat(coat);
        const lw = lean(tan); if (T < 3.3 && lw > 0) { const rk = w.kind === 'mars' ? ROCKS.mars! : ice > 0.5 ? ROCKS.ice! : ch[C.crystal]! > 0.5 ? ROCKS.massive! : ROCKS.bedded!, k = Math.min(1, lw / 0.9); locate(p, R + h0, R); const out = faceOut(rk, spot.x, spot.y, spot.z, T); h += lw * out; faceTone(rk, spot.x, spot.y, spot.z, T, 1 / Math.hypot(1, tan)); const q = Math.min(1.6, Math.max(0.25, 1 + k * (0.3 * face.tone + 0.16 * face.pale) - k * (0.55 * face.crack + 0.45 * face.run))); for (let z = 0; z < 16; z++) alb[z] = alb[z]! * q; }
      }
      if (T < 2 && (h0 > 0.5 || !w.sea) && river < 0.5 && tan < 0.75 && (bare || h === h0)) { // open ground: stones, washes, shrubs, tufts
        fl.shrubs = bare ? 0 : num(r, 'shrubs', 0.16); fl.tuft = bare ? 0 : num(r, 'tuft', 0.35); floorAt(fl, x, y, gx, gy, T); h += top.h; occ = top.occ; for (let z = 0; z < 16; z++) { let v = alb[z]!; if (!bare) { v += (dry[z]! - v) * 0.35 * top.tuft; v += (bush[z]! * (1 + 0.5 * top.leaf) - v) * top.plant; } v += (sandA[z]! - v) * 0.3 * top.sand * (bare ? 1 : 0.5); v += (stoneA[z]! * (1 + 0.5 * top.tone) - v) * 0.85 * top.stone; alb[z] = v * occ; }
      }
      H[o] = h; for (let z = 0; z < 16; z++) A[16 * o + z] = u8(alb[z]!); M[4 * o] = u8(rough); M[4 * o + 1] = Math.round(255 * river); M[4 * o + 2] = Math.round(255 * wood_); M[4 * o + 3] = Math.round(255 * wet);
    }
     parentPort!.postMessage(0);
  });
  parentPort!.postMessage(0);
} else if (process.argv[1]?.endsWith('bake.ts')) {
  const shot = process.argv[2]!, r = readRec(shot), dir = r.pages!, [a, b] = (process.argv[3] ?? r.levels ?? '4-18').split('-').map(Number) as [number, number], R = worldOf(r).R; mkdirSync(`${dir}/pages`, { recursive: true });
  const w0 = worldOf(r); if (w0.kind === 'earth') { // land maps first, on all cores
    const c = lonlat(num(r, 'lon'), num(r, 'lat')), [e, n] = eastNorth(c), keys = new Map<string, [number, number, number, number]>(); prepare(w0);
    for (let level = a; level <= b; level++) { if (existsSync(`${dir}/L${level}.pg`)) continue; const T = texelOf(R, level), half = T * N / 2, [ox, oy] = focus(r, T), L = levelOf(R, T); if (L === 0) continue; const m = Math.ceil(2 * half / (2 * R / 2 ** L) * 3) + 2; for (let j = 0; j <= m; j++) for (let i = 0; i <= m; i++) { const d = place(c, e, n, R, (2 * i / m - 1) * half + ox, (2 * j / m - 1) * half + oy), F = sector(d), s = 2 ** L / 2, x = (su + 1) * s, y = (sv + 1) * s, g = 36 / CORE; for (const X of [x - g, x + g]) for (const Y of [y - g, y + g]) { const q: [number, number, number, number] = [L, F, Math.floor(X), Math.floor(Y)]; keys.set(q.join('-'), q); } } }
    { sector(c); const F = sector(c), s = 2 ** 12 / 2; keys.set('site', [12, F, Math.floor((su + 1) * s), Math.floor((sv + 1) * s)]); }      // Scene asks the ground at the site when it starts
    const land = landOf(w0); land.globe.height(c); const all = closure([...keys.values()]).filter(k => !land.store!.has(k.join('-'))); void LEVELS; void fromSector; if (all.length) console.log(`${all.length} land maps: ${(await ahead(w0, all)).toFixed(0)} s`);
  }
  const ws = Array.from({ length: +(process.env.THREADS ?? 4) }, () => new Worker(new URL(import.meta.url), { workerData: { shot, dir } })); await Promise.all(ws.map(w => new Promise(ok => w.once('message', ok))));
  for (let level = a; level <= b; level++) {
    const file = `${dir}/L${level}.pg`; if (existsSync(file)) continue; const t0 = performance.now(), T = texelOf(R, level), [ox, oy] = focus(r, T); const J: Job = { shot, level, cx: ox, cy: oy, h: new SharedArrayBuffer(4 * N * N), a: new SharedArrayBuffer(16 * N * N), m: new SharedArrayBuffer(4 * N * N) }; new Float32Array(J.h).fill(-4000);
    let next = 0; const nb = (N / BL) ** 2; await Promise.all(ws.map(w => new Promise<void>((ok, bad) => { const give = () => { if (next < nb) w.postMessage({ ...J, b: next++ }); else { w.off('message', give); ok(); } }; w.on('message', give); w.once('error', bad); give(); })));
    const t1 = performance.now(); shore(r, T, N, J.cx, J.cy, new Float32Array(J.h), new Uint8Array(J.a), new Uint8Array(J.m), dir, level);
    writeFileSync(file + '.tmp', Buffer.concat([Buffer.from(Float64Array.of(N, T, level, J.cx, J.cy, 0, 0, 0).buffer), new Uint8Array(J.h), new Uint8Array(J.a), new Uint8Array(J.m)])); renameSync(file + '.tmp', file); console.log(`level ${level}: ${T.toFixed(2)} m, made in ${((t1 - t0) / 1000).toFixed(1)} s, shore ${((performance.now() - t1) / 1000).toFixed(1)} s`);
  }
  for (const w of ws) void w.terminate();
}
