// Living poses: weight on some legs, a curve in the back, a head turned to something.
import type { Stance } from '../life-core/stance.ts';
export const POSES: Record<string, Record<string, Stance>> = {
  threestep: { stand: { trunk: { yaw: 3 }, step: { 'fore<body+': [0.10, 0.02, 0], 'fore<body-': [-0.10, -0.01, 0] }, bend: { neck: [4, -22, 1.6], tail: [6, 14, 1.4], head: [2, -14] } } },
  glazier: { stand: { bend: { head: [4, -18], tail: [0, 12] } } }, lampfisher: { stand: { step: { 'hind<body+': [-0.16, 0, 0], 'fore<body-': [0.14, 0, 0] }, bend: { neck: [0, -16, 1.4] } } }, twain: { stand: {} }, moorling: { stand: { free: true, bend: { line: [6, 4] } } }, weir: { stand: {} } };
