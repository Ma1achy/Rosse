/**
 * The first engine's strokes round a galaxy with shells (sim/shells.ts there: shellCurves, limbAlphas), whole. It found its shells in stars it had let fall itself; ours are
 * handed in from our records (scene.ts), each with its own axis: that is the one change.
 */
import type { Curve } from './curves';
import { Draws } from './rng';
import { Stream } from './streams';
import { strokeIndex, strokePools, type StrokesMeta } from './strokes';

export interface ShellParams { seed: number; shellAxis: number; auto?: boolean }
/** A shell found: the radius, which side (the sign of x) and the opening half-angle (L737). */
export interface ShellArc {
  R: number;
  side: 1 | -1;
  open: number;
  /** its own axis, radians, in place of the common one */
  axis?: number;
}

/** `dynAuto` (ADR 0128): the limb's pieces, as shares of the arc, and their widths and alphas */
export const LIMB_CORE_LO = 0.25;
export const LIMB_CORE_HI = 0.75;
export const LIMB_CORE_W = 1.2;
export const LIMB_CORE_A = 0.65;

/**
 * `dynAuto` (ADR 0127): the limb of one view. In the scene a shell's meridian carries three overlay
 * windows of 21 of its 41 points (starting at 0, 10 and 20), whose alphas the view tier sets from the
 * camera: a thin shell is brightest where the line of sight grazes its surface, so the ink peaks at
 * the point where the meridian crosses the great circle perpendicular to the line of sight.
 */
export const LIMB_WIN_STARTS = [0, 10, 20] as const;
export const LIMB_WIN_LEN = 21;
/** the limb's peak alpha, and the softening of its 1/sqrt edge (the surface seen at cos γ = 0) */
export const LIMB_A_MAX = 1;
export const LIMB_EPS = 0.08;

/** A meridian's points and the index of its first overlay window among the shells' curves. */
export interface LimbGroup {
  pts: [number, number, number][];
  /** index of window 0 among the curves `shellCurves` returned */
  first: number;
}

/**
 * The three windows' alphas for a line of sight `los` (a unit vector in the galaxy frame): the
 * meridian's limb index j* (where n·los changes sign, else its smallest |n·los|), a tent over the
 * windows' centres, and the softened path-length 1/sqrt(|n·los| + ε) at that point, peak 1.
 */
export function limbAlphas(
  pts: readonly [number, number, number][],
  los: readonly number[],
): number[] {
  const c = pts.map((q) => {
    const r = Math.hypot(q[0], q[1], q[2]) || 1;
    return (q[0] * (los[0] ?? 0) + q[1] * (los[1] ?? 0) + q[2] * (los[2] ?? 0)) / r;
  });
  let jstar = 0;
  let smin = Infinity;
  for (let j = 0; j < c.length; j++) {
    const s = Math.abs(c[j] as number);
    if (s < smin) {
      smin = s;
      jstar = j;
    }
  }
  for (let j = 0; j + 1 < c.length; j++) {
    const a = c[j] as number;
    const b = c[j + 1] as number;
    if (a * b < 0) {
      // the crossing: closest to the middle of the arc if there are two
      const t = j + a / (a - b);
      if (smin > 0 && Math.abs(t - 20) < Math.abs(jstar - 20)) jstar = t;
      smin = 0;
    }
  }
  const mid = Math.min(30, Math.max(10, jstar));
  const peak = Math.sqrt(LIMB_EPS / (smin + LIMB_EPS));
  return LIMB_WIN_STARTS.map((st) => {
    const w = Math.max(0, 1 - Math.abs(mid - (st + 10)) / 10);
    return LIMB_A_MAX * peak * w;
  });
}

/**
 * `shellArcs()` (app23.js:L750–760): each shell as 41 points of an arc round the infall axis, in the
 * plate's frame (`pts2d`: no projection), a `faint` stroke of width 0.7. A curve's points are
 * (x, y, 0) in galaxy units: drawn through a face-on camera (incl, az and pa 0), as v21 draws them.
 *
 * `picks`: v21's stroke rows (replayed from `mulberry32(seed · 5 + 17)`), or the engine's own draws.
 */
