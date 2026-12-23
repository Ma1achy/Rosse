// Where fire landforms occur, how many and how big: from numbers of the body and the place, never from a planet's name.
// Labels: M measured count or size (source in landforms-fire.md), S scaling law, O ours.
import { Rand, hash4 } from '../planet-surfaces/core.ts';

/** What erupts. rho melt density, kg/m3; yield strength of a cooling flow, Pa; gas mass share dissolved at depth; T, K; K softness of its rock against water, 1 = ordinary. */
export interface Melt { rho: number; yield: number; gas: number; T: number; ice: boolean }
export const BASALT: Melt = { rho: 2700, yield: 2e3, gas: 0.005, T: 1443, ice: false }, STIFF: Melt = { rho: 2450, yield: 1.2e5, gas: 0.04, T: 1150, ice: false }, BRINE: Melt = { rho: 1000, yield: 5e3, gas: 0.01, T: 265, ice: true };
/** The place: g m/s2; air Pa; T surface K; heat flow W/m2; liquid water on or in the ground; depth of sea over it, m (0 on land); setting 0..1 each; lid thickness km; years since the last eruption; life on it. */
export interface Place { g: number; air: number; T: number; heat: number; groundwater: boolean; sea: number; seaT?: number; arc: number; rift: number; spot: number; moves: boolean; lid: number; life: boolean; melt: Melt; icy?: boolean }
export interface Kind { name: string; /** number per 1e6 km2 */ per: number; /** size drawn: width in m */ size: (r: Rand) => number; /** height over width */ shape: number; label: string }
/** Boiling point of water at a pressure, K (Clausius-Clapeyron from 373 K; under 5 K off from 1e3 to 1e6 Pa). */
export const boil = (P: number) => 1 / (1 / 373.15 - 8.314 / (40660) * Math.log(Math.max(P, 1) / 101325));
/** Share of gas that has come out of the melt at the vent, from the root law for dissolved water, n = 4.1e-6 P^0.5 (S). Fragments when bubbles pass 3/4 of the volume. */
export function blows(m: Melt, P: number): boolean { const free = Math.max(0, m.gas - 4.1e-6 * Math.sqrt(P)), v = free * 8.314 * m.T / 0.018 / Math.max(P, 10), melt = (1 - free) / m.rho; return v / (v + melt) > 0.75; }
/** Speed of the gas-driven jet, m/s: expansion from the breaking pressure to the air (S, isothermal; losses halve the energy, O). */
export function jet(m: Melt, P: number): number { const free = Math.max(0, m.gas - 4.1e-6 * Math.sqrt(P)); return Math.sqrt(free * 8.314 * m.T / 0.018 * Math.log(Math.max(2, 1e7 / Math.max(P, 1e3)))); }
/** Thickness a flow keeps on a slope, m: yield / (rho g slope) (Hulme 1974). */
export const flowDepth = (m: Melt, g: number, slope: number) => m.yield / (m.rho * g * Math.max(slope, 0.005));
/** Highest edifice the pressure in the melt column can feed, m: lid x density contrast (0.09) (S); and what rock can carry, 90 km2/s2 / g (O, set by Earth's 9 km and Mars's 22 km). */
export const tallest = (p: Place) => Math.min(p.lid * 1000 * 0.12, 9.0e4 / p.g);
const logn = (mid: number, s: number, lo: number, hi: number) => (r: Rand) => Math.min(hi, Math.max(lo, mid * Math.exp(s * r.n())));
const pow = (lo: number, hi: number, b: number) => (r: Rand) => (lo ** -b - r.u() * (lo ** -b - hi ** -b)) ** (-1 / b);
export function kinds(p: Place): Kind[] {
  const o: Kind[] = [], P = p.air + p.sea * 1030 * p.g, wet = p.groundwater || p.sea > 0, boom = blows(p.melt, P), runny = p.melt.yield < 2e4 && !p.melt.ice, stiff = p.melt.yield >= 2e4, put = (name: string, per: number, size: Kind['size'], shape: number, label: string) => { if (per > 0) o.push({ name, per, size, shape, label }); }, land = p.sea <= 0, k = 9.81 / p.g, hot = p.heat > 0.02;
  if (!hot && !p.icy) return o;
  if (p.icy) { // ice shells: melt is brine or slush
    if (p.heat > 0.005 && p.melt.ice) put('ice mound', 0.4 * p.spot, logn(1.2e5, 0.4, 2e4, 2.5e5), 0.03, 'M one or two on Pluto; count O'); if (p.heat > 0.2 && p.melt.gas > 0.005) put('ice cracks with curtains', 6 * p.rift, logn(1.3e5, 0.2, 5e4, 2e5), 0.004, 'M Enceladus, four'); if (p.heat < 0.02 && p.air > 0.5 && p.air < 10) put('nitrogen geyser', 2, logn(200, 0.4, 50, 1000), 0, 'M Triton, a few seen; count O'); return o; }
  if (runny) put(p.moves ? 'shield' : 'giant shield', p.moves ? 0.6 * p.spot + 0.8 * p.rift : 0.15 * p.spot, logn(p.moves ? 2.5e4 * k ** 0.5 : 4e5 * (k / 2.64), 0.6, 2e3, 7e5), Math.min(0.045, tallest(p) / 1.2e5), 'M 158 on Earth (Grosse and Kervyn 2018); Mars O');
  if (stiff && boom && land) put('stratovolcano', 40 * p.arc, logn(1.1e4, 0.5, 2e3, 4e4), 0.13, 'M 759 wider than 2 km on Earth, nearly all on about 1.9e7 km2 of arc (area O)');
  if (runny && boom && land) { const spread = Math.min(12, Math.max(1, (jet(p.melt, P) / jet(p.melt, 1e5)) ** 2 * k)); put(spread > 4 ? 'broad cinder ring' : 'scoria cone', 60 * p.rift + 25 * p.spot + 15 * p.arc, logn(900 * Math.min(spread, 6), 0.35, 250, 2500 * spread), 0.18 / Math.min(spread, 6) ** 1.2, 'M shape (Wood 1980); count O; S width with v2/g'); put('fissure row', 3 * p.rift, logn(9e3, 0.6, 1e3, 3e4), 0.02, 'O'); }
  if (runny) { put('lava plain', 2 * p.rift + p.spot, logn(6e4, 0.8, 3e3, 6e5), 0.001, 'O'); if (land) put('lava tube', 6 * p.spot + 4 * p.rift, logn(Math.min(12 * k, 200), 0.4, 3, 500), 1, 'S width with 1/g, O'); }
  if (runny && p.sea > 200) put('pillow field', 30 * p.rift, logn(5e3, 0.7, 300, 5e4), 0.01, 'O'); if (p.sea > 1000) put('black smoker field', 25 * p.rift, logn(100, 0.6, 20, 500), 0.2, 'O');
  if (stiff && land) put(P > 2e6 ? 'pancake dome' : 'lava dome', P > 2e6 ? 0.3 * p.spot : 12 * p.arc, P > 2e6 ? logn(2.5e4, 0.35, 1e4, 1e5) : logn(700, 0.5, 100, 3000), P > 2e6 ? 0.03 : 0.22, 'M Venus 25 km by 750 m; Mount St Helens 1100 by 250 m; thick air keeps gas in and the flow whole');
  if (boom && stiff && land) put('caldera', 0.9 * p.arc + 0.5 * p.spot, pow(1.6e3, 8e4, 1.1), 0.08, 'M 1.6 to 80 km; slope O'); if (p.heat > 1 && !wet) put('patera', 10, logn(3.4e4, 0.6, 2.5e3, 2.03e5), 0.04, 'M 417 on Io, 4.2e7 km2, mean 41 km');
  if (wet && land && p.T < boil(P) && p.T > 200) { put('maar', 8 * (p.rift + p.arc), logn(900, 0.45, 150, 3000), 0.12, 'M shape; count O'); if (p.groundwater && p.heat > 0.08) { put('hot spring', 200 * Math.max(p.arc, p.rift, p.spot), logn(6, 0.9, 0.5, 100), 0, 'O'); put('geyser', 1.5 * Math.max(p.arc, p.spot), logn(1, 0.5, 0.2, 5), 0, 'M about a thousand on Earth, PRIOR'); put('mud and sulphur ground', 20 * Math.max(p.arc, p.spot), logn(120, 0.7, 10, 1500), 0, 'O'); } }
  if (p.air > 2e6 && !p.moves) put('corona', 0.9, logn(2.3e5, 0.5, 6e4, 2.6e6), 0.004, 'M about 500 on Venus, PRIOR');
  if (p.sea > 0 && p.life && (p.seaT ?? 0) > 291 && p.moves) put('atoll', 3 * p.spot, logn(1.5e4, 0.7, 2e3, 1e5), 0, 'M warm seas only; count O');
  return o;
}
/** The sites in one cell of a map: Poisson counts, then sizes. Same place and seed, same list. */
export function sites(p: Place, area: number, cell: [number, number, number], seed: number): { name: string; u: number; v: number; width: number; height: number; seed: number }[] {
  const o: ReturnType<typeof sites> = []; kinds(p).forEach((k, n) => { const r = new Rand(hash4(cell[0] * 31 + cell[1], cell[2], n, seed)); const m = r.poisson(k.per * area / 1e12); for (let i = 0; i < m; i++) { const w = k.size(r); o.push({ name: k.name, u: r.u(), v: r.u(), width: w, height: k.shape * w, seed: (r.u() * 2 ** 31) | 0 }); } }); return o;
}
