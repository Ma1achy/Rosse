// The engine's own shader of a studied nebula beside the old program's picture, light by light:
//   node tools/study/lab.mjs NAME OLD.f32 OUT.f32 [steps, 260]
// OLD: the old picture's floats, W x W x channels. Draws the same view with parallel rays in software WebGPU and prints, for each light, the
// ratio of the totals, the mean difference and the mean difference after a blur of 2 pixels, all over the old one's total.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import http from 'node:http';
import { chromium } from '@playwright/test';
import { createServer } from 'vite';
import { softBrowser } from '../soft-browser.mjs';
const [, , name, oldFile, out, steps = '0'] = process.argv, root = path.resolve(import.meta.dirname, '../..');
const server = await createServer({ root, configFile: false, envFile: false, logLevel: 'error', cacheDir: path.join(os.tmpdir(), `vite-study-${process.pid}`), server: { middlewareMode: true, hmr: false, watch: null }, optimizeDeps: { noDiscovery: true, include: [] }, appType: 'custom' });
const { labJob } = await server.ssrLoadModule('/tools/study/job.ts');
const old = new Float32Array(fs.readFileSync(oldFile).buffer.slice(0)), job = await labJob(name, old.length, +steps);
await server.close();
const site = http.createServer((q, s) => { s.setHeader('content-type', 'text/html'); s.end('<html></html>'); });
await new Promise(r => site.listen(0, '127.0.0.1', r));
const browser = await softBrowser(chromium), page = await browser.newPage(); page.setDefaultTimeout(600000);
page.on('console', m => console.log(m.text())); await page.goto(`http://127.0.0.1:${site.address().port}/`);
const t0 = Date.now(), text = await page.evaluate(async job => {
  const ad = await navigator.gpu.requestAdapter(), d = await ad.requestDevice({ requiredLimits: { maxBufferSize: ad.limits.maxBufferSize, maxStorageBufferBindingSize: ad.limits.maxStorageBufferBindingSize } });
  d.addEventListener('uncapturederror', e => console.log('GPU', e.error.message.slice(0, 700)));
  const bytes = b => Uint8Array.from(atob(b), c => c.charCodeAt(0)), U = GPUBufferUsage, C = GPUShaderStage.COMPUTE, T = GPUTextureUsage;
  const tex = (t, format) => { const x = d.createTexture({ size: t.size, dimension: '3d', format, usage: T.TEXTURE_BINDING | T.COPY_DST }); if (t.data) d.queue.writeTexture({ texture: x }, bytes(t.data), { bytesPerRow: t.size[0] * t.texel, rowsPerImage: t.size[1] }, t.size); return x; };
  const u = d.createBuffer({ size: job.uniform.size, usage: U.UNIFORM | U.COPY_DST }); d.queue.writeBuffer(u, 0, bytes(job.uniform.data));
  const field = tex(job.field, 'rgba16float'), list = tex(job.list, 'rgba32uint'), n = job.W * job.W * job.K, o = d.createBuffer({ size: 4 * n, usage: U.STORAGE | U.COPY_SRC }), v = d.createBuffer({ size: 64, usage: U.UNIFORM | U.COPY_DST });
  const layout0 = d.createBindGroupLayout({ entries: [{ binding: 0, visibility: C, buffer: { type: 'storage' } }, { binding: 1, visibility: C, buffer: { type: 'uniform' } }] });
  const layout1 = d.createBindGroupLayout({ entries: [{ binding: 27, visibility: C, buffer: { type: 'uniform' } }, { binding: 28, visibility: C, texture: { viewDimension: '3d' } }, { binding: 29, visibility: C, texture: { viewDimension: '3d', sampleType: 'uint' } }, { binding: 30, visibility: C, sampler: {} }] });
  const m = d.createShaderModule({ code: job.code }); for (const x of (await m.getCompilationInfo()).messages) if (x.type === 'error') console.log('WGSL', x.lineNum, x.message, job.code.split('\n')[x.lineNum - 1]);
  const pipe = await d.createComputePipelineAsync({ layout: d.createPipelineLayout({ bindGroupLayouts: [layout0, layout1] }), compute: { module: m, entryPoint: 'shoot' } });
  const g0 = d.createBindGroup({ layout: layout0, entries: [{ binding: 0, resource: { buffer: o } }, { binding: 1, resource: { buffer: v } }] });
  const g1 = d.createBindGroup({ layout: layout1, entries: [{ binding: 27, resource: { buffer: u } }, { binding: 28, resource: field.createView() }, { binding: 29, resource: list.createView() }, { binding: 30, resource: d.createSampler({ magFilter: 'linear', minFilter: 'linear' }) }] });
  for (let y = 0; y < job.W; y += 32) { const a = new Float32Array(16); a.set(job.view); a[3] = y; d.queue.writeBuffer(v, 0, a); const e = d.createCommandEncoder(), p = e.beginComputePass(); p.setPipeline(pipe); p.setBindGroup(0, g0); p.setBindGroup(1, g1); p.dispatchWorkgroups(Math.ceil(job.W / 8), 4); p.end(); d.queue.submit([e.finish()]); await d.queue.onSubmittedWorkDone(); }
  const r = d.createBuffer({ size: 4 * n, usage: U.MAP_READ | U.COPY_DST }), e = d.createCommandEncoder(); e.copyBufferToBuffer(o, 0, r, 0, 4 * n); d.queue.submit([e.finish()]); await r.mapAsync(GPUMapMode.READ);
  const b = new Uint8Array(r.getMappedRange()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s);
}, job);
await browser.close(); site.close();
const b = Buffer.from(text, 'base64'), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)), W = job.W, K = job.K; fs.writeFileSync(out, b);
const blur = (x, c) => { const g = [.054, .244, .403, .244, .054]; let p = Float64Array.from({ length: W * W }, (_, i) => x[K * i + c]); for (const st of [1, W]) p = p.map((_, i) => g.reduce((t, w, k) => { const x0 = i % W, q = i + (k - 2) * st; return t + w * (q < 0 || q >= W * W || (st === 1 && (x0 + k - 2 < 0 || x0 + k - 2 >= W)) ? 0 : p[q]); }, 0)); return p; };
console.log(`${name} ${W} x ${W}, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
for (let c = 0; c < K; c++) { let A = 0, B = 0, D = 0, E = 0; for (let i = c; i < a.length; i += K) { A += a[i] * job.scale[c]; B += old[i]; D += Math.abs(a[i] * job.scale[c] - old[i]); } if (!(B > 0)) continue; const p = blur(a, c), q = blur(old, c); for (let i = 0; i < p.length; i++) E += Math.abs(p[i] * job.scale[c] - q[i]); console.log(`${job.names[c].padEnd(16)} total ${(A / B).toFixed(4)}  difference ${(D / B).toFixed(4)}  blurred ${(E / B).toFixed(4)}`); }