export function shellCurves(
  arcs: readonly ShellArc[],
  p: ShellParams,
  strokes: StrokesMeta | undefined,
  picks?: readonly number[],
  /** ADR 0095: the shells as caps of spheres in the scene, for a camera that turns round them */
  scene3d = false,
  /** `dynAuto` in the scene: collects each meridian's overlay windows, for the view tier */
  groups?: LimbGroup[],
): Curve[] {
  const pools = strokePools(strokes?.kind ?? []);
  const curve = (pts: [number, number, number][], k: number, w = 1, a = 1): Curve => ({
    pts,
    w: (p.auto ? 0.9 : 0.7) * w,
    k,
    a,
    taper: false,
    stretch: false,
    edgeAlpha: false,
    role: 'shell',
  });
  /**
   * `dynAuto` (ADR 0128): the limb. A thin shell is brightest where its surface is seen edge-on, which
   * from a side is near the cap's tip on the axis and falls toward its opening, so each stroke gets
   * an overlay on its middle half, broader and nearly as full (LIMB_*), of the same row. (Cutting the
   * stroke into a broad middle and thin ends instead drew the shells almost out: each piece restarts
   * the stroke's pattern, and a short piece lays little ink.)
   */
  const limb = (pts: [number, number, number][], k: number): Curve[] => {
    const n = pts.length - 1;
    const a = Math.round(n * LIMB_CORE_LO);
    const b = Math.round(n * LIMB_CORE_HI);
    return [curve(pts, k), curve(pts.slice(a, b + 1), k, LIMB_CORE_W, LIMB_CORE_A)];
  };
  const out: Curve[] = [];
  /** the scene's limb: the full stroke, then three windows whose alpha the view sets (0 for none) */
  const limbWin = (pts: [number, number, number][], k: number): Curve[] => {
    const base = [curve(pts, k)];
    const first = out.length + base.length;
    if (groups) groups.push({ pts, first });
    return [
      ...base,
      ...LIMB_WIN_STARTS.map((st, q) =>
        curve(pts.slice(st, st + LIMB_WIN_LEN), k, LIMB_CORE_W, q === 1 ? LIMB_CORE_A : 0),
      ),
    ];
  };
  arcs.forEach((a, i) => {
    const ax = a.axis ?? (p.shellAxis * Math.PI) / 180;
    const pts: [number, number, number][] = [];
    const c0 = a.side > 0 ? 0 : Math.PI;
    for (let j = 0; j <= 40; j++) {
      const t = c0 - a.open + (2 * a.open * j) / 40;
      pts.push([a.R * Math.cos(t + ax), a.R * Math.sin(t + ax), 0]);
    }
    const u = new Draws(p.seed >>> 0, Stream.shells, 1000 + i).f32();
    if (scene3d && p.auto) {
      // `dynAuto` (ADR 0127): the shell is a cap of a sphere, so its limb is drawn as two meridians
      // (±50° round the axis) rather than the one in the disc's plane, which an edge-on host turns
      // to a line, and not a rim, which a side view turns to a straight stroke
      [-1, 1].forEach((m, q) => {
        const ph = (m * 50 * Math.PI) / 180;
        const mer: [number, number, number][] = pts.map((_, j) => {
          const t = c0 - a.open + (2 * a.open * j) / 40;
          const lx = a.R * Math.cos(t);
          const ly = a.R * Math.sin(t) * Math.cos(ph);
          return [
            lx * Math.cos(ax) - ly * Math.sin(ax),
            lx * Math.sin(ax) + ly * Math.cos(ax),
            a.R * Math.sin(t) * Math.sin(ph),
          ];
        });
        const v = new Draws(p.seed >>> 0, Stream.shells, 1200 + 2 * i + q).f32();
        out.push(...limbWin(mer, picks?.[i] ?? strokeIndex('faint', pools, v)));
      });
      return;
    }
    const kk = picks?.[i] ?? strokeIndex('faint', pools, u);
    if (p.auto) out.push(...limb(pts, kk));
    else out.push(curve(pts, kk));
    // `dynAuto`: no rim. A shell fades out at its opening angle; it has no edge there, and a circle
    // seen from the side drew as a straight stroke across the arcs (ADR 0127)
    if (scene3d && !p.auto) {
      // the rim of the cap, a circle round the infall axis at the shell's opening angle
      const rim: [number, number, number][] = [];
      const x0 = (a.side > 0 ? 1 : -1) * a.R * Math.cos(a.open);
      const rr = a.R * Math.sin(a.open);
      for (let j = 0; j <= 48; j++) {
        const ph = (2 * Math.PI * j) / 48;
        const y = rr * Math.cos(ph);
        rim.push([
          x0 * Math.cos(ax) - y * Math.sin(ax),
          x0 * Math.sin(ax) + y * Math.cos(ax),
          rr * Math.sin(ph),
        ]);
      }
      const v = new Draws(p.seed >>> 0, Stream.shells, 1100 + i).f32();
      out.push(curve(rim, strokeIndex('faint', pools, v)));
    }
  });
  return out;
}
