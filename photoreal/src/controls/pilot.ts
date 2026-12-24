/**
 * From actions to the one camera (rosse-core/camera.ts). The view moves on the same grid of steps as the hands, so a flight is the same at any
 * frame rate; a frame that falls between two steps is drawn a part of a step ahead, and that part is taken back afterwards.
 */
import { cameraEye, cameraFocalPx, cameraRotationMatrix, enterFlyFromOrbit, enterOrbitFromFly, orbitDragScreenDelta, panOrbitScreenDelta, screenPointToGalaxyTarget3D, startGoToPoint3D, stepFlyCamera, zoomOrbitAtScreenPoint, type CameraState, type FlightFrames, type StructureAnchor3D } from '../rosse-core/camera';
import { exp } from '../universe/det';
import { DT, axis, pair, type Hands, type Said } from './hands';

type Quat = [number, number, number, number];
export interface World {
  /** The camera whose picture is seen, if it is not the camera itself (a film body crops it). */ view?: (c: CameraState) => CameraState;
  anchors?: () => readonly StructureAnchor3D[] | undefined;
  frames?: () => FlightFrames | undefined;
  /** The lens is made longer by this power of e. False: it cannot be. */ zoom?: (c: CameraState, by: number) => boolean;
}
export interface PilotState { cruise: boolean; glance?: { quat: Quat; /** Steps since it was let go. */ back?: number; from?: Quat };
  /** The map: where one stood, steps of the way out still to go, and the way back once it has begun. */ pulled?: { stood: CameraState; out: number; back?: { n: number; eye: number[]; quat: Quat } } }
/** Radians of a turn for one pixel of a drag round a thing: `turn` in actions.ts. */
const DRAG = 0.0024;
/** Half the height of the usual field of 55 degrees, over its distance. */
const USUAL = 0.52056705;
const HOME = 42;
/** The way out to the map: steps, and how much farther it ends (a power of e). */
const OUT = 110, FAR = 1.7, RETURN = 130;
const eased = (u: number) => u * u * u * (10 - 15 * u + 6 * u * u);

const mixed = (a: Quat, b: Quat, k: number): Quat => {
  const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1, q = a.map((v, i) => v + (s * b[i]! - v) * k) as Quat;
  const l = Math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3]); return q.map(v => v / l) as Quat;
};

export class Pilot {
  state: PilotState = { cruise: false };
  private held?: { grid: CameraState; drawn: CameraState };
  private wasBetween = false;
  constructor(readonly world: World = {}) {}

  private dolly(cam: CameraState, factor: number, at: readonly [number, number]) {
    const c = this.world.view?.(cam) ?? cam;
    zoomOrbitAtScreenPoint(c, factor, at[0], at[1], this.world.anchors?.());
    if (c === cam) return;
    cam.panGal = c.panGal;
    if (cam.orbitDistance && c.orbitDistance) cam.zoom *= cam.orbitDistance / c.orbitDistance;
    cam.orbitDistance = c.orbitDistance;
  }
  /** One step, or a part of one that is only to be looked at. Says whether the view moved. */
  step(cam: CameraState, s: Said, dt = DT, trial = false): boolean {
    const middle: readonly [number, number] = [cam.width / 2, cam.height / 2], at = s.at ?? middle, turn = pair(s, 'turn');
    let moved = false;
    const target = () => screenPointToGalaxyTarget3D(this.world.view?.(cam) ?? cam, at[0], at[1], this.world.anchors?.() as StructureAnchor3D[] | undefined);
    if (s.struck.includes('journey') || (s.struck.includes('centre') && cam.mode === 'fly')) { startGoToPoint3D(cam, target()); moved = true; }
    else if (s.struck.includes('centre')) { cam.panGal = target(); this.dolly(cam, 1.65, middle); moved = true; }
    if (s.struck.includes('leave') && cam.goToFlight) { cam.goToFlight = null; moved = true; }

    if (!trial) {
      if (s.struck.includes('circle')) { if (cam.mode === 'fly') enterOrbitFromFly(cam); else enterFlyFromOrbit(cam); this.state = { cruise: false }; return true; }
      if (s.struck.includes('map')) this.pull(cam);
      if (this.state.pulled && this.away(cam)) return true;
    }
    const zoom = axis(s, 'zoom'), speed = axis(s, 'speed');
    if (!trial && zoom && this.world.zoom?.(cam, zoom)) moved = true;
    if (!trial && speed) { cam.flySpeed = Number(Math.min(50, Math.max(0.001, (cam.flySpeed ?? 1.8) * exp(speed))).toPrecision(8)); moved = true; }

    if (cam.mode !== 'fly') {
      if (!trial) { this.state.cruise = false; delete this.state.glance; }
      if (turn[0] || turn[1]) { orbitDragScreenDelta(cam, -turn[0] / DRAG, -turn[1] / DRAG); moved = true; }
      const pan = pair(s, 'pan');
      if (pan[0] || pan[1]) { const c = this.world.view?.(cam) ?? cam; panOrbitScreenDelta(c, -pan[0], -pan[1]); cam.panGal = c.panGal; moved = true; }
      const near = axis(s, 'dolly');
      if (near) { this.dolly(cam, exp(near), at); moved = true; }
      return moved;
    }

    const st = this.state, move = pair(s, 'move'), looks = s.held.includes('look');
    if (!trial && (s.struck.includes('cruise') || (st.cruise && (move[1] > 0.5 || s.struck.includes('leave'))))) st.cruise = !st.cruise && s.struck.includes('cruise');
    let ahead = -move[1], right = move[0], up = axis(s, 'rise');
    if (st.cruise && !move[1]) ahead = 1;
    if (!trial) {
      if (looks) { if (!st.glance) st.glance = { quat: [...cam.flyQuat ?? [0, 0, 0, 1]] }; else delete st.glance.back; }
      else if (st.glance && st.glance.back === undefined) { st.glance.back = 0; st.glance.from = [...cam.flyQuat!]; }
    }
    const g = st.glance;
    if (g && !looks && g.back !== undefined && !trial) {
      // The eyes go back to the way by themselves, unless a hand turns them.
      if (turn[0] || turn[1] || cam.goToFlight) st.glance = undefined;
      else {
        const k = Math.min(1, ++g.back / HOME); cam.flyQuat = mixed(g.from!, g.quat, k * k * (3 - 2 * k)); moved = true;
        if (k === 1) { cam.flyQuat = [...g.quat]; st.glance = undefined; }
      }
    }
    // Through a long lens the same hand turns less: what is seen crosses the picture at the same speed.
    const field = turn[0] || turn[1] ? Math.min(1, cam.height / 2 / cameraFocalPx(cam) / USUAL) : 1;
    let yaw = turn[0] * field, pitch = turn[1] * field;
    if (st.glance && (ahead || right || up)) {
      // While the eyes look about, the way stays the one from before. They turn first, for the way is told in their axes.
      const speed = cam.flyVel; cam.flyVel = [0, 0, 0];
      moved = stepFlyCamera(cam, { forward: 0, right: 0, up: 0, roll: 0, yawDeltaRad: yaw, pitchDeltaRad: pitch }, 0) || moved;
      cam.flyVel = speed; yaw = pitch = 0;
      const o = cameraRotationMatrix({ ...cam, flyQuat: st.glance.quat }), n = cameraRotationMatrix(cam);
      const w = [0, 1, 2].map(i => right * o[i]! - up * o[3 + i]! - ahead * o[6 + i]!), dot = (r: number) => w[0]! * n[r]! + w[1]! * n[r + 1]! + w[2]! * n[r + 2]!;
      right = dot(0); up = -dot(3); ahead = -dot(6);
    }
    return stepFlyCamera(cam, { forward: ahead, right, up, roll: axis(s, 'roll'), yawDeltaRad: yaw, pitchDeltaRad: pitch }, dt, this.world.anchors?.(), this.world.frames?.()) || moved;
  }

