import test from 'node:test';
import assert from 'node:assert/strict';
import { type V3, Scene, sub, len } from '../kit.ts';
import { grow, mainKid } from '../grow.ts';
import { BUSHES, SPECIES } from '../species.ts';
import { ready, tree } from '../tree.ts';
const E = { age: 0.7, seed: 5, crowd: 0 };
test('at least twelve kinds, and every one grows sound wood', () => {
  assert.ok(Object.keys(SPECIES).length >= 12); for (const S of [...Object.values(SPECIES), ...Object.values(BUSHES)]) { const K = grow(S, E); assert.ok(K.n > 20, S.name); let foot = 0; for (let i = 0; i < K.n; i++) { assert.ok(K.up[i]! < i, 'a piece comes after what bears it'); for (const v of [...K.P[i]!, K.r[i]!]) assert.ok(Number.isFinite(v), S.name); if (K.up[i]! < 0) foot = Math.max(foot, K.r[i]!); } if (S.form === 'crown' && !S.stems) assert.ok(Math.abs(foot / (K.D / 2) - 1) < 0.08, `${S.name} foot ${foot} for ${K.D / 2}`); }
});
test('same place, age and seed: the same tree; another seed: another', () => { for (const n of ['oak', 'spruce', 'palm', 'joshua']) { const a = grow(SPECIES[n]!, E), b = grow(SPECIES[n]!, E), c = grow(SPECIES[n]!, { ...E, seed: 6 }); assert.deepEqual(a.P, b.P); assert.deepEqual(a.r, b.r); assert.notDeepEqual(a.P.slice(0, 40), c.P.slice(0, 40)); } });
test('no branch is thicker than the wood that bears it', () => { for (const n of ['oak', 'birch', 'pine', 'mangrove', 'maple']) { const K = grow(SPECIES[n]!, E); let bad = 0; for (let i = 1; i < K.n; i++) if (K.up[i]! >= 0 && K.r[i]! > K.r[K.up[i]!]! * 1.001) bad++; assert.ok(bad <= K.n * 0.002, `${n}: ${bad} of ${K.n}`); assert.ok(mainKid(K).length === K.n); } });
test('a wood draws trees up: taller, narrower, bare below', () => { const a = grow(SPECIES.oak!, { ...E, age: 1 }), b = grow(SPECIES.oak!, { ...E, age: 1, crowd: 1 }); assert.ok(b.H > a.H * 1.1 && b.R < a.R * 0.7 && b.base > a.base * 1.8 && b.D < a.D); });
test('light from one side fills that side of the crown', () => { const side: V3 = [1, 0, 0], K = grow(SPECIES.oak!, { ...E, side, lean: 1 }), x = K.at.map(a => a.m[3]!); assert.ok(x.reduce((s, v) => s + v, 0) / x.length > 0.08 * K.R); });
test('years of wind bend a tree to leeward and thin its windward side', () => { const K = grow(SPECIES.pine!, { ...E, wind: [1, 0, 0], gale: 0.8 }), F = grow(SPECIES.pine!, E), stem = (k: typeof K, z: number) => { let b = 1e9, x = 0; k.P.forEach((p, i) => { if (k.ord[i] === 0 && Math.abs(p[2] - z) < b) { b = Math.abs(p[2] - z); x = p[0]; } }); return x; }, tip = (k: typeof K) => stem(k, 99), windward = (k: typeof K) => k.at.filter(a => a.m[3]! < stem(k, a.m[11]!)).length / k.at.length; assert.ok(tip(K) > tip(F) + 1 && windward(K) < 0.7 * windward(F) && K.H < F.H, `${windward(K)} ${windward(F)}`); });
test('weak pull gives tall thin trees, strong pull short thick ones', () => { const s = (g: number) => { const K = grow(SPECIES.pine!, { ...E, g }); return K.H / K.D; }; assert.ok(s(0.4) > 1.4 * s(1) && s(2) < 0.8 * s(1)); });
test('a coarser level keeps leaf area', () => { for (const n of ['oak', 'birch', 'maple', 'pine', 'willow', 'redwood']) { const sc = new Scene(), k = ready(sc, SPECIES[n]!, { skin: 8 }), A = [0, 1, 2, 3].map(l => { const m0 = sc.obj.length; tree(k, E, l); const o = sc.obj[m0]!; let s = 0, c = 0; for (const p of o) { if (c++ === 0) continue; s += sc.mesh[p.mesh!]!.area(m => m === k.leaf) * Math.hypot(p.m[0]!, p.m[4]!, p.m[8]!) ** 2; } return s; }); for (const l of [1, 2, 3]) assert.ok(Math.abs(A[l]! / A[0]! - 1) < 0.16, `${n} level ${l}: ${(A[l]! / A[0]!).toFixed(3)}`); } });
void sub; void len;
