/**
 * The observer on the GPU: one uniform block, one table of the engine's own spectra at shifted wavelengths, and the
 * variants of the engine's pipelines that read them. The renderer makes one of these the first time the observer is on
 * and swaps the pipelines into the frame; with it off nothing here exists.
 */
import { compileBandLut, resolveBandWavelengthsUm, channelGrainOptics } from '../spectra';
import { BAND_LUT_TOTAL_VEC4S, BAND_LUT_HEADER_VEC4S, BAND_LUT_N_STAR } from '../generated/config';
import { fieldTable } from '../deep-field';
import { dustIrTable } from '../volume/dust-ir';
import type { DustVolume } from '../dust-volume';
import type { ObsState } from '../types';
import type { CameraState } from '../../rosse-core/camera';
import { cullVariant, NODE, SCALE_WGSL, OB_BINDING, rasterVariant, sceneVariant, sceneTilesVariant, TABLE_WORDS, withSpin } from './variants';
import { G_NODES, G_STEP, G_UNITY, gNode, observerFrame, OB_ROWS, spins, type ObserverFrame, type ObserverState } from './state';

const LUT_BYTES = BAND_LUT_TOTAL_VEC4S * 16;

export interface NodeTables { lut: Float32Array<ArrayBuffer>; kExt: number[]; albedo: number[]; asym: number[]; far: number[] }

/**
 * The band tables seen at frequency ratio g: the spectrum is read at (observed wavelength) x g. Below 0.1 um the engine
 * has no light at all (its spectra start there, and the interstellar gas is opaque from 0.0912 um down), so a channel
 * fades out as it slides past; above 1000 um likewise.
 */
export function nodeTables(obs: ObsState, g: number, rest: { exact: Float32Array; grid: Float32Array; kExact: ArrayLike<number>; kGrid: ArrayLike<number> }): NodeTables {
  // The preset's own H-alpha layer is a filter 1% wide: any shift worth a node carries the line out of it.
  const slid = { ...obs, slide: g, ...(g === 1 ? {} : { halphaNarrowbandWeight: 0 }) };
  const { lut, kExt } = compileBandLut(slid), waves = resolveBandWavelengthsUm({ ...obs, presentMode: 2 }).map(w => w * g / (1 + obs.redshiftZ));
  const cover = waves.map(w => ramp(w, 0.093, 0.107) * (1 - ramp(w, 900, 1100)));
  // The table at rest integrates each filter at the spectra's native resolution, the slid ones on the common grid. Carry
  // the ratio of the two at rest along, so that a slowly growing speed starts from exactly the picture at rest.
  for (let i = BAND_LUT_HEADER_VEC4S; i < BAND_LUT_TOTAL_VEC4S; i++) for (let c = 0; c < 3; c++) {
    const at = 4 * i + c, line = i >= BAND_LUT_HEADER_VEC4S + BAND_LUT_N_STAR && i < BAND_LUT_HEADER_VEC4S + 2 * BAND_LUT_N_STAR;
    const fit = !line && rest.grid[at]! > 0 ? Math.min(Math.max(rest.exact[at]! / rest.grid[at]!, 0.5), 2) : 1;
    lut[at] = lut[at]! * fit * cover[c]!;
  }
  const optics = channelGrainOptics({ ...slid, surveyPreset: 'custom_lambda' }, waves.map(w => Math.max(w, 0.09)) as [number, number, number]);
  const field = fieldTable([], waves);
  return { lut, kExt: kExt.map((k, c) => k * rest.kExact[c]! / rest.kGrid[c]!), albedo: optics.map(o => o.albedo), asym: optics.map(o => o.g),
    far: [0, 1, 2].map(c => field[12 + c]! * cover[c]!) };
}
const ramp = (x: number, a: number, b: number) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };

export interface ObserverSources { cull: string; raster: string; sky: string; sceneTiles: string }
interface Entries { cull: GPUBindGroupEntry[]; scene: GPUBindGroupEntry[]; linear: GPUBindGroupEntry[]; raster: GPUBindGroupEntry[]; bounds: GPUBindGroupEntry; rows: GPUBuffer[] }

