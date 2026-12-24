/**
 * Views from the suns: the one answer to "what stands between this place and that sun" for everything that is not a sphere
 * (docs/modules.md 2.4). Each of the two strongest sources has three square sheets of 256 x 256 round the eye, square to its light, each six
 * times as wide as the one before. A texel holds how far towards the sun the ground reaches on its line: every place on that line that lies
 * less far is in shadow, so one number answers for all heights, and the haze shows the shadows of mountains as bands that run from the sun.
 * Beside it stands the depth of a veil (cloud, smoke, rain), and where it begins and ends.
 *
 * The sheets lie still on the turning ground and step by whole texels, so shadows do not crawl. They are drawn again where the eye has moved on,
 * where the sun has, or where finer ground has come; at most BUDGET a frame, all at once after a cut. A sun's disc has no width here: the
 * edge of a shadow is as soft as a texel, or as the step of haze it is averaged over. For the ground itself `land_edge` asks the exact way.
 *
 * COUNTS (no timings): 6 sheets of 256 x 256, rgba32float, 6.3 MB. A sheet is 65,536 lines of at most 288 steps, a step reads the height at two
 * levels. In the haze: 4 loads a step and sun, so 96 more a pixel and sun with the trace's 24 steps; on the ground 4 where there is a veil.
 */
import sunviewMakeWgsl from '../../shaders/photometric/body/sunview-make.wgsl?raw';
import { viewAxes, type BodyFrame } from './frame';
import type { CameraState, FlightFrames } from '../../core/camera';
import { PAIR_FLOATS } from './frame';
import type { V3 } from './light';

export const SUN_VIEWS = 2, SUN_SHEETS = 3, SUN_CELLS = 256, SHEET_FLOATS = 16, WIDER = 6;
/** Half the width of the nearest sheet, km: at least NEAR, and this many times the eye's height. */
export const NEAR = 6, BY_HEIGHT = 1.5;
/** Sheets drawn again a frame in steady flight. */
const BUDGET = 2;
/** A shadow is drawn again when the sun has moved by this share of a texel, seen from what throws it as far off as the sheet is wide / 4. */
const MOVED = 0.5;

const dot = (a: readonly number[], b: readonly number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!;
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const add = (a: V3, b: V3, t = 1): V3 => [a[0] + b[0] * t, a[1] + b[1] * t, a[2] + b[2] * t];
const unit = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };

/** A sheet on the axes of the turning ground, km from the ball's centre. */
export interface Sheet { way: V3; right: V3; down: V3; at: V3; half: number }
/** The sheets of one sun: `eye` and `look` on the ground's axes. */
export function laySheets(way: V3, pole: V3, eye: V3, look: V3, radiusKm: number): Sheet[] {
  const across = cross(pole, way), right = unit(Math.hypot(...across) > 1e-3 ? across : cross([way[1], way[2], way[0]], way)), down = cross(way, right);
  const r = Math.hypot(...eye), up = unit(eye), foot = up.map(x => x * Math.min(r, radiusKm)) as V3, flat = add(look, up, -dot(look, up)), l = Math.hypot(...flat);
  return Array.from({ length: SUN_SHEETS }, (_, i) => {
    const half = Math.max(NEAR, BY_HEIGHT * (r - radiusKm)) * WIDER ** i, quantum = 2 ** Math.ceil(Math.log2(half)), cell = 2 * quantum / SUN_CELLS;
    // Most of it lies ahead. Its width goes by powers of two, so that it does not change with every breath of the eye.
    const at = l > 1e-6 ? add(foot, flat, 0.5 * quantum * Math.min(l, 1) / l) : foot, snap = (x: number) => Math.round(x / cell) * cell;
    return { way, right, down, half: quantum, at: add(add(way.map(x => x * dot(at, way)) as V3, right, snap(dot(at, right))), down, snap(dot(at, down))) };
  });
}
/** Must this sheet be drawn again, now that it should lie so? */
export function stale(drawn: Sheet | undefined, now: Sheet): boolean {
  if (!drawn || drawn.half !== now.half) return true;
  const cell = 2 * now.half / SUN_CELLS;
  return Math.abs(dot(add(now.at, drawn.at, -1), drawn.right)) > 0.12 * now.half || Math.abs(dot(add(now.at, drawn.at, -1), drawn.down)) > 0.12 * now.half ||
    Math.hypot(...add(now.way, drawn.way, -1)) * now.half / 4 > MOVED * cell;
}
/** Share of a source's light at p that the ground lets by, asked directly: a walk towards the sun over `height` (km over the sphere by the way from the centre). What the sheets are tested against. */
export function groundOpen(p: V3, way: V3, radiusKm: number, topKm: number, height: (d: V3) => number, step = 0.05): number {
  for (let t = 0; t < 4 * radiusKm;) {
    const q = add(p, way, t), r = Math.hypot(...q), up = r - radiusKm; if (up > topKm && dot(q, way) > 0) return 1;
    const gap = up - height(unit(q)); if (gap < 0) return 0; t += Math.max(gap * 0.5, step);
  }
  return 1;
}

