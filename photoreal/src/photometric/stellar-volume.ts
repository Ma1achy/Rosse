import { ciottiSersicBn } from './subsystems/diffuse-stellar';
import { evalSpiralKinematics, spiralArmAngleAtR, type GalaxyStructureContext } from './subsystems/galaxy-field';
import { ARM_ROWS, armRow } from './scene/disc-asymmetry';

// DustClip ends with ten header vectors, 256 arm rows and two halo
// vectors. An arm row holds eight ridge phases (primary arms, then
// forks), the shock vector (dust phase and the three azimuthal means),
// and per ridge the strength, young knots, dust clouds, width and
// segment brightness.
export const PATTERN_HEAD = 40;
export const PATTERN_ROW = 52;
export const STELLAR_PATTERN_FLOATS = PATTERN_HEAD + ARM_ROWS * PATTERN_ROW + 8;

const closedMean = (m: number, aw: number) => m * (1 - Math.pow(1 - 1 / m, aw + 1)) / (aw + 1);

// Azimuthal means of the old ridge, the young ridge (narrower by `knot`)
// and the dust lane, as in stellar-field.wgsl arms(): primary arms are
// max over mean + e (profile - mean), forks e times their profile.
// Without per-arm structure the closed form holds.
function ringMeans(n: number, slots: number, knot: number, knotSize: number, r: number, width: number,
  phases: number[], widths: number[], amps: number[]): [number, number, number] {
  const m = Math.max(n, 1), arms = Math.ceil(n);
  const aw = [1.6 / width, Math.max(1.6 * knot / width, knotSize * r), 4.2 / width];
  const closed = aw.map(a => closedMean(m, a));
  const used = Math.max(arms, slots);
  if (slots <= arms && amps.slice(0, used).every(a => a === 1) && widths.slice(0, used).every(w => w === 1)
    && knot === 1 && knotSize === 0) {
    return [closed[0]!, closed[1]!, closed[2]!];
  }
  const steps = 360, sum = [0, 0, 0];
  for (let j = 0; j < steps; j++) {
    const angle = 2 * Math.PI * (j + .5) / steps;
    const best = [0, 0, 0];
    for (let a = 0; a < used; a++) {
      const q = (phases[a]! - angle) / (2 * Math.PI) + .5;
      const x = Math.abs(q - Math.floor(q) - .5) * 2;
      const w = Math.min(1, Math.max(0, n - a));
      for (let c = 0; c < 3; c++) {
        const p = Math.pow(Math.max(0, 1 - x), aw[c]! / widths[a]!);
        const v = a < arms ? closed[c]! + amps[a]! * (p * w * w * (3 - 2 * w) - closed[c]!) : amps[a]! * p;
        if (v > best[c]!) best[c] = v;
      }
    }
    for (let c = 0; c < 3; c++) sum[c]! += Math.max(0, best[c]!) / steps;
  }
  return [sum[0]!, sum[1]!, sum[2]!];
}

/** Normalize the Prugniel-Simien deprojection in units of the half-light radius. */
export function spheroidFit(index: number) {
  const bn = ciottiSersicBn(index);
  const slope = 1 - .6097 / index + .05463 / (index * index);
  // Integrate 4πr²ρ(r) dr in log radius to include the central cusp.
  let integral = 0;
  for (let i = 0; i < 512; i++) {
    const logR = (i + .5) / 24 - 13;
    integral += Math.exp(logR * (3 - slope) - bn * Math.exp(logR / index));
  }
  return [bn, slope, 24 / (4 * Math.PI * integral)] as const;
}

export function stellarPattern(ctx?: GalaxyStructureContext) {
  const table = new Float32Array(STELLAR_PATTERN_FLOATS);
  if (!ctx) {
    // Catalogue-only inputs have world positions but no host model.
    table[19] = 1;
    for (let i = 0; i < ARM_ROWS; i++) table.fill(1, PATTERN_HEAD + PATTERN_ROW * i + 36, PATTERN_HEAD + PATTERN_ROW * (i + 1));
    return table;
  }
  const p = ctx.params;
  const n = Math.min(8, Math.max(0, p.arms));
  const index = Math.min(8, Math.max(.7, p.sersicN));
  table.set([
    Math.cos(ctx.barAngleRad), Math.sin(ctx.barAngleRad), p.barLen, p.barLen * (p.barWidth ?? .066),
    p.bulgeSize * (1 + .45 * ctx.wEllip), p.bulgeFlat, index, p.bpPseudobulge ?? 0,
    n, p.scaffoldOnly ? 0 : p.armStrength, p.armWidth, p.thick,
    ctx.wBar, p.seed % 1024, p.warpStrength ?? 0, (p.warpAngleDeg ?? 0) * Math.PI / 180,
    ...spheroidFit(index), Number(!!ctx.placedPopulations),
  ]);
  const d = ctx.asym;
  if (d) {
    const w = d.warp;
    table.set([
      d.a1, d.phi0, d.wind, d.extent,
      d.kappaSf, d.rBreak, d.r25, w.gas,
      w.onset, w.soft, w.side, w.nodeWind,
      d.bar.x, d.bar.y, d.bar.ends, 0,
    ], 20);
    table[14] = w.slope;
    table[15] = w.node;
  } else {
    table[14] = 0;
  }
  // Forks take the ridge slots after the primary arms.
  const arms = Math.ceil(n);
  const forks = d ? d.branches.slice(0, 8 - arms) : [];
  const slots = arms + forks.length;
  const knot = d?.knot ?? 1, knotSize = d?.knotSize ?? 0;
  table.set([knot, slots, knotSize, 0], 36);
  // Match the extended stellar envelope used by the heating quadrature.
  const f = Math.min(1, Math.max(0, (p.gcSwarm ?? 0) / .65));
  const icl = f*f*(3-2*f);
  const haloN = 1.6 + .8*icl;
  table.set([1.75 + .9*icl, Math.max(p.bulgeFlat*.95, .52), haloN, .25,
    ...spheroidFit(haloN), 0], table.length - 8);
  // Interpolate the unwrapped phases before taking the angular distance.
  const width = Math.max(p.armWidth, .06);
  for (let i = 0; i < ARM_ROWS; i++) {
    const r = i / 64;
    const j = PATTERN_HEAD + PATTERN_ROW * i;
    for (let a = 0; a < n; a++) table[j + a] = spiralArmAngleAtR(ctx, a, r);
    forks.forEach((f, b) => { table[j + arms + b] = f.phase[i]!; });
    table[j + 8] = evalSpiralKinematics(ctx, Math.max(.01, r)).dustPhaseRad;
    const lane = (key: 'amp' | 'young' | 'dust' | 'widths' | 'seg') => Array.from({ length: 8 }, (_, a) =>
      a < arms ? armRow(d?.arms[a]?.[key], r) : forks[a - arms]?.[key][i] ?? (key === 'amp' ? 0 : 1));
    const amp = lane('amp'), widths = lane('widths');
    table.set(amp, j + 12);
    table.set(lane('young'), j + 20);
    table.set(lane('dust'), j + 28);
    table.set(widths, j + 36);
    table.set(lane('seg'), j + 44);
    // Knots and clouds move light and dust along the ridge: normalise
    // by the unclumped means so they do not dim the rest of the ring.
    const means = ringMeans(n, slots, knot, knotSize, r, width, Array.from(table.subarray(j, j + 8)), widths, amp);
    table.set(means, j + 9);
  }
  return table;
}
