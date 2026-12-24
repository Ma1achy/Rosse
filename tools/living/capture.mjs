// Living planets in the real engine, without a page: SOFT=1 node tools/living/capture.mjs OUTPUT_DIR jobs.json [WIDTHxHEIGHT]
// A job: a View of tests/living/alone.ts with an id, or world: null for no system; and look? (graph/looks.ts; default 'eye'), obs?, pose? (tests/body/poses.ts, for two-suns), wait? (ms), read? (an expression for the line printed).
// WATCH=1: stays, and does jobs.json again each time it is written, on a page loaded anew; a file `stop` beside it ends that.
// The way of tools/systems/capture.mjs (cloud/port-systems): one page for all jobs; the galaxy's long shaders get empty bodies unless WHOLE=1, so the sky has stars but no glow.
import { chromium } from '@playwright/test';
import { createServer, transformWithEsbuild } from 'vite';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { freePort } from '../free-port.mjs';
import { handMarch } from '../gpu-safe/hook.mjs';
import { wgslSkeleton } from '../wgsl-skeleton.mjs';
import { openBrowser } from '../soft-browser.mjs';

const [out, jobFile, size = '640x400'] = process.argv.slice(2), [width, height] = size.split('x').map(Number);
if (!jobFile) throw Error('usage: capture.mjs OUTPUT_DIR jobs.json [WIDTHxHEIGHT]');
mkdirSync(out, { recursive: true });
const server = await createServer({ root: process.env.ROOT ?? fileURLToPath(new URL('../..', import.meta.url)), configFile: false, envFile: false, plugins: [handMarch()], cacheDir: join(out, `vite-${process.pid}`),
  define: { __ALMAGEST_BUILD_SOURCE__: JSON.stringify({ mode: 'development' }) }, server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null, fs: { strict: false } }, logLevel: 'error' });
