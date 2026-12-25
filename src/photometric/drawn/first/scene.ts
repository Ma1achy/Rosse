/**
 * The first engine's line work on this engine's galaxy. Its text stands beside this file as it was (rng, streams, noise, params, strokes, vector, variation, curves, lanes, stream-orbits,
 * dust, incl; last in the tree at 368ede2b6~1) and gives the same numbers (first-engine.test.ts). Here its parameters are read from our record, and what our galaxy already has is
 * handed to it: the arms, spurs, jet, streams and tail. So it draws the same thing the light shows, and has no galaxy of its own.
 */
import { STREAM_PHOTO_VARIATION } from '../../../core/streams';
import { randF32 } from '../../../core/rng';
import { evalYoungMidplaneZ, spiralArmAngleAtR, type GalaxyStructureContext } from '../../subsystems/galaxy-field';
import { solveContinuousShellApocentre } from '../../subsystems/diffuse-stellar';
import { name, unit } from '../chance';
import { shellCurves, type LimbGroup, type ShellArc } from './shells';
import { ownCompanions } from './sky';
import { lensStamps } from './lens-marks';
import { placedDrawings, type Placed, type Sketches, type Stamp } from './placed';
import { armPhaseCpu, curves, type Curve, type Vec3 } from './curves';
import { UNIT_SCALE } from './camera';
import { dustLanes, type DustLanes } from './lanes';
import { BAR_TIP_R, withDefaults, type Params } from './params';
import type { StrokesMeta } from './strokes';
import { makeVariation, type DrawingsMeta, type Variation } from './variation';
import type { VectorSheet } from './vector';

/** Its sheets, as public/drawn has them. */
export interface FirstSheets { strokes: StrokesMeta; penlines: VectorSheet; dots: DrawingsMeta['dots']; cores: DrawingsMeta['cores']; sketches: Sketches }
/** One stroke in space. */
export interface Ribbon { at: Float32Array; id: number; k: number; w: number; a: number; role: Curve['role']; taper: boolean; stretch: boolean; /** Share of its width at each point: a stroke thins where a tide stretches it (tide.ts). */ thin?: Float32Array; /** One of three pieces of a shell's edge, darkest where the eye grazes the shell (shells.ts limbAlphas): the whole edge, and which piece. */ limb?: { pts: Vec3[]; q: number } }
/** One pen line of the dust: `lanes.ts` Hatch, in our frame. */
export interface Hatch { a: Vec3; b: Vec3; offN: number; offY: number; offF: number; dAng: number; len: number; tile: number }
export interface FirstScene { /** The owner's drawings on it (placed.ts). */ placed: Placed; ribbons: Ribbon[]; hatches: Hatch[]; /** Dots near these stand back: points (x, y), and pen lines that are never drawn. */ gaps: { points: Vec3[]; reach: number; share: number; lines: Vec3[][]; width: number; often: number } }

/** What the first engine's page turned on (core/page-overrides.ts), for the parts that are used here. `barAuto` stays off: our bar has its own length. */
const PAGE = { strokesAuto: 1, lineWorld: 1, dustAuto: 1, armsAuto: 1, discAuto: 1, barEnds: 1, dynAuto: 1, mergerLit: 1 } as const;
const RAD = Math.PI / 180, share = (v: number | undefined) => Math.min(1, Math.max(0, v ?? 0));

