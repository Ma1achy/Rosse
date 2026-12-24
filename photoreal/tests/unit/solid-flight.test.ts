/** The live camera cannot fly through a world (rosse-core/camera.ts, solid/). */
import { expect, it } from 'vitest';
import { cameraEye, cameraPlace, defaultCamera, flyBy, stepFlyCamera, type CameraState, type FlightFrames } from '../../src/rosse-core/camera';
import { MILKY_WAY_KPC_PER_UNIT as K } from '../../src/photometric/milky-way';
import { systemFrames, twoSuns } from '../../src/photometric/body/scene';
import { flightFrames } from '../../src/photometric/scene/frames';
import { convert, convertVector, type Vec3 } from '../../src/rosse-core/frames';

const s = twoSuns(), frames: FlightFrames = flightFrames(K, systemFrames(s));
const put = (body: string, d: Vec3, r: number) => { const f = frames.solid!.find(x => x.frame.id.endsWith(body))!, c = Object.assign(defaultCamera(1000, 600), { mode: 'fly' }) as CameraState, at = { frame: f.frame, cell: [0, 0, 0] as Vec3, offset: d.map(x => x * r) as Vec3 }; c.flyPos = [...convert(at, frames.scene).offset]; c.place = { at, flyPos: [...c.flyPos] }; return { c, f }; };
const still = { forward: 0, right: 0, up: 0, roll: 0, yawDeltaRad: 0, pitchDeltaRad: 0 };

it('stops on the near side of the world and of its moon, however long the step', () => {
  for (const [name, R] of [['world', 3.3895e6], ['moon', 1.7374e6]] as const) for (const d of [[1, 0, 0], [0.6, 0.64, 0.48], [0, 0, -1]] as Vec3[]) for (const far of [1.4, 30]) for (const long of [1.0001 * far + 1, 1e6]) {
    const { c, f } = put(name, d, far * R);
    flyBy(c, convertVector(d.map(x => -x * long * R) as Vec3, f.frame, frames.scene), frames);
    const o = convert(cameraPlace(c, frames), f.ground).offset, l = Math.hypot(...o), h = l - R - (f.height?.(o.map(x => x / l) as Vec3) ?? 0);
    const e = convert(cameraPlace(c, frames), f.frame).offset;
    expect(e[0] * d[0] + e[1] * d[1] + e[2] * d[2]).toBeGreaterThan(0.9 * R); expect(h).toBeGreaterThan(-1e-3); expect(h).toBeLessThan(5);
  }
});
it('passes beside a world as before', () => {
  const { c, f } = put('world', [1, 0, 0], 1.4 * 3.3895e6); flyBy(c, convertVector([0, 3e7, 0], f.frame, frames.scene), frames);
  expect(convert(cameraPlace(c, frames), f.frame).offset[1]).toBeCloseTo(3e7, -1);
});
it('ends a straight journey where it meets a world', () => {
  const { c, f } = put('world', [1, 0, 0], 3 * 3.3895e6), end = convert({ frame: f.frame, cell: [0, 0, 0], offset: [-3 * 3.3895e6, 0, 0] }, frames.scene).offset;
  c.goToFlight = { startPos: cameraEye(c), endPos: [...end], targetPos: [...end], startQuat: [0, 0, 0, 1], endQuat: [0, 0, 0, 1], startBankRad: 0, elapsedSec: 0, durationSec: 3 };
  for (let k = 0; k < 240; k++) stepFlyCamera(c, still, 1 / 60, undefined, frames);
  expect(c.goToFlight).toBeNull(); expect(convert(cameraPlace(c, frames), f.frame).offset[0]).toBeGreaterThan(3.37e6);
});
