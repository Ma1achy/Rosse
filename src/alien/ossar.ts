/** The yard and the hall of the Ossar (cloud/dinosaurs, elsewhere/worlds.ts `extra`): the houses of their town (src/flora/old/elsewhere.ts), raised as fine as the old picture from this eye saw them. */
import type { LaidMaker, LaidScene } from '../craft/laid/scene';
import { CAST_PLACES, grown } from '../flora/old/elsewhere';
import { laidScene } from './maker';
import { Scene } from './old/living-ground/kit.ts';
import { palette } from './old/other-peoples/dress';
import { raise } from './old/other-peoples/raise';

export const OSSAR = ['ossar-town', 'ossar-hall'] as const;
export type OssarView = typeof OSSAR[number];
const made = new Map<OssarView, Scene>();
/** z up, on the axes of the town's own land. */
export function ossarHouses(v: OssarView): Scene {
  let sc = made.get(v); if (sc) return sc;
  sc = new Scene(); const { t } = grown(22), Q = palette(sc, 'ossar', { stone: [0.27, 0.25, 0.22], clay: [0.34, 0.255, 0.17], pale: [0.60, 0.57, 0.50] });
  raise(sc, t, Q, { eye: CAST_PLACES[v]!().seen!.eye, pix: 2 * Math.tan(26 * Math.PI / 180) / 1600, fine: 1 }); made.set(v, sc); return sc;
}
export const ossarScene = (v: OssarView): LaidScene => laidScene(ossarHouses(v));
export const ossarMaker: LaidMaker<{ ossar: OssarView }> = { version: 'ossar-1', scene: a => ossarScene(a.ossar) };
