// Runs sweep.wgsl on a block written by `sky-light export` and compares one pass with the reference. node gpu/check.mjs out/block.f32
import { createServer } from 'node:http'; import { readFileSync } from 'node:fs'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const wgsl = readFileSync(new URL('./sweep.wgsl', import.meta.url), 'utf8'), block = readFileSync(process.argv[2]);
const srv = createServer((q, r) => { r.setHeader('content-type', q.url === '/' ? 'text/html' : 'application/octet-stream'); r.end(q.url === '/' ? '<p>' : q.url === '/b' ? block : wgsl); }).listen(0); const at = `http://localhost:${srv.address().port}/`;
const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] });
const page = await b.newPage(); page.on('console', m => console.log(m.text())); await page.goto(at);
const out = await page.evaluate(async () => {
  const f = new Float32Array(await (await fetch('/b')).arrayBuffer()), code = await (await fetch('/w')).text(), n = [f[0], f[1], f[2]], nt = n[0] * n[1] * n[2], edge = Math.max(...n);
  const ad = await navigator.gpu.requestAdapter(); if (!ad) return 'no adapter'; const dev = await ad.requestDevice(); const errs = []; dev.addEventListener('uncapturederror', e => errs.push(e.error.message));
  let p = 5; const take = k => f.subarray(p, p += k); const S = GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC | GPUBufferUsage.COPY_DST;
  const put = a => { const x = dev.createBuffer({ size: a.byteLength, usage: S }); dev.queue.writeBuffer(x, 0, a); return x; }, make = k => dev.createBuffer({ size: k * 16, usage: S });
  const medium = put(take(nt * 12)), first = put(take(nt * 16)), light = put(take(nt * 16)), outside = put(take(24 * n[2] * 4 + n[0] * n[1] * 4)), want = take(nt * 16), source = make(nt * 7), line = make(48 * edge * edge), next = make(nt * 4);
  const mod = dev.createShaderModule({ code }); const info = await mod.getCompilationInfo(); if (info.messages.length) return info.messages.map(m => `${m.lineNum}: ${m.message}`).join('\n');
  const bgl = dev.createBindGroupLayout({ entries: [0, 1, 2, 3, 4, 5, 6, 7].map(i => ({ binding: i, visibility: GPUShaderStage.COMPUTE, buffer: i ? { type: [1, 2, 7].includes(i) ? 'read-only-storage' : 'storage' } : { type: 'uniform', hasDynamicOffset: true, minBindingSize: 48 } })) });
  const lay = dev.createPipelineLayout({ bindGroupLayouts: [bgl] }), pipe = e => dev.createComputePipeline({ layout: lay, compute: { module: mod, entryPoint: e } }), emit = pipe('emit'), plane = pipe('plane');
  const jobs = [[0, 0, 0]]; for (let a = 0; a < 3; a++) for (const fw of [0, 1]) for (let i = 0; i < n[a]; i++) jobs.push([a, fw, fw ? i : n[a] - 1 - i]);
  const U = new ArrayBuffer(256 * jobs.length); jobs.forEach(([a, fw, i], j) => { new Uint32Array(U, 256 * j, 8).set([...n, a, fw, i, edge, 0]); new Float32Array(U, 256 * j + 32, 4).set([f[3], f[3], f[4], 0]); }); const ub = dev.createBuffer({ size: U.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }); dev.queue.writeBuffer(ub, 0, U);
  const bg = dev.createBindGroup({ layout: bgl, entries: [{ buffer: ub, size: 48 }, ...[medium, first, light, source, line, next, outside].map(x => ({ buffer: x }))].map((resource, binding) => ({ binding, resource })) });
  const read = dev.createBuffer({ size: nt * 64, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST }), en = dev.createCommandEncoder(), c = en.beginComputePass();
  c.setPipeline(emit); c.setBindGroup(0, bg, [0]); c.dispatchWorkgroups(...n.map(x => Math.ceil(x / 4))); c.setPipeline(plane); jobs.slice(1).forEach(([a], j) => { c.setBindGroup(0, bg, [256 * (j + 1)]); c.dispatchWorkgroups(Math.ceil(n[(a + 1) % 3] / 8), Math.ceil(n[(a + 2) % 3] / 8)); }); c.end(); en.copyBufferToBuffer(next, 0, read, 0, nt * 64);
  const t = performance.now(); dev.queue.submit([en.finish()]); await read.mapAsync(GPUMapMode.READ); const g = new Float32Array(read.getMappedRange()); let worst = 0, sq = 0, q = 0; for (let o = 0; o < nt; o++) for (let b = 0; b < 4; b++) { const w = want[o * 16 + b]; for (let z = 0; z < 4; z++) { const e = (g[o * 16 + z * 4 + b] - want[o * 16 + z * 4 + b]) / w; worst = Math.max(worst, Math.abs(e)); sq += e * e; q++; } }
  return errs.length ? errs.join('\n') : `${n} cells, ${jobs.length} dispatches: worst difference ${worst.toExponential(1)}, rms ${Math.sqrt(sq / q).toExponential(1)} of the cell's light; software adapter, ${(performance.now() - t).toFixed(0)} ms (says nothing of a real card)`;
});
console.log(out); await b.close(); srv.close(); process.exit(/worst difference ([\d.e-]+)/.test(out) && Number(RegExp.$1) < 2e-3 ? 0 : 1);
