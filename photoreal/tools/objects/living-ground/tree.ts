// A species made ready: materials, skin, its shoots at each level; and trees put together from them.
import { type Affine, Mesh, Scene, UNIT, type V3, type Part, along, sat } from './kit.ts';
import { type Place, type Skel, type Species, grow, wood } from './grow.ts';
import { type Shoot, drawShoot, leaf, shoot } from './leaf.ts';
import { leafColour, season } from './light.ts';
import { reader, skin } from './bark.ts';
export interface Look { /** 0 summer .. 1 leaves brown */ autumn?: number; /** Star temperature, K. */ star?: number; /** Leaves already down, 0..1. */ bare?: number; /** Size of the skin in texels. */ skin?: number }
export interface Kit { S: Species; bark: number; leaf: number; stem: number; extra: number; dry: number; /** Bark as one mean colour, for cells. */ plain: number; read: (u: number, v: number) => number; shoots: Shoot[]; /** mesh number by level and kind */ parts: Map<string, number>; look: Look; sc: Scene }
const NV = 6;
export function ready(sc: Scene, S: Species, look: Look = {}): Kit {
  const n = S.name + JSON.stringify(look), a = S.evergreen ? 0 : look.autumn ?? 0, c = leafColour(season(S.pigment, a, S.red ?? 0), look.star), dc = leafColour({ chl: 0.5, car: 2, ant: 2, brown: 0.35 }, look.star), sk = skin(S.bark, look.skin ?? 512); let t = -1;
  const bark = sc.material('bark ' + n, () => { t = sc.skin(sk); return { kind: 1, refl: [1, 1, 1], rough: S.bark.kind === 'rib' ? 0.5 : S.bark.kind === 'paper' || S.bark.kind === 'peel' ? 0.65 : 0.9, f0: 0.035, tex: t, bump: S.bark.depth * 0.8, moss: S.bark.moss ?? 0 }; });
  const veins = S.leaf.shape === 'needle' ? 0 : S.leaf.shape === 'feather' || S.leaf.shape === 'linear' ? 2 : S.leaf.shape === 'fan' ? 3 : 1, lm = sc.material('leaf ' + n, () => ({ kind: 0, refl: c.refl.map((v, i) => v + (S.felt ?? 0) * ([0.30, 0.32, 0.27][i]! - v)) as V3, tran: c.tran.map(v => v * (1 - (S.felt ?? 0))) as V3, rough: S.gloss ?? 0.45, f0: 0.04, vein: veins, nv: S.leaf.shape === 'linear' ? 3 : S.leaf.shape === 'fan' ? 6 : 9 })), wc = S.bark.kind === 'rib' ? S.bark.top : S.bark.top.map((v, i) => 0.6 * v + 0.35 * c.refl[i]! + 0.02) as V3;
  const stem = sc.material('stem ' + n, () => ({ kind: 4, refl: wc, rough: 0.7 })), extra = sc.material('extra ' + n, () => { const k = S.shoot.extra?.kind; return k === 'blossom' && S.name === 'gorse' ? { kind: 0, refl: [0.62, 0.42, 0.012], tran: [0.4, 0.25, 0.005], rough: 0.6 } : k === 'blossom' ? { kind: 0, refl: [0.60, 0.50, 0.53], tran: [0.33, 0.25, 0.28], rough: 0.7, f0: 0.03 } : k === 'thorn' ? { kind: 4, refl: [0.55, 0.52, 0.45], rough: 0.5 } : { kind: 4, refl: [0.20, 0.125, 0.07], rough: 0.7 }; }), dry = sc.material('dry ' + n, () => ({ kind: 0, refl: dc.refl, tran: [dc.tran[0] * 0.4, dc.tran[1] * 0.4, dc.tran[2] * 0.4], rough: 0.8 }));
  const plain = sc.material('plain ' + n, () => { const m: V3 = [0, 0, 0], c = sk.w * sk.h; for (let i = 0; i < c; i++) for (let a = 0; a < 3; a++) m[a]! += (sk.d[4 * i + a]! / 255) ** 2 / c; return { kind: 4, refl: m, rough: 0.9 }; }); return { plain, S, bark, leaf: lm, stem, extra, dry, read: reader(sk), shoots: S.form === 'crown' || S.form === 'whorl' ? Array.from({ length: NV }, (_, i) => shoot(S.shoot, S.leaf, 31 * i + 7)) : [], parts: new Map(), look, sc };
}
/** The mesh of shoot `kind` at a level, made when first asked for. */
export function part(k: Kit, kind: number, level: number): number {
  const S = k.S, v = S.form === 'crown' || S.form === 'whorl' ? kind % NV : kind, key = `${level}/${v}`; let i = k.parts.get(key); if (i !== undefined) return i; let M = new Mesh(); const mats = { leaf: k.leaf, wood: k.stem, extra: k.extra };
  if (S.form === 'palm') leaf(M, { ...S.leaf, curl: [0.75, 1.15, 1.5, 1.7][v]!, W: S.leaf.W * (v === 3 ? 0.6 : 1), deep: (S.leaf.deep ?? 0.06) }, UNIT, v === 3 ? k.dry : k.leaf, 1, [1, 1, 1], level, v === 3 ? k.dry : k.leaf);
  else if (S.form === 'fork') { const dead = v === 8, s = shoot(dead ? { ...S.shoot, len: 0.13, r: 0.001, gap: 0.0042, lean: 2.35 } : S.shoot, dead ? { ...S.leaf, L: 0.21 } : S.leaf, 5 + v); if (dead) { s.leaves.forEach(l => { const x = l.m[0]! * 0; void x; }); drawShoot(s, { leaf: k.dry, wood: k.dry }, level, 0, M); } else drawShoot(s, mats, level, 0, M); }
  else M = drawShoot(k.shoots[v]!, mats, level, S.evergreen ? 0 : sat(k.look.bare ?? 0), M);
  i = k.sc.add(M); k.parts.set(key, i); return i;
}
export interface Tree { obj: number; K: Skel; tris: number; shoots: number }
/** Object of one tree at a level. fine: face size on the trunk for close views. */
export function tree(k: Kit, E: Place, level = 0, fine = 0, top = 4, K: Skel = grow(k.S, E), pose?: { P: V3[]; at: Affine[] }): Tree {
  const M = wood(k.S, K, k.bark, level, { fine, skin: fine ? k.read : undefined, depth: k.S.bark.depth, cell: k.S.bark.cell, P: pose?.P, top }), parts: Part[] = [{ mesh: k.sc.add(M), m: UNIT }]; let tris = M.nt; if (k.S.form === 'column') spines(k, K, parts, level); else if ((k.look.bare ?? 0) < 0.995 || k.S.evergreen) K.at.forEach((a, i) => { const big = level === 3 && k.shoots.length > 0; if (big && i % 4 !== 1) return; const id = part(k, a.kind, level), d = 0.80 + 0.26 * a.lit; parts.push({ mesh: id, m: big ? wide(pose ? pose.at[i]! : a.m) : pose ? pose.at[i]! : a.m, tint: [a.tint[0] * d, a.tint[1] * d, a.tint[2] * d] }); tris += k.sc.mesh[id]!.nt; });
  return { obj: k.sc.object(parts), K, tris, shoots: K.at.length };
}
/** Level 3 keeps one shoot in four, twice the size. */
const wide = (m: Affine): Affine => m.map((v, i) => i % 4 === 3 ? v : 2 * v);
/** Clusters of spines on the ribs. */
function spines(k: Kit, K: Skel, parts: Part[], level: number): void { if (level > 0) return; const key = `sp${level}`; let id = k.parts.get(key); if (id === undefined) { const M = new Mesh(); for (let i = 0; i < (level ? 5 : 13); i++) { const a = i * 2.4, e = 0.35 + 0.95 * (i / 13); leaf(M, { shape: 'needle', L: 0.032 + 0.02 * ((i * 7) % 3) / 3, W: 0.0016 * (level ? 2 : 1) }, along([Math.cos(e), Math.sin(e) * Math.cos(a), Math.sin(e) * Math.sin(a)], [0, 0, 1], [0, 0, 0]), k.extra, 1, [2.6, 3.6, 5], 1); } id = k.sc.add(M); k.parts.set(key, id); }
  for (let i = 1; i < K.n; i++) { const u = K.up[i]!; if (u < 0 || K.r[i]! < 0.03) continue; const p = K.P[i]!, q = K.P[u]!, d: V3 = [p[0] - q[0], p[1] - q[1], p[2] - q[2]], f = along(d, [1, 0, 0], [0, 0, 0]); for (let s = 0; s < 3; s++) for (let r = 0; r < 16; r++) { const a = Math.PI * 2 * r / 16, x = Math.cos(a), y = Math.sin(a), t = s / 3, o: V3 = [f[0]! * x + f[1]! * y, f[4]! * x + f[5]! * y, f[8]! * x + f[9]! * y], R = (K.r[u]! + (K.r[i]! - K.r[u]!) * t) * 1.03, c: V3 = [q[0] + d[0] * t + o[0] * R, q[1] + d[1] * t + o[1] * R, q[2] + d[2] * t + o[2] * R], m = along(d, o, c); parts.push({ mesh: id, m }); } } }
export { grow };
