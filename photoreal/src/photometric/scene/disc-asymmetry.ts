import { randF32 } from '../../rosse-core/rng';
import { STREAM_PHOTO_VARIATION } from '../../rosse-core/streams';
import { stellarBudget } from '../physics/galaxy-model';
import { SCENE_RD as rd } from '../physics/units';
import type { ProceduralGalaxyParams } from '../types';

// Departures from symmetry as generative structure (Rix & Zaritsky 1995;
// Zaritsky et al. 2013; Savchenko et al. 2020; Garcia-Ruiz et al. 2002).
// A few latent drivers are drawn first and every component reads them:
// the m=1 density and extent of the outer disc, one warp, per-arm
// strength, extent, pitch and clumps, and the bar. Nothing is displaced.
// Calibration and measured targets: $LAB/tmp/asym-hires/RESEARCH.md
// section 6 and $LAB/tmp/asym-gen.

/** Radial rows of the shared arm tables: r = i / ROWS_PER_UNIT scene units. */
export const ARM_ROWS = 256;
export const ROWS_PER_UNIT = 64;
/** Arm pitch offsets are tabulated in u = ln(r / r_tip) on [0, PITCH_U]. */
const PITCH_SAMPLES = 129;
const PITCH_U = 4;

export interface ArmAsymmetry {
  /** Relative strength of the arm, mean 1 over the arms. */
  strength: number;
  /** Width multiplier of the ridge profile. */
  width: number;
  /** Smooth start and end radii in scene units. */
  rStart: number;
  rEnd: number;
  /** Extra arm phase (radians, before winding sign) on the pitch grid. */
  phase: number[];
  /** Row tables: strength times extent with segment brightness and gaps,
   * compact star-forming complexes (catalogue sites), the knots they light,
   * dust clouds and the ridge width along the arm. */
  amp: number[];
  seg: number[];
  sites: number[];
  young: number[];
  dust: number[];
  widths: number[];
}

/** A fork of a primary arm (ArmBranchVariation) on the same rows. */
export interface BranchRows {
  parent: number;
  /** Absolute ridge angle per row; the parent's inside the fork. */
  phase: number[];
  amp: number[];
  seg: number[];
  young: number[];
  dust: number[];
  widths: number[];
}

export interface DiscAsymmetry {
  /** 0 symmetric, 1 measured population, larger is stronger. */
  scale: number;
  /** Tidal and accretion forcing in [0, 1]. */
  forcing: number;
  /** Log-density m=1 amplitude of the old disc once the ramp is complete. */
  a1: number;
  /** Growth of the m=1 per scale length beyond the break: the outer extent. */
  extent: number;
  rBreak: number;
  phi0: number;
  /** dphi1 / d ln R in radians per e-fold. */
  wind: number;
  kappaGas: number;
  kappaSf: number;
  r25: number;
  warp: { slope: number; onset: number; soft: number; side: number; node: number; nodeWind: number; gas: number };
  bar: { x: number; y: number; ends: number };
  ring: number;
  arms: ArmAsymmetry[];
  branches: BranchRows[];
  /** Narrowing of the young ridge relative to the old one. */
  knot: number;
  /** Young ridge exponent per unit radius: complexes about 0.45 kpc
   * across in angle too (pi ln 2 / half-width). */
  knotSize: number;
}

export interface AsymmetryInputs {
  armsEff: number;
  arms: number;
  wBar: number;
  wFlocc: number;
  tanPitch: number;
  winding: 1 | -1;
  r25: number;
  kpcPerUnit: number;
  warpAngleRad: number;
}

const ID = 8200;
const smooth = (e0: number, e1: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
};

/** Modified Bessel I0 for the normalisation of exp(a cos). Exact to 1e-5 for |a| < 2. */
export function besselI0(a: number) {
  const q = a * a / 4;
  return 1 + q + q * q / 4 + q * q * q / 36 + q * q * q * q / 576;
}

/** Log-density m=1 amplitude and phase of the old disc at scene radius r. */
export function lopsidedAt(d: DiscAsymmetry | undefined, r: number): [number, number] {
  if (!d || !(d.a1 || d.extent)) return [0, 0];
  const t = r / rd;
  const a = d.a1 * smooth(1, 3, t) + d.extent * Math.max(0, r - d.rBreak) / rd;
  return [Math.min(1.5, a), d.phi0 + d.wind * Math.log(Math.max(1, t))];
}

