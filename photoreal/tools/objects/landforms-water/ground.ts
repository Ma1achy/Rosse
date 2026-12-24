// Hands a water landform to the shared interface (cloud/landforms-dry: photoreal/tools/objects/landforms/interface.md):
// height(x, y, fp) with detail down to fp metres, liquid surface, overhanging rock, and the planes planet-land stores.
import { Drawer, type Light, type Look, prepare } from './view.ts';
import { DRY, type Region, plane } from './region.ts';

export class WaterGround {
  top: number; private d: Drawer;
  constructor(r: Region, look: Look) { const p = prepare(r, look), z = new Float32Array(1); const l: Light = { sun: [0, 0, 1], E: [1, 1, 1], amb: [0, 0, 0], sky: z, haze: z }; this.d = new Drawer(r, p, look, l, { name: 'ground', eye: [0, 0, 0], at: [1, 1, 0], fov: 60, sun: [0, 90] }); this.top = p.hi[p.hi.length - 1]![0]!; }
  /** Metres over the datum. */
  height(x: number, y: number, fp: number): number { return this.d.ground(x, y, fp); }
  /** Height of the liquid's surface, or null where dry. */
  liquid(x: number, y: number): number | null { const d = this.d, h = d.waterAt(d.fold(x), d.fold(y)); return h > DRY / 2 ? h : null; }
  /** Signed distance to overhanging rock, positive inside; null outside its brick. */
  rock(x: number, y: number, z: number, fp: number): number | null { const s = this.d.rockAt(x, y, z, fp); return s < -1e8 ? null : s; }
}
/** What a process changed, as the shared page wants it: loose cover added and hard ground removed, m, against the ground it was given. */
export function page(before: Float32Array, r: Region): { added: Float32Array; cut: Float32Array; wet: Float32Array } {
  const N = r.n * r.n, added = plane(r.n), cut = plane(r.n), wet = plane(r.n); for (let i = 0; i < N; i++) { added[i] = r.soil[i]! + r.ice[i]! + Math.max(0, r.rock[i]! - before[i]!); cut[i] = Math.max(0, before[i]! - r.rock[i]!); wet[i] = r.water[i]! > r.rock[i]! + r.soil[i]! + r.ice[i]! ? 1 : 0; } return { added, cut, wet };
}
