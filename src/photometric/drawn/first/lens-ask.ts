import { lensingDistanceRatioEta } from '../../lensing';
import type { CameraState } from '../../../core/camera';
import { isDynamicalMergerEnabled } from '../../sim/merger-sim';
import type { ObsState, ProceduralGalaxyParams } from '../../types';
import { UNIT_SCALE } from './camera';

/** What the drawing needs of our lens. Lengths in units of the galaxy. */
export interface LensAsk { radius: number; q: number; angle: number; core: number; shear: number; shearAngle: number; x: number; y: number; size: number; source: 'galaxy' | 'quasar' | 'drawing'; cluster: boolean; double: boolean; /** 0 to 1: the deep field behind it. */ field: number; /** Two galaxies in collision bend the light: they are drawn as always, and the images over them. */ over?: boolean }
/** From the instrument's settings (lensing.ts packs the same ones for the light), or nothing when no lens is on. */
export function lensAsk(obs: ObsState, field: number, sketch: boolean, over = false): LensAsk | undefined {
  if (!obs.enableLensing || !((obs.einsteinRadius ?? 0) > .05)) return; const z = .035 + .965 * Math.max(obs.redshiftZ, 0), far = Math.max(obs.sourceRedshiftZ ?? 1.85, z + .2);
  return { radius: obs.einsteinRadius! * lensingDistanceRatioEta(z, far) / .76, q: Math.min(Math.max(obs.lensAxisRatioQ ?? .78, .18), .9999), angle: obs.lensPaDeg ?? 0, core: obs.lensCoreRadius ?? .004, shear: Math.min(Math.max(obs.shearGamma ?? .035, 0), .45), shearAngle: obs.shearPhiDeg ?? 25, x: obs.sourceOffsetX ?? .04, y: obs.sourceOffsetY ?? .02, size: obs.sourceScale ?? .14, source: obs.lensMode === 'quasar_cross' ? 'quasar' : sketch || obs.lensedDrawing ? 'drawing' : 'galaxy', cluster: obs.lensMode === 'cluster', double: obs.lensMode === 'double_ring', field, ...(over && { over }) };
}
/** The ring's radius on the first engine's page, in its units: 84 px on a plate of 800. */
export const ringOf = (a: LensAsk) => a.over ? 1.2 : a.cluster ? 1.15 : a.source === 'drawing' ? 1.45 : 1.3;
/** A lens scene that is opened as a drawing stands as far off as on the first engine's page, small on a wide sheet: the ring takes the same share of the shorter side. Only for a camera that has not been bound to its instrument yet; the photograph keeps its own. */
export function lensFraming(camera: CameraState, obs: ObsState, params: ProceduralGalaxyParams) {
  const a = obs.drawn && lensAsk(obs, 0, obs.drawn.sketch === 'whole', isDynamicalMergerEnabled(params)); if (a) camera.zoom = 256 * UNIT_SCALE / 800 * ringOf(a) / a.radius / camera.baseScale256;
}
