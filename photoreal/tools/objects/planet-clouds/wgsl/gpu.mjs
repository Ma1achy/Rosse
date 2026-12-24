// Runs compute passes in the installed Chromium's software WebGPU. run(code, entry, buffers, groups) -> Float32Arrays of the outputs
import { createRequire } from 'node:module'; import http from 'node:http';
const { chromium } = createRequire(import.meta.url)('playwright');
/** buffers: [{ data: Float32Array|Uint32Array, kind: 'read'|'write'|'uniform' }], in binding order; entry points run one after another. */
export async function run(code, passes, buffers) {
  const srv = http.createServer((_, r) => { r.setHeader('content-type', 'text/html'); r.end('<p>ok'); }); await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] });
  try {
    const p = await b.newPage(); p.setDefaultTimeout(0); await p.goto(`http://127.0.0.1:${srv.address().port}/`);
    const pack = buffers.map(x => ({ kind: x.kind, b64: Buffer.from(x.data.buffer, x.data.byteOffset, x.data.byteLength).toString('base64') }));
    const out = await p.evaluate(async ({ code, passes, pack }) => {
      const a = await navigator.gpu?.requestAdapter(); if (!a) throw new Error('no WebGPU adapter');
      const d = await a.requestDevice(); d.pushErrorScope('validation'); const m = d.createShaderModule({ code }); const info = (await m.getCompilationInfo()).messages.filter(x => x.type === 'error').map(x => `${x.lineNum}:${x.linePos} ${x.message}`); if (info.length) throw new Error('WGSL\n' + info.slice(0, 12).join('\n'));
      const un = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)); const U = GPUBufferUsage;
      const bufs = pack.map(x => { const v = un(x.b64); const g = d.createBuffer({ size: v.byteLength, usage: (x.kind === 'uniform' ? U.UNIFORM : U.STORAGE | U.COPY_SRC) | U.COPY_DST }); d.queue.writeBuffer(g, 0, v); return g; });
      const V = GPUShaderStage.COMPUTE; const bl = d.createBindGroupLayout({ entries: pack.map((x, i) => ({ binding: i, visibility: V, buffer: { type: x.kind === 'uniform' ? 'uniform' : x.kind === 'read' ? 'read-only-storage' : 'storage' } })) });
      const bg = d.createBindGroup({ layout: bl, entries: bufs.map((g, i) => ({ binding: i, resource: { buffer: g } })) }); const pl = d.createPipelineLayout({ bindGroupLayouts: [bl] }); const ms = [];
      for (const [entry, x, y, z] of passes) { const t = performance.now(); const c = await d.createComputePipelineAsync({ layout: pl, compute: { module: m, entryPoint: entry } }); const t1 = performance.now(); const e = d.createCommandEncoder(); const q = e.beginComputePass(); q.setPipeline(c); q.setBindGroup(0, bg); q.dispatchWorkgroups(x, y ?? 1, z ?? 1); q.end(); d.queue.submit([e.finish()]); await d.queue.onSubmittedWorkDone(); ms.push([entry, t1 - t, performance.now() - t1]); }
      const outs = []; for (let i = 0; i < pack.length; i++) if (pack[i].kind === 'write') { const s = d.createBuffer({ size: bufs[i].size, usage: U.MAP_READ | U.COPY_DST }); const e = d.createCommandEncoder(); e.copyBufferToBuffer(bufs[i], 0, s, 0, bufs[i].size); d.queue.submit([e.finish()]); await s.mapAsync(1); const v = new Uint8Array(s.getMappedRange()); let t = ''; for (let k = 0; k < v.length; k += 32768) t += String.fromCharCode(...v.subarray(k, k + 32768)); outs.push(btoa(t)); }
      const err = await d.popErrorScope(); if (err) throw new Error(err.message); return { outs, ms, info: a.info?.description ?? a.info?.vendor };
    }, { code, passes, pack });
    return { ms: out.ms, info: out.info, out: out.outs.map(s => { const v = Buffer.from(s, 'base64'); return new Float32Array(v.buffer.slice(v.byteOffset, v.byteOffset + v.byteLength)); }) };
  } finally { await b.close(); srv.close(); }
}
