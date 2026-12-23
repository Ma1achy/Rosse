/**
 * The regions of the census (physics/nebular/census.ts) that get a front map of their own, and the birth cloud round each.
 */
import type { AnalyticDiscGas } from '../physics/gas/gas-field';
import { ABSORBED_PER_SFR } from '../physics/gas/ionisation';
import { eachHeavyStar, memberRandom, type Census, type Member } from '../physics/nebular/census';
import { ionParameter, o3Edge, starKelvin, starLife } from '../physics/nebular/chain';
import { MSUN_PC3_PER_H, Q_PER_SFR, type GasDensity } from '../physics/nebular/front';
import { verticalAt } from '../physics/gas/vertical';
import { evalYoungMidplaneZ, type GalaxyStructureContext } from '../subsystems/galaxy-field';

type V3 = [number, number, number];
/** A region with less ionising light than this (photons/s) stays in the smooth layer: about one O9.5 star. */
export const HII_MIN_Q = 1e48;
/** ... and so do those past this rank (rows of the march's tables). */
export const HII_REGIONS_MAX = 4096;
/**
 * Peak density of the birth cloud, cm^-3: log-normal about 550, sigma 0.85, so 95% lie in 100-3000, the
 * range that brackets the measured n_e D = 630 cm^-3 pc of Galactic regions (Hunt & Hirashita 2009 [R]).
 */
const BIRTH_N = 550, BIRTH_SIGMA = 0.85;
/**
 * Share of a cluster's own clump that became stars: 0.1-0.3 for embedded clusters (Lada & Lada 2003 [M, recalled]).
 * The far lower share of a whole giant cloud belongs to the field's gas around it, not to this clump.
 */
const CLUMP_EFFICIENCY = 0.2;
/** The giant cloud a complex formed in, shared by its regions: mean density, H per cm^3 (a 40 pc cloud of 100 Msun/pc^2 [D]). */
export const CLOUD_N = 100;
/** A giant cloud ends this many of its sigmas out. */
const CLOUD_SIGMAS = 3;
/** Its hydrogen, H per cm^3 x pc^3: the integral of birthGas's shape is 14.6 sigma^3. */
const giantGas = (sigma: number) => 14.6 * CLOUD_N * sigma ** 3;
/** The cluster sits this many cloud sigmas off its centre, on the thin side [A]: regions are bowls, not balls. */
const OFFSET = 1;

export interface HiiCluster {
  /** Stable over camera, detail and edits: slot, generation, rank of its brightest cluster in the complex. */
  id: string;
  slot: number; generation: number;
  /** Scene units. */
  centre: V3;
  massMsun: number; ageMyr: number;
  /** Ionising photons/s that give the map the light the census says it holds (its dust and open sides take the rest). */
  q: number;
  /** Photons/s its gas turns into lines, and those it leaks to the diffuse gas. */
  held: number; leak: number;
  /** Heaviest living star, Msun. */
  star: number;
  /** Share of its light left where O++ ends. */
  o3Edge: number;
  logZ: number;
  /** Birth cloud: peak density (cm^-3) and Gaussian sigma (pc). */
  nPeak: number; sigmaPc: number;
  /** Giant cloud of its complex: centre (scene units) and Gaussian sigma (pc). */
  cloudAt: V3; cloudPc: number;
  /** The clusters inside its front. */
  members: Member[];
  /** Hydrogen (H per cm^3 x pc^3) of its complex's giant cloud and birth clumps, on the widest region, which draws the cloud. */
  cloudGas?: number;
}

/**
 * Ionising photons/s a region turns into lines: what its dust leaves (0.80 - 0.145 lg Q49) less what escapes
 * through its open side, by age. Fits [M] to 52 unpicked front maps, within 5% on the mean; the maps
 * themselves decide what each region shows, this only what is left for the diffuse gas.
 */
export function regionPhotons(c: { q: number; ageMyr: number }) {
  return leftByDust(c.q) * (1 - escaping(c.ageMyr));
}
const leftByDust = (q: number) => q * Math.min(0.95, Math.max(0.3, 0.8 - 0.145 * Math.log10(q / 1e49)));
const escaping = (ageMyr: number) => ageMyr < 0.7 ? 0.12 : ageMyr < 3 ? 0.2 : 0.75;
/** ... and the other way round: the light that makes a map hold this many. */
export function photonsFor(held: number, ageMyr: number) {
  let q = held / 0.6;
  for (let i = 0; i < 12; i++) q *= held / regionPhotons({ q, ageMyr });
  return q;
}
export const leakedPhotons = (c: { leak: number }) => c.leak;

