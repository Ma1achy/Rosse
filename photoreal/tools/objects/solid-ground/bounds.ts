/** How high the live land rises over a coarse reading of itself: the numbers behind `top` in src/solid/land.ts. `node bounds.mjs [seed] [places a reach]` */
import { faceOf, texelM, CELLS } from '../../../src/photometric/body/land/cube';
import { sheet, world } from '../../../src/photometric/body/land/relief';
import { BUMP, RISE, landRelief } from '../../../src/solid/land';
import { add, mul, unit, type V3 } from '../../../src/solid/vec';
import { chances } from './paths';
import { compass } from './worlds';
const seed = Number(process.argv[2] ?? 4), N = Number(process.argv[3] ?? 60), [R, g] = seed === 4 ? [3.3895e6, 3.71] : seed === 5 ? [1.7374e6, 1.62] : [6.0e6, 9.5], w = world({ seed, gravity: g, oldestGyr: 3.85 }, R), r = chances(seed);
const land = landRelief(w), read = (d: V3, level: number) => { const { face, u, v } = faceOf(d), n = CELLS / 2 * 2 ** level, i = Math.min(Math.floor((u + 1) * n), 2 * n - 1), j = Math.min(Math.floor((v + 1) * n), 2 * n - 1); return sheet(w, face, level, i, j, 2, 2).h; };
let fine = 0; while (texelM(R, fine) > 1.4142) fine++;
for (let reach = 16; reach < 3e6; reach *= 4) {
  const over: number[] = [];
  for (let k = 0; k < N; k++) {
    const d = unit([r() - 0.5, r() - 0.5, r() - 0.5]), top = land.top(d, reach) - RISE * reach - BUMP, [E, Q] = compass(d); let most = -1e9;
    for (let q = 0; q < 24; q++) { const a = 6.2832 * r(), s = reach * Math.sqrt(r()); most = Math.max(most, ...read(unit(add(mul(d, R), add(mul(E, Math.cos(a) * s), mul(Q, Math.sin(a) * s)))), fine)); }
    over.push(most - top);
  }
  over.sort((a, b) => a - b);
  console.log(`${over[N - 1]! > RISE * reach + BUMP ? 'BROKEN ' : ''}seed ${seed} reach ${reach} m: most ${over[N - 1]!.toFixed(1)} m, ${(over[N - 1]! / reach).toFixed(3)} of the reach; 90 % under ${over[Math.floor(0.9 * N)]!.toFixed(1)}`);
}