export function firstParams(ctx: GalaxyStructureContext): Params {
  const p = ctx.params, armless = ctx.placedPopulations || p.armStrength < .05 || !!p.irregularMode;
  // The ring stands where our records have it (subsystems/diffuse-stellar.ts).
  const barred = ctx.wBar, ringAt = barred && !p.unrestricted && ctx.rings ? ctx.rings.inner : Math.max(p.ringR, .28) * (1 - barred) + barred * Math.max(p.ringR, BAR_TIP_R * Math.max(p.barLen, .25));
  return Object.assign(withDefaults({ ...PAGE, seed: p.seed >>> 0, arms: armless ? 0 : Math.min(Math.round(p.arms), ctx.arms.length), bulge: Math.min(1, p.bulge), bulgeSize: p.bulgeSize, pitch: p.pitchDeg, armStrength: p.armStrength, armWidth: p.armWidth, flocc: share(p.flocc),
    bar: p.bar > .05 && !ctx.placedPopulations ? share(p.bar) : 0, barLen: Math.max(p.barLen, .25), ring: ctx.placedPopulations ? 0 : share(p.ring), ringR: p.ringR, dust: share(p.dust), irr: p.irregularMode ? 1 : 0, sersicN: p.bulge >= .95 ? p.sersicN : 0,
    jet: share(p.jetStrength), streams: share(p.streamStrength), tail: share(p.outerTail), kind: ctx.placedPopulations ? 'merger' : 'auto' }), { ringAt });
}
const metaOf = (s: FirstSheets) => ({ dots: s.dots, knots: { count: 160 }, stars: { count: 48 }, cores: s.cores, strokes: s.strokes, penlines: s.penlines, vectors: { ...s.sketches, penlines: s.penlines } });
export function firstVariation(ctx: GalaxyStructureContext, P: Params, sheets: FirstSheets): Variation {
  const p = ctx.params, seed = p.seed, V = makeVariation(P, metaOf(sheets)), r = (i: number, k: number) => randF32(seed, STREAM_PHOTO_VARIATION, i, k);
  // Our disc carries its own lopsidedness; dots would not follow a second one.
  V.lop = 0; V.arms.forEach((a, k) => { if (ctx.arms[k]) a.rmax = ctx.arms[k]!.rMax; });
  if (P.arms >= 1) V.spurs = ctx.spurs.map(s => ({ k: s.armIdx % P.arms, R0: s.r0, len: s.length, pk: Math.atan(Math.max(s.launchTanPitch, .35)) / RAD / Math.max(Math.min(P.pitch, 30), 4) }));
  const plain = { ...V }, theirs = (k: number, R: number) => armPhaseCpu(P, plain, R, k);
  V.own = {
    // In its frame the bar lies along x and everything winds one way; the two are undone in `place`.
    ...(P.arms >= 1 && { arm: (k, R) => ctx.winding * (spiralArmAngleAtR(ctx, k, R) - ctx.barAngleRad) - 2 * Math.PI * k / P.arms }),
    // A drawn arm keeps its own line, unbent, as the first engine laid it: beside the galaxy's arm, at the angle to it that it had there. Neither followed the other.
    ...(P.arms >= 1 && { turn: k => { let c = 0, s = 0; for (let R = .6; R <= 2.6; R += .1) { const a = ctx.winding * (spiralArmAngleAtR(ctx, k, R) - ctx.barAngleRad) - 2 * Math.PI * k / P.arms - theirs(k, R); c += Math.cos(a); s += Math.sin(a); } return .3 + Math.atan2(s, c); } }),
    // Where our records put the light (subsystems/diffuse-stellar.ts, 8, 9B and 9C).
    jet: { ang: 2 * Math.PI * r(800, 0), tilt: (p.jetTiltDeg ?? 18) * RAD, long: (1.55 + 1.4 * ctx.wEllip) * (.22 + .98 * Math.max(P.jet, 1e-3) ** .58) },
    streams: P.streams > .02 ? [0, 1].slice(0, p.streamCount === 1 ? 1 : p.streamCount === 2 || P.streams > .4 ? 2 : 1).map(q => ({ R0: 2.25 + 1.15 * r(840 + q, 0), span: .55 * (2.35 + 1.45 * r(840 + q, 1)), a0: 2 * Math.PI * r(840 + q, 2), tilt: .28 + .55 * r(840 + q, 3), mu: Math.cbrt(10 ** (-4.1 + 1.15 * r(840 + q, 4))) })) : [],
    tail: { a1: 2 * Math.PI * r(920, 0), from: 2.05, reach: 2.95, sweep: 1.65 * ctx.winding, up: .55, lift: .27 },
  };
  return V;
}