/** q: all ionising light of young stars, photons/s. usedQ: what the mapped regions turn into lines. smoothQ: light of regions too faint for a map. massShare: the mapped clusters' share of the young stars' mass. */
export interface HiiPopulation { clusters: HiiCluster[]; q: number; smoothQ: number; usedQ: number; mass: number; massShare: number }
/** The census's brightest regions, ready for maps. */
export function hiiClusters(gas: AnalyticDiscGas, census: Census): HiiPopulation {
  const seed = gas.frame.params.seed >>> 0, clusters: HiiCluster[] = [], widest = new Map<number, { size: number; c: HiiCluster; clumps: number }>();
  // The census counts photons as drawn; `scale` brings them to the galaxy's rate after dust, `whole` before it.
  const whole = census.scale * Q_PER_SFR / ABSORBED_PER_SFR;
  let mapped = 0, usedQ = 0, mass = 0, born = 0;
  for (const c of census.complexes) if (c.ageMyr < 12) born += c.msun;
  for (const r of census.regions) {
    if (clusters.length >= HII_REGIONS_MAX) break;
    if (r.q * whole < HII_MIN_Q) continue;
    const x = census.complexes[r.complex]!, first = r.members[0]!, held = r.held * census.scale;
    const [a, b] = memberRandom(seed, x, first.k, 0);
    const nPeak = BIRTH_N * Math.exp(BIRTH_SIGMA * Math.min(2.5, Math.max(-2.5, Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * b))));
    const sigmaPc = Math.cbrt(first.msun / CLUMP_EFFICIENCY / (nPeak * MSUN_PC3_PER_H)) / Math.sqrt(2 * Math.PI);
    const c: HiiCluster = { id: `${x.slot}.${x.generation}.${first.k}`, slot: x.slot, generation: x.generation, centre: r.at, massMsun: r.msun, ageMyr: r.ageMyr, q: photonsFor(held, r.ageMyr), held,
      leak: (r.q - r.held) * census.scale, star: r.star, o3Edge: o3Edge(starKelvin(r.star), ionParameter(r.held, r.radiusPc, r.n)), logZ: x.logZ, nPeak, sigmaPc, members: r.members,
      cloudAt: x.at, cloudPc: Math.cbrt(x.cloudMsun / (CLOUD_N * MSUN_PC3_PER_H * 14.6)) };
    clusters.push(c); mapped += r.q * whole; usedQ += held; mass += r.msun;
    const clumpGas = (2 * Math.PI) ** 1.5 * nPeak * sigmaPc ** 3, w = widest.get(r.complex);
    if (!w) widest.set(r.complex, { size: r.radiusPc, c, clumps: clumpGas });
    else { w.clumps += clumpGas; if (r.radiusPc > w.size) { w.size = r.radiusPc; w.c = c; } }
  }
  // In slot order, not by brightness: a small edit must not make two of them change places.
  clusters.sort((a, b) => a.slot - b.slot || a.members[0]!.k - b.members[0]!.k);
  for (const w of widest.values()) w.c.cloudGas = giantGas(w.c.cloudPc) + w.clumps;
  const q = census.q * whole;
  return { clusters, q, smoothQ: Math.max(0, q - mapped), usedQ, mass, massShare: Math.min(1, mass / Math.max(born, 1)) };
}

/** Rms size of a young cluster per axis, pc: they are 1-3 pc across (Portegies Zwart+2010 [M, recalled]). */
export const CLUSTER_PC = 1;
/** Single stars drawn per cluster at most; the rest of its light is a smooth core. */
const CLUSTER_STARS = 24;
/**
 * A region's brightest living stars, the ones the census drew: light as a share of the region's, places in pc from its
 * centre. Red light ~ m^1.6 above 8 Msun and ~ m^3 below [A]: the stars below 8 Msun give 22.8 per star above it, one per
 * 100 Msun formed. share: part of the light in the stars listed.
 */
export function clusterStars(c: HiiCluster, seed: number, pcPerUnit: number) {
  const stars: { at: V3; light: number }[] = [];
  let listed = 0, total = 0;
  for (const m of c.members) {
    const here: { mass: number; j: number }[] = [], off = m.at.map((x, a) => (x - c.centre[a]!) * pcPerUnit);
    eachHeavyStar(seed, c, m.k, m.msun, (mass, j) => { if (starLife(mass) > m.ageMyr) here.push({ mass, j }); });
    total += 0.228 * m.msun;
    here.sort((a, b) => b.mass - a.mass).forEach(({ mass, j }, i) => {
      const light = mass ** 1.6;
      total += light;
      if (i >= CLUSTER_STARS) return;
      listed += light;
      const [a, b, e, f] = memberRandom(seed, c, m.k, 8 + j), g = Math.sqrt(-2 * Math.log(a)), h = Math.sqrt(-2 * Math.log(e));
      stars.push({ light, at: [off[0]! + CLUSTER_PC * g * Math.cos(2 * Math.PI * b), off[1]! + CLUSTER_PC * g * Math.sin(2 * Math.PI * b), off[2]! + CLUSTER_PC * h * Math.cos(2 * Math.PI * f)] });
    });
  }
  return { stars: stars.map(s => ({ at: s.at, light: s.light / total })), share: total > 0 ? listed / total : 0 };
}

