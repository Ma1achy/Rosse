import { onSite, type KindScene } from '../../engine/scene';
import type { Standing } from './index';

export const scenes: readonly KindScene<Standing>[] = [
  { name: 'mist of an oak wood', items: [onSite(0, [0, 0, 1.6], { loss: 0.0022, ahead: 0.72 })], eye: [0, 0, 1.6], to: [0, 40, 2], fovDeg: 45, sun: { heightDeg: 40, azimuthDeg: 325 }, like: ['plant-kinds-images/views/oakwood'] },
];