/** Density weight exp(k a cos(phi - phi1)) / I0(k a): unit mean on every ring. */
export function lopsidedWeight(d: DiscAsymmetry | undefined, r: number, phi: number, kappa = 1) {
  const [a, phase] = lopsidedAt(d, r);
  if (!a) return 1;
  const k = Math.min(1.8, kappa * a);
  return Math.exp(k * Math.cos(phi - phase)) / besselI0(k);
}

/**
 * Integral-sign warp of the midplane, zero inside the onset near R25. The
 * line of nodes is straight inside R25 and winds as a leading spiral
 * beyond; the two sides differ. Gas and young stars bend further.
 */
export function warpHeight(d: DiscAsymmetry | undefined, r: number, phi: number, gas = false) {
  const w = d?.warp;
  if (!w || !w.slope || r <= w.onset) return 0;
  const x = r - w.onset;
  const node = w.node + w.nodeWind * Math.max(0, Math.log(r / d!.r25));
  const s = Math.sin(phi - node);
  return w.slope * x * x / (x + w.soft) * s * (1 + w.side * s) * (gas ? w.gas : 1);
}

/** Linear interpolation of a row table at scene radius r. */
export function armRow(table: number[] | undefined, r: number) {
  if (!table) return 1;
  const u = Math.min(ARM_ROWS - 1.001, Math.max(0, r * ROWS_PER_UNIT));
  const i = Math.floor(u);
  return table[i]! + (u - i) * (table[i + 1]! - table[i]!);
}

/** Extra arm phase from the per-arm pitch profile at u = ln(r / r_tip). */
export function armPitchPhase(arm: ArmAsymmetry | undefined, u: number) {
  if (!arm || u <= 0) return 0;
  const x = Math.min(PITCH_SAMPLES - 1.001, u / PITCH_U * (PITCH_SAMPLES - 1));
  const i = Math.floor(x);
  return arm.phase[i]! + (x - i) * (arm.phase[i + 1]! - arm.phase[i]!);
}

function gauss(seed: number, id: number, lane: number) {
  const u = Math.max(1e-7, randF32(seed, STREAM_PHOTO_VARIATION, id, lane));
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * randF32(seed, STREAM_PHOTO_VARIATION, id, lane + 1));
}

/**
 * Latent drivers and per-arm pitch profiles. Arm strengths, extents and
 * clumps need the arm phases and are completed by `completeArmTables`.
 * Every draw is a counter keyed by seed and index, so the scale changes
 * amplitudes only: off, typical and strong are the same galaxy.
 */
