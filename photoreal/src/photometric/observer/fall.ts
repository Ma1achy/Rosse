/** Ways to be near a hole: where the camera hovers, falls from or circles, and the fall itself, in 64 bits on the CPU. */
import { cameraRotationMatrix, cameraEye, type CameraState } from '../../rosse-core/camera';
import { boosted, carry, radius, type State } from './kerr';
import { hoverState, rainState, type HoleState, type V3 } from './state';

/** The viewer's hole: 10^-9 disc scale lengths, some 6 x 10^7 suns in a galaxy like ours. */
export const HOLE_MASS = 1e-9;
export const holeDistance = (camera: CameraState, h: HoleState) =>
  Math.hypot(...(h.camera ? h.camera.slice(1, 4) : cameraEye(camera).map((e, i) => (e - h.at[i]!) / h.mass)));

/** A hole `distance` masses from the camera, straight ahead or `aside` = (right, down) masses off the line of sight. */
export function holeAhead(camera: CameraState, mass: number, distance: number, aside: readonly [number, number] = [0, 0]): HoleState {
  const R = cameraRotationMatrix(camera), eye = cameraEye(camera);
  const hole: HoleState = { mass, at: [0, 1, 2].map(i => eye[i]! + mass * (-distance * R[6 + i]! + aside[0] * R[i]! + aside[1] * R[3 + i]!)) as V3 };
  // Nothing hovers at the horizon or inside: there the camera is one that fell from rest far away.
  if (distance < 2.05) hole.camera = [...rainState(eye.map((e, i) => (e - hole.at[i]!) / mass))];
  return hole;
}

export type Start = 'far' | 'here' | 'orbit';
/** The camera's state at x (masses from the hole, scene axes): falling from far, let go here at rest, or on a circle. */
export function startFall(x: V3, how: Start, round: V3 = [0, 0, 1]): State {
  if (how === 'far') return rainState(x);
  const rest = hoverState(x);
  if (how === 'here') return rest;
  const r = Math.hypot(...x), n = [round[1] * x[2] - round[2] * x[1], round[2] * x[0] - round[0] * x[2], round[0] * x[1] - round[1] * x[0]], l = Math.hypot(...n) || 1;
  return boosted(rest, n.map(c => c / l), Math.atanh(Math.min(1 / Math.sqrt(Math.max(r - 2, 1.0001)), 0.999999)));
}

/** A fall in progress. `step` takes proper time in masses (GM/c^3) and stops at `floor` masses from the centre. */
export class Fall {
  constructor(readonly state: State, readonly mass: number, readonly floor = 0.05) {}
  step(span: number): number { return carry(this.state, 0, span, this.floor); }
  get r(): number { return radius(this.state, 0); }
  /** For ObserverState.hole. The hole's place in the scene only decides what lies around it: the camera keeps the scene's own. */
  hole(at: V3): HoleState { return { at, mass: this.mass, camera: [...this.state] }; }
}
