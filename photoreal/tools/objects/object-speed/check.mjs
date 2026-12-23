// node check.mjs DIR: reads DIR/jobs.json, draws each job in software WebGPU, writes DIR/<i>.f32 and <i>.json. Called by run.py.
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
export const HERE = path.dirname(fileURLToPath(import.meta.url)), SH = process.env.OM_SHADERS ?? path.join(HERE, '../../../src/shaders/photometric/volume');
const TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wgsl': 'text/plain', '.bin': 'application/octet-stream' };
export const serve = port => new Promise(ok => { const s = http.createServer((q, r) => { const u = path.normalize(decodeURIComponent(q.url.split('?')[0])).replace(/^\/+/, '').replace(/^tools\/objects\/object-speed\/?/, ''), m = /^src\/shaders\/photometric\/volume\/(object-[\w-]+\.wgsl)$/.exec(u), f = m ? path.join(SH, m[1]) : path.join(HERE, u || 'timing.html'); if (!f.startsWith(HERE) && !f.startsWith(SH) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', TYPE[path.extname(f)] ?? 'application/octet-stream'); r.end(fs.readFileSync(f)); }).listen(port, '127.0.0.1', () => ok(s)); });
if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) {
  const { chromium } = createRequire(import.meta.url)('playwright'), dir = process.argv[2], { make, jobs } = JSON.parse(fs.readFileSync(dir + '/jobs.json')), s = await serve(0);
  const b = await chromium.launch({ executablePath: process.env.CHROMIUM ?? '/opt/pw-browsers/chromium', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] }), p = await b.newPage(); p.setDefaultTimeout(600000); let bad = 0;
  p.on('console', m => { const t = m.text(); console.log(t.slice(0, 600)); if (/^(GPU|WGSL)/.test(t)) bad++; }); p.on('pageerror', e => { console.log(String(e.stack ?? e).slice(0, 800)); bad++; });
  await p.goto(`http://127.0.0.1:${s.address().port}/check.html`); await p.evaluate(() => window.ready);
  await p.evaluate(async m => { window.S = await O.Objects.make(dev, './', { count: true, ...m }); }, make);
  for (const [i, j] of jobs.entries()) {
    if (j.frames) {      // a run of frames through the fewer-rays path; the frames in j.keep come back as half floats
      const r = await p.evaluate(async j => {
        const t0 = performance.now(), d = dev, c0 = j.frames[0].cam, out = []; S.begin(c0.w, c0.h, j.block, j.few ?? {});
        for (const [n, f] of j.frames.entries()) {
          for (const x of S.discs) S.turn(x, f.t ?? 0, j.every ?? 1); const o = f.objects ?? j.objects, dt = n ? ((f.t ?? 0) - (j.frames[n - 1].t ?? 0)) * (j.dtk ?? 1) : 0;
          const rec = o => o.kind === 'layer' ? S.layer(S.discs[o.i ?? 0], { ...o, dt }) : o.kind === 'bricks' ? S.bricks(o) : S.sheet(o.i ?? 0, o), extra = (j.small ?? []).map(rec); if (extra.length && !S.pCards) await S.smallPipes();
          S.view(f.cam, o.map(rec), { ...j.set, block: j.block, extra }); if (extra.length) S.plan(f.cam, extra, { time: n / 60, first: o.length, ...j.plan });
          const e = d.createCommandEncoder(); if ([...o, ...(j.small ?? [])].some(o => o.kind === 'layer')) { const p = e.beginComputePass(); for (const x of S.discs) S.bakeFlow(p, x); p.end(); } S.few(e); if (extra.length) S.small(e, { big: o.length > 0 }); d.queue.submit([e.finish()]); await d.queue.onSubmittedWorkDone();
          if (j.keep.includes(n)) { const b = await S.readPicture(j.small ? S.crowd : S.picture); let q = ''; for (let k = 0; k < b.length; k += 32768) q += String.fromCharCode(...b.subarray(k, k + 32768)); out.push(btoa(q)); }
        } return { out, w: c0.w, h: c0.h, ms: Math.round(performance.now() - t0) };
      }, j); fs.writeFileSync(`${dir}/${i}.f16`, Buffer.concat(r.out.map(x => Buffer.from(x, 'base64')))); fs.writeFileSync(`${dir}/${i}.json`, JSON.stringify({ w: r.w, h: r.h, ms: r.ms })); if (bad) break; continue;
    }
    const r = await p.evaluate(async j => {
      const t0 = performance.now(), d = dev; for (const x of S.discs) S.turn(x, j.t ?? 0);
      const recs = j.objects.map(o => o.kind === 'layer' ? S.layer(S.discs[o.i ?? 0], o) : o.kind === 'bricks' ? S.bricks(o) : S.sheet(o.i ?? 0, o)); S.view(j.cam, recs, j.set ?? {});
      const e = d.createCommandEncoder(); e.clearBuffer(S.out); const p = e.beginComputePass(); if (j.objects.some(o => o.kind === 'layer')) for (const x of S.discs) S.bakeFlow(p, x); S.march(p); p.end(); d.queue.submit([e.finish()]);
      const a = await S.read(), b = new Uint8Array(a.buffer); let q = ''; for (let k = 0; k < b.length; k += 32768) q += String.fromCharCode(...b.subarray(k, k + 32768)); return { data: btoa(q), w: S.size[0], h: S.size[1], ms: Math.round(performance.now() - t0) };
    }, j); fs.writeFileSync(`${dir}/${i}.f32`, Buffer.from(r.data, 'base64')); fs.writeFileSync(`${dir}/${i}.json`, JSON.stringify({ w: r.w, h: r.h, ms: r.ms })); if (bad) break;
  }
  await b.close(); s.close(); process.exit(bad ? 1 : 0);
}
