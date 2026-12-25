import { onSite, type KindScene } from '../../engine/scene';
import { SEAS, seaLamps, seaScene, type SeaPlace } from '../../alien-seas/seas';
import { item, type Copy, type Thing } from '../../craft/laid/kind';
import { seaLaid } from './index';

const lookAt = (sea: SeaPlace) => { const { life } = seaScene(sea), a = life.azimuthDeg * Math.PI / 180, p = life.pitchDeg * Math.PI / 180; return { eye: life.eye, to: [life.eye[0] + 10 * Math.cos(a) * Math.cos(p), life.eye[1] + 10 * Math.sin(a) * Math.cos(p), life.eye[2] + 10 * Math.sin(p)] as const, fov: life.fovDeg }; };
/** Without their water, which a scene of a kind has not: things stand in air where the makers put them, z up from the mean sea. */
export const scenes: readonly KindScene<Thing, Copy>[] = SEAS.map(sea => ({
  name: sea, heavy: true, like: [sea === 'hoops' ? 'alien-seas-images/hoops' : `alien-seas-2-images/${sea}`], sun: { heightDeg: 60, azimuthDeg: 60 },
  get items() { return seaLaid(sea).map((l, n) => item(n, onSite(n, [0, 0, 0], 0).place as never, l, [], n ? [] : seaLamps(seaScene(sea).life))); },
  get eye() { return lookAt(sea).eye; }, get to() { return lookAt(sea).to; }, get fovDeg() { return 360 / Math.PI * Math.atan(Math.tan(lookAt(sea).fov * Math.PI / 360) * 9 / 16); },
}));
