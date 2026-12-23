// Runs observer.wgsl in the browser's software WebGPU on the cases of truth.py. node gpu/check.mjs DIR
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const here = path.dirname(new URL(import.meta.url).pathname), D = process.argv[2];
const code = fs.readFileSync(here + '/observer.wgsl', 'utf8') + fs.readFileSync(here + '/check.wgsl', 'utf8');
const cases = JSON.parse(fs.readFileSync(D + '/cases.json')), dirs = fs.readFileSync(D + '/dirs.bin').toString('base64');
const srv = http.createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end('<html></html>'); }).listen(0); const port = srv.address().port;
const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] });
const p = await b.newPage(); await p.goto(`http://localhost:${port}/`); p.on('console', m => console.log(m.text()));
const res = await p.evaluate(async ({ code, cases, dirs }) => {
  const ad = await navigator.gpu.requestAdapter(); const dev = await ad.requestDevice(); const mod = dev.createShaderModule({ code }); const inf = await mod.getCompilationInfo(); if (inf.messages.length) return { err: inf.messages.map(m => m.lineNum + ': ' + m.message) };
  const d = Uint8Array.from(atob(dirs), c => c.charCodeAt(0)), n = d.byteLength / 16; const S = GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST;
  const buf = a => { const f = new Float32Array(a); const x = dev.createBuffer({ size: Math.max(f.byteLength, 16), usage: S }); dev.queue.writeBuffer(x, 0, f); return x; };
  const layout = dev.createBindGroupLayout({ entries: [0, 1, 2, 3, 4, 5].map(i => ({ binding: i, visibility: 4, buffer: { type: i == 5 ? 'storage' : 'read-only-storage' } })) }); const pl = dev.createPipelineLayout({ bindGroupLayouts: [layout] });
  const pipe = {}; for (const k of ['flat', 'hole', 'round']) pipe[k] = await dev.createComputePipelineAsync({ layout: pl, compute: { module: mod, entryPoint: k + '_main' } });
  const db = dev.createBuffer({ size: d.byteLength, usage: S }); dev.queue.writeBuffer(db, 0, d); const out = [];
  for (const c of cases) {
    const o = dev.createBuffer({ size: n * 32, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), r = dev.createBuffer({ size: n * 32, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
    const g = dev.createBindGroup({ layout, entries: [db, buf(c.obs || new Array(16).fill(0)), buf(c.hole || new Array(24).fill(0)), buf(c.tab), buf(c.rnd || [0, 0, 0, 0]), o].map((buffer, binding) => ({ binding, resource: { buffer } })) });
    const e = dev.createCommandEncoder(), q = e.beginComputePass(); q.setPipeline(pipe[c.kind]); q.setBindGroup(0, g); q.dispatchWorkgroups(Math.ceil(n / 64)); q.end(); e.copyBufferToBuffer(o, 0, r, 0, n * 32); dev.queue.submit([e.finish()]); await r.mapAsync(1);
    const u = new Uint8Array(r.getMappedRange()); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); out.push(btoa(s));
  }
  return { out };
}, { code, cases, dirs });
if (res.err) { console.log(res.err.join('\n')); process.exitCode = 1; } else res.out.forEach((s, i) => fs.writeFileSync(`${D}/out${i}.bin`, Buffer.from(s, 'base64')));
await b.close(); srv.close();
