/**
 * What the camera's own motion and one hole do to the picture. Everything here runs on the CPU in 64 bits, once a frame,
 * and ends in one uniform block (shaders/photometric/observer.wgsl `Observer`).
 *
 * The camera's own effects are switches from 0 to 1 and all start at 0: ordinary flying is untouched, and the engine then
 * never builds or binds any of this (observing() is false). What belongs to an object, like the bending round a hole, is
 * not a switch here: it follows from the object being there.
 */
import { cameraFocalPx, cameraFrame, cameraRotationMatrix, type CameraState } from '../../rosse-core/camera';
import { roundTable, ROUND_N, ROUND_W } from './round';
import { boosted, dot, freeCamera, horizon, metric, rows, settle, tidy, type State } from './kerr';

export type V3 = [number, number, number];

export interface HoleState {
  /** Centre in scene units (galaxy frame), at time 0 when it moves. */
  at: V3;
  /** GM/c^2 in scene units. The horizon of a hole without spin is at twice this. */
  mass: number;
  /** Velocity in units of c, for a hole that moves under the camera; `clock` is the time in scene units / c. */
  velocity?: V3;
  /** Spin, 0 to 0.998, and the direction it points along in the galaxy frame (north when absent). */
  spin?: number;
  spinAxis?: V3;
  /**
   * The carried camera (kerr.ts State, 20 numbers, units of the mass, axes labelled as the scene's x, y, z). Without it the
   * camera hovers where the scene camera is, and outside the horizon only.
   */
  camera?: readonly number[];
}

export interface ObserverState {
  /** Speed of the camera against the stars, in units of c, 0 to below 1. */
  beta: number;
  /** Direction of flight in the galaxy frame; where the camera looks when absent. */
  axis?: V3;
  /** The four effects of the camera's own motion, each 0 (off) to 1. */
  direction: number;
  colour: number;
  brightness: number;
  delay: number;
  clock?: number;
  hole?: HoleState | null;
}
export const OBSERVER_OFF: Readonly<ObserverState> = Object.freeze({ beta: 0, direction: 0, colour: 0, brightness: 0, delay: 0, hole: null });
export const BETA_MAX = 1 - 1e-6;

const on = (x: number | undefined) => Math.min(Math.max(Number.isFinite(x) ? x! : 0, 0), 1);
/** Does the picture differ from the plain camera's at all? Only then is any observer pipeline made, bound or run. */
export function observing(o: ObserverState | null | undefined): o is ObserverState {
  if (!o) return false;
  return !!(o.hole && o.hole.mass > 0) || moving(o);
}

/** The bend, in pixels, below which a ray far from a hole goes straight. */
export const STRAIGHT = 0.05;
/**
 * Can the frame show anything of the observer? A hole so far that its ring is under half a pixel bends nothing one could
 * see (it can still brighten a star behind it, which is left out): the frame is then the ordinary one, at no cost.
 */
export function noticeable(o: ObserverState | null | undefined, camera: CameraState): o is ObserverState {
  if (!observing(o)) return false;
  if (!o.hole || o.hole.camera || moving(o)) return true;
  const r = Math.hypot(...holeNow(o, cameraFrame(camera).eye)) / o.hole.mass;
  return 4 / r > (0.5 / cameraFocalPx(camera)) ** 2;
}
const moving = (o: ObserverState) => o.beta > 0 && (on(o.direction) > 0 || on(o.colour) > 0 || on(o.brightness) > 0);

/** Colour nodes: log2 g from -3.5 to 6, a node at g = 1. Outside, the engine has no light to show (see gBands). */
export const G_STEP = 1 / 6, G_LOW = -21, G_NODES = 58, G_UNITY = -G_LOW;
export const gNode = (k: number) => 2 ** ((G_LOW + k) * G_STEP);

/** Vec4 rows of the uniform before the table of opacities, and the whole. */
export const OB_HEAD = 16, OB_SPIN_ROW = OB_HEAD + 64 + ROUND_N / 2, OB_ROWS = OB_SPIN_ROW + 9;
/** Steps a quarter turn of traced light takes. */
export const SPIN_STEPS = 20;
export const spins = (o: ObserverState | null | undefined): boolean => !!o?.hole && (o.hole.spin ?? 0) !== 0;

export interface ObserverFrame {
  f32: Float32Array<ArrayBuffer>;
  /** Range of the colour slide over the whole sky: which nodes the frame can need. */
  gMin: number; gMax: number;
  /** The hole's own numbers, for the points and for tests: distance in masses, half-angle of the dark (rain frame). */
  r?: number; edge?: number;
  /** The hole is far enough that the way to it is marched before the bend. */
  legs: boolean;
}

