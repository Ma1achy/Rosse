/**
 * To and from the engine's SavedScene (docs/modules.md, section 5). That type is a design today, and its `Clock` and `View` are not
 * settled, so the parts needed here are written out below. When the engine has them, import them and delete these.
 */
import type { Address, Change, Journey, PictureRecord, ReadRecord, Value, Vec3, View } from './record.ts';

export interface Name { hi: number; lo: number }
export interface SceneView {
  /** Address of the thing whose frame the camera stands in (null: the universe). */ frame: Address | null;
  cell: Vec3; offset: Vec3; orientation: [number, number, number, number];
  /** Distance to the nearest thing seen, frame units: the engine knows it from its depth. */ near: number;
  fovY: number; width: number; height: number; heightAboveGround?: number;
  exposure: number; wavelengthsUm: Vec3; look: number; device: number;
}
export interface SavedScene {
  format: number; world: number; seed: Name;
  clock: { now: bigint; delay: 'none' | 'camera' | 'home'; aboard?: number };
  edits: { id: string; at: Address; set?: Record<string, Value>; hide?: boolean }[];
  settings: Record<string, Value>; journey?: Journey; view: SceneView;
}
export const SCENE_FORMAT = 1;

export function toRecord(s: SavedScene): PictureRecord {
  const v = s.view;
  return { world: s.world, seed: BigInt(s.seed.hi >>> 0) << 32n | BigInt(s.seed.lo >>> 0), spot: { at: v.frame, cell: v.cell, offset: v.offset }, direction: v.orientation,
    time: s.clock.now, near: v.near, ...(s.journey && { journey: s.journey }), edits: s.edits.map((e): Change => ({ at: e.at, ...(e.hide && { hide: true }), set: e.set ?? {} })),
    view: { width: v.width, height: v.height, fov: v.fovY, exposure: v.exposure, waves: v.wavelengthsUm, look: v.look, device: v.device, delay: s.clock.delay,
      ...(v.heightAboveGround !== undefined && { height0: v.heightAboveGround }), ...(s.clock.aboard !== undefined && { aboard: s.clock.aboard }), settings: s.settings } satisfies View };
}
/** `usual` fills in the lens and light when only the core was found. Edits get plain numbers as ids: names are never carried. */
export function toScene(r: ReadRecord, usual: Pick<SceneView, 'width' | 'height' | 'exposure' | 'wavelengthsUm' | 'look' | 'device'>): SavedScene {
  const v = r.view;
  return { format: SCENE_FORMAT, world: r.world, seed: { hi: Number(r.seed >> 32n), lo: Number(r.seed & 0xffffffffn) },
    clock: { now: r.time, delay: v?.delay ?? 'none', ...(v?.aboard !== undefined && { aboard: v.aboard }) },
    edits: r.edits.map((e, i) => ({ id: `picture-${i + 1}`, at: e.at, set: e.set, ...(e.hide && { hide: true }) })), settings: v?.settings ?? {}, ...(r.journey && { journey: r.journey }),
    view: { frame: r.spot.at, cell: r.spot.cell, offset: r.spot.offset, orientation: r.direction, near: 0, fovY: v?.fov ?? r.roughFov, width: v?.width ?? usual.width, height: v?.height ?? usual.height,
      ...(v?.height0 !== undefined && { heightAboveGround: v.height0 }), exposure: v?.exposure ?? usual.exposure, wavelengthsUm: v?.waves ?? usual.wavelengthsUm, look: v?.look ?? usual.look, device: v?.device ?? usual.device } };
}
/** What to do with a picture from another version of the world. */
export function versionNote(record: number, known: readonly number[], now: number): { world: number; exact: boolean; say: string } {
  if (known.includes(record)) return { world: record, exact: true, say: record === now ? '' : `This picture comes from version ${record} of the world, which is still kept.` };
  return { world: now, exact: false, say: `This picture comes from version ${record} of the world. Version ${now} is shown: the place is the same, what stands there may differ.` };
}
