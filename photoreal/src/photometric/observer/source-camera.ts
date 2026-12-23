import { cameraFocalPx, cameraFrame, mat3ToQuat, type CameraState } from '../../rosse-core/camera';

/**
 * The camera that lists resolved stars when rays leave the frame in other directions than the plain camera's. The lists
 * are cut to a view cone, so this one stands at the same place with the same sharpness, faces the galaxy and holds all of
 * it. Near or inside the galaxy the lists are not cut by view, and any cone is as good.
 */
export function sourceCamera(camera: CameraState): CameraState {
  const { eye } = cameraFrame(camera), d = Math.hypot(...eye), focal = cameraFocalPx(camera), reach = 8;
  if (d <= reach * 1.02) return camera;
  const z = eye.map(x => x / d), a = Math.abs(z[2]!) < 0.9 ? [0, 0, 1] : [1, 0, 0];
  const cross = (p: number[], q: number[]) => [p[1]! * q[2]! - p[2]! * q[1]!, p[2]! * q[0]! - p[0]! * q[2]!, p[0]! * q[1]! - p[1]! * q[0]!];
  const x0 = cross(a, z), n = Math.hypot(...x0), x = x0.map(v => v / n), y = cross(z, x);
  const size = 2 * focal * Math.tan(Math.min(Math.asin(Math.min(reach / d, 1)), 1.5));
  return { ...camera, mode: 'fly', flyPos: [...eye] as [number, number, number], flyQuat: mat3ToQuat([...x, ...y, ...z]),
    width: size, height: size, fovYDeg: 360 / Math.PI * Math.atan(size / 2 / focal), sensorShortMm: undefined, focalLength_mm: undefined };
}
