/**
 * A galaxy for render.cpp: npx vite-node tools/objects/nebula-census/export.ts OUT.bin m33 1
 * Float32: the gas field (gas.h, world in kpc), then counts, a polar map of the disc, and lists of regions, clouds, stars, shells and planetary nebulae in pc, luminosities in 1e36 erg/s.
 */
import { writeFileSync } from 'node:fs';
import { gamerLut, GAMER_DEFAULTS, GAMER_LACUNARITY, GAMER_OFFSETS, GAMER_ROTATIONS } from '../../../src/photometric/physics/dust/gamer';
import { dustFieldUniform } from '../../../src/photometric/physics/dust/field';
import { sceneDust } from '../../../src/photometric/physics/gas/birthplace';
import { HA_PER_PHOTON } from '../../../src/photometric/physics/gas/ionisation';
import { nebularLines } from '../../../src/photometric/physics/gas/nebula';
import { oh12 } from '../../../src/photometric/physics/gas/metallicity';
import { verticalAt } from '../../../src/photometric/physics/gas/vertical';
import { stellarBudget } from '../../../src/photometric/physics/galaxy-model';
import { drawCensus, eachHeavyStar, memberRandom } from '../../../src/photometric/physics/nebular/census';
import { H_PER_MSUN_PC3, ionParameter, o3Edge, starKelvin, starLife } from '../../../src/photometric/physics/nebular/chain';
import { planetaryNebulae, PN_FLOATS } from '../../../src/photometric/physics/planetary/population';
import { associationLight } from '../../../src/photometric/subsystems/star-clusters';
import { evalYoungMidplaneZ } from '../../../src/photometric/subsystems/galaxy-field';
import { discMean } from '../../../src/photometric/volume/hii-clusters';
import { remnants } from '../../../src/photometric/volume/remnants';
import { discs } from './galaxies';

const [, , file, name, seed] = process.argv, { ctx, activity } = discs(name!, Number(seed ?? 1))[0]!, gas = ctx.gas!, k = gas.kpcPerUnit, pc = 1000 * k, dust = sceneDust(ctx), s0 = gas.frame.params.seed >>> 0;
const lut = gamerLut(GAMER_DEFAULTS).filter((_, i) => i % 4 === 0), u = Float32Array.from(dustFieldUniform(dust));
// The field lives in scene units: its lengths go to kpc.
u[0]! *= k; u[5]! *= k;
const c = drawCensus(ctx, gas, activity), unit = HA_PER_PHOTON * c.scale, nr = 192, np = 1024, rMax = Math.min(5.2 * gas.tables.profiles.lH2 + 3, 1.6 * gas.tables.profiles.r25), map: number[] = [];
const { bulgeFraction, stellarMass } = stellarBudget(ctx.params), rd = gas.model.rd;
for (let i = 0; i < nr; i++) {
  const r = rMax * (i + 0.5) / nr, v = verticalAt(gas.tables.vertical, r);
  for (let j = 0; j < np; j++) { const p = 2 * Math.PI * j / np; map.push(gas.sigma('H2', r, p) * H_PER_MSUN_PC3, gas.sigma('HI', r, p) * H_PER_MSUN_PC3, v.H2.rms, v.HI.rms, evalYoungMidplaneZ(ctx, r / k, p) * pc); }
}
const regions: number[] = [], stars: number[] = [], clouds: number[] = [], shells: number[] = [], pns: number[] = [], young: number[] = [];
for (const r of c.regions) {
  const x = c.complexes[r.complex]!, U = Math.max(-4, Math.min(-1.5, ionParameter(r.held, r.radiusPc, r.n))), oh = Math.max(7.5, x.logZ + 8.69);
  const l = nebularLines({ q: r.held, log10U: U, oh, ageYr: Math.max(1e6, r.ageMyr * 1e6), neCm3: Math.max(r.n, 1) }) as Record<string, number>, ha = l['Ha']!, get = (re: RegExp) => Object.entries(l).filter(([n]) => re.test(n)).reduce((a, [, v]) => a + v, 0) / ha;
  regions.push(...r.at.map(v => v * pc), r.radiusPc, r.held * unit / 1e36, r.ageMyr, get(/^O(3|III)/i), get(/^N(2|II)/i), get(/^S(2|II)/i), o3Edge(starKelvin(r.star), U), ...x.at.map(v => v * pc), x.cloudPc, x.cloudN, (r.q - r.held) * unit / 1e36);
  for (const m of r.members) eachHeavyStar(s0, x, m.k, m.msun, (mass, j) => {
    if (starLife(mass) < m.ageMyr || mass < 9) return;
    const [a, b, e, f] = memberRandom(s0, x, m.k, 8 + j), g = Math.sqrt(-2 * Math.log(a)), h = Math.sqrt(-2 * Math.log(e));
    stars.push(m.at[0] * pc + g * Math.cos(6.2832 * b), m.at[1] * pc + g * Math.sin(6.2832 * b), m.at[2] * pc + h * Math.cos(6.2832 * f), 1200 * (Math.min(mass, 120) / 15) ** 1.6, starKelvin(mass));
  });
}
for (const x of c.clouds) { const q = c.complexes[x.complex]!; if (x.msun > 1e4) clouds.push(...q.at.map(v => v * pc), x.radiusPc, q.cloudN); }
for (const x of c.complexes) { const w = associationLight(x.ageMyr); if (w > 0.01 && x.msun > 200) young.push(...x.at.map(v => v * pc), 8 + 2 * x.ageMyr, x.msun * w * 25, x.ageMyr); }
for (const s of remnants(ctx, gas, dust, c, discMean(ctx, gas)).shells) shells.push(...s.centre.map(v => v * pc), s.kind, s.radiusPc, s.ha / 1e36, s.o3 / 1e36, s.n, s.key % 65536);
const pn = planetaryNebulae(ctx);
for (let i = 0; i < pn.count; i++) { const o = i * PN_FLOATS, d = pn.data; pns.push(d[o]! * pc, d[o + 1]! * pc, d[o + 2]! * pc, d[o + 3]!, d[o + 5]! / 1e36, d[o + 4]! / 1e36, d[o + 6]! / 1e36); }
const head = [nr, np, rMax, regions.length / 16, stars.length / 5, clouds.length / 5, shells.length / 9, pns.length / 7, young.length / 6, rd * 1000, stellarMass, bulgeFraction, c.leaked * absorbed() / 1e36, 0, 10 ** (oh12(gas.tables.profiles, rd) - 8.69), c.sfr];
function absorbed() { return c.q * unit; }
const all = Float32Array.from([...u.slice(0, 32), ...GAMER_ROTATIONS.flat(), ...GAMER_LACUNARITY, ...GAMER_OFFSETS.flat(), ...lut, ...head].concat(map, regions, stars, clouds, shells, pns, young));
const bad = all.findIndex(x => !Number.isFinite(x));
if (bad >= 0) throw new Error(`number ${bad} of the scene does not fit a 32-bit float`);
writeFileSync(file!, all);
console.log(name, head.map(x => Number(x.toPrecision(4))).join(' '));
