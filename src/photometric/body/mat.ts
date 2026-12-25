/**
 * The dark growth over a star with life on it, in the body trace. Law and looks: star-life/mat.ts, body/mat.wgsl. Its map is made on the card once for a pattern, a slice a frame, and lies among the shared tables; the cut that gives the
 * record's cover comes from the processor (`cut`, a job). Until both are there the star is dimmed evenly by its cover, so its light is right from the first picture on.
 */
import { Table } from '../../engine/table';
import type { Jobs } from '../../engine/jobs';
import { cutFor, MAT, type MatForm } from '../../star-life/mat';
import { MAT_CUT } from '../../star-life/life';
import { CELL } from '../../star-life/old/cell';
import fieldWgsl from '../../shaders/photometric/body/mat-field.wgsl?raw';
import bakeWgsl from '../../shaders/photometric/body/mat-bake.wgsl?raw';
import matWgsl from '../../shaders/photometric/body/mat.wgsl?raw';
import noiseWgsl from '../../shaders/photometric/body/star-noise.wgsl?raw';
import { computePipeline } from '../gpu/pipelines';
import { retire } from '../gpu/retired';
import { BallRows, type Bands, type BodyFrame } from './frame';
import type { PartLayer, TracePart } from './parts';
import { radiance } from './planck';
import type { BodyScene, Sphere } from './scene';
import { SOURCE, sunLaws } from './sun-rows';
import { sunLike, sunNow, sunStar } from './sun';
import { LAYER_TEXELS, layers, type TableRoom } from './tables';
import { COLUMNS, ROWS } from './land/heat';

/** Places a side of each face; the layers all six take among the tables, after one of rows. */
export const SIDE = 512, MAT_LAYERS = Math.ceil(6 * SIDE * SIDE / 4 / LAYER_TEXELS);
/** Texels made in one pass, and passes a frame: 16,000 places of some 1000 noises each. */
const SLICE = 4096, SLICES = 2, ROW = 80, COPIED = 25;
export const MatRows = new Table('MAT', { head: ['ball', 'cut', 'soft', 'cover'], heat: ['r', 'g', 'b', 'side'] } as const);
export const WorkRows = new Table('MATWORK', { m: ['x', 'y', 'z', 'rss'], star: ['super', 'hours', 'seed', 'poles'], form: ['days', 'rot', 'own', 'foot'], work: ['first:u32', 'side:u32', 'later', 'pad'] } as const);
export const matBakeCode = `${noiseWgsl}\n${fieldWgsl}\n${bakeWgsl}`;
export const matPart: TracePart = { id: 'mat', module: matWgsl, tables: 1 + MAT_LAYERS, at: { surface: `if (b.star > 0.5 && mat_here(b)) {
  let away_r = b.dist / b.radius; let off = cross(b.dir, m) * (cos_t * away_r) - b.dir * (sin_t * sin_t * away_r); let t = mat_through(off, d, sin_t * away_r < 1.0 && cos_t > 0.0);
  light += through * (1.0 - t) * table_texel(mat_first(), 1u).rgb; through *= t;
}` } };

