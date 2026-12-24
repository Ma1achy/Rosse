// The pictures: which body, where the camera stands, when.
import { cool, glowTable } from './thermal.ts';
import { fbm, n3, rnd, shared, smooth } from './fast.ts';
import { type LakeMap, type LakeSpec, solveLake } from './lake.ts';
import { lakeLights } from './crust.ts';
import { type LakeArgs, LEVEL } from './scene-lake.ts';
import { type Grid, blockMax, frame, grid, ground, look, nrm, slabs, volume } from './trace.ts';
import { dome, stars } from './sky.ts';
import { level, putDrops, putStars, reduce, save } from './develop.ts';
import type { Ctx } from './draw.ts';
import * as SL from './scene-lake.ts';
import { type Eruption, type Land, erupt, newLand, settle } from './land.ts';
import { type Flow, type LandArgs, type Vent, flowLights } from './scene-land.ts';
import { type GlobeArgs, type Plume, type WorldKind, newMaps, vents, wide } from './scene-globe.ts';
import { planck } from '../planet-surfaces/materials.ts';
import { spectrum } from './thermal.ts';
import { type AshArgs, type AshSpec, puffs, stroke } from './scene-ash.ts';
import * as SA from './scene-ash.ts';
import * as SD from './scene-land.ts';
import { type Jet, clots, jetLights } from './fountain.ts';

const LAKE = new URL('./scene-lake.ts', import.meta.url).href, TRACE = new URL('./trace.ts', import.meta.url).href, ASH = new URL('./scene-ash.ts', import.meta.url).href, GLOBE = new URL('./scene-globe.ts', import.meta.url).href, LAND = new URL('./scene-land.ts', import.meta.url).href;
type Draw = (c: Ctx, name: string) => Promise<void>;
const spec: LakeSpec = { seed: 7, size: 220, n: 640, speed: 0.35, plates: 15, dt: 0.5, time: 420, shots: [420] };
export function lakeMaps(c: Ctx, s: LakeSpec): LakeMap[] { const a = c.keep('lake', s, () => { const r: Float32Array[] = []; solveLake(s, (_, m) => r.push(m.age, m.id, m.pu, m.pv, m.shore, m.stir)); return r; }); return s.shots.map((_, k) => ({ n: s.n, size: s.size, age: a[k * 6]!, id: a[k * 6 + 1]!, pu: a[k * 6 + 2]!, pv: a[k * 6 + 3]!, shore: a[k * 6 + 4]!, stir: a[k * 6 + 5]! })); }