  /** Out and up from where one stands, or back to it. */
  private pull(cam: CameraState): void {
    const p = this.state.pulled;
    if (!p) { const stood = structuredClone(cam); if (cam.mode === 'fly') enterOrbitFromFly(cam); cam.goToFlight = null; this.state = { cruise: false, pulled: { stood, out: OUT } }; return; }
    if (p.back) return;
    if (cam.mode !== 'fly') enterFlyFromOrbit(cam);
    p.back = { n: 0, eye: [...cameraEye(cam)], quat: [...cam.flyQuat!] };
  }
  /** True while the way back has the view to itself. */
  private away(cam: CameraState): boolean {
    const p = this.state.pulled!;
    if (!p.back) {
      if (p.out > 0) { const u = eased(1 - p.out / OUT), v = eased(1 - --p.out / OUT); if (cam.mode !== 'fly') this.dolly(cam, exp(-FAR * (v - u)), [cam.width / 2, cam.height / 2]); }
      return false;
    }
    const to = structuredClone(p.stood); if (to.mode !== 'fly') enterFlyFromOrbit(to);
    const k = eased(++p.back.n / RETURN), eye = cameraEye(to);
    if (p.back.n < RETURN) { cam.flyPos = p.back.eye.map((x, i) => x + (eye[i]! - x) * k) as [number, number, number]; cam.flyQuat = mixed(p.back.quat, to.flyQuat!, k); return true; }
    const { width, height } = cam;
    for (const key of Object.keys(cam)) if (!(key in p.stood)) Reflect.deleteProperty(cam, key);
    Object.assign(cam, structuredClone(p.stood), { width, height }); this.state = { cruise: false };
    return true;
  }

  /** All steps of a frame, and the part of one after them. `each` sees every step. `before`: with the view as it is still. Says whether there is something new to draw. */
  frame(cam: CameraState, hands: Hands, now: number, each?: (s: Said) => void, before?: (s: Said) => void): boolean {
    let moved = this.wasBetween; this.wasBetween = false;
    hands.frame(now, s => { before?.(s); moved = this.step(cam, s) || moved; each?.(s); });
    const { said, dt } = hands.ahead();
    if (dt > 0.02 * DT && !this.state.pulled?.out && !this.state.pulled?.back) {
      const grid = structuredClone(cam);
      if (this.step(cam, said, dt, true)) { this.held = { grid, drawn: structuredClone(cam) }; this.wasBetween = moved = true; }
    }
    return moved;
  }
  /** After drawing: back to the last whole step, except for what someone else has changed meanwhile. */
  settle(cam: CameraState): void {
    if (!this.held) return;
    const { grid, drawn } = this.held; this.held = undefined;
    for (const k of new Set([...Object.keys(grid), ...Object.keys(drawn)]) as Set<keyof CameraState>) if (same(cam[k], drawn[k])) { if (grid[k] === undefined && !(k in grid)) Reflect.deleteProperty(cam, k); else Reflect.set(cam, k, grid[k]); }
  }
}
function same(a: unknown, b: unknown): boolean {
  if (Object.is(a, b)) return true;
  if (typeof a !== 'object' || typeof b !== 'object' || !a || !b) return false;
  const k = Object.keys(a); return k.length === Object.keys(b).length && k.every(i => same((a as Record<string, unknown>)[i], (b as Record<string, unknown>)[i]));
}
