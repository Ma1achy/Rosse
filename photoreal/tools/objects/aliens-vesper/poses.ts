// Living poses of the ten: which feet carry, where the back bends, what the head is turned to. Feet are set on the ground and the legs solved back from them.
import type { Stance } from '../life-core/stance.ts';
export const POSES: Record<string, Record<string, Stance>> = { veil: { stand: {} }, deadfall: { stand: {} }, grove: { stand: {} }, scroll: { stand: {} }, dabble: { stand: {} }, coatrack: { stand: {} }, cortege: { stand: {} }, fanhand: { stand: { free: true } }, shadeglider: { stand: { free: true } }, lanternbell: { stand: { free: true } } };
