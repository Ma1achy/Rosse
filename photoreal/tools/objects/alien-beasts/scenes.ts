// Animals in their places. A place is a world, a ground and its plants; animals are found by asking the world's seeds for a body that can live there; three shots of each: in its place, whole, and close.
import { Mesh, Rand, Scene, TAU, UNIT, type V3, add, cross, hash4, len, mad, mix, noise, sat, scale, smooth, sub, tube, unit } from '../living-ground/kit.ts';
import { type Site, water } from '../living-ground/place.ts';
import { gentle } from '../living-ground/sites.ts';
import { leafColour, starColour } from '../living-ground/light.ts';
import { flora } from '../alien-lands/isle.ts';
import { forest } from '../alien-lands/forest.ts';
import { homeOf, kinds, type Sown } from '../alien-lands/sow.ts';
import { type World, world } from '../alien-lands/world.ts';
import { type Form, formed, hipOf, person } from '../life-core/form.ts';
import type { Genome, Home } from '../life-core/genome.ts';
import { type Skel, stand } from '../life-core/bones.ts';
import { Track, type Gait, aloft, moment, plan, wheel } from '../life-core/move.ts';
import { flock } from '../life-core/mind.ts';
import { type Beast, place, show } from './cast.ts';
import type { Opt, View } from './views.ts';
export const num = (o: Opt, k: string, d: number) => o[k] === undefined ? d : +o[k]!, live = (n: string, o: Partial<World> = {}): World => world(n, { imaginedLife: true, ...o });
export type Kind = Genome & { form: Form; mass: number };
/** The first animal of a world, by seed, that has what the place asks for. */
export function find(w: World, want: (f: Form) => boolean, size: number, nth = 0, from = 1): Kind { const h = homeOf(w); for (let s = from, k = 0; s < 4000; s++) { const g = formed(h, w.seed * 100 + s, size); if (want(g.form) && k++ === nth) return g; } throw new Error('no such body'); }
export const legsOf = (f: Form) => f.reach.filter(l => l.load > 0.5), headsOf = (f: Form) => f.reach.filter(l => l.head > 0).reduce((a, l) => a + l.n, 0), walks = (f: Form) => legsOf(f).length > 0 && !f.ways.wing && !f.ways.bag;
/** An animal on the ground at a moment. */
export interface Actor { b: Beast; mass: number; gait?: Gait; still?: (t: number) => ReturnType<typeof moment> & { fwd?: V3; up?: V3 } }
export const poseOf = (a: Actor, t: number) => a.still ? a.still(t) : moment(a.gait!, a.mass, t);
/** A point of the body frame in the world. */
export const lift = (a: Actor, t: number): ((p: V3) => V3) => { const m = poseOf(a, t) as ReturnType<typeof moment> & { fwd?: V3; up?: V3 }, A = place(m.p, m.fwd ?? [Math.cos(m.yaw), Math.sin(m.yaw), 0], a.b.size, m.up); return p => [A[0]! * p[0] + A[1]! * p[1] + A[2]! * p[2] + A[3]!, A[4]! * p[0] + A[5]! * p[1] + A[6]! * p[2] + A[7]!, A[8]! * p[0] + A[9]! * p[1] + A[10]! * p[2] + A[11]!]; };
export interface Count { tri: number; hairs: number; bones: number; n: number }
export function put(sc: Scene, a: Actor, t: number, eye: V3, pix: number, o: { share?: [number, number]; err?: number; count?: Count; cell?: number } = {}): Skel { const m = poseOf(a, t) as ReturnType<typeof moment> & { fwd?: V3; up?: V3 }, d = Math.max(len(sub(m.p, eye)) - 0.5 * a.b.size, 0.35 * a.b.size), px = a.b.size / (d * pix * (o.err ?? 1)), r = show(sc, a.b, place(m.p, m.fwd ?? [Math.cos(m.yaw), Math.sin(m.yaw), 0], a.b.size, m.up), px, m.ask, { share: o.share, cell: o.cell }); if (o.count) { o.count.tri += r.tri; o.count.hairs += r.hairs; o.count.bones += r.sk.spine.length - 1 + r.sk.chains.reduce((s, c) => s + c.l.length, 0); o.count.n++; } return r.sk; }
/** A herd of one kind: grown ones of both sexes, young beside their mothers, no two alike. */
export function herd(k: Kind, h: Home, S: Site, o: { n: number; young: number; x: number; y: number; r: number; T: number; seed?: number; scare?: { t: number; x: number; y: number; near: number }; drift?: number; free?: (x: number, y: number) => boolean; walk?: number; run?: number }): Actor[] {
  const hip = hipOf(k.form) * k.size, walk = o.walk ?? Math.sqrt(0.10 * 9.81 * h.g * hip), run = o.run ?? Math.sqrt(1.1 * 9.81 * h.g * hip), R = new Rand((o.seed ?? 1) * 37 + 5), who = Array.from({ length: o.n + o.young }, (_, i) => { const calf = i >= o.n, age = calf ? mix(0.15, 0.55, R.u()) : mix(0.9, 1.25, R.u()), sex = R.u() < 0.35 ? 1 : 0; return { size: k.size * (calf ? mix(0.34, 0.62, age / 0.6) : mix(0.88, 1.06, R.u()) * (sex ? 1.06 : 1)), age, sex, mother: calf ? (i - o.n) % o.n : -1 }; });
  const g = (x: number, y: number) => S.at(x, y).z, K = flock({ n: who, seed: o.seed ?? 1, T: o.T, x: o.x, y: o.y, r: o.r, walk, run, scare: o.scare, drift: o.drift, free: o.free }); return who.map((q, i) => { const f = person(k.form, 100 + i + (o.seed ?? 1) * 50, q.age, q.sex); return { b: { f, seed: k.seed + i % 5, size: q.size }, mass: k.mass * (q.size / k.size) ** 3, gait: plan(f, q.size, h, K[i]!, g, i + 3) }; });
}
export interface Land { w: World; site: Site; reach: number; small?: string[]; giants?: boolean; floor?: string[]; herbs?: number; plants?: Sown[]; soil?: V3; green?: V3; stones?: number; litter?: number; dense?: number; keep?: (x: number, y: number, r: number) => boolean; water?: number }
export const pixOf = (fov: number, W: number) => 2 * Math.tan(fov * Math.PI / 360) / W;
/** Ground and plants as seen from one camera; plants give way where animals stand and where the camera must see. */
export function land(sc: Scene, L: Land, eye: V3, look: V3, fov: number, W: number, err = 1): void { const F = flora(L.w), az = Math.atan2(look[1] - eye[1], look[0] - eye[0]) * 180 / Math.PI; forest(sc, { w: L.w, F, site: L.site, eye, az, fov, pix: pixOf(fov, W), err, reach: L.reach, glow: null, giants: L.giants ?? false, small: L.small ?? F.trees.slice(0, 4), slings: 0, vines: 0.6, floorKinds: L.floor, herbs: L.herbs ?? 1, plants: L.plants ?? [], soil: L.soil, green: L.green, stones: L.stones ?? 0.4, litter: L.litter ?? 0.6, dense: L.dense, keep: s => L.keep?.(s.x, s.y, s.S.D * s.age + 0.35 * s.S.R * s.age) ?? true }); if (L.water !== undefined) water(sc, L.site, { eye, reach: L.reach } as never); }
export type Shot = 'place' | 'body' | 'face';
/** Where the camera stands for a shot of an animal at a moment. */
export function camera(a: Actor, t: number, shot: Shot, S: Site, o: { az?: number; d?: number; up?: number; fov?: number; head?: number; aim?: V3 } = {}): { eye: V3; look: V3; fov: number } { const m = poseOf(a, t), sk = stand(a.b.f, m.ask), W = lift(a, t), hc = sk.chains.filter(c => a.b.f.reach[c.reach]!.head > 0)[o.head ?? 0], s = a.b.size, z = sk.spine[6]![2]; let to: V3, D: number, fov: number; if (shot === 'face' && hc) { const n = hc.p.length, h = a.b.f.reach[hc.reach]!.head; to = W(add(scale(hc.p[n - 1]!, 0.42), scale(hc.p[n - 2]!, 0.58))); fov = o.fov ?? 20; D = (o.d ?? 1.25) * h * s * 3.0 / Math.tan(fov * Math.PI / 360) / 2; } else { to = W([0, 0, z]); fov = o.fov ?? 34; D = (o.d ?? 1.1) * s * 1.05 / Math.tan(fov * Math.PI / 360); } if (o.aim) to = add(to, o.aim); const q = (m.yaw * 180 / Math.PI + (o.az ?? 42)) * Math.PI / 180, e: V3 = [to[0] + D * Math.cos(q), to[1] + D * Math.sin(q), to[2] + (o.up ?? 0) * D]; e[2] = Math.max(e[2], S.at(e[0], e[1]).z + Math.min(1.5, 0.25 * s + 0.12)); return { eye: e, look: to, fov }; }
/** Clear of plants on the line of sight and where the animals stand. */
export const open = (eye: V3, spots: { p: V3; r: number }[], wide = 0.35) => (x: number, y: number, r: number): boolean => { for (const s of spots) { if (Math.hypot(x - s.p[0], y - s.p[1]) < s.r + r) return false; const d = sub(s.p, eye), l = Math.hypot(d[0], d[1]) || 1, u = ((x - eye[0]) * d[0] + (y - eye[1]) * d[1]) / l; if (u > -1 && u < l && Math.abs((x - eye[0]) * d[1] - (y - eye[1]) * d[0]) / l < r + 0.4 + wide * s.r * 2 * u / l) return false; } return true; };
void Mesh; void TAU; void UNIT; void cross; void hash4; void mad; void noise; void sat; void smooth; void tube; void unit; void leafColour; void starColour; void kinds; void Track; void aloft; void wheel; void gentle; export type { Opt, View };
