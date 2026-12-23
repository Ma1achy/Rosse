// Replays the production march kernels on captured scenes, in both precisions.
//   replay.ts <dump dir> <view tag> <out dir> [frames averaged, default 1] [y:rows,... default all]
// The dump is what cloud/transport-split's tools/transport-split/dump.js writes.
// Writes <tag>.<name>.f32, tau r g b per half-resolution texel; score.py reads them.
// OLD_SHADERS=<dir> adds the march of another tree. VARIANTS=ftz,... adds
// 16-bit builds changed as VARIANT below says. PLANES=1 also writes the two
// depth planes (.ka, .kb) and the moments (.mom) of the last frame; pack.py reads them.
import { readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { build, buffer, device, read, shader, type Precision } from './gpu';

const [dir, tag, outDir, frames = '1', only] = process.argv.slice(2) as [string, string, string, string?, string?];
const file = (n: string) => { const b = readFileSync(join(dir, n)); return new Uint8Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const meta = JSON.parse(readFileSync(join(dir, `${tag}.meta.json`), 'utf8')) as { tex: Record<string, { format: GPUTextureFormat; dims: [number, number, number][]; layers: boolean }> };
const BPP: Record<string, number> = { rgba32float: 16, rgba16float: 8, r16float: 2 };
function texture(name: string, bytes: Uint8Array) {
  const m = meta.tex[name]!, [w, h, d] = m.dims[0]!, bpp = BPP[m.format]!;
  const t = device.createTexture({ size: [w, h, d], dimension: m.layers ? '2d' : '3d', format: m.format, mipLevelCount: m.dims.length, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
  let at = 0;
  m.dims.forEach(([mw, mh, md], mipLevel) => {
    const n = mw * mh * md * bpp;
    device.queue.writeTexture({ texture: t, mipLevel }, bytes.slice(at, at + n), { bytesPerRow: mw * bpp, rowsPerImage: mh }, [mw, mh, md]);
    at += n;
  });
  return t;
}
const C = GPUShaderStage.COMPUTE;
const buf = (binding: number, type: GPUBufferBindingType): GPUBindGroupLayoutEntry => ({ binding, visibility: C, buffer: { type } });
const tex = (binding: number, sampleType: GPUTextureSampleType, viewDimension: GPUTextureViewDimension): GPUBindGroupLayoutEntry => ({ binding, visibility: C, texture: { sampleType, viewDimension } });
const smp = (binding: number): GPUBindGroupLayoutEntry => ({ binding, visibility: C, sampler: { type: 'filtering' } });
const out = (binding: number): GPUBindGroupLayoutEntry => ({ binding, visibility: C, storageTexture: { access: 'write-only', format: 'rgba32float', viewDimension: '2d' } });
// Only what the march kernels read, with the binding types of DustVolume and VtHost.
const layouts = [
  [buf(0, 'uniform'), buf(1, 'uniform'), smp(9), buf(6, 'read-only-storage'), buf(10, 'read-only-storage'), out(12), out(13), out(14), out(30),
    tex(20, 'float', '2d-array'), smp(21), buf(26, 'uniform'), buf(31, 'uniform'), tex(32, 'float', '3d'),
    tex(27, 'unfilterable-float', '2d'), tex(28, 'unfilterable-float', '2d'), tex(29, 'unfilterable-float', '2d')],
  [buf(0, 'read-only-storage'), buf(1, 'read-only-storage'), buf(2, 'read-only-storage'), buf(3, 'read-only-storage'), buf(6, 'uniform'),
    tex(8, 'float', '3d'), tex(13, 'float', '3d'), tex(14, 'float', '3d'), smp(15), tex(16, 'float', '3d'), buf(17, 'storage'), tex(22, 'float', '2d-array'), smp(23)],
  [buf(0, 'uniform'), buf(1, 'storage')],
].map(entries => device.createBindGroupLayout({ entries }));

const obs = file(`${tag}.0.obs`);
const [W, H] = [meta.tex.out!.dims[0]![0], meta.tex.out!.dims[0]![1]];
// Stripes start on a multiple of 8 rows, where ks_tail's blocks do.
const stripes = only ? only.split(',').map(x => x.split(':').map(Number) as [number, number]) : Array.from({ length: Math.ceil(H / 64) }, (_, i) => [64 * i, Math.min(64, H - 64 * i)] as [number, number]);
const rowsOut = stripes.reduce((n, [, h]) => n + h, 0);
const gx = Math.ceil(W / 16), gy = Math.max(...stripes.map(([, h]) => Math.ceil(h / 2))), stride = Math.ceil(gx * gy / 64) * 64;
const planes = [0, 1, 2, 3].map(() => device.createTexture({ size: [W, H], format: 'rgba32float', usage: GPUTextureUsage.STORAGE_BINDING | GPUTextureUsage.COPY_SRC }));
const none = device.createTexture({ size: [W, H], format: 'rgba32float', usage: GPUTextureUsage.TEXTURE_BINDING });
// The light bricks: named by the shared atlas read, never sampled by the march.
const dark = device.createTexture({ size: [1, 1, 1], dimension: '3d', format: 'rgba16float', usage: GPUTextureUsage.TEXTURE_BINDING });
const lin = (o: GPUSamplerDescriptor) => device.createSampler({ magFilter: 'linear', minFilter: 'linear', ...o });
const clamp = lin({ mipmapFilter: 'linear' });
const repeat = lin({ addressModeU: 'repeat', addressModeV: 'repeat', addressModeW: 'repeat' });
const bytes = (n: string) => file(`${tag}.${n}`);
const vtFrame = bytes('0.frame');
const acc = buffer(32, GPUBufferUsage.UNIFORM), work = buffer(64 + 778 * 4 * stride), band = buffer(16, GPUBufferUsage.UNIFORM);
const b = (binding: number, x: GPUBuffer) => ({ binding, resource: { buffer: x } });
const t = (binding: number, x: GPUTexture, dimension?: GPUTextureViewDimension) => ({ binding, resource: x.createView(dimension ? { dimension } : {}) });
const U = GPUBufferUsage.UNIFORM;
const groups = [
  [b(0, buffer(obs, U)), b(1, buffer(bytes('0.clips'), U)), { binding: 9, resource: lin({}) }, b(6, buffer(bytes('sed'))), b(10, buffer(bytes('peak'))),
    t(12, planes[0]!), t(13, planes[1]!), t(14, planes[2]!), t(30, planes[3]!), t(20, texture('star', bytes('star')), '2d-array'), { binding: 21, resource: clamp },
    b(26, acc), b(31, buffer(bytes('blue'), U)), t(32, texture('froxel', bytes('0.froxel'))), t(27, none), t(28, none), t(29, none)],
  [b(0, buffer(bytes('0.systems'))), b(1, buffer(bytes('nodes'))), b(2, buffer(bytes('prims'))), b(3, buffer(bytes('tables'))), b(6, buffer(vtFrame, U)),
    t(8, texture('c1', bytes('c1'))), t(13, dark), t(14, dark), { binding: 15, resource: repeat }, t(16, texture('lut', bytes('lut'))), b(17, buffer(16)),
    t(22, texture('gas', bytes('gas')), '2d-array'), { binding: 23, resource: lin({ mipmapFilter: 'linear', addressModeV: 'repeat' }) }],
  [b(0, band), b(1, work)],
].map((entries, i) => device.createBindGroup({ layout: layouts[i]!, entries }));
const halton = (i: number, base: number) => { let f = 1, r = 0; for (let n = i; n > 0; n = Math.floor(n / base)) { f /= base; r += f * (n % base); } return r; };
const cell = new Float32Array(bytes('0.acc').buffer)[6]!;

/** Text changes that answer "what if"; each must match, so a renamed line cannot pass unnoticed. */
const VARIANT: Record<string, [RegExp, string][]> = {
  // Subnormals flushed to zero, as WGSL allows, on every 16-bit exponential.
  ftz: [[/return exp2\((Half\(LOG2_E \* dust_tile[^;]*)\);/g, 'let e = exp2($1); return select(e, 0.0, e < 6.103515625e-5);'],
    [/fn vt_root\(x: f32\) -> Half \{ return ([^;]*); \}/g, 'fn vt_root(x: f32) -> Half { let e = $1; return select(e, 0.0, e < 6.103515625e-5); }']],
  // Not a picture: per ray, the largest (.ka) and smallest non-zero (.kb) density, step, optical depth and light of a step.
  ranges: [[/if \(kd > 0\.0 \|\| g\.stars_on\) \{/g, `{ let v = vec4f(kd, step_w, kd * step_w, l_hi(add)); rg_hi = max(rg_hi, v); rg_lo = min(rg_lo, select(vec4f(1e30), v, v > vec4f(0.0))); }
        if (kd > 0.0 || g.stars_on) {`], [/fn ks_ray_geom\(gid: vec2<u32>\) -> KsGeom \{/g, 'var<private> rg_hi: vec4f;\nvar<private> rg_lo: vec4f;\nfn ks_ray_geom(gid: vec2<u32>) -> KsGeom {\n  rg_hi = vec4f(0.0); rg_lo = vec4f(1e30);'],
    [/(kb = mix\(textureLoad\(prev_b, vec2<i32>\(gid\), 0\), kb, wk\);[\s\S]*?)textureStore\(out_a, vec2<i32>\(gid\), ka\);\s*textureStore\(out_b, vec2<i32>\(gid\), kb\);/g, '$1textureStore(out_a, vec2<i32>(gid), rg_hi); textureStore(out_b, vec2<i32>(gid), rg_lo);']],
  // Not shipped: the running transmittance as a 16-bit product, the running light in 16 bits, smooth starlight's exponentials in 16 bits.
  trans16: [[/m_trans = l_mul\(m_trans, step_t\);/g, 'm_trans = vec3f(vec3h(m_trans) * vec3h(step_t));']],
  light16: [[/m_emis \+= e;/g, 'm_emis = vec3f(vec3h(m_emis) + vec3h(e));']],
  tau16: [[/m_tau = next;/g, 'm_tau = f32(f16(m_tau) + f16(dtau));']],
  stars16: [[/let ea = exp2\((.*?)\);/g, 'let ea = f32(exp2(f16($1)));'], [/let ed = exp2\((.*?)\);/g, 'let ed = f32(exp2(f16($1)));'],
    [/exp2\((\(-1\.44269504089 \* \w+\.x\) \* exp2\([^)]*\) - \w+\.y \* \w+)\)/g, 'f32(exp2(f16(max($1, -1000.0))))']],
};
async function march(root: string | undefined, precision: Precision, variant?: string) {
  let code = build(shader('dust-volume-march.wgsl', root), precision);
  for (const [from, to] of variant ? VARIANT[variant]! : []) {
    const next = code.replace(from, to);
    if (next === code) throw Error(`${variant}: ${from} matches nothing`);
    code = next;
  }
  const module = device.createShaderModule({ code });
  const layout = device.createPipelineLayout({ bindGroupLayouts: layouts });
  const names = ['ks_classify', 'ks_tail', 'ks_light', 'ks_dense1', 'ks_denseN', 'ks_prim'];
  const pipes = await Promise.all(names.map(entryPoint => device.createComputePipelineAsync({ layout, compute: { module, entryPoint } })));
  const go = (list: [number, number, number][]) => {
    const e = device.createCommandEncoder(), p = e.beginComputePass();
    groups.forEach((g, i) => p.setBindGroup(i, g));
    for (const [k, x, y] of list) if (x > 0) { p.setPipeline(pipes[k]!); p.dispatchWorkgroups(x, y); }
    p.end(); device.queue.submit([e.finish()]);
  };
  const mean = new Float64Array(4 * W * rowsOut), tiles = [0, 0, 0, 0];
  const extra = process.env.PLANES ? ([[0, 'ka'], [1, 'kb'], [3, 'mom']] as const).map(([k, n]) => ({ k, n, a: new Float32Array(4 * W * rowsOut) })) : [];
  const row = Math.ceil(16 * W / 256) * 256;
  for (let j = 0; j < +frames; j++) {
    device.queue.writeBuffer(acc, 0, Float32Array.of(halton(j + 1, 5), halton(j + 1, 2), halton(j + 1, 3), 1, +frames > 1 ? .03 : .12, 1, cell, 0));
    let at = 0;
    for (const [y0, rows] of stripes) {
      const ty = Math.ceil(rows / 2);
      device.queue.writeBuffer(band, 0, Uint32Array.of(y0, rows, stride, W));
      go([[0, gx, ty], [1, Math.ceil(gx / 8), Math.ceil(ty / 16)]]);
      // KS_PREP_WGSL's compaction: one queue of tile ids per class.
      const cls = new Uint32Array(await read(work, 64 + 4 * gx * ty), 64), q: number[][] = [[], [], [], []];
      cls.forEach((c, i) => { if (c > 0) q[c - 1]!.push(i); });
      q.forEach((ids, k) => { tiles[k]! += ids.length; if (ids.length) device.queue.writeBuffer(work, 64 + 4 * stride * (k + 1), Uint32Array.from(ids)); });
      go(q.map((ids, k) => [2 + k, ids.length, 1]));
      const plane = async (k: number, into: (i: number, v: number) => void) => {
        const r = device.createBuffer({ size: row * rows, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
        const e = device.createCommandEncoder();
        e.copyTextureToBuffer({ texture: planes[k]!, origin: [0, y0] }, { buffer: r, bytesPerRow: row }, [W, rows]);
        device.queue.submit([e.finish()]);
        await r.mapAsync(GPUMapMode.READ);
        const a = new Float32Array(r.getMappedRange());
        for (let y = 0; y < rows; y++) for (let x = 0; x < 4 * W; x++) into(4 * W * (at + y) + x, a[y * row / 4 + x]!);
        r.destroy();
      };
      await plane(2, (i, v) => { mean[i]! += v / +frames; });
      for (const x of extra) await plane(x.k, (i, v) => { x.a[i] = v; });
      at += rows;
    }
  }
  for (const x of extra) writeFileSync(join(outDir, `${tag}.${variant ?? (root ? 'old' : precision)}.${x.n}`), x.a);
  console.log('  tiles light, dense1, denseN, prim:', ...tiles);
  return Float32Array.from(mean);
}
// Rows and frames differ between runs: never leave a stale build beside a new one.
for (const f of readdirSync(outDir)) if (f.startsWith(`${tag}.`) && /\.(f32|ka|kb|mom|size)$/.test(f)) rmSync(join(outDir, f));
const jobs: [string, string | undefined, Precision, string?][] = [['f32', undefined, 'f32'], ['f16', undefined, 'f16']];
if (process.env.OLD_SHADERS) jobs.unshift(['old', process.env.OLD_SHADERS, 'f32']);
for (const v of process.env.VARIANTS?.split(',') ?? []) jobs.push([v, undefined, 'f16', v]);
for (const [name, root, precision, variant] of jobs) {
  const t0 = performance.now();
  console.log(tag, name, `${W} x ${rowsOut}`);
  writeFileSync(join(outDir, `${tag}.${name}.f32`), await march(root, precision, variant));
  console.log(`  ${((performance.now() - t0) / 1000).toFixed(1)} s on the CPU driver (not a timing of any GPU)`);
}
writeFileSync(join(outDir, `${tag}.size`), `${W} ${rowsOut}`);
process.exit(0);