export class ObserverPasses {
  readonly block: GPUBuffer;
  readonly table: GPUBuffer;
  private readonly far: GPUBuffer;
  private readonly luts: GPUBuffer;
  /** Points and scene, without and with the traced ray of a spinning hole: made when first asked for. */
  private readonly rays = new Map<boolean, { cull: GPUComputePipeline; scene: GPUComputePipeline; linear?: GPURenderPipeline }>();
  private readonly rasters: { raster: GPUComputePipeline; spill: GPUComputePipeline };
  private spin = false;
  private readonly scalePipe: GPUComputePipeline;
  private readonly scaleBg: GPUBindGroup;
  private bgs?: { cull: GPUBindGroup; raster: GPUBindGroup[]; spill: GPUBindGroup; scene: GPUBindGroup; linear?: GPUBindGroup };
  private boundTo?: Entries;
  private key = '';
  private readonly have = new Set<number>();
  private readonly nodes = new Map<number, NodeTables>();
  frame!: ObserverFrame;

  constructor(private readonly device: GPUDevice, private readonly src: ObserverSources, spill: Record<string, number>) {
    const buf = (label: string, size: number, usage: number) => device.createBuffer({ label, size, usage: usage | GPUBufferUsage.COPY_DST });
    this.block = buf('observer', 16 * OB_ROWS, GPUBufferUsage.UNIFORM);
    this.far = buf('observer sky', 16 * 64, GPUBufferUsage.UNIFORM);
    this.table = buf('observer spectra', 4 * TABLE_WORDS, GPUBufferUsage.STORAGE);
    this.luts = buf('observer band tables', G_NODES * LUT_BYTES, GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC);
    const pipe = this.pipe;
    this.scalePipe = pipe('observer spectra now', SCALE_WGSL, 'scale');
    this.scaleBg = device.createBindGroup({ layout: this.scalePipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.table } }] });
    const raster = rasterVariant(src.raster);
    this.rasters = {
      raster: pipe('raster, observer', raster, 'main'),
      spill: pipe('raster spill, observer', raster, 'spill_tiles', spill),
    };
  }

  private pipe = (label: string, code: string, entryPoint: string, constants?: Record<string, number>) => this.device.createComputePipeline({
    label, layout: 'auto', compute: { module: this.device.createShaderModule({ label, code }), entryPoint, constants } });
  private ray() {
    let r = this.rays.get(this.spin);
    if (!r) this.rays.set(this.spin, r = {
      cull: this.pipe('points, observer', withSpin(cullVariant(this.src.cull), this.spin), 'main'),
      scene: this.pipe('scene, observer', withSpin(sceneTilesVariant(this.src.sceneTiles), this.spin), 'scene_tiles') });
    return r;
  }

  /** This frame's block. Returns the key of everything the march depends on. */
  update(o: ObserverState, obs: ObsState, camera: CameraState, key: string, exact: Float32Array, kExact: ArrayLike<number>): string {
    if (key !== this.key) { this.key = key; this.have.clear(); this.nodes.clear(); this.rest = undefined; }
    if (this.spin !== spins(o)) { this.spin = spins(o); this.bgs = undefined; }
    const f = this.frame = observerFrame(o, camera, k => (this.nodes.get(k)?.kExt ?? kExact));
    const far = new Float32Array(256);
    for (const k of this.wanted()) this.node(k, obs, exact, kExact);
    for (let k = 0; k < 64; k++) {
      const n = this.nodes.get(Math.min(k, G_NODES - 1));
      f.f32.set(n?.kExt ?? Array.from(kExact).slice(0, 3), 4 * (16 + k));
      if (n) far.set(n.far, 4 * k);
    }
    this.device.queue.writeBuffer(this.block, 0, f.f32);
    this.device.queue.writeBuffer(this.far, 0, far);
    return `${hash(f.f32)}|${key}|${[...this.have].length}`;
  }
  private rest?: { exact: Float32Array; grid: Float32Array; kExact: ArrayLike<number>; kGrid: ArrayLike<number> };

  /** The nodes the frame reads: those bracketing the slides on the sky, and always the one at rest. */
  private wanted(): number[] {
    const at = (g: number) => Math.min(Math.max(Math.log2(Math.max(g, 1e-6)) / G_STEP + G_UNITY, 0), G_NODES - 1), out = new Set([0, G_UNITY]);
    if (this.frame.gMin !== 1 || this.frame.gMax !== 1)
      for (let k = Math.floor(at(this.frame.gMin)); k <= Math.min(Math.ceil(at(this.frame.gMax)) + 1, G_NODES - 1); k++) out.add(k);
    return [...out];
  }

  private node(k: number, obs: ObsState, exact: Float32Array, kExact: ArrayLike<number>) {
    if (this.nodes.has(k)) return;
    if (!this.rest) { const at = compileBandLut({ ...obs, slide: 1 }); this.rest = { exact, grid: at.lut.slice(), kExact, kGrid: at.kExt }; }
    const n = nodeTables(obs, gNode(k), this.rest);
    if (k === G_UNITY) { n.lut = exact.slice() as Float32Array<ArrayBuffer>; n.kExt = Array.from(kExact).slice(0, 3); }
    this.nodes.set(k, n);
    const Q = this.device.queue, base = 4 * k * NODE.words;
    Q.writeBuffer(this.luts, k * LUT_BYTES, n.lut);
    Q.writeBuffer(this.table, base + 4 * NODE.optics, Float32Array.of(...n.albedo, 0, ...n.asym, 0));
    Q.writeBuffer(this.table, base + 4 * NODE.ir, dustIrTable(n.lut) as Float32Array<ArrayBuffer>);
  }

  /** Sum the catalogue at every node not yet tabled, with the engine's own cull and deposit passes. Once per scene and speed range. */
  bake(enc: GPUCommandEncoder, dv: DustVolume, lut: GPUBuffer, cull: (enc: GPUCommandEncoder) => void) {
    const todo = this.wanted().filter(k => !this.have.has(k)), rows = dv.vt?.lightRows;
    if (!todo.length || !dv.lit) return;
    for (const k of todo) {
      enc.copyBufferToBuffer(this.luts, k * LUT_BYTES, lut, 0, LUT_BYTES);
      cull(enc);
      dv.encodeSpectra(enc);
      const base = 4 * k * NODE.words;
      enc.copyBufferToBuffer(dv.starPeak!, 0, this.table, base, 512);
      if (rows) for (let s = 0; s < rows.systems; s++) for (let g = 0; g < 8; g++)
        enc.copyBufferToBuffer(rows.buffer, 16 * (rows.first + 16 * s + 2 * g + 1), this.table, base + 4 * NODE.lum + 16 * (8 * s + g), 16);
      this.have.add(k);
    }
    enc.copyBufferToBuffer(this.luts, G_UNITY * LUT_BYTES, lut, 0, LUT_BYTES);
  }
  /** Scale the tabled spectra to the diffuse light as it is now (after the frame's own deposit left it in the table). */
  readonly scale = (enc: GPUCommandEncoder): void => {
    const p = enc.beginComputePass({ label: 'observer spectra now' });
    p.setPipeline(this.scalePipe);
    p.setBindGroup(0, this.scaleBg);
    p.dispatchWorkgroups(Math.ceil(10 * G_NODES / 8), 4);
    p.end();
  };
  get ready() { return this.wanted().every(k => this.have.has(k)); }

  bind(e: Entries) {
    if (this.boundTo === e && this.bgs) return this.bgs;
    this.boundTo = e;
    const D = this.device, P = this.pipelines, block = { binding: OB_BINDING, resource: { buffer: this.block } };
    const far = { binding: OB_BINDING + 1, resource: { buffer: this.far } };
    const bg = (pipe: GPUComputePipeline | GPURenderPipeline, entries: GPUBindGroupEntry[]) => D.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries });
    return this.bgs = {
      cull: bg(P.cull, [...e.cull.filter(x => x.binding !== 3), { binding: 3, resource: { buffer: this.luts } }, block]),
      raster: e.rows.map(buffer => bg(P.raster, [...e.raster, { binding: 12, resource: { buffer } }])),
      spill: bg(P.spill, [...e.raster, e.bounds]),
      scene: bg(P.scene, [...e.scene, block, far]),
    };
  }
  get pipelines() { return { ...this.rasters, ...this.ray() }; }

  /** The linear readback's (and the film's) scene pass. */
  linearPass(e: Entries) {
    const ray = this.ray();
    if (!ray.linear) {
      const module = this.device.createShaderModule({ label: 'scene, observer, linear', code: withSpin(sceneVariant(this.src.sky), this.spin) });
      ray.linear = this.device.createRenderPipeline({ layout: 'auto', vertex: { module, entryPoint: 'vs_main' },
        fragment: { module, entryPoint: 'fs_main', targets: [{ format: 'rgba32float' }] } });
    }
    const block = { binding: OB_BINDING, resource: { buffer: this.block } }, far = { binding: OB_BINDING + 1, resource: { buffer: this.far } };
    return { pipe: ray.linear, bg: this.bgs!.linear ??= this.device.createBindGroup({ layout: ray.linear.getBindGroupLayout(0), entries: [...e.linear, block, far] }) };
  }

  destroy() { for (const b of [this.block, this.far, this.table, this.luts]) b.destroy(); }
}
export type ObserverEntries = Entries;

function hash(a: Float32Array): number {
  let h = 2166136261;
  for (const w of new Uint32Array(a.buffer, a.byteOffset, a.length)) h = Math.imul(h ^ w, 16777619);
  return h >>> 0;
}