/** Red light (1e6 Lsun r) of all the single stars above. */
export function clusterStarLum(ctx: GalaxyStructureContext) {
  if (!ctx.hii || !ctx.gas || ctx.params.enableCameraStars === false) return 0;
  const seed = ctx.params.seed >>> 0, unit = ctx.gas.ionised.mappedStars / ctx.hii.mass, pc = 1000 * ctx.gas.kpcPerUnit;
  return ctx.hii.clusters.reduce((a, c) => a + unit * c.massMsun * clusterStars(c, seed, pc).share, 0);
}

/** The scene's density structure: unit-mean field at a scene point and footprint (scene units). */
export type SceneField = (p: V3, footprint: number) => number;
/** Mean density of the disc gas, cm^-3, at a scene point. */
export type SceneMean = (p: V3) => number;

/**
 * Gas around a cluster: the scene's own field on the disc's mean gas plus two
 * smooth Gaussians, the cluster's birth clump and its complex's giant cloud:
 *   n = field x (mean + peak e^(-q/2) + giant (e^(-4.5 x^2) - e^-4.5)), x = distance / wide.
 * They add no structure of their own; their gas is taken out of the disc's dense clouds (prepareGasMaps).
 * The clump centre lies up the gradient of the gas, so the thin side opens.
 * All offsets in pc from the star. kept: share of the clouds' gas the disc could give.
 */
export interface BirthCloud { at: V3; sigma: number; peak: number; giantAt: V3; giantPeak: number; wide: number }
export function birthCloud(c: HiiCluster, pcPerUnit: number, field: SceneField, mean: SceneMean, kept = 1): BirthCloud {
  const s = c.sigmaPc, u = 1 / pcPerUnit, g: V3 = [0, 0, 0];
  const at = (o: V3): V3 => [c.centre[0] + o[0] * u, c.centre[1] + o[1] * u, c.centre[2] + o[2] * u];
  for (let a = 0; a < 3; a++) for (const e of [-1, 1]) {
    const d: V3 = [0, 0, 0]; d[a] = 2 * e * s;
    g[a]! += e * Math.log(Math.max(1e-6, field(at(d), s * u) * mean(at(d))));
  }
  const n = Math.hypot(...g) || 1, cloud = g.map(x => x / n * OFFSET * s) as V3;
  const giantAt = c.cloudAt.map((x, a) => (x - c.centre[a]!) * pcPerUnit) as V3;
  // The peaks are densities of the clouds themselves, so the field's own height there is divided out.
  const giantField = Math.max(1, field(at(giantAt), c.cloudPc * u)), wide = CLOUD_SIGMAS * c.cloudPc;
  return { at: cloud, sigma: s, peak: kept * c.nPeak / Math.max(1, field(at(cloud), 2 * s * u)),
    giantAt, giantPeak: kept * CLOUD_N / giantField, wide };
}
export function birthGas(c: HiiCluster, pcPerUnit: number, field: SceneField, mean: SceneMean) {
  const b = birthCloud(c, pcPerUnit, field, mean), u = 1 / pcPerUnit;
  const density: GasDensity = (d, r, width) => {
    const p: V3 = [c.centre[0] + d[0] * r * u, c.centre[1] + d[1] * r * u, c.centre[2] + d[2] * r * u];
    const from = (o: V3) => (d[0] * r - o[0]) ** 2 + (d[1] * r - o[1]) ** 2 + (d[2] * r - o[2]) ** 2, g = from(b.giantAt);
    const x = g / b.wide ** 2;
    return field(p, width * u) * (mean(p)
      + b.peak * Math.exp(-0.5 * from(b.at) / b.sigma ** 2) + b.giantPeak * Math.max(0, Math.exp(-4.5 * x) - Math.exp(-4.5)) / (1 - Math.exp(-4.5)));
  };
  return { density, ...b };
}

/** Mean density of the disc's gas (H per cm^3), for `mean` above. */
export function discMean(ctx: GalaxyStructureContext, gas: AnalyticDiscGas): SceneMean {
  return p => {
    const r = Math.hypot(p[0], p[1]) * gas.kpcPerUnit, phi = Math.atan2(p[1], p[0]), v = verticalAt(gas.tables.vertical, r);
    const z = (p[2] - evalYoungMidplaneZ(ctx, r / gas.kpcPerUnit, phi)) * 1000 * gas.kpcPerUnit;
    const layer = (sigma: number, h: number) => sigma / (Math.sqrt(2 * Math.PI) * h) * Math.exp(-0.5 * (z / h) ** 2);
    return (layer(gas.sigma('H2', r, phi), v.H2.rms) + layer(gas.sigma('HI', r, phi), v.HI.rms)) / MSUN_PC3_PER_H;
  };
}
