/**
 * Places that open by name and stand in no list: the imagined worlds (`alien-…`, src/alien/systems.ts), the places where things grow (`place-…`, src/flora/sites) and the stony ones
 * (`ground-…`, src/ground/core.ts), each from the camera of its old picture. A name comes from `?place=` or from the viewer's setPreset. Old landforms have their own ids (living/scenes.ts systemOf).
 */
import { ALIEN_SYSTEMS } from '../alien/systems';
import { alienCamera, alienWorld } from '../alien/worlds';
import { mat3ToQuat, type CameraState } from '../core/camera';
import { PC_PER_KM, childFrame, convert, convertVector } from '../core/frames';
import { inFrame, standing } from '../engine/stand';
import { LIVING } from '../flora/sites/all';
import { MAKERS as STONY, groundSoon, type Maker as StonyId } from '../ground/core';
import { broadAt, viewOf, type Maker } from '../ground/makers';
import { direction } from '../photometric/body/land/cube';
import type { V3 } from '../photometric/body/light';
import { WORLDS } from '../photometric/body/living/record';
import { livingSphere } from '../photometric/body/living/scenes';
import { AU_M, SUN_RADIUS_M, systemFrames, type BodyScene } from '../photometric/body/scene';
import { galacticDirection, MILKY_WAY_KPC_PER_UNIT, SUN_POSITION } from '../photometric/milky-way';
import { flightFrames, sceneFrame } from '../photometric/scene/frames';
import type { Moment } from '../universe/clock';

export interface Named { id: string; name: string; /** Until its maker can be asked. */ soon(): Promise<void>; make(time: Moment): BodyScene; camera(scene: BodyScene, kpcPerUnit: number): Partial<CameraState> }
const big = (s: string) => s[0]!.toUpperCase() + s.slice(1).replaceAll('-', ' '), called = (s: string) => s.replaceAll(' ', '-');
/** Where such a place lies on its world. */
const AT: [face: number, u: number, v: number] = [0, 0.31, 0.27], SUN = { az: -60, el: 35 }, RAD = Math.PI / 180;
/** Made by the maker of dry soils under thin air; the others stand on a world with water. */
const DRY: readonly string[] = ['mars', 'moon'];

const cross = (a: readonly number[], b: readonly number[]): V3 => [a[1]! * b[2]! - a[2]! * b[1]!, a[2]! * b[0]! - a[0]! * b[2]!, a[0]! * b[1]! - a[1]! * b[0]!], unit = (v: readonly number[]): V3 => { const l = Math.hypot(...v); return v.map(x => x / l) as V3; };
/** One sun, a world, and the place on it. The old pictures' own suns are not in the records: this one stands 35 degrees high. */
function placeWorld(id: string, maker: Maker, time: Moment): BodyScene {
  const dry = DRY.includes(maker), radiusM = dry ? 3.39e6 : 6.2e6, pc = 4.6, dir = galacticDirection(96, 21), k = pc / (1e3 * MILKY_WAY_KPC_PER_UNIT), at: V3 = [AU_M, 0, 0];
  const world = livingSphere({ ...WORLDS[dry ? 'dry' : 'wet'], tilt: 0, clouds: 'off' }, 'world', at, radiusM);
  if (world.land) world.land = { ...world.land, close: true, place: { maker, at: AT, heading: 0 } };
  const frame = childFrame(sceneFrame(MILKY_WAY_KPC_PER_UNIT), { id, kind: 'system', unitPc: PC_PER_KM / 1e3, offset: SUN_POSITION.map((x, i) => x + dir[i]! * k) as V3, radius: 40 * AU_M });
  const scene: BodyScene = { frame, detailed: 1, time, spheres: [world] }, ground = systemFrames(scene).solid[0]!.ground, up = direction(...AT), a = SUN.az * RAD, e = SUN.el * RAD;
  const way = unit(convertVector(inFrame(standing(up, 0), [Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e)]) as V3, ground, frame));
  scene.spheres = [{ id: 'sun a', position: at.map((x, i) => x + way[i]! * AU_M) as V3, radiusM: SUN_RADIUS_M, temperatureK: 5772 }, world];
  return scene;
}
function placeCamera(scene: BodyScene, maker: Maker, kpcPerUnit: number): Partial<CameraState> {
  const known = systemFrames(scene), frames = flightFrames(kpcPerUnit, known), g = known.solid[0]!, radiusM = scene.spheres.find(s => s.id === 'world')!.radiusM, up = direction(...AT), turn = standing(up, 0), v = viewOf(maker);
  const foot = radiusM + (g.height?.(up) ?? 0) - broadAt(maker, [0, 0])[0]!, put = (p: readonly number[]): V3 => inFrame(turn, p as V3).map((x, i) => x + up[i]! * foot) as V3;
  const eye = put(v.eye), to = put(v.look), back = unit(convertVector(eye.map((x, i) => x - to[i]!) as V3, g.ground, frames.scene)), top = unit(convertVector([...up] as V3, g.ground, frames.scene)), right = unit(cross(back, top));
  const at = { frame: g.ground, cell: [0, 0, 0] as V3, offset: eye }, flyPos = [...convert(at, frames.scene).offset] as V3;
  // The old pictures were 1600 by 1000, their angle counted across.
  return { mode: 'fly', flyPos, place: { at, flyPos: [...flyPos] }, flyQuat: mat3ToQuat([...right, ...cross(back, right), ...back]), fovYDeg: 2 / RAD * Math.atan(Math.tan(v.fov * RAD / 2) * 0.625), flyBankRad: 0, flyVel: [0, 0, 0], aim: undefined };
}
const place = (kind: 'place' | 'ground', m: Maker, soon: () => Promise<void>): Named => { const id = `${kind}-${called(m)}`; return { id, name: big(m), soon, make: t => placeWorld(id, m, t), camera: (s, k) => placeCamera(s, m, k) }; };

export const NAMED: readonly Named[] = [
  ...ALIEN_SYSTEMS.map((a): Named => ({ id: a.id, name: a.name, soon: a.soon, make: t => { const s = alienWorld(a.view, t); return { ...s, frame: { ...s.frame, id: a.id } }; }, camera: (s, k) => alienCamera(s, a.view, k) })),
  ...LIVING.map(m => place('place', m, async () => {})),
  // The old beech wood's ground stands here without its trees until they are back (kinds/beech-wood).
  ...STONY.filter(m => m !== 'beech wood').map(m => place('ground', m, () => groundSoon(m as StonyId))),
];
const byId = new Map(NAMED.map(n => [n.id, n]));
export const namedPlace = (id: unknown): Named | undefined => typeof id === 'string' ? byId.get(id) : undefined;
/** Whether all of its ground can be asked for heights; asking sends for what is missing. */
export const stands = (s: BodyScene): boolean => systemFrames(s).solid.every(x => !x.waits);