export class MatLayer implements PartLayer {
  readonly part = matPart; /** Given by the pass before each picture. */ jobs: (() => Jobs) | null = null;
  private pipe?: GPUComputePipeline; private asked = false; private map?: GPUBuffer; private poles?: GPUBuffer; private work?: GPUBuffer[];
  /** Texels made of the pattern `key`; past the last, the map lies among the tables. */ private done = 0; private key = ''; private laid = false; private copied = 0; private room?: TableRoom;
  private readonly samples = new Map<string, Float32Array>(); private cut: { key: string; cut: number } = { key: '', cut: 0 }; private stop?: () => void; private hopeless = false;
  constructor(private readonly device: GPUDevice, private readonly ready: () => void) {}
  static star(scene: BodyScene): Sphere | undefined { return scene.life?.form && scene.life.cover > 0 ? scene.spheres.find(s => s.id === scene.life!.star && sunLike(s)) : undefined; }
  static wanted(scene: BodyScene): boolean { return !!MatLayer.star(scene); }
  wanted(scene: BodyScene): boolean { return MatLayer.wanted(scene); }
  entries(): GPUBindGroupEntry[] { return []; }
  get waits(): boolean { return !this.hopeless && (!this.laid || !this.samples.has(this.sampleKey)); }
  private sampleKey = '';
  write(f: BodyFrame, bands: Bands, scene: BodyScene, _from: unknown, _air: unknown, room?: TableRoom): void {
    const s = MatLayer.star(scene); if (!room || !s) return;
    const life = scene.life!, form = life.form!, now = sunNow(s, scene.time), laws = sunLaws(sunStar(s)), hours = life.hours, pattern: MatForm = { seed: form.seed, days: form.days, rot: form.rot };
    const star = { field: life.field === 'kept' ? 'kept' as const : { m: now.m, rss: SOURCE, poles: now.poles }, seed: (s.star!.seed >>> 0) % 4096, super: laws.super, hours }, key = JSON.stringify([star, pattern]); this.room = room;
    if (key !== this.key) { this.key = key; this.done = 0; this.laid = false; this.copied = 0; this.start(now.poles, now.m, star, pattern); }
    if (room.fresh) { this.laid = false; this.copied = 0; }
    const cut = this.cutOf(star, pattern, life.cover, form.soft), row = f.order.indexOf(s), own = (c: 0 | 1 | 2) => bands.channels[c]!.reduce((a, [um, w]) => a + w * radiance(CELL.T, um, bands.z), 0);
    const head = MatRows.write({ head: { ball: row, cut: cut ?? 0, soft: form.soft, cover: life.cover }, heat: { r: own(0), g: own(1), b: own(2), side: this.laid && cut !== null ? SIDE : 0 } });
    if (room.fresh) room.put(0, layers(head, 1)); else room.few(0, head);
    // Too small for a disc the star is a point, which no part draws.
    if (s.radiusM / 1e3 / Math.hypot(...f.eyeKm[row]!) * f.focal < POINT_PX) { const o = row * BallRows.rows * 4 + BallRows.float('glow'); for (let c = 0; c < 3; c++) f.balls[o + c]! *= 1 - life.cover; }
  }
  /** The mean over the star is the record's cover: worked out from 40,000 places in a worker, once for a pattern. */
  private cutOf(star: object, form: MatForm, cover: number, soft: number): number | null {
    const jobs = this.jobs?.(); if (!jobs) return null; this.stop ??= jobs.onDone(this.ready);
    const keys = [0, 1, 2, 3].map(part => jobs.ask(MAT_CUT, 'cut', { star, form, part }, 60)); this.sampleKey = keys.join();
    for (const d of jobs.take<{ v: Float32Array }>(MAT_CUT, 1e7)) this.samples.set(d.key, d.made.v);
    jobs.begin(MAT_CUT); this.hopeless = keys.some(k => jobs.hopeless(k)); if (keys.some(k => !this.samples.has(k))) return null;
    if (!this.samples.has(this.sampleKey)) { const parts = keys.map(k => this.samples.get(k)!), all = new Float32Array(parts.reduce((a, p) => a + p.length, 0)); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; } this.samples.set(this.sampleKey, all); }
    const key = `${this.sampleKey} ${cover} ${soft}`; if (this.cut.key !== key) this.cut = { key, cut: cutFor(this.samples.get(this.sampleKey)!, cover, soft) };
    return this.cut.cut;
  }
  private start(poles: readonly { at: readonly number[]; q: number }[], m: readonly number[], star: { seed: number; super: number; hours: number }, form: MatForm): void {
    const d = this.device; this.release();
    if (!this.asked) { this.asked = true; computePipeline(d, 'mat bake', { label: 'mat bake', layout: 'auto', compute: { module: d.createShaderModule({ label: 'mat bake', code: matBakeCode }), entryPoint: 'bake' } }).then(p => { this.pipe = p; this.ready(); }, (e: unknown) => { this.hopeless = true; console.error('The growth over the star cannot be drawn', e); }); }
    this.map = d.createBuffer({ label: 'mat map', size: 16 * ROW * ROWS * MAT_LAYERS, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC });
    this.poles = d.createBuffer({ label: 'mat poles', size: Math.max(16, 16 * poles.length), usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST }); d.queue.writeBuffer(this.poles, 0, Float32Array.from(poles.flatMap(p => [...p.at, p.q])));
    // One small block a slice, so that several can go in one submit.
    this.work = Array.from({ length: Math.ceil(6 * SIDE * SIDE / 4 / SLICE) }, (_, i) => { const b = d.createBuffer({ label: 'mat slice', size: 16 * WorkRows.rows, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
      d.queue.writeBuffer(b, 0, WorkRows.write({ m: { x: m[0]!, y: m[1]!, z: m[2]!, rss: SOURCE }, star: { super: star.super, hours: star.hours, seed: star.seed, poles: poles.length }, form: { days: form.days, rot: form.rot, own: form.seed, foot: MAP_FOOT }, work: { first: i * SLICE, side: SIDE, later: MAT.later, pad: 0 } })); return b; });
  }
  encode(enc: GPUCommandEncoder, between?: () => void): void {
    if (this.laid || !this.pipe || !this.map || !this.work || !this.room) return;
    for (let k = 0; k < SLICES && this.done < this.work.length; k++, this.done++) {
      const p = enc.beginComputePass({ label: 'mat bake' }); p.setPipeline(this.pipe); p.setBindGroup(0, this.device.createBindGroup({ layout: this.pipe.getBindGroupLayout(0), entries: [this.work[this.done]!, this.poles!, this.map].map((buffer, binding) => ({ binding, resource: { buffer } })) }));
      p.dispatchWorkgroups(SLICE / 16); p.end(); between?.();
    }
    // Into the tables a sixth at a time: 1.2 MB a frame.
    if (this.done >= this.work.length) { const n = Math.min(COPIED, MAT_LAYERS - this.copied); this.room.copy(enc, this.map, this.copied, 1 + this.copied, n); this.copied += n; this.laid = this.copied >= MAT_LAYERS; }
    this.ready();
  }
  private release(): void { retire(this.device, this.map, this.poles, ...this.work ?? []); this.map = this.poles = this.work = undefined; }
  destroy(): void { this.stop?.(); this.release(); }
}
/** trace.wgsl. */
const POINT_PX = 0.5;
/** What one place of the map covers, radii: fine enough for all the field has. */
const MAP_FOOT = .001;
if (COLUMNS > ROW) throw new Error('The rows of the tables have grown past the map of the growth');
