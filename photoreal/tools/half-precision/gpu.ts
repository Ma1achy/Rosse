// WGSL on a CPU Vulkan driver, through Dawn's Node binding: the shader's own
// text, compiled by Chrome's compiler, with real 16-bit arithmetic. The
// package `webgpu` is not a dependency of the app: see README.md.
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { halfPrecision } from '../../src/photometric/half-precision';
import { resolveWgslModule } from '../../src/photometric/gpu/wgsl-modules';

const from = process.env.WEBGPU_NODE ?? process.cwd();
const dawn = await import(pathToFileURL(createRequire(join(from, 'x.js')).resolve('webgpu')).href) as
  { create: (flags: string[]) => GPU; globals: object };
Object.assign(globalThis, dawn.globals);
// Dawn's instance dies with this object, so keep it for the whole run.
const gpu = dawn.create(['backend=vulkan']);
(globalThis as { dawnInstance?: GPU }).dawnInstance = gpu;
const adapter = await gpu.requestAdapter();
if (!adapter?.features.has('shader-f16')) throw Error('No Vulkan driver with shader-f16 (Mesa lavapipe has it)');
export const device = await adapter.requestDevice({ requiredFeatures: ['shader-f16', 'float32-filterable'] as GPUFeatureName[],
  requiredLimits: { maxStorageBufferBindingSize: adapter.limits.maxStorageBufferBindingSize, maxBufferSize: adapter.limits.maxBufferSize } });
device.addEventListener('uncapturederror', e => { console.error(e.error.message); process.exit(1); });
console.log('adapter', adapter.info.description, adapter.info.device);

/** A shader file with its imports, as the validator resolves them. */
export function shader(entry: string, root = 'src/shaders/photometric'): string {
  const read = new Proxy({} as Record<string, string>, { get: (_, f: string) => readFileSync(join(root, f), 'utf8') });
  return resolveWgslModule(entry, read);
}
export type Precision = 'f32' | 'f16';
export const build = (code: string, p: Precision) => p === 'f16' ? halfPrecision(code) : code;

export async function pipeline(code: string, entryPoint: string, layout: GPUPipelineLayout | 'auto' = 'auto') {
  const module = device.createShaderModule({ code });
  const errors = (await module.getCompilationInfo()).messages.filter(m => m.type === 'error');
  if (errors.length) throw Error(errors.map(m => `${m.lineNum}: ${m.message}`).join('\n'));
  return device.createComputePipelineAsync({ layout, compute: { module, entryPoint } });
}
export function buffer(data: ArrayBufferView | number, usage = GPUBufferUsage.STORAGE) {
  const b = device.createBuffer({ size: typeof data === 'number' ? data : Math.max(16, data.byteLength), usage: usage | GPUBufferUsage.COPY_DST | GPUBufferUsage.COPY_SRC });
  if (typeof data !== 'number') device.queue.writeBuffer(b, 0, data as Uint8Array<ArrayBuffer>);
  return b;
}
export async function read(b: GPUBuffer, size = b.size) {
  const r = device.createBuffer({ size, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
  const e = device.createCommandEncoder();
  e.copyBufferToBuffer(b, 0, r, 0, size);
  device.queue.submit([e.finish()]);
  await r.mapAsync(GPUMapMode.READ);
  const out = r.getMappedRange().slice(0);
  r.destroy();
  return out;
}
export function lutTexture(lut: Uint8Array, n: number, nz: number) {
  const t = device.createTexture({ size: [n, n, nz], dimension: '3d', format: 'r16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  device.queue.writeTexture({ texture: t }, lut as Uint8Array<ArrayBuffer>, { bytesPerRow: 2 * n, rowsPerImage: n }, [n, n, nz]);
  return t;
}
export function lcg(seed: number) {
  let s = seed >>> 0;
  return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 2 ** 32);
}
export function stats(d: ArrayLike<number>) {
  let s = 0, s2 = 0, m = 0; const n = d.length, a = new Float64Array(n);
  for (let i = 0; i < n; i++) { const v = d[i]!; s += v; s2 += v * v; a[i] = Math.abs(v); m = Math.max(m, a[i]!); }
  a.sort();
  const q = (f: number) => a[Math.min(n - 1, Math.floor(f * n))]!, e = (x: number) => x.toExponential(2);
  return `mean ${e(s / n)} (+-${e(Math.sqrt(s2) / n)}) rms ${e(Math.sqrt(s2 / n))} p50 ${e(q(.5))} p99 ${e(q(.99))} p99.9 ${e(q(.999))} max ${e(m)}`;
}
