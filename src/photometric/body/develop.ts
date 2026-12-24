/** What of a star system is lit by a sun, as the film of the display asks for it (src/graph/film-curve.ts). */
import { cameraFocalPx, type CameraState } from '../../core/camera';
import type { LitBall } from '../../graph/film-curve';
import { PAIR_FLOATS, type BodyFrame } from './frame';

export function litBalls(f: BodyFrame, camera: Pick<CameraState, 'width' | 'height'> & CameraState): LitBall[] {
  const focal = cameraFocalPx(camera), n = f.order.length, half = camera.height / 2;
  return f.order.flatMap((s, i) => {
    if (s.albedo === undefined) return [];
    const c = f.eyeKm[i]!, d = Math.hypot(...c), R = s.radiusM / 1e3, ahead = -c[2], inside = d < 1.02 * R;
    const a = Math.asin(Math.min(R / d, 1)), off = Math.acos(Math.min(Math.max(ahead / d, -1), 1));
    // From the eye's foot point: the eye is at -c from the middle.
    const o = f.sourceRow.length ? (i * n + f.sourceRow[0]!) * PAIR_FLOATS : -1, up = o < 0 ? -90 : Math.asin(Math.min(Math.max([0, 1, 2].reduce((t, k) => t - c[k]! / d * f.pairs[o + k]!, 0) / Math.hypot(f.pairs[o]!, f.pairs[o + 1]!, f.pairs[o + 2]!), -1), 1)) * 180 / Math.PI;
    if (!inside && off - a > 1.4) return [];
    return [{ radiusPx: focal * Math.tan(Math.min(a, 1.5)), offPx: focal * Math.tan(Math.min(off, 1.5)), halfPx: half, inside, sunUp: up }];
  });
}
/** Angle about a sun that a film's meter leaves out, radians: the aureole of dusty air is brighter than any ground out to some twenty degrees. */
export const GLARE = 20 * Math.PI / 180;
/** Place of the strongest sun in the picture, the radius about it that is not metered, pixels, and how much that counts. */
export function sunGlare(f: BodyFrame, camera: CameraState, share: number): [number, number, number, number] {
  const row = f.sourceRow[0]; if (row === undefined || share <= 0) return [0, 0, 0, 0];
  const c = f.eyeKm[row]!, d = Math.hypot(...c), ahead = -c[2] / d; if (ahead < .15) return [0, 0, 0, 0];
  const focal = cameraFocalPx(camera); return [camera.width / 2 + focal * c[0] / -c[2], camera.height / 2 + focal * c[1] / -c[2], focal * Math.tan(GLARE) / ahead, share];
}
