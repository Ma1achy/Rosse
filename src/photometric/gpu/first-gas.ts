/**
 * Gas lit from inside, over the finished picture: the first star, the first stars and the first explosion, a first galaxy in the bubble it has cleared, a quasar's halo (early/first-gas-view.ts,
 * first-gas.wgsl). Made in strips, a few a frame, then kept while the view stays. Holds while it is on: the gas 32 MB at most, the light's reach 0.1 MB, the picture at half size 8 bytes a point (11 MB at
 * 3024 x 1890), and the galaxies behind it 16 bytes a point until the picture is made.
 */
import { WEB } from '../../early/ask';
import { HALO, LIT, VIEW_FLOATS, behindOf, marchRow, stamped, starsOf, type Lit, type LitName } from '../../early/first-gas-view';
import type { Jobs } from '../../engine/jobs';
import wgsl from '../../shaders/photometric/first-gas.wgsl?raw';
import { retire } from './retired';

const STRIP = 16, STRIPS = 4, PACE = 768, MARCHES = 3, POINTS = 16;
export class FirstGas {
  private readonly module: GPUShaderModule; private readonly pipe: GPUComputePipeline; private readonly tones = new Map<GPUTextureFormat, GPURenderPipeline>();
  private readonly uniform: GPUBuffer; private readonly tone: GPUBuffer; private gas?: GPUBuffer; private front?: GPUBuffer; private picture?: GPUTexture; private behind?: GPUTexture; private row = 0; private name?: LitName;
  pending = false;
  constructor(private readonly device: GPUDevice) {
    this.module = device.createShaderModule({ label: 'first gas', code: wgsl });
    this.pipe = device.createComputePipeline({ label: 'first gas', layout: 'auto', compute: { module: this.module, entryPoint: 'cs_gas' } });
    this.uniform = device.createBuffer({ label: 'first gas: view', size: PACE * STRIPS, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }); this.tone = device.createBuffer({ label: 'first gas: tone', size: 32 + 32 * POINTS, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  }
  get held(): number { return (this.gas?.size ?? 0) + (this.front?.size ?? 0) + (this.picture ? 8 * this.picture.width * this.picture.height : 0) + (this.behind ? 16 * this.behind.width * this.behind.height : 0); }
  private drop(): void { retire(this.device, this.gas, this.front, this.picture, this.behind); this.gas = this.front = undefined; this.picture = this.behind = undefined; this.row = 0; }
  destroy(): void { this.drop(); retire(this.device, this.uniform, this.tone); }
  update(jobs: Jobs, seed: number, name: LitName, width: number, height: number, whole: boolean): void {
    if (name !== this.name) { this.drop(); this.name = name; }
    if (!this.gas) {
      const key = jobs.ask(WEB, 'lit', { seed, name }, 100); jobs.begin(WEB);
      for (const d of jobs.take<{ gas: Float32Array<ArrayBuffer>; front: Float32Array<ArrayBuffer> }>(WEB, Infinity)) if (d.key === key) {
        const put = (label: string, v: Float32Array<ArrayBuffer>) => { const b = this.device.createBuffer({ label: `first gas: ${label}`, size: v.byteLength, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST }); this.device.queue.writeBuffer(b, 0, v); return b; };
        this.gas = put('block', d.made.gas); this.front = put('front', d.made.front); this.row = 0;
      }
      this.pending = !jobs.hopeless(key);
      if (!this.gas) return;
    }
    const w = Math.ceil(width / 2), h = Math.ceil(height / 2), l: Lit = LIT[name];
    if (this.picture?.width !== w || this.picture.height !== h) { retire(this.device, this.picture, this.behind); this.behind = undefined; this.row = 0; this.picture = this.device.createTexture({ label: 'first gas: picture', size: [w, h], format: 'rgba16float', usage: GPUTextureUsage.STORAGE_BINDING | GPUTextureUsage.TEXTURE_BINDING }); }
    if (this.row < h && !this.behind) {
      const far = stamped(behindOf(name), w, h), size = far ? [w, h] : [1, 1]; this.behind = this.device.createTexture({ label: 'first gas: behind', size, format: 'rgba32float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
      this.device.queue.writeTexture({ texture: this.behind }, far ?? new Float32Array(4), { bytesPerRow: 16 * size[0]! }, size);
    }
    const to = this.picture.createView();
    while (this.row < h) {
      for (let i = 0; i < STRIPS && this.row < h; i++, this.row += STRIP) {
        const f = Float32Array.from(Array.from({ length: MARCHES }, (_, k) => marchRow(l, l.marches[k], w, h, this.row)).flat());
        this.device.queue.writeBuffer(this.uniform, i * PACE, f);
        const e = this.device.createCommandEncoder({ label: 'first gas' }), p = e.beginComputePass({ label: 'first gas' }); p.setPipeline(this.pipe);
        p.setBindGroup(0, this.device.createBindGroup({ layout: this.pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.uniform, offset: i * PACE, size: 4 * MARCHES * VIEW_FLOATS } }, { binding: 1, resource: { buffer: this.gas } }, { binding: 2, resource: { buffer: this.front! } }, { binding: 3, resource: to }, { binding: 4, resource: this.behind!.createView() }] }));
        p.dispatchWorkgroups(Math.ceil(w / 8), STRIP / 8); p.end(); this.device.queue.submit([e.finish()]);
      }
      if (!whole) break;
    }
    this.pending = this.row < h;
    if (!this.pending && this.behind) { retire(this.device, this.behind); this.behind = undefined; }
  }
  encode(enc: GPUCommandEncoder, target: GPUTextureView, format: GPUTextureFormat, width: number, height: number): void {
    if (!this.picture || !this.name || this.pending) return;
    let pipe = this.tones.get(format);
    if (!pipe) this.tones.set(format, pipe = this.device.createRenderPipeline({ label: 'first gas tone', layout: 'auto', vertex: { module: this.module, entryPoint: 'vs_full' }, fragment: { module: this.module, entryPoint: 'fs_gas', targets: [{ format }] } }));
    // The exposure of the old picture. The view never changes, so neither does it.
    const l: Lit = LIT[this.name], stars = starsOf(this.name).slice(0, POINTS), t = new Float32Array(8 + 8 * POINTS); t.set([width, height, l.exposure, l.depth, l.halo, HALO, stars.length, 1600]); stars.forEach(([x, y, r, g, b], i) => t.set([x!, y!, 0, 0, r!, g!, b!, 0], 8 + 8 * i));
    this.device.queue.writeBuffer(this.tone, 0, t);
    const p = enc.beginRenderPass({ label: 'first gas tone', colorAttachments: [{ view: target, loadOp: 'load', storeOp: 'store' }] }); p.setPipeline(pipe);
    p.setBindGroup(1, this.device.createBindGroup({ layout: pipe.getBindGroupLayout(1), entries: [{ binding: 0, resource: this.picture.createView() }, { binding: 1, resource: { buffer: this.tone } }] })); p.draw(3); p.end();
  }
}