/** Time ago at which light left a thing at x (from the camera now) that moves steadily at v (|v| < 1). */
export function delaySteady(x: V3, v: V3): number {
  const b = x[0] * v[0] + x[1] * v[1] + x[2] * v[2], a = Math.max(1 - (v[0] ** 2 + v[1] ** 2 + v[2] ** 2), 1e-12);
  return (Math.sqrt(b * b + a * (x[0] ** 2 + x[1] ** 2 + x[2] ** 2)) - b) / a;
}

/** Where the hole is seen from `eye`: now, or with the delay switch where its light left it. */
export function holeNow(o: ObserverState, eye: readonly number[]): V3 {
  const h = o.hole!, v = h.velocity ?? [0, 0, 0], t = o.clock ?? 0;
  const x = h.at.map((c, i) => c + v[i]! * t - eye[i]!) as V3, back = h.velocity ? on(o.delay) * delaySteady(x, v as V3) : 0;
  return x.map((c, i) => c - v[i]! * back) as V3;
}

/** A state at x (masses, from the hole) at rest in the rain frame, its axes the scene's. */
export function rainState(x: readonly number[]): State {
  const m = metric(x[0]!, x[1]!, x[2]!, 0), r = m.r, n = x.map(c => c / r), v = Math.sqrt(2 / r), s = new Float64Array(20);
  // Free fall from rest far away, E = 1: u^r = -v; u^t from the norm, regular at the horizon.
  s.set([0, ...x], 0);
  const f = m.f, c = 1 + v * v * (1 + f); // (1 - f) t^2 + 2 v f t - c = 0
  s.set([c / (v * f + Math.sqrt(Math.max(v * v * f * f + (1 - f) * c, 0))), -v * n[0]!, -v * n[1]!, -v * n[2]!], 4);
  const u = s.subarray(4, 8), T = [1, 0, 0, 0], tu = dot(T, u, m);
  for (let i = 0; i < 3; i++) {
    const e = [0, +(i === 0), +(i === 1), +(i === 2)];
    e[0] = -dot(e, u, m) / tu;
    s.set(e, 8 + 4 * i);
  }
  return s;
}

/** Hovering camera: the rain frame boosted outwards at the fall's speed. */
export const hoverState = (x: readonly number[]): State => settle(rainState(x), 0, 0);

const unit = (v: readonly number[]): V3 => { const n = Math.hypot(...v) || 1; return [v[0]! / n, v[1]! / n, v[2]! / n]; };

export function observerFrame(o: ObserverState, camera: CameraState, kExt: (node: number) => ArrayLike<number>): ObserverFrame {
  const f32 = new Float32Array(4 * OB_ROWS), { eye } = cameraFrame(camera), R = cameraRotationMatrix(camera);
  const beta = Math.min(Math.max(o.beta || 0, 0), BETA_MAX), axis = unit(o.axis ?? [-R[6]!, -R[7]!, -R[8]!]);
  const s = beta * on(o.direction), gamma = 1 / Math.sqrt((1 - s) * (1 + s)), full = 1 / Math.sqrt((1 - beta) * (1 + beta));
  const c = on(o.colour), b = on(o.brightness);
  f32.set([...axis, s, 1 - s, gamma, gamma * s, 1e9, 1 - beta, full, beta, 0], 0);
  f32.set([c, 4 * b - c, 0, 0, G_LOW, 1 / G_STEP, G_NODES, G_UNITY], 12);
  let gMin = full * (1 - beta), gMax = full * (1 + beta), legs = false, r: number | undefined, edge: number | undefined;
  const hole = o.hole && o.hole.mass > 0 ? o.hole : null;
  if (hole) {
    // With spin a carried camera is given in the hole's own frame, and the round block below is only the first guess for the
    // points and the measure of a bundle's size: it takes the plain cameras at the same place.
    const M = hole.mass, held = spins(o) ? undefined : hole.camera, T = axisTurn(hole), put = hole.camera?.slice(1, 4);
    const to = !put ? holeNow(o, eye) : (spins(o) ? T.map(t => t[0]! * put[0]! + t[1]! * put[1]! + t[2]! * put[2]!) : put).map(x => -x * M);
    const x = to.map(v => -v / M);
    r = Math.hypot(...x);
    const rain = rainState(x);
    // The camera as it moves, and the camera whose directions are shown: the first with its own motion taken away as far as
    // the direction switch says. Hovering has no sense inside, so there the falling directions stay.
    let own: State = held ? Float64Array.from(held) : r > 2.002 ? hoverState(x) : rain;
    if (beta > 0) own = boosted(own, axis, Math.atanh(beta));
    const keep = on(o.direction), rest = settle(own, 0, 0);
    const shown = keep >= 1 ? own : keep <= 0 ? rest : between(own, rest, keep, x);
    const m = metric(x[0]!, x[1]!, x[2]!, 0), v4 = (q: State, k: number) => q.subarray(4 * k, 4 * k + 4);
    // Light seen along d (ship axes) has p = u - d_i e_i. Its energy and direction in the rain frame, and its energy for the
    // camera as it moves, are all linear in d.
    const row = (w: ArrayLike<number>, sign: number) => [2, 3, 4].map(k => sign * -dot(v4(shown, k), w, m)).concat(sign * dot(v4(shown, 1), w, m));
    f32.set(row(v4(rain, 1), -1), 20);
    for (let i = 0; i < 3; i++) f32.set(row(v4(rain, 2 + i), -1), 24 + 4 * i);
    f32.set(row(v4(own, 1), -1), 36);
    const back = inverse([24, 28, 32, 20].map(k => Array.from(f32.subarray(k, k + 4))));
    back.forEach((q, i) => f32.set(q, 48 + 4 * i));
    const t = roundTable(r, f32.subarray(4 * (OB_HEAD + 64)));
    edge = t.edge;
    legs = r * M > (camera.nearClip ?? 0.012);
    f32.set([...unit(to), edge], 40);
    // A hovering camera's ray at angle x is moved by 4 / (r sin x) at most: below 1/20 pixel it needs no bending.
    const far = 4 * cameraFocalPx(camera) / (r * STRAIGHT);
    if (!held && !spins(o) && !moving(o) && far < 0.5) f32[7] = 4 * Math.sin(Math.asin(far) / 2) ** 2;
    f32.set([Math.sqrt(2 / r), r * M, ROUND_W, legs ? 2 : 1], 44);
    if (spins(o)) spinRows(f32, o, x, own => beta > 0 ? boosted(own, turnTo(axisTurn(hole), axis), Math.atanh(beta)) : own);
    if (c > 0) [gMin, gMax] = slideRange(f32);
  }
  if (c <= 0) gMin = gMax = 1;
  for (let k = 0; k < 64; k++) f32.set(Array.from(kExt(Math.min(k, G_NODES - 1))).slice(0, 3), 4 * (OB_HEAD + k));
  return { f32, gMin: gMin ** c, gMax: gMax ** c, r, edge, legs };
}