export function discAsymmetry(p: ProceduralGalaxyParams, g: AsymmetryInputs): DiscAsymmetry | undefined {
  const scale = Math.max(0, Math.min(3, p.asymmetry ?? 1));
  const extra = Math.max(0, p.lopsidedM1 ?? 0);
  const extraWarp = Math.max(0, p.warpStrength ?? 0);
  if (!(scale || extra || extraWarp) || p.scaffoldOnly) return;
  const seed = p.seed >>> 0;
  const u = (i: number) => randF32(seed, STREAM_PHOTO_VARIATION, ID + i, 0);
  const n = (i: number) => gauss(seed, ID + i, 1);

  // Morphological class and mass condition the priors.
  const mass = stellarBudget(p).stellarMass;
  const lowMass = 1 - smooth(9.4, 10.5, Math.log10(mass));
  const early = smooth(.3, .6, p.bulge);
  const late = Math.max(g.wFlocc, 1 - smooth(.1, .3, p.bulge));
  const multi = smooth(2, 3, g.arms) * (1 - g.wFlocc);
  const grand = (1 - multi) * (1 - g.wFlocc);
  // Most field discs are weakly forced; companions raise the tail.
  const forcing = 1 - Math.exp(-(.12 * -Math.log(Math.max(1e-6, u(0))) + .6 * Math.max(0, p.companions ?? 0)));

  // Outer A1 is lognormal (RESEARCH section 3): median about .08-.09 and
  // p90 .2-.3 including the m=1 of the arms and clumps themselves.
  // A1 = a/2 for exp(a cos), so the injected log amplitude is doubled.
  const median = .046 * (1 + .3 * late) * (1 - .2 * early) * (1 + .25 * lowMass) * (1 + 1.5 * forcing);
  // Up to 1 the knob scales this galaxy's own draw. Beyond 1 it moves the
  // draw up the population: at 2 every disc sits at or above the p90.
  const z1 = n(1), tail = Math.max(0, scale - 1) * (1.28 + Math.max(0, -z1));
  const A1 = Math.min(.45, median * Math.exp(.8 * (z1 + tail)));
  const a1 = Math.min(1, scale) * 2 * A1 + extra;
  // Beyond the break the m=1 keeps growing (A1 at R25 about 1.5 times
  // A1 at 0.7 R25): a longer disc on the heavy side.
  const extent = .5 * a1 * Math.max(.3, 1 + .3 * n(3));
  const phi0 = 2 * Math.PI * u(5);
  // Weakly wound: |w| lognormal with median 1 rad per e-fold, trailing preferred.
  const wind = (u(6) < .7 ? g.winding : -g.winding) * Math.min(5, Math.exp(1.0 * n(7)));

  // About half of discs are warped, more often when forced.
  const warped = u(9) < .5 + .3 * forcing;
  const angle = (1 + 5 * u(10)) * Math.PI / 180;
  const slope = scale * (warped ? Math.tan(angle) : 0) + .25 * extraWarp;
  const warp = {
    slope,
    onset: (.85 + .25 * u(11)) * g.r25,
    soft: .3 * g.r25,
    side: .5 * u(12) * Math.min(1, scale + extraWarp),
    node: g.warpAngleRad,
    nodeWind: -g.winding * (.3 + .9 * u(13)),
    gas: 1.5 + .5 * u(14),
  };

  // Bar offsets only in low-mass Magellanic discs (Kruk et al. 2017).
  const offsetKpc = scale * lowMass * late * g.wBar * Math.min(2.5, (.2 + 4 * a1) * Math.exp(.5 * n(15)));
  const kpcPerUnit = g.kpcPerUnit;
  const barAngle = phi0 + .5 * n(17);
  const bar = {
    x: offsetKpc / kpcPerUnit * Math.cos(barAngle),
    y: offsetKpc / kpcPerUnit * Math.sin(barAngle),
    ends: Math.max(-.35, Math.min(.35, scale * g.wBar * (.12 * n(19) + .6 * a1 * Math.cos((p.barAngleDeg ?? 0) * Math.PI / 180 - phi0)))),
  };
  const ring = Math.min(.3, scale * (.08 * Math.abs(n(21)) + .75 * A1));

  // Per-arm pitch profiles (Savchenko & Reshetnikov 2013; Diaz-Garcia
  // et al. 2019): an offset, a trend falling outward and smoothed kinks.
  // Relative to the mean pitch: arm-to-arm about 10% in grand designs and
  // 20% in multi-arm discs (Savchenko & Reshetnikov 2013), a fall of about
  // 8% per e-fold, segments of 10-18%. Two thirds of grand designs vary
  // by more than 20% along an arm.
  const sigmaPitch = .07 * grand + .2 * (1 - grand);
  const sigmaKink = .1 * grand + .18 * (1 - grand);
  const trend = -.08 + .05 * n(23);
  const arms: ArmAsymmetry[] = [];
  const pitch0 = Math.atan(g.tanPitch);
  for (let k = 0; k < Math.max(1, g.armsEff); k++) {
    const id = 8300 + 40 * k;
    const v = (lane: number) => randF32(seed, STREAM_PHOTO_VARIATION, id + lane, 0);
    const z = (lane: number) => gauss(seed, id + lane, 1);
    const offset = sigmaPitch * z(0);
    // Segments of 0.5-1 rad in azimuth, each with its own pitch
    // deviation about the smooth profile; the joints are smoothed.
    const kinks: [number, number][] = [];
    let last = 0;
    for (let x = .12 + .2 * v(2), j = 0; x < PITCH_U && j < 16; j++) {
      const next = sigmaKink * z(3 + j);
      kinks.push([x, next - last]);
      last = next;
      x += .18 + .2 * v(20 + j);
    }
    // Small ridge wobble, a few per cent of the radius.
    const wobble = [.025 * z(37), 2 * Math.PI * v(38), 9 + 6 * v(39)];
    const phase: number[] = [0];
    let sum = 0;
    for (let i = 1; i < PITCH_SAMPLES; i++) {
      const x = (i - .5) / (PITCH_SAMPLES - 1) * PITCH_U;
      // Pitch falls outward over the optical disc, then holds.
      let dp = offset + trend * Math.min(x, 1.2);
      for (const [at, jump] of kinks) dp += jump * smooth(at - .03, at + .03, x);
      const p1 = Math.min(1, pitch0 * Math.exp(Math.max(-.35, Math.min(.35, scale * dp))));
      sum += (1 / Math.tan(p1) - 1 / Math.tan(pitch0)) * PITCH_U / (PITCH_SAMPLES - 1);
      const y = i / (PITCH_SAMPLES - 1) * PITCH_U;
      phase.push(sum + scale * wobble[0]! * Math.sin(wobble[2]! * y + wobble[1]!) * smooth(0, .3, y));
    }
    arms.push({
      strength: Math.exp(scale * (.12 * grand + .25 * (1 - grand)) * z(30)),
      width: Math.exp(scale * .12 * z(31)),
      rStart: v(32),
      rEnd: z(33),
      phase, amp: [], seg: [], sites: [], young: [], dust: [], widths: [],
    });
  }
  // Young complexes sit on a ridge about a third as wide as the old arm.
  const knot = 1 + 2 * Math.min(1, scale);
  return { scale, forcing, a1, extent, rBreak: .77 * g.r25, phi0, wind,
    kappaGas: 1.3, kappaSf: 2, r25: g.r25, warp, bar, ring, arms, branches: [], knot,
    knotSize: scale > 0 ? Math.PI * Math.LN2 / (.45 / g.kpcPerUnit) : 0 };
}

