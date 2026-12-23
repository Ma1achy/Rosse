// How materials meet: rock where it is steep, broken rock under it, soil and sand where it is flat and hollow. The borders follow relief and are broken at every size.
import { ST, bit, f2, n2, sat, smooth, stone } from '../lib.ts'; import { type Rock, lay, rock, rubble } from '../matter.ts'; import { blend } from '../light.ts'; import { type Out, type Site, blank, over, tint } from '../tiles.ts';
export const fresh = (o: Out): Out => { o.h = 0; o.a = 1; o.f0 = 0.04; o.wet = 0; o.soft = 0; return o; };
const R1 = blank(), R2 = blank();
export interface Country { rock: Rock; big?: number; /** slope at which soil no longer holds */ bare?: number; /** largest fallen block, m; 0 none */ scree?: number; soil(Q: Site, S: Out): void; /** scale of cliffs, m */ R?: number; seed?: number; screeC?: readonly number[]; kinds?: readonly Rock[] }
export const seen = { rock: 0, scree: 0 };
export function country(K: Country, Q: Site, S: Out): void {
  const s = K.seed ?? 300, R = K.R ?? 20, bare = K.bare ?? 0.75, br = f2(Q.x, Q.y, R * 0.7, 0.55, Q.fp, s, 8), hol = Q.hollow(R * 0.25), w = smooth(bare - 0.10, bare + 0.10, Q.slope + 0.07 * br - 0.9 * hol), D = K.scree ?? 0, sc = D ? smooth(0.32, 0.48, Q.slope + 0.05 * br) * smooth(0.45, 0.8, Q.rise(R) + 0.06 * br) : 0; seen.rock = w; seen.scree = sc;
  if (w < 1) { K.soil(Q, S); if (sc > 0) { rubble(K.rock, D, 0.75, 0, 0.62, Q, fresh(R1), s + 40, K.screeC ?? GRIT, K.kinds, undefined, 1.03); lay(S, R1, sc); } } if (w > 0) { rock(K.rock, Q, fresh(R2), s + 80, K.big ?? 1); lay(S, R2, w); }
}
const GRIT = blend({ quartz: 0.4, illite: 0.4, goethite: 0.05 });
/** Low bushes or tussocks standing apart; from far away their share of the ground. */
export function bushes(Q: Site, S: Out, D: number, cover: number, c: readonly number[], s: number, tall = 0.8): void { const { x, y, fp } = Q, p = cover * sat(0.6 + 0.55 * n2(x / (14 * D), y / (14 * D), s + 1)); if (fp > 0.55 * D) { over(S, c, 0.5 * p, 0.8 + 0.1 * n2(x / (3 * fp), y / (3 * fp), s + 2)); return; } stone(x + 0.13 * D * n2(x / (0.45 * D), y / (0.35 * D), s + 3), y + 0.13 * D * n2(x / (0.45 * D) + 5, y / (0.45 * D), s + 4), D, p, 1, tall, s); if (ST.h <= 0) return; const lf = f2(x, y, 0.3 * D, 0.5, fp, s + 5, 6), id = ST.id; tint(S, c, (0.75 + 0.5 * bit(id, 0)) * (0.55 + 0.6 * ST.h / (D * tall) + 0.2 * lf)); S.h += ST.h * (1 + 0.10 * lf); S.a = 1; S.wet = 0; }
export const LEAF = { sage: blend({ grass: 0.35, dryGrass: 0.45, lichenGrey: 0.3 }), green: blend({ grass: 0.9, moss: 0.4 }), dark: blend({ moss: 0.9, humus: 0.12 }), straw: blend({ dryGrass: 1 }), heath: blend({ humus: 0.45, moss: 0.5, sphagnumRed: 0.4 }) };
