/** Clouds grown in voxels, on the chip: the blocks that the worker made (desk.ts `grow`), as march/towers.wgsl reads them. A plain block each, four bytes a cell: a proof of the look; for flight they go into the engine's tree. */
import type { GrowAt, GrownBlock } from './core';
import type { V3 } from './march/sky';
import { TOWER_BYTES, TOWERS, towerWords, type GrownAt } from './towers';

/** Levels sent at once, so that the copy on the way stays small. */
const LEVELS = 8;
/** Heaps stand first, storms second, whatever was asked for first. */
export const inOrder = <T extends { storms: boolean }>(asked: readonly T[]): (T | null)[] => [false, true].map(s => asked.find(a => a.storms === s) ?? null);
export const towerBytes = (asked: readonly GrowAt[]) => asked.reduce((s, a) => s + 4 * a.cells ** 2 * (Math.ceil(a.topKm / (2 * a.half / a.cells)) + 1), 0);
export class TowerSet {
  private readonly blocks: (GrownAt | null)[]; private readonly textures: GPUTexture[] = []; private readonly foot: GPUTexture; private readonly uniforms: GPUBuffer[] = [];
  /** What the pages leave out. */
  readonly heaps?: { c: V3; km: number }; readonly storms?: { c: V3; km: number };
  constructor(private readonly d: GPUDevice, private readonly world: { radiusKm: number; hours: number }, asked: readonly GrowAt[], made: readonly GrownBlock[]) {
    const T = GPUTextureUsage, both = inOrder(asked.map((a, i) => ({ ...a, made: made[i]! }))), wide = Math.max(...asked.map(a => a.cells), 1);
    this.blocks = both.map(b => b?.made.count ? { c: b.c, half: b.half, cells: b.cells, levels: b.made.levels } : null);
    this.foot = d.createTexture({ label: 'feet of grown clouds', format: 'r32float', size: [wide, wide, TOWERS], usage: T.TEXTURE_BINDING | T.COPY_DST });
    both.forEach((b, i) => {
      const n = b?.made.count ? b.cells : 1, levels = b?.made.count ? b.made.levels : 1, t = d.createTexture({ label: 'grown clouds', dimension: '3d', format: 'rg16float', size: [n, n, levels], usage: T.TEXTURE_BINDING | T.COPY_DST }); this.textures.push(t); if (!b?.made.count) return;
      for (let k = 0; k < levels; k += LEVELS) { const now = Math.min(LEVELS, levels - k); d.queue.writeTexture({ texture: t, origin: [0, 0, k] }, b.made.words.subarray(k * n * n, (k + now) * n * n), { bytesPerRow: 4 * n, rowsPerImage: n }, [n, n, now]); }
      d.queue.writeTexture({ texture: this.foot, origin: [0, 0, i] }, b.made.foot, { bytesPerRow: 4 * n, rowsPerImage: n }, [n, n, 1]);
      Object.assign(this, { [i ? 'storms' : 'heaps']: { c: b.c, km: b.made.reachKm } });
    });
  }
  get bytes(): number { return this.blocks.reduce((s, b) => s + (b ? 4 * b.cells ** 2 * b.levels : 0), 0); }
  /** Bindings 17 to 20 for an eye. `use`: passes that may run at the same time for two eyes take settings of their own. */
  entries(eye: V3, flow: V3, use: 0 | 1): GPUBindGroupEntry[] {
    const u = this.uniforms[use] ??= this.d.createBuffer({ label: 'grown clouds', size: TOWER_BYTES, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    this.d.queue.writeBuffer(u, 0, towerWords({ ...this.world, eye, flow, blocks: this.blocks }));
    return [{ binding: 17, resource: { buffer: u } }, ...this.textures.map((t, i) => ({ binding: 18 + i, resource: t.createView() })), { binding: 20, resource: this.foot.createView({ dimension: '2d-array' }) }];
  }
  destroy(): void { for (const t of [...this.textures, this.foot]) t.destroy(); for (const u of this.uniforms) u?.destroy(); }
}