await server.listen();
const browser = await openBrowser(chromium), began = Date.now();
let bad = 0;
const stamp = () => statSync(jobFile, { throwIfNoEntry: false })?.mtimeMs ?? 0;
try { for (let turn = 0, done = 0; !turn || process.env.WATCH === '1' && !existsSync(join(out, 'stop')); turn++) {
  while (turn && stamp() === done && !existsSync(join(out, 'stop'))) await new Promise(r => setTimeout(r, 400));
  done = stamp(); server.moduleGraph.invalidateAll();
  const loaded = Date.now();
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { bad++; console.error('page', e.message, e.stack?.slice(0, 600)); });
  page.on('console', m => { if (['error', 'warning'].includes(m.type()) && !m.text().includes('404')) { if (m.type() === 'error') bad++; console.error(m.text().slice(0, 2500)); } });
  // Without a chip the first frame on a canvas loses the device: it goes into a texture (src/measure/offscreen.ts).
  const own = fileURLToPath(new URL('../../src/measure/offscreen.ts', import.meta.url)), { code } = await transformWithEsbuild(readFileSync(own, 'utf8'), own, { format: 'iife', globalName: '__offscreen', sourcemap: false });
  await page.addInitScript(`${code}\nglobalThis.__offscreen = __offscreen; __offscreen.drawOffscreen();`);
  if (process.env.WHOLE !== '1') await page.addInitScript(`(() => { const skeleton = ${wgslSkeleton.toString()}, D = GPUDevice.prototype, make = D.createShaderModule, sources = new WeakMap();
    D.createShaderModule = function (d) { const m = make.call(this, d); sources.set(m, d.code); return m; };
    for (const name of ['createComputePipeline', 'createComputePipelineAsync']) { const real = D[name]; D[name] = function (d) {
      const source = sources.get(d.compute.module), entry = d.compute.entryPoint ?? /@compute[\\s\\S]*?fn\\s+(\\w+)/.exec(source)?.[1], s = d.layout !== 'auto' || /^starlight|^layer front/.test(d.label ?? '') ? skeleton(source, entry) : null;
      if (s && s.calls > 6000 && !/^body trace|^cloud|^sea/.test(d.label ?? '')) { d = { label: d.label, layout: d.layout, compute: { ...d.compute, module: make.call(this, { code: s.code }), entryPoint: entry } }; }
      return real.call(this, d); }; } })()`);
  await page.addInitScript(() => { const wait = globalThis.setTimeout; globalThis.setTimeout = (f, ms, ...a) => wait(f, ms === 15000 ? 1e6 : ms, ...a); });
  await page.goto(server.resolvedUrls.local[0] + 'headless.html?submitBudgetMs=50&scenario=milky_way', { timeout: 120000 });
  await page.waitForFunction(() => window.__galaxySession, null, { timeout: 180000 });
  console.log(`engine up after ${Math.round((Date.now() - loaded) / 1000)} s`);
  const ready = (wait) => page.waitForFunction(() => { const s = window.__galaxySession, t = s.telemetry(), now = performance.now();
    const ok = globalThis.__vtReady !== false && globalThis.__dustFieldReady !== false && globalThis.__landReady !== false && globalThis.__livingReady !== false && !s.renderer.resources?.body?.partsWaited && t?.dustAccumulating === false && !t.opticsPending;
    if (!ok) globalThis.__since = 0; else globalThis.__since ||= now; return ok && now - globalThis.__since > 1500; }, null, { timeout: wait ?? 300000, polling: 250 });
  for (const job of JSON.parse(readFileSync(jobFile, 'utf8'))) {
    const t0 = Date.now(); let note = '';
    try {
      const info = await page.evaluate(async j => {
        const s = window.__galaxySession, [a, u, p, r, m, seen] = await Promise.all(['/tests/living/alone.ts', '/src/photometric/scene/units.ts', '/src/photometric/body/land/page.ts', '/src/photometric/body/land/relief.ts', '/tests/body/poses.ts', '/src/graph/observe.ts'].map(x => import(x)));
        const obs = structuredClone(s.state().obs); (j.look ?? 'eye') && seen.installLook(obs, j.look ?? 'eye');
        // um: three wavelengths, red to blue on the screen, in place of the eye's.
        if (j.um) Object.assign(obs, { look: undefined, surveyPreset: 'custom_lambda', bandWavelengthsUm: j.um }); else if (obs.surveyPreset === 'custom_lambda') obs.surveyPreset = 'custom_bands';
        s.setInstrument({ obs: { ...obs, freezeDetectorNoise: true, redshiftZ: 0, ...j.obs } });
        if (!j.world) { s.setBodies(null); return null; }
        // Pages made at once, before the first frame: each frame in software costs seconds.
        const lands = new Map(); s.renderer.resources.body.makePage = q => { const name = JSON.stringify([q.land, q.radiusM]); if (!lands.has(name)) lands.set(name, r.world(q.land, q.radiusM)); return p.makePage(lands.get(name), q.face, q.level, q.i, q.j); };
        globalThis.__framesAt = s.renderer.gpu.frames;
        const k = u.galaxyScale(s.state().params), v = a.viewOf({ height: 1e4, ...j }, k, innerWidth, innerHeight); globalThis.__scene = v.scene;
        s.setBodies(v.scene); s.setCamera({ ...s.state().camera, ...v.camera, ...j.pose && m.poses(v.scene, k)[j.pose], width: innerWidth, height: innerHeight });
        return { ground: v.ground, at: v.at };
      }, job);
      await ready(job.wait).catch(() => { note = 'not ready'; });
      writeFileSync(join(out, `${job.id}.png`), Buffer.from(await page.evaluate(async () => { await window.__galaxySession.picture(); const p = await globalThis.__offscreen.readOffscreen(document.getElementById('galaxy-canvas')), to = new OffscreenCanvas(p.width, p.height); to.getContext('2d').putImageData(new ImageData(p.data, p.width, p.height), 0, 0); const b = new Uint8Array(await (await to.convertToBlob({ type: 'image/png' })).arrayBuffer()); let t = ''; for (let i = 0; i < b.length; i += 8192) t += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(t); }), 'base64'));
      console.log(JSON.stringify({ id: job.id, ...info, note, s: Math.round((Date.now() - t0) / 1000), frames: await page.evaluate(() => window.__galaxySession.renderer.gpu.frames - (globalThis.__framesAt ?? 0)), land: await page.evaluate(() => globalThis.__landMade), ...job.read && { read: await page.evaluate(job.read) } }));
    } catch (e) { bad++; console.log(job.id, 'FAILED', e.message.slice(0, 1500)); }
  }
  console.log('TURN DONE'); await page.close();
} } finally { await browser.close(); await server.close(); }
console.log(`done in ${Math.round((Date.now() - began) / 1000)} s, ${bad} faults`);
process.exit(bad ? 1 : 0);