/** Our dwarf satellites (subsystems/diffuse-stellar.ts, 10), each under a drawing the first engine picks. Its page left them to the reader's choice; here the record has them or not. */
function companionsOf(ctx: GalaxyStructureContext, sheets: FirstSheets) {
  const p = ctx.params, much = Math.min(1, Math.max(0, p.companions ?? 0)), n = [1e-3, .22, .5].filter(v => much > v).length, r = (s: number, k: number) => randF32(p.seed, STREAM_PHOTO_VARIATION, 950 + s, k);
  return ownCompanions({ companions: n }, { companions: sheets.sketches.companions?.n ?? 0 }, p.seed >>> 0).map((c, s) => { const far = 3.2 + 1.8 * r(s, 0), a = 2 * Math.PI * r(s, 1); return { ...c, w: [far * Math.cos(a), far * Math.sin(a), (r(s, 2) - .5) * 1.6] as Vec3 }; });
}
/** Our shells (diffuse-stellar.ts, 9A) as the first engine's arcs; the faintest it would not have found. */
function shellsOf(ctx: GalaxyStructureContext): ShellArc[] {
  const p = ctx.params, much = Math.min(1, Math.max(0, p.tidalShells ?? 0)) ** .65, step = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  return much < .05 || ctx.placedPopulations ? [] : [2, 3, 4, 5, 7, 9, 12].flatMap((m, i) => { const R = solveContinuousShellApocentre(m, p.shellTime ?? 68); return step(.45, .85, R) * (1 - step(3.45, 4.65, R)) * much < .25 ? [] : [{ R, side: i % 2 ? -1 as const : 1 as const, open: .64 + .26 * Math.min(R / 3.5, 1), axis: (p.shellAxisDeg ?? 28) * RAD + .28 * Math.sin(1.9 * i + .6) }]; });
}
/** Made once, face on, and looked at from everywhere: the first engine's page did so (`lineWorld`, camera.ts structuralIncl). Its other lines for a disc on edge were switched off there. */
export function firstScene(ctx: GalaxyStructureContext, sheets: FirstSheets): FirstScene {
  const P = firstParams(ctx), V = firstVariation(ctx, P, sheets), c = Math.cos(ctx.barAngleRad), s = Math.sin(ctx.barAngleRad), w = ctx.winding;
  /** From its frame to ours, onto our warped disc. */
  const place = ([x, y, z]: Vec3): Vec3 => { const Y = w * y, X = c * x - s * Y, Q = s * x + c * Y; return [X, Q, z + evalYoungMidplaneZ(ctx, Math.hypot(X, Q), Math.atan2(Q, X), X, Q)]; };
  const free = new Set<Curve['role']>(['jet', 'stream', 'tail', 'shell']), lay = (list: Curve[]) => list.filter(q => q.pts.length > 1).map((q, i): Ribbon => ({ at: Float32Array.from(q.pts.flatMap(p => free.has(q.role) ? p : place(p))), id: name(P.seed, 700, i), k: q.k, w: q.w, a: q.a, role: q.role, taper: q.taper, stretch: q.stretch }));
  const hatches = (L: DustLanes) => L.hatches.map((h): Hatch => ({ ...h, a: place(h.a), b: place(h.b), offN: w * h.offN, dAng: w * h.dAng }));
  const face = curves(P, V, sheets.strokes, 0), limbs: LimbGroup[] = [], shells = shellCurves(shellsOf(ctx), { seed: P.seed, shellAxis: 0, auto: true }, sheets.strokes, undefined, true, limbs), L = dustLanes(P, V, sheets.penlines, 0);
  return { placed: placedDrawings(P, V, metaOf(sheets), place, companionsOf(ctx, sheets)), ribbons: [...lay(face), ...lay(shells).map((s, i) => { const g = limbs.find(g => i >= g.first && i < g.first + 3); return { ...s, id: name(P.seed, 720, i), ...(g && { limb: { pts: g.pts, q: i - g.first } }) }; })], hatches: hatches(L),
    gaps: { points: L.pts.map(place), reach: L.laneR / UNIT_SCALE, share: P.barEnds > 0 && P.bar > .05 ? 0.6 : .7, lines: L.lines.map(l => l.map(place)), width: (4 + 5 * P.dustLines) / UNIT_SCALE, often: .9 * P.dustLines } };
}
/** What may cross the lens, once for a whole scene. */
export function crossings(ctx: GalaxyStructureContext, sheets: FirstSheets): Stamp[] { const P = firstParams(ctx); return lensStamps(P.seed, makeVariation(P, metaOf(sheets)), sheets); }
/** Whether a dot of the disc stands back beside a lane (kernels/project.ts nearCarve, inLane). Told on the disc and not on the page, so that turning it brings no dot back. */
export function standsBack(g: FirstScene['gaps'], x: number, y: number, id: number): boolean {
  if (g.lines.length && unit(id, 60) < g.often) for (const l of g.lines) for (let i = 0; i + 1 < l.length; i++) { const [ax, ay] = l[i]!, vx = l[i + 1]![0] - ax, vy = l[i + 1]![1] - ay, t = Math.min(1, Math.max(0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1))); if (Math.hypot(ax + t * vx - x, ay + t * vy - y) < g.width) return true; }
  return g.points.length > 0 && unit(id, 61) < g.share && g.points.some(q => (q[0] - x) ** 2 + (q[1] - y) ** 2 < g.reach ** 2);
}