/** Rows that turn the hole's frame (spin along z) into the scene's. */
export function axisTurn(h: HoleState): number[][] {
  const z = unit(h.spinAxis ?? [0, 0, 1]), a: V3 = Math.abs(z[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0], k = a[0] * z[0] + a[1] * z[1] + a[2] * z[2];
  const x = unit(a.map((c, i) => c - k * z[i]!)), y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
  return [0, 1, 2].map(i => [x[i]!, y[i]!, z[i]!]);
}
/** Scene vector -> the hole's frame. */
const turnTo = (T: number[][], v: readonly number[]) => [0, 1, 2].map(j => T[0]![j]! * v[0]! + T[1]![j]! * v[1]! + T[2]![j]! * v[2]!);

/** A state with the velocity of `s` and axes along the coordinates x, y, z, made square. */
export function squared(s: State, a: number): State {
  const o = Float64Array.from(s), m = metric(s[1]!, s[2]!, s[3]!, a), u = o.subarray(4, 8), tu = dot([1, 0, 0, 0], u, m);
  for (let i = 0; i < 3; i++) { const e = [0, +(i === 0), +(i === 1), +(i === 2)]; e[0] = -dot(e, u, m) / tu; o.set(e, 8 + 4 * i); }
  tidy(o, a);
  return o;
}

/**
 * The block of a hole with spin. The same recipe as without: a camera that fell from far, or the carried one, with its own
 * motion taken away as far as the direction switch says.
 */
function spinRows(f: Float32Array, o: ObserverState, x: readonly number[], move: (s: State) => State) {
  const h = o.hole!, a = Math.min(Math.max(h.spin!, -0.998), 0.998), T = axisTurn(h), q = turnTo(T, x), r = metric(q[0]!, q[1]!, q[2]!, a).r;
  const cos = Math.min(Math.max(q[2]! / r, -1), 1), at = freeCamera(r, Math.min(Math.max(Math.acos(cos), 1e-4), Math.PI - 1e-4), a), phi = Math.atan2(q[1]!, q[0]!) - Math.atan2(at[2]!, at[1]!);
  const fall = squared(freeCamera(r, Math.min(Math.max(Math.acos(cos), 1e-4), Math.PI - 1e-4), a, { phi }), a);
  const own = move(h.camera ? Float64Array.from(h.camera) : r > horizon(a) * 1.05 ? settle(fall, a, 0) : fall), rest = settle(own, a, 0);
  const keep = on(o.direction), shown = keep >= 1 ? own : keep <= 0 ? rest : between(own, rest, keep, q, a), R = rows(shown, a);
  const m = metric(shown[1]!, shown[2]!, shown[3]!, a);
  // A direction d of the scene is T^t d on the hole's axes.
  const scene = (row: number[]) => [0, 1, 2].map(i => T[i]![0]! * row[0]! + T[i]![1]! * row[1]! + T[i]![2]! * row[2]!).concat(row[3]!);
  const energy = [2, 3, 4, 1].map(k => (k === 1 ? -1 : 1) * dot(shown.subarray(4 * k, 4 * k + 4), own.subarray(4, 8), m));
  f.set(scene(energy), 36);
  [scene(R.e), scene(R.l), scene(R.t), scene(R.r), R.at, [...R.way, SPIN_STEPS], ...T.map(t => [...t, 0])].forEach((row, i) => f.set(row, 4 * (OB_SPIN_ROW + i)));
}

/** The camera part of the way from `rest` to `own`: the same boost, a share of its rapidity, on the axes of `own`. */
function between(own: State, rest: State, keep: number, x: readonly number[], a = 0): State {
  const m = metric(x[0]!, x[1]!, x[2]!, a), g = -dot(own.subarray(4, 8), rest.subarray(4, 8), m);
  const v = [2, 3, 4].map(k => dot(own.subarray(4 * k, 4 * k + 4), rest.subarray(4, 8), m) / g), sp = Math.hypot(...v);
  return sp < 1e-14 ? own : boosted(own, v.map(c => c / sp), Math.atanh(Math.min(sp, 1 - 1e-15)) * (1 - keep));
}

/** Rows that turn (direction, 1) x energy of the rain frame back into the ship's: the inverse of a boost and a turn. */
function inverse(q: number[][]): number[][] {
  // Lorentz: L^-1 = eta L^T eta. Rows 0..2 are the direction, row 3 the energy; columns d, then the constant.
  const eta = [1, 1, 1, -1];
  return [0, 1, 2, 3].map(i => [0, 1, 2, 3].map(j => eta[i]! * eta[j]! * q[j]![i]!));
}

/** Least and most of g over the lit sky, from a coarse walk (enough to choose the colour nodes, one spare node each side). */
function slideRange(f: Float32Array): [number, number] {
  let lo = Infinity, hi = 0;
  for (let i = 0; i < 2000; i++) {
    const z = 1 - (2 * i + 1) / 2000, q = Math.sqrt(1 - z * z), p = i * 2.399963;
    const s = lookRound(f, [q * Math.cos(p), q * Math.sin(p), z]);
    if (s) { lo = Math.min(lo, s.g); hi = Math.max(hi, s.g); }
  }
  return hi > 0 ? [lo / 1.15, hi * 1.3] : [1, 1];
}

/** The shader's lens lookup in 64 bits on the same uniform: ship direction -> sky direction, g, share of sky per share of view. */
export function lookRound(f: ArrayLike<number>, d: readonly number[]): { dir: V3; g: number; area: number } | null {
  const lin = (o: number) => f[o]! * d[0]! + f[o + 1]! * d[1]! + f[o + 2]! * d[2]! + f[o + 3]!;
  const E = lin(20), q = [lin(24) / E, lin(28) / E, lin(32) / E], h = [f[40]!, f[41]!, f[42]!], edge = f[43]!;
  const mu = q[0]! * h[0]! + q[1]! * h[1]! + q[2]! * h[2]!, s = q.map((c, i) => c - mu * h[i]!), sn = Math.hypot(...s), x = Math.atan2(sn, mu);
  if (x <= edge) return null;
  const w = Math.min(Math.max(-Math.log((x - edge) / (Math.PI - edge)), 0), ROUND_W), at = w / ROUND_W * (ROUND_N - 1);
  const i = Math.min(Math.floor(at), ROUND_N - 2), t = at - i, o = 4 * (OB_HEAD + 64) + 2 * i;
  const [a, da, e, de] = [f[o]!, f[o + 1]!, f[o + 2]!, f[o + 3]!];
  const val = a + t * (da + t * (3 * (e - a) - 2 * da - de + t * (2 * (a - e) + da + de)));
  const slope = da + t * (2 * (3 * (e - a) - 2 * da - de) + 3 * t * (2 * (a - e) + da + de));
  const y = x - val, dy = 1 + slope * (ROUND_N - 1) / ROUND_W / (x - edge), away = 1 - f[44]! * mu;
  const dir = h.map((c, k) => c * Math.cos(y) + (sn > 0 ? s[k]! / sn : 0) * Math.sin(y)) as V3;
  return { dir, g: lin(36) / (E * away), area: Math.abs(Math.sin(y) * dy) / Math.max(sn, 1e-12) / (E * E) };
}