/** Smooth random field on the rows, unit variance, correlation length `ell`. */
function rowField(seed: number, id: number, ell: number) {
  const step = Math.max(ell / 2, 1 / ROWS_PER_UNIT);
  const count = Math.ceil(ARM_ROWS / ROWS_PER_UNIT / step) + 4;
  const w = Array.from({ length: count }, (_, j) => gauss(seed, id, 2 * j));
  const out: number[] = [];
  for (let i = 0; i < ARM_ROWS; i++) {
    const x = i / ROWS_PER_UNIT;
    let f = 0;
    for (let j = 0; j < count; j++) f += w[j]! * Math.exp(-.5 * ((x - (j - 2) * step) / (.5 * ell)) ** 2);
    out.push(f);
  }
  const m = out.reduce((a, b) => a + b, 0) / out.length;
  const sd = Math.sqrt(out.reduce((a, b) => a + (b - m) ** 2, 0) / out.length) || 1;
  return out.map(v => (v - m) / sd);
}

/** A segment of arm between r0 and r1 on the rows: brightness, width, knots and clouds. */
interface Segment { id: number; r0: number; r1: number; width: number; strength: number;
  envelope: (x: number) => number }

/**
 * Arm strength, extent, clumps and dust clouds on the shared radial rows.
 * `armAngle(k, r)` is the final arm phase. The heavy side of the disc has
 * the stronger and longer arms (Zaritsky et al. 2013). Star formation is a
 * clustered point process along each arm (Elmegreen & Efremov 1996; Grosbol
 * & Dottori 2012), dust clouds a lognormal field tied to the same complexes.
 * Along each arm the brightness varies in segments of 1-2 kpc, the ridge
 * widens and narrows, and short gaps break it (Elmegreen et al. 2011);
 * forks follow the shared branches (ArmBranchVariation).
 */