/** Puts a world's own veil into the sheets: `text` defines veil_on (sunview-make.wgsl). */
export function withVeil(make: string, text: string): string {
  const own = make.match(/^fn veil_on\(.*$/m); if (!own) throw new Error('The sun view has no line for a veil'); return make.replace(own[0], () => text);
}

export class SunViews {
  readonly sheets: GPUBuffer; readonly texture: GPUTexture;
  private drawn: (Sheet | undefined)[] = []; private body = ''; private pages = -1; private late: number[] = [];
  private readonly jobs: GPUBuffer[]; private pipe?: GPUComputePipeline; private groups: GPUBindGroup[] = []; private common: GPUBindGroup | null = null;
  /** For tests and worlds with weather: the text that says where a veil lies. */
  veil?: string;
  constructor(private readonly device: GPUDevice, private readonly trace: () => string) {
    const n = SUN_VIEWS * SUN_SHEETS;
    this.sheets = device.createBuffer({ label: 'sun sheets', size: n * SHEET_FLOATS * 4, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    this.texture = device.createTexture({ label: 'views from the suns', format: 'rgba32float', size: [SUN_CELLS, SUN_CELLS, n], usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.STORAGE_BINDING });
    this.jobs = Array.from({ length: n }, () => device.createBuffer({ label: 'sun sheet job', size: 16, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }));
  }
  get bytes() { return this.sheets.size + SUN_CELLS ** 2 * SUN_VIEWS * SUN_SHEETS * 16; }
  /** The number of sheets the next encode() draws. */
  get due() { return this.late.length; }

  /** Lays the sheets for the ball of row `row`, or takes them away (-1). `ground`: its row among the grounds, or -1; `pages`: changes whenever finer ground has come; `cut`: nothing of the last picture holds. */
  write(f: BodyFrame, row: number, ground: number, camera: CameraState, frames: FlightFrames, pages: number, cut: boolean): void {
    const out = new Float32Array(this.sheets.size / 4), s = f.order[row]; this.late = [];
    const solid = s && (frames.solid ?? []).find(x => x.frame.id.endsWith('/' + s.id));
    if (!s || !solid?.ground) { this.drawn = []; this.body = ''; this.device.queue.writeBuffer(this.sheets, 0, out); return; }
    if (this.body !== s.id) { this.drawn = []; this.body = s.id; }
    // The picture's right, down and back on the ground's axes: from there to the view and the other way.
    const axes = viewAxes(camera, frames, solid.ground), view = (v: V3): V3 => [dot(axes[0]!, v), dot(axes[1]!, v), dot(axes[2]!, v)], back = (v: readonly number[]): V3 => add(add(axes[0]!.map(x => x * v[0]!) as V3, axes[1]!, v[1]!), axes[2]!, v[2]!);
    const n = f.order.length, R = s.radiusM / 1e3, eye = back(f.eyeKm[row]!.map(x => -x)), look = axes[2]!.map(x => -x) as V3, o = 32 * row, pole = unit(back([f.balls[o + 20]!, f.balls[o + 21]!, f.balls[o + 22]!]));
    const fresh = pages !== this.pages; this.pages = pages;
    for (let k = 0; k < Math.min(SUN_VIEWS, f.sourceRow.length); k++) {
      const p = (row * n + f.sourceRow[k]!) * PAIR_FLOATS, now = laySheets(unit(back([f.pairs[p]!, f.pairs[p + 1]!, f.pairs[p + 2]!])), pole, eye, look, R);
      now.forEach((sheet, i) => {
        const layer = k * SUN_SHEETS + i;
        if (!cut && !fresh && !stale(this.drawn[layer], sheet)) return;
        // Far sheets wait their turn, the near ones come first; one that has never been drawn is not put off.
        if (!cut && this.drawn[layer] && this.late.length >= BUDGET) { this.pages = fresh ? -1 : this.pages; return; }
        this.drawn[layer] = sheet; this.late.push(layer);
      });
    }
    this.drawn.forEach((sheet, layer) => {
      if (!sheet || Math.floor(layer / SUN_SHEETS) >= f.sourceRow.length) return;
      out.set([...view(sheet.way), sheet.half, ...view(sheet.right), row, ...view(sheet.down), 0, ...view(sheet.at), 0], layer * SHEET_FLOATS);
      this.device.queue.writeBuffer(this.jobs[layer]!, 0, new Uint32Array([layer, Number(ground >= 0), Math.max(ground, 0), 0]));
    });
    this.device.queue.writeBuffer(this.sheets, 0, out);
  }

  /** `entries`: the trace's own buffers and textures by binding; `key` changes when any of them does. */
  encode(enc: GPUCommandEncoder, entries: () => GPUBindGroupEntry[], remade: boolean): void {
    if (remade) this.common = null;
    if (!this.late.length) return;
    if (!this.pipe) {
      const text = this.trace() + '\n' + (this.veil ? withVeil(sunviewMakeWgsl, this.veil) : sunviewMakeWgsl);
      this.pipe = this.device.createComputePipeline({ label: 'sun view', layout: 'auto', compute: { module: this.device.createShaderModule({ code: text, label: 'sun view' }), entryPoint: 'sun_view_make' } });
    }
    this.common ??= this.device.createBindGroup({ layout: this.pipe.getBindGroupLayout(0), entries: [...entries().filter(e => SUN_READS.includes(e.binding)), { binding: 19, resource: { buffer: this.sheets } }] });
    const pass = enc.beginComputePass({ label: 'sun view' }); pass.setPipeline(this.pipe); pass.setBindGroup(0, this.common);
    for (const layer of this.late) {
      this.groups[layer] ??= this.device.createBindGroup({ layout: this.pipe.getBindGroupLayout(1), entries: [{ binding: 1, resource: { buffer: this.jobs[layer]! } }, { binding: 2, resource: this.texture.createView({ dimension: '2d-array' }) }] });
      pass.setBindGroup(1, this.groups[layer]); pass.dispatchWorkgroups(SUN_CELLS / 8, SUN_CELLS / 8);
    }
    pass.end(); this.late = [];
  }
  destroy(): void { this.sheets.destroy(); this.texture.destroy(); for (const j of this.jobs) j.destroy(); }
}
/** Bindings of the trace that sun_view_make reads. */
export const SUN_READS = [3, 8, 9, 10, 11, 15];