/** A place on the rim, within an arc of azimuths (degrees), that sees most of the lake from `up` m above the ground. */
function vantage(gs: Grid[], a0: number, a1: number, up: number): number[] { let best = -1, at = [0, 0, 0]; for (let a = a0; a <= a1; a += 3) for (let r = 140; r < 215; r += 1.5) { const x = Math.sin(a / 57.296) * r, y = Math.cos(a / 57.296) * r, g = ground(gs, x, y); if (g < -8) continue; const z = g + up; let s = 0; for (let j = 0; j < 9; j++) for (let i = 0; i < 9; i++) { const X = (i - 4) * 20, Y = (j - 4) * 17; if (Math.hypot(X / 92, Y / 74) > 1) continue; let ok = 1; for (let k = 1; k < 60; k++) { const t = k / 60; if (z + (LEVEL + 0.5 - z) * t < ground(gs, x + (X - x) * t, y + (Y - y) * t) - (t > 0.97 ? 1 : 0)) { ok = 0; break; } } s += ok; } if (s > best) { best = s; at = [x, y, z]; } } return at; }
async function lake(c: Ctx, name: string, o: { eye: number[]; at: number[]; fov: number; sun?: number; sunAz?: number; mid: number; smoke: number; rim?: boolean }): Promise<void> {
  const m = lakeMaps(c, spec)[0]!; c.log('lake map'); const inner = grid(2048, 1300, shared(2048 ** 2)), outer = grid(1024, 48000, shared(1024 ** 2));
  await Promise.all([c.par(LAKE, 'bake', { spec, g: inner, outer: false }, 2048)]); await c.par(LAKE, 'bake', { spec, g: outer, outer: true }, 1024); blockMax(inner); blockMax(outer); const gs = [inner, outer], g = glowTable(), k = cool(), L = lakeLights(m, k, g, LEVEL + 0.3);
  const D = o.sun !== undefined ? dome(o.sun, o.sunAz ?? 0) : null, v = volume(-190, -190, LEVEL, 420, 420, 330, 3.0, 2, { alb: [0.93, 0.9, 0.86], amb: D ? D.amb : [2.2e-4, 2.2e-4, 2.2e-4], sunG: 0.6 }); await c.par(LAKE, 'gas', { v, spec, t: 40, k: o.smoke }, v.nz); await c.par(TRACE, 'lightSlab', { v, L }, slabs(v)); c.log(`ground, gas, ${L.length / 10} lights`);
  const W = Math.round(1600 * c.scale) * c.ss, H = Math.round(900 * c.scale) * c.ss, F = frame(W, H, 900), eye = o.rim ? vantage(gs, o.eye[0]!, o.eye[1]!, o.eye[2]!) : o.eye, cam = look(eye, o.at, o.fov), A: LakeArgs = { key: name + W, spec, lake: m, cool: k, glow: g, gs, lights: L, vol: v, dome: D, night: 1, cam, F, level: LEVEL, t: 0, seed: 1 };
  await c.par(LAKE, 'strip', A, H, 8); c.log('light'); putStars(SL.make(A), F, stars()); const I = reduce(F, c.ss); save(`${c.out}/${name}`, I, o.mid, { linear: true }); c.log(`exposed for ${o.mid} cd/m2; median ${level(I, 0.5).toPrecision(3)}, 99th ${level(I, 0.99).toPrecision(3)}`);
}
// ---- lava land
interface LandSpec { seed: number; n: number; size: number; slope: number; flows: number; fissure: boolean; rough: number }
/** Older flows from random vents, then the live eruption from a fissure across the slope. y points down the slope. */
function landMap(c: Ctx, s: LandSpec): { land: Land; flows: Flow[] } {
  const base = (x: number, y: number) => -s.slope * y + 9 * fbm(x, y, s.seed, 420, 6, 0.5, 2) + (s.fissure ? ramparts(x, y) : 0), flows: Flow[] = [], es: Eruption[] = [], r = (k: number, a: number) => rnd(k, a, s.seed);
  for (let k = 0; k < s.flows; k++) { const rough = r(k, 5) < s.rough ? 1 : 0; es.push({ x: (r(k, 1) - 0.5) * s.size * 0.9, y: (-0.48 + 0.75 * r(k, 2) ** 1.6) * s.size, volume: (3e4 + 2.6e5 * r(k, 3) ** 2) * (s.size / 1600) ** 2, hold: 0.7 + 1.6 * r(k, 4), id: k }); flows.push({ rough, age: 1500 * Math.exp(-5.5 * k / s.flows) * (0.6 + 0.8 * r(k, 6)), hot: 0 }); }
  if (s.fissure) { es.push({ x: -150, y: -s.size * 0.27 + 14, volume: 1.5e5, hold: 1.5, id: s.flows, line: [300, 0] }, { x: -40, y: -s.size * 0.27 + 14, volume: 2.4e5, hold: 1.9, id: s.flows + 1, line: [90, 0] }); flows.push({ rough: 0.8, age: 0, hot: 9000 }, { rough: 1, age: 0, hot: 3500 }); }
  const a = c.keep('land', { s, v: 3 }, () => { const L = newLand(s.n, s.size, base); for (const e of es) { erupt(L, e, e.id >= s.flows ? 90 : 34); } settle(L); return [L.h, L.id, L.thick, L.s, L.dx, L.dy, L.flux]; }); return { land: { n: s.n, size: s.size, h: a[0]!, id: a[1]!, thick: a[2]!, s: a[3]!, dx: a[4]!, dy: a[5]!, flux: a[6]! }, flows };
}
/** Spatter banks along the fissure, open on the downhill side in the middle, and one older cone. */
function ramparts(x: number, y: number): number { const Y = y + 1600 * 0.27, e = smooth(185, 150, Math.abs(x)), g = 1 - 0.95 * smooth(75, 45, Math.abs(x)) * smooth(0, 6, Y), w = 1 + 0.5 * n3(x / 16, 3, 1), d = Math.abs(Y) - 10, r = Math.hypot(x + 420, Y + 190), cone = 62 * Math.exp(-((Math.max(0, r - 26) / 62) ** 1.25)) - 22 * smooth(30, 6, r); return e * g * w * 8.5 * Math.exp(-((d / 7.5) ** 2)) + cone; }
interface LandView { spec: LandSpec; eye?: number[]; at?: number[]; fov: number; sun?: number; sunAz?: number; mid: number; jets?: boolean; smoke?: number; night?: number; front?: boolean; toes?: number; far?: number }
async function landView(c: Ctx, name: string, o: LandView): Promise<void> {
  const { land, flows } = landMap(c, o.spec); c.log('land map'); const S = o.spec, inner = grid(land.n, land.size, land.h), outer = grid(1024, 60000, shared(1024 ** 2)); for (let j = 0; j < 1024; j++) for (let i = 0; i < 1024; i++) { const x = (i + 0.5) * 60000 / 1024 - 30000, y = (j + 0.5) * 60000 / 1024 - 30000, r = Math.hypot(x, y); outer.h[j * 1024 + i] = -S.slope * y * Math.exp(-r / 9000) + 9 * fbm(x, y, S.seed, 420, 2, 0.5, 60) + (o.far ?? 0) * (330 * Math.max(0, fbm(x, y, 2, 9000, 8, 0.48, 60)) * smooth(2500, 9000, r) + 1500 * Math.exp(-((Math.hypot(x - 9000, y + 21000) / 7000) ** 1.3))); }
  blockMax(inner); blockMax(outer); const gs = [inner, outer], g = glowTable(), k = cool(), D = o.sun !== undefined ? dome(o.sun, o.sunAz ?? 0) : null; let qmax = 0; { const f: number[] = []; for (let q = 0; q < land.flux.length; q++) if (land.id[q]! >= S.flows) f.push(land.flux[q]!); f.sort((a, b) => a - b); qmax = f[Math.floor(f.length * 0.985)] ?? 1; }
  const W = Math.round(1600 * c.scale) * c.ss, H = Math.round(900 * c.scale) * c.ss, F = frame(W, H, 1500), A: LandArgs = { key: name + W, land, flows, qmax, cool: k, glow: g, gs, lights: new Float32Array(0), vols: [], dome: D, night: o.night ?? 1, cam: look([0, 0, 0], [0, 1, 0], o.fov), F, seed: 1, t: 0, red: [0.14, 0.066, 0.042], ...(o.toes ? { toes: o.toes } : {}), ...(D ? { haze: { beta: [1.3e-5, 2.1e-5, 4.2e-5], H: 5000 } } : {}) };
  const jets: Jet[] = [], vents: Vent[] = []; let drops = new Float32Array(0); const lights: number[] = [...flowLights(A)];
  if (o.jets) { const y0 = -S.size * 0.27; for (let i = 0; i < 15; i++) { const x = -145 + 290 * (i + 0.5 * rnd(i, 1, 8)) / 15, ht = 14 + 62 * Math.exp(-((x / 75) ** 2)) * (0.65 + 0.7 * rnd(i, 2, 8)) + 14 * rnd(i, 3, 8), z = ground(gs, x, y0) + 1; jets.push({ x, y: y0, z, height: ht, share: 0.4 + ht / 40, tilt: [0.05 * (rnd(i, 4, 8) - 0.5), 0.05 * (rnd(i, 5, 8) - 0.3)] }); vents.push({ x, y: y0, z, r: 9 + ht * 0.13, k: 0.010 * (o.smoke ?? 1) * (0.5 + ht / 60) }); } drops = clots(jets, 330000, 3, k, g, { wind: [3, 1], floor: (x, y) => ground(gs, x, y) }); lights.push(...jetLights(drops, jets)); }
  A.lights = Float32Array.from(lights);
  if (o.smoke) { const v = volume(-420, -S.size * 0.27 - 260, -60, 1150, 620, 640, 6, 2, { alb: [0.95, 0.93, 0.9], sunG: 0.6, ...(D ? { sun: D.sun, sunDir: D.dir, amb: D.amb } : { amb: [2.2e-4, 2.2e-4, 2.2e-4] }) }); await c.par(LAND, 'fume', { v, vents, t: 30, wind: [5.2, -1.2], rise: 9, gs, low: 1.2e-4 }, v.nz); await c.par(TRACE, 'lightSlab', { v, L: A.lights }, slabs(v)); A.vols.push(v); } c.log(`${A.lights.length / 10} lights, ${drops.length / 10} clots, sun ${D?.sun.map(x => x.toPrecision(3))}`);
  let eye: number[], at: number[]; if (o.front) { let q = 0, b = -1e9; for (let i = 0; i < land.s.length; i++) if (land.id[i] === S.flows + 1 && land.s[i]! < 1e8) { const y = (i / land.n | 0), x = i % land.n, v = y - Math.abs(x - land.n / 2) * 0.3; if (y < land.n * 0.94 && v > b) { b = v; q = i; } } const cc = land.size / land.n, x = (q % land.n + 0.5) * cc - land.size / 2, y = ((q / land.n | 0) + 0.5) * cc - land.size / 2, e = o.eye!; eye = [x + e[0]!, y + e[1]!, 0]; at = [x + o.at![0]!, y + o.at![1]!, 0]; eye[2] = ground(gs, eye[0]!, eye[1]!) + e[2]!; at[2] = ground(gs, at[0]!, at[1]!) + o.at![2]!; } else { eye = [...o.eye!]; eye[2] = ground(gs, eye[0]!, eye[1]!) + o.eye![2]!; at = [...o.at!]; at[2] = ground(gs, at[0]!, at[1]!) + o.at![2]!; }
  A.cam = look(eye, at, o.fov); await c.par(LAND, 'strip', A, H, 8); c.log('light'); const V = SD.make(A); if (o.night !== 0) putStars(V, F, stars()); if (drops.length) putDrops(V, F, drops, 1 / 50); const I = reduce(F, c.ss); save(`${c.out}/${name}`, I, o.mid, { linear: true }); c.log(`exposed for ${o.mid} cd/m2; median ${level(I, 0.5).toPrecision(3)}, 99th ${level(I, 0.99).toPrecision(3)}`);
}
const live: LandSpec = { seed: 3, n: 640, size: 1600, slope: 0.075, flows: 9, fissure: true, rough: 0.45 };
// ---- whole worlds
interface GlobeView { kind: WorldKind; from: number[]; dist: number; fov: number; sun: number[]; mid: number; at?: number[]; um?: number[]; night?: number; back?: 'jupiter'; cross?: number }
/** Star light on the body in cd/m2 x sr (illuminance by band). */
const starE = (T: number, flux: number) => { const k = flux / (5.670374e-8 * T ** 4) * Math.PI; return spectrum(l => planck(l, T) * k); };
const unit = (a: number[]) => { const l = Math.hypot(...a); return a.map(x => x / l); };
async function globe(c: Ctx, name: string, o: GlobeView): Promise<void> {
  const m = newMaps(), { pats, mounts } = vents(11), R = { io: 1.8216e6, magma: 9.6e6, young: 6.4e6 }[o.kind], sunR = o.kind === 'magma' ? 0.42 : 0.001, axis = o.kind === 'young' ? unit([0.55, -0.75, 0.35]) : [1, 0, 0], Tsub = 2850, n = 512, Tn = shared(n);
  for (let i = 0; i < n; i++) Tn[i] = (Tsub ** 4 * wide(-1 + 2 * i / (n - 1), sunR) / wide(1, sunR) + 180 ** 4) ** 0.25;                         // local balance under a wide star
  await c.par(GLOBE, 'bake', { kind: o.kind, m, seed: 4, pats: o.kind === 'io' ? pats : [], mounts: o.kind === 'io' ? mounts : [], Tsub, cosShore: [], axis, Tn }, 2048, 32); c.log('maps');
  const W = Math.round(1600 * c.scale) * c.ss, H = Math.round(1000 * c.scale) * c.ss, F = frame(W, H, 1e9), eye = unit(o.from).map(x => x * R * o.dist), at = (o.at ?? [0, 0, 0]).map(x => x * R), cam = look(eye, at, o.fov), sun = unit(o.sun), E = o.kind === 'io' ? starE(5772, 50.3) : o.kind === 'magma' ? starE(4600, 5.670374e-8 * Tsub ** 4 / 0.94) : starE(5400, 950);
  const plumes: Plume[] = o.kind === 'io' ? [{ d: pats[0]!.d, H: 300e3, k: 0.55, col: [0.85, 0.92, 1.1], shade: [0.8, 1, 1.5] }, { d: pats[3]!.d, H: 330e3, k: 0.42, col: [0.8, 0.92, 1.2], shade: [0.8, 1, 1.4] }, { d: pats[2]!.d, H: 85e3, k: 0.7, col: [0.9, 0.95, 1.05], shade: [1, 1, 1.1] }] : [];
  const A: GlobeArgs = { key: name, kind: o.kind, m, F, glow: glowTable(o.um), R, ...cam, sun, sunL: o.um ? [0, 0, 0] : E.map(x => x * 1), sunR, seed: 3, plumes: o.um ? [] : plumes, air: o.um || o.kind === 'io' ? { H: 1, tau: [0, 0, 0], em: 0 } : o.kind === 'magma' ? { H: 26e3, tau: [0.020, 0.012, 0.010], em: 0.62 } : { H: 38e3, tau: [0.10, 0.15, 0.24], em: 0.80 }, back: o.back ?? null, ring: o.kind === 'young', cloudCol: o.kind === 'magma' ? [0.50, 0.46, 0.40] : [0.45, 0.42, 0.38], amb: o.kind === 'io' && !o.um && o.back ? E.map(x => x * 0.002) : [0, 0, 0] };
  await c.par(GLOBE, 'strip', A, H, 8); c.log('light'); const v = { ...cam, W, H } as unknown as Parameters<typeof putStars>[0]; if (!o.um) putStars(v, F, stars(60000, 9.5), o.night ?? 1); const I = reduce(F, c.ss); if (o.um) { const b = I.rgb; void b; } save(`${c.out}/${name}`, I, o.mid, { linear: true, cross: o.cross ?? 0.035 }); c.log(`exposed for ${o.mid}; median ${level(I, 0.5).toPrecision(3)}, 99th ${level(I, 0.99).toPrecision(3)}`);
}
// ---- ash column
async function ash(c: Ctx, name: string, o: { eye: number[]; at: number[]; fov: number; sun?: number; sunAz?: number; mid: number; bolts: number; night: number; dx: number; t?: number }): Promise<void> {
  const inner = grid(1536, 14000, shared(1536 ** 2)), outer = grid(1024, 120000, shared(1024 ** 2)); await c.par(ASH, 'bake', { g: inner, seed: 6 }, 1536); await c.par(ASH, 'bake', { g: outer, seed: 6 }, 1024); blockMax(inner); blockMax(outer); const gs = [inner, outer], vent = ground(gs, 0, 0), g = glowTable(), k = cool(), D = o.sun !== undefined ? dome(o.sun, o.sunAz ?? 0) : null;
  const spec: AshSpec = { seed: 5, top: 5600, r0: 150, spread: 1500, wind: [1900, 500], vent, t: o.t ?? 100, puffs: 760, ext: 0.022 }, P = puffs(spec), dx = o.dx / Math.max(0.6, Math.min(1, c.scale * 1.3)), v = volume(-2100, -3300, vent - 700, 8600, 7200, 7300, dx, 3, { alb: [0.90, 0.865, 0.82], sunG: 0.55, ...(D ? { sun: D.sun, sunDir: D.dir, amb: D.amb } : { amb: [2.2e-4, 2.2e-4, 2.2e-4] }) });
  await c.par(ASH, 'fill', { v, P, spec, gs }, v.nz, 8); c.log(`${P.length} puffs, grid ${v.nx}x${v.ny}x${v.nz}`);
  const jets: Jet[] = [0, 1, 2, 3, 4].map(i => ({ x: 60 * Math.cos(i * 2.5), y: 60 * Math.sin(i * 2.5), z: vent + 5, height: 330 + 260 * rnd(i, 1, 3), share: 1, tilt: [0.12 * (rnd(i, 2, 3) - 0.5), 0.12 * (rnd(i, 3, 3) - 0.5)] })), drops = clots(jets, 60000, 5, k, g, { floor: (x, y) => ground(gs, x, y) }); for (let q = 0; q < drops.length; q += 10) drops[q + 6]! *= 7;      // bombs and sheets of melt metres across, not drops
  const L = [...jetLights(drops, jets, 0.35)], bolt: number[] = [], col = [2.1e8, 2.4e8, 4.2e8], ex = 0.02; for (let b = 0; b < o.bolts; b++) { const h0 = 250 + 1900 * rnd(b, 1, 4), h1 = h0 + (rnd(b, 2, 4) - 0.35) * 1900, a0 = rnd(b, 3, 4) * 6.28, side = 1.05, r0 = (150 + 0.135 * h0) * side + 60, r1 = (150 + 0.135 * Math.max(h1, 0)) * side + 60, le = (h: number) => (Math.max(h, 0) / spec.top) ** 1.7, d = nrm([o.eye[0]!, o.eye[1]!, 0]), w = (a0 - 3.14) * 0.42, p = (r: number, h: number, s: number) => { const a = Math.atan2(d[1]!, d[0]!) + s; return [spec.wind[0]! * le(h) + r * Math.cos(a), spec.wind[1]! * le(h) + r * Math.sin(a), vent + Math.max(60, h)]; }; const S = stroke(p(r0, h0, w), p(r1, h1, w + 0.9 * (rnd(b, 5, 4) - 0.5)), 2.2, b + 3); let X = 0, Y = 0, Z = 0, A = 0; for (const s of S) { bolt.push(s[0]!, s[1]!, s[2]!, s[3]! / ex, s[4]! / ex, s[5]! / ex, s[6]!, ...col.map(q => q * 0.0022 * 0.05)); const l = Math.hypot(s[3]!, s[4]!, s[5]!) * s[6]! * 2; X += s[0]! * l; Y += s[1]! * l; Z += s[2]! * l; A += l; } L.push(X / A, Y / A, Z / A, 0, 0, 0, ...col.map(q => q * 0.0022 * 0.05 * A * 4), 4e4); }
  const lights = Float32Array.from(L); await c.par(TRACE, 'lightSlab', { v, L: lights, gs }, slabs(v), 2); c.log(`${lights.length / 10} lights`);
  const W = Math.round(1600 * c.scale) * c.ss, H = Math.round(1000 * c.scale) * c.ss, F = frame(W, H, 26000), eye = [o.eye[0]!, o.eye[1]!, ground(gs, o.eye[0]!, o.eye[1]!) + o.eye[2]!], cam = look(eye, o.at, o.fov), A: AshArgs = { key: name + W, gs, lights, vols: [v], dome: D, night: o.night, cam, F, seed: 1, ...(D ? { haze: { beta: [1.2e-5, 2e-5, 4e-5], H: 3500 } } : {}) }; await c.par(ASH, 'strip', A, H, 6); c.log('light');
  const V = SA.make(A); putStars(V, F, stars()); putDrops(V, F, drops, 1 / 15); putDrops(V, F, Float32Array.from(bolt), ex); const I = reduce(F, c.ss); save(`${c.out}/${name}`, I, o.mid, { linear: true }); c.log(`exposed for ${o.mid}; median ${level(I, 0.5).toPrecision(3)}, 99th ${level(I, 0.99).toPrecision(3)}`);
}
export const VIEWS: Record<string, Draw> = {
  'lake-night': (c, n) => lake(c, n, { eye: [170, 215, 3], rim: true, at: [4, 0, -118], fov: 54, mid: 5, smoke: 0.011 }),
  'lake-dusk': (c, n) => lake(c, n, { eye: [170, 215, 3], rim: true, at: [10, 30, -88], fov: 68, sun: -5.5, sunAz: 0.5, mid: 14, smoke: 0.009 }),
  'lake-close': (c, n) => lake(c, n, { eye: [-20, -52, LEVEL + 9], at: [5, 20, LEVEL - 2], fov: 50, mid: 30, smoke: 0.006 }),
  'fissure-dusk': (c, n) => landView(c, n, { spec: live, eye: [190, 10, 26], at: [-10, -400, 38], fov: 40, sun: -4.5, sunAz: 3.5, mid: 22, jets: true, smoke: 1 }),
  'front-dusk': (c, n) => landView(c, n, { spec: live, front: true, eye: [5, 19, 1.8], at: [-1, -4, 1.6], fov: 46, sun: -5, sunAz: 3.3, mid: 7 }),
  'plain-day': (c, n) => landView(c, n, { spec: { ...live, fissure: false, flows: 14, seed: 5, slope: 0.03 }, eye: [40, 300, 1.9], at: [20, 200, -1], fov: 55, sun: 24, sunAz: 1.9, mid: 2600, night: 0, far: 1 }),
  'io-day': (c, n) => globe(c, n, { kind: 'io', from: [0.80, 0.52, 0.16], dist: 7, fov: 19.5, sun: [0.95, -0.42, 0.1], mid: 330, back: 'jupiter' }),
  'io-night': (c, n) => globe(c, n, { kind: 'io', from: [0.80, 0.42, 0.16], dist: 7, fov: 19.5, sun: [-0.86, -0.50, -0.05], mid: 0.4 }),
  'io-infrared': (c, n) => globe(c, n, { kind: 'io', from: [0.80, 0.42, 0.16], dist: 7, fov: 19.5, sun: [-0.9, -0.4, 0], mid: 1.2, um: [4.8, 3.3, 2.1] }),
  'magma-day': (c, n) => globe(c, n, { kind: 'magma', from: [0.72, 0.66, 0.22], dist: 7, fov: 19.5, sun: [1, 0, 0], mid: 6e6 }),
  'magma-crescent': (c, n) => globe(c, n, { kind: 'magma', from: [-0.62, 0.74, 0.25], dist: 7, fov: 19.5, sun: [1, 0, 0], mid: 9e5 }),
  'magma-night': (c, n) => globe(c, n, { kind: 'magma', from: [-0.99, 0.10, 0.09], dist: 1.85, fov: 74, sun: [1, 0, 0], mid: 900 }),
  'young': (c, n) => globe(c, n, { kind: 'young', from: [0.55, -0.80, 0.42], dist: 11, fov: 24, sun: [0.75, 0.6, 0.15], mid: 4e4 }),
  'ash-dusk': (c, n) => ash(c, n, { eye: [2500, -15500, 60], at: [900, 0, 3900], fov: 40, sun: 3.5, sunAz: -1.9, mid: 900, bolts: 0, night: 0, dx: 28 }),
  'ash-night': (c, n) => ash(c, n, { eye: [2500, -12500, 60], at: [700, 0, 3500], fov: 42, sun: -7.5, sunAz: -1.2, mid: 4, bolts: 4, night: 1, dx: 28 }),
};