export function completeArmTables(d: DiscAsymmetry, p: ProceduralGalaxyParams, start: number,
  tanPitch: number, kpcPerUnit: number, armAngle: (k: number, r: number) => number,
  branches: { parent: number; rFork: number; rMax: number; rel: number }[] = [],
  branchAngle: (b: number, r: number) => number = () => 0, slots = 8) {
  const seed = p.seed >>> 0;
  const s = Math.min(1, d.scale);
  const sin = Math.sin(Math.atan(tanPitch));
  const kpc = 1 / kpcPerUnit;
  const tail = (z: number) => Math.max(-2.5, Math.min(2.5, z));
  const heavy = d.arms.map((_, k) => {
    let c = 0;
    for (const f of [.45, .7, .95]) {
      const r = f * d.r25;
      c += Math.cos(armAngle(k, r) - lopsidedAt(d, r)[1]) / 3;
    }
    return c;
  });
  const bias = Math.min(.5, d.a1);
  const raw = d.arms.map((a, k) => a.strength * Math.exp(d.scale * bias * heavy[k]!));
  const mean = raw.reduce((x, y) => x + y, 0) / raw.length;
  const area = (r: number) => r * Math.exp(-r / rd);
  // Unit mean over the disc, so structure moves light and dust along
  // the arm and conserves it.
  const unit = (t: number[], f: (v: number, z: number) => number = v => v) => {
    let m = 0, w = 0, q = 0;
    t.forEach((v, i) => { const a = area(i / ROWS_PER_UNIT); m += a * v; w += a; });
    m /= w;
    t.forEach((v, i) => { q += area(i / ROWS_PER_UNIT) * (v - m) ** 2; });
    const sd = Math.sqrt(q / w) || 1;
    let n = 0;
    t.forEach((v, i) => { t[i] = f(v / m, (v - m) / sd); n += area(i / ROWS_PER_UNIT) * t[i]!; });
    t.forEach((v, i) => { t[i] = v * w / n; });
  };
  const field = (list: [number, number, number][], widen: number, x: number) => {
    let c = 0;
    for (const [at, w, a] of list) c += a * Math.exp(-.5 * ((x - at) / (widen * w)) ** 2);
    return c;
  };
  const rows = (g: Segment) => {
    const v = (lane: number) => randF32(seed, STREAM_PHOTO_VARIATION, g.id + lane, 0);
    // Neyman-Scott complexes: parents spaced about three complex sizes
    // along the arc, L^-2 luminosities, two to four children each.
    const bumps: [number, number, number][] = [];
    const clouds: [number, number, number][] = [];
    let r = g.r0, j = 0;
    while (r < g.r1 && j < 48) {
      const size = (.3 + .7 * v(4 * j)) * kpc;
      // Round complexes: as deep in radius as they are long.
      const sigma = Math.max(1.2 / ROWS_PER_UNIT, .5 * size);
      const lum = Math.min(25, 1 / Math.max(.04, v(4 * j + 1)));
      const kids = 2 + Math.floor(3 * v(4 * j + 2));
      for (let c = 0; c < kids; c++) {
        const w = randF32(seed, STREAM_PHOTO_VARIATION, g.id + 120 + c, j);
        bumps.push([r + (w - .5) * 2 * sigma, sigma * (.5 + .5 * w), lum / kids]);
      }
      // Giant molecular complexes host the star formation; about half
      // of the clouds sit on them, the rest are independent.
      clouds.push([r, 1.5 * sigma, v(4 * j + 3) < .5 ? 1 : -1]);
      clouds.push([r + 3 * sigma * (v(4 * j + 3) - .5), 1.2 * sigma, v(4 * j + 2) < .5 ? 1 : -1]);
      r += 3 * size * sin * (.6 + .8 * randF32(seed, STREAM_PHOTO_VARIATION, g.id + 190, j));
      j++;
    }
    // Segments of 1-2 kpc along the arm in brightness and 2 kpc in width;
    // a radial row is the along-arm length times sin(pitch).
    const bright = rowField(seed, g.id + 160, 1.5 * kpc * sin);
    const wide = rowField(seed, g.id + 170, 2 * kpc * sin);
    // Up to three short breaks, more when stronger; dust and stars share them.
    const gaps: [number, number][] = [];
    for (let q = 0; q < 3; q++) if (v(180 + q) < .3 * d.scale) {
      gaps.push([g.r0 + (.15 + .75 * v(183 + q)) * (g.r1 - g.r0), (.4 + .5 * v(186 + q)) * kpc * sin]);
    }
    const gap = (x: number) => {
      let f = 1;
      for (const [at, w] of gaps) f *= 1 - .85 * Math.exp(-.5 * ((x - at) / w) ** 2);
      return Math.pow(f, s);
    };
    const amp: number[] = [], seg: number[] = [], sites: number[] = [], young: number[] = [], dust: number[] = [], widths: number[] = [];
    // Between knots a diffuse young ridge remains; stronger settings
    // concentrate more of it into the complexes.
    const floor = Math.max(.05, .12 - .05 * Math.max(0, d.scale - 1));
    for (let i = 0; i < ARM_ROWS; i++) {
      const x = i / ROWS_PER_UNIT;
      const ramp = 1 + (g.strength - 1) * smooth(rd, 3 * rd, x);
      seg.push(Math.exp(d.scale * .3 * tail(bright[i]!)) * gap(x));
      amp.push((1 - s + s * g.envelope(x)) * ramp);
      widths.push(g.width * Math.exp(d.scale * .12 * tail(wide[i]!)));
      sites.push(field(bumps, 1, x));
      young.push(field(bumps, 1, x));
      dust.push(field(clouds, 1.3, x));
    }
    unit(sites, v => Math.max(.05, 1 + d.scale * .85 * (v - 1)));
    unit(young, v => 1 + s * (floor + (1 - floor) * Math.min(12, v) - 1));
    // A lone cloud row is several sigma out: cap at 2.5 sigma so strong
    // settings move dust rather than pile it onto one ring.
    unit(dust, (_, z) => Math.exp(d.scale * .45 * tail(z)));
    young.forEach((y, i) => { young[i] = y * gap(i / ROWS_PER_UNIT); });
    dust.forEach((y, i) => { dust[i] = y * gap(i / ROWS_PER_UNIT); });
    unit(young);
    unit(dust);
    // Segments modulate the ridge only, like the knots (stellar-field.wgsl).
    unit(seg);
    return { amp, seg, sites, young, dust, widths };
  };
  d.arms.forEach((arm, k) => {
    arm.strength = raw[k]! / mean;
    // Later starts for some arms; ends near R25, longer on the heavy side.
    arm.rStart = start * (1 + .35 * arm.rStart * s);
    arm.rEnd = d.r25 * (1.05 + .15 * arm.rEnd) * (1 + .5 * bias * heavy[k]!);
    const taper = .14 * d.r25;
    const { rStart, rEnd } = arm;
    const t = rows({ id: 9000 + 200 * k, r0: rStart, r1: rEnd + taper, width: arm.width, strength: arm.strength,
      envelope: x => smooth(.8 * rStart, rStart + .12, x) * (1 - smooth(rEnd - taper, rEnd + taper, x)) });
    Object.assign(arm, { amp: t.amp, seg: t.seg, sites: t.sites, young: t.young, dust: t.dust, widths: t.widths });
  });
  // Forks fill the free ridge slots, at most one per arm and only where
  // it leaves well inside its parent, which it ends with. Absent when
  // symmetric.
  d.branches = [];
  const taken = new Set<number>();
  if (s > 0) branches.forEach((br, b) => {
    const parent = d.arms[br.parent];
    if (!parent || taken.has(br.parent) || d.branches.length >= slots || br.rFork > parent.rEnd - .45) return;
    taken.add(br.parent);
    const end = Math.min(br.rMax, parent.rEnd);
    const envelope = (x: number) => smooth(br.rFork, br.rFork + .22, x) * (1 - smooth(end - .2, end + .15, x));
    const t = rows({ id: 12000 + 200 * b, r0: br.rFork, r1: end + .15, width: .8 * parent.width, strength: 1, envelope });
    const phase: number[] = [];
    for (let i = 0; i < ARM_ROWS; i++) {
      const x = i / ROWS_PER_UNIT;
      phase.push(x <= br.rFork ? armAngle(br.parent, x) : branchAngle(b, x));
      t.amp[i] = s * br.rel * envelope(x);
    }
    d.branches.push({ parent: br.parent, phase, amp: t.amp, seg: t.seg, young: t.young, dust: t.dust, widths: t.widths });
  });
}
