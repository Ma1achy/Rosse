// How far crowns fill the space they were given: node check-crown.ts
import { grow } from './grow.ts'; import { SPECIES } from './species.ts';
for (const n of ['oak', 'maple', 'cherry', 'mangrove', 'pine', 'acacia', 'birch']) { const K = grow(SPECIES[n]!, { age: 1, seed: 3, crowd: 0 }), r = K.at.map(a => Math.hypot(a.m[3]!, a.m[7]!)).sort((a, b) => a - b), q = (p: number) => (r[Math.floor(p * (r.length - 1))]! / K.R).toFixed(2); console.log(n.padEnd(9), `H ${K.H.toFixed(1)} R ${K.R.toFixed(1)} nodes ${K.n} shoots ${K.at.length}  radius share at 50/80/95 %: ${q(0.5)} ${q(0.8)} ${q(0.95)}`); }
