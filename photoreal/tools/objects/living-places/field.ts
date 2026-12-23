// Counts a person with a tape would make, over whole hectares, beside published ranges. node field.ts [name ...]
// Sources and labels stand in docs/objects/living-places.md, section 6. lo..hi: what is found in the field.
import { SPECIES } from '../living-ground/species.ts';
import { PLACES } from './places.ts';
import './more.ts';
import { country } from './land.ts';
import { survey, wood, type Wood } from './stand.ts';
import { nearest, omega } from './points.ts';
import { closure, leafArea, litterMass } from './cause.ts';
type R = [number, number]; interface Want { n?: R; basal?: R; mean?: R; top?: R; dead?: R; omega?: R; cover?: R; lai?: R; bush?: R; young?: R }
/** Trunks of 10 cm and more a hectare; basal area m2/ha; mean trunk width m; height of the 100 thickest m; dead wood m3/ha; clumping within 10 m; crown cover; leaf area; bushes and young trees a hectare. */
export const FIELD: Record<string, Want> = {
  rainforest: { n: [400, 700], basal: [24, 42], top: [25, 40], dead: [25, 110], omega: [1.1, 6], cover: [0.75, 1], lai: [3.8, 7] }, 'spring-wood': { n: [180, 450], basal: [25, 42], top: [18, 32], dead: [20, 150], cover: [0.65, 1], lai: [4, 7.5] },
  'wet-woods': { n: [150, 600], basal: [45, 110], top: [30, 60], dead: [140, 600], cover: [0.55, 1], lai: [5, 9] }, taiga: { n: [500, 1600], basal: [15, 34], top: [12, 24], dead: [15, 100], cover: [0.4, 0.9], lai: [2, 5] }, pinewood: { n: [250, 1100], basal: [18, 38], top: [14, 26], dead: [5, 60], cover: [0.35, 0.8], lai: [1.5, 4] },
  savanna: { n: [5, 90], basal: [1, 12], cover: [0.05, 0.4], lai: [0.4, 2.6], omega: [1.2, 40] }, mangrove: { n: [800, 4500], basal: [12, 40], top: [6, 14], cover: [0.6, 1], lai: [3, 6.5] }, desert: { n: [10, 260], cover: [0, 0.2], lai: [0.1, 2.2], bush: [60, 900] }, burnt: { n: [200, 1100], dead: [80, 350], young: [100, 100000] } };
export function count(name: string, side = 200, kept?: Wood): { row: Record<string, number>; w: Wood } { const P = PLACES[name]!(), g = { ...P.ground, far: undefined }, L = country(g), o = { ...P.wood!, where: undefined, ...(name === 'desert' ? {} : {}) }, w = kept ?? wood({ ...L, land: undefined, water: undefined, bank: undefined }, o, 0, 0, side, side), a = side * side, s = survey(w, a), main = SPECIES[P.wood!.kinds[0]?.name ?? '']; const T = main ? w.stems.filter(q => q.S === main && !q.bush && q.S.D * q.age >= 0.1) : []; void nearest; return { w, row: { n: s.n, basal: s.basal, mean: s.mean, sdD: s.sdD, top: s.top, sdH: s.sdH, dead: s.dead, standing: s.standing, cover: s.cover, closure: closure(g.cause), lai: main ? leafArea(g.cause, main) * Math.min(1, s.cover / Math.max(0.05, closure(g.cause) * 0.8)) : 0, omega: T.length > 5 ? omega(T, 0, 0, side, 10) : NaN, litter: litterMass(g.cause), bush: w.stems.filter(q => q.bush).length / (a / 1e4), young: w.stems.filter(q => !q.bush && q.S.D * q.age < 0.1).length / (a / 1e4) } }; }
if (process.argv[1]?.endsWith('field.ts')) for (const n of process.argv.length > 2 ? process.argv.slice(2) : Object.keys(FIELD)) { const { row } = count(n), f = FIELD[n] ?? {}; console.log(n.padEnd(12) + Object.entries(row).map(([k, v]) => { const r = f[k as keyof Want]; return `${k} ${v >= 20 ? v.toFixed(0) : v.toFixed(2)}${r ? (v >= r[0] && v <= r[1] ? ' ok' : ` OUT(${r[0]}..${r[1]})`) : ''}`; }).join(' | ')); }
