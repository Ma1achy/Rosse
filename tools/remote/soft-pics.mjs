// One picture in software: node tools/remote/soft-pics.mjs OUTPUT_DIR jobs.json ID. The ways of placing things are those of tools/body/capture.mjs
// (thing, system) and tools/living/capture.mjs (world, and the galaxy's long shaders left empty unless `whole`). Throwaway: never joins.
import { chromium } from '@playwright/test';
import { createServer, transformWithEsbuild } from 'vite';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { freePort } from '../free-port.mjs';
import { handMarch } from '../gpu-safe/hook.mjs';
import { openBrowser } from '../soft-browser.mjs';
import { wgslSkeleton } from '../wgsl-skeleton.mjs';

const [dir, jobFile, id] = process.argv.slice(2), out = resolve(dir), job = JSON.parse(readFileSync(jobFile, 'utf8')).find(j => j.id === id), { width, height } = job;
const began = Date.now(), s = () => Math.round((Date.now() - began) / 1000), say = (...a) => console.log(`[${s()} s]`, ...a), LIMIT = 60e3 * (job.minutes ?? 17);
mkdirSync(out, { recursive: true });
const server = await createServer({ root: fileURLToPath(new URL('../..', import.meta.url)), configFile: false, envFile: false, plugins: [handMarch()], cacheDir: join(out, `vite-${process.pid}`),
  define: { __ALMAGEST_BUILD_SOURCE__: JSON.stringify({ mode: 'development' }) }, server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null, fs: { strict: false } }, logLevel: 'error' });
await server.listen();
let browser, bad = 0;
try {
  browser = await openBrowser(chromium);
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 }); page.setDefaultTimeout(0);
  const heard = new Map();
  page.on('pageerror', e => { bad++; say('PAGE ERROR', e.message, e.stack?.slice(0, 600)); });
  page.on('console', m => { const t = m.text(), k = t.slice(0, 80), n = (heard.get(k) ?? 0) + 1; heard.set(k, n); if (['error', 'warning'].includes(m.type()) && !t.includes('404') && n <= 3) say(m.type(), t.slice(0, 1200)); });
  const own = fileURLToPath(new URL('../../src/measure/offscreen.ts', import.meta.url)), { code } = await transformWithEsbuild(readFileSync(own, 'utf8'), own, { format: 'iife', globalName: '__offscreen', sourcemap: false });
  await page.addInitScript(`${code}\nglobalThis.__offscreen = __offscreen; __offscreen.drawOffscreen();`);
  // The app gives a graphics device 15 s to start.
  await page.addInitScript(() => { const wait = globalThis.setTimeout; globalThis.setTimeout = (f, ms, ...a) => wait(f, ms === 15000 ? 1e6 : ms, ...a); });
  // What the adapter has, what the engine asks of it, and what is refused.
  await page.addInitScript(() => { const old = GPUAdapter.prototype.requestDevice; globalThis.__asked = []; GPUAdapter.prototype.requestDevice = async function (d, ...a) {
    const limits = {}; for (const k in this.limits) limits[k] = this.limits[k]; const note = { limits, features: [...this.features], asked: { features: [...(d?.requiredFeatures ?? [])], limits: d?.requiredLimits } }; globalThis.__asked.push(note);
    try { const device = await old.call(this, d, ...a); void device.lost.then(i => console.error('DEVICE LOST', i.reason, i.message)); return device; } catch (e) { note.refused = String(e); throw e; } }; });
  if (!job.whole) await page.addInitScript(`(() => { const skeleton = ${wgslSkeleton.toString()}, D = GPUDevice.prototype, make = D.createShaderModule, sources = new WeakMap(); globalThis.__emptied = [];
    D.createShaderModule = function (d) { const m = make.call(this, d); sources.set(m, d.code); return m; };
    for (const name of ['createComputePipeline', 'createComputePipelineAsync']) { const real = D[name]; D[name] = function (d) {
      const source = sources.get(d.compute.module), entry = d.compute.entryPoint ?? /@compute[\\s\\S]*?fn\\s+(\\w+)/.exec(source)?.[1], s = d.layout !== 'auto' || /^starlight|^layer front/.test(d.label ?? '') ? skeleton(source, entry) : null;
      if (s && s.calls > 6000 && !/^body trace|^cloud|^sea/.test(d.label ?? '')) { globalThis.__emptied.push(d.label ?? entry); d = { label: d.label, layout: d.layout, compute: { ...d.compute, module: make.call(this, { code: s.code }), entryPoint: entry } }; }
      return real.call(this, d); }; } })()`);
  await page.goto(server.resolvedUrls.local[0] + 'headless.html?submitBudgetMs=50&scenario=milky_way', { timeout: 180000 });
  await page.waitForFunction(() => window.__galaxySession, null, { timeout: 600000 }); say('engine up');
  say('adapter', JSON.stringify(await page.evaluate(() => globalThis.__asked)));
  const info = await page.evaluate(async j => {
    const s = window.__galaxySession, [o, b, l, u] = await Promise.all(['/tests/body/poses.ts', '/src/photometric/body/scene.ts', '/src/photometric/body/living/scenes.ts', '/src/photometric/scene/units.ts'].map(x => import(x)));
    s.setScene({ preset: 'milky_way' });
    if (j.look) { const obs = structuredClone(s.state().obs); (await import('/src/graph/observe.ts')).installLook(obs, j.look); s.setInstrument({ obs: { ...obs, freezeDetectorNoise: true, redshiftZ: 0 } }); } else s.setInstrument({ obs: { freezeDetectorNoise: true } });
    const k = u.galaxyScale(s.state().params), sized = { width: innerWidth, height: innerHeight, focalLength_mm: undefined };
    if (j.system) {
      const scene = l.systemOf(j.system), v = scene?.look; if (!v) throw Error(`No view named ${j.system}`);
      await (await import('/src/made/core.ts')).madeSoon(); s.setBodies(scene); s.setCamera({ ...s.state().camera, ...o.place(scene, k, v.eye, v.fwd, v.up, v.fov), ...sized });
    } else if (j.thing) {
      const [t, kinds, c] = await Promise.all(['/tools/kinds/site.ts', '/src/kinds/index.ts', '/src/kinds/scenes.ts'].map(x => import(x))), scene = b.twoSuns(), kind = kinds.KINDS.find(x => x.id === j.thing.kind);
      s.setBodies(scene); if (scene.spheres.some(x => x.land?.strewn)) await (await import('/src/ground/core.ts')).groundSoon('wide mars');
      const shown = c.SCENES[j.thing.kind].find(x => x.name === j.thing.scene); if (!shown) throw Error(`No scene named ${j.thing.scene}`);
      s.setCamera(t.onWorld(scene, k, kind, shown, s.renderer.things, 'world', j.thing.lift)); s.setCamera({ width: innerWidth, height: innerHeight });
    } else {
      // The view of the gate's sheets: the sun `sunUp` degrees over the horizon under the eye, looking at the middle of the ball.
      const scene = l.livingScene(j.world), w = scene.spheres.find(x => x.id === 'world'), rad = Math.PI / 180, add = (a, x, t = 1) => a.map((v, i) => v + t * x[i]), dot = (a, x) => a.reduce((q, v, i) => q + v * x[i], 0);
      scene.time = (await import('/src/universe/clock.ts')).steps(0);
      const sun = o.unit(add(scene.spheres[0].position, w.position, -1)), pole = w.spin.pole, north = o.unit(add(pole, sun, -dot(pole, sun))), side = o.unit(o.cross(north, sun)), h = (90 - j.sunUp) * rad, e = 20 * rad;
      const up = o.unit(add(add(sun.map(x => x * Math.cos(h)), side, Math.sin(h) * Math.cos(e)), north, Math.sin(h) * Math.sin(e)));
      s.setBodies(scene); s.setCamera({ ...s.state().camera, ...o.place(scene, k, add(w.position, up, w.radiusM + j.heightKm * 1e3), up.map(x => -x), Math.abs(dot(up, pole)) > .95 ? side : pole, 50), ...sized });
    }
    return { fov: s.state().camera.fovYDeg, look: s.state().obs.look ?? null };
  }, job);
  say('placed', JSON.stringify(info));
  const state = () => page.evaluate(() => { const s = window.__galaxySession, t = s.telemetry() ?? {}, i = s.renderer.resources?.items?.state, flags = Object.fromEntries(['vt', 'dustField', 'land', 'living', 'items'].map(k => [k, globalThis[`__${k}Ready`] ?? null]));
    return { frames: s.renderer.gpu.frames, flags, gathering: !!t.dustAccumulating, optics: !!t.opticsPending, items: i ? { drawn: i.drawn, waiting: i.waiting, noRoom: i.noRoom, over: i.over, cut: i.cut, errorPx: i.errorPx } : null, faults: { refused: s.renderer.gpu.faults?.refused, out: [...(s.renderer.gpu.faults?.passesOut ?? [])] } }; });
  // At rest: every part says it is there, and neither the frames nor the drawn things change for ten looks two seconds apart. A page that stands still while something is still on its way is asked for one more frame.
  let same = 0, last = '', told = 0, now;
  const from = Date.now(), rest = async limit => { same = 0; while (same < 10 && Date.now() - from < limit) { await new Promise(r => setTimeout(r, 2000)); now = await state(); const ok = !Object.values(now.flags).includes(false) && !now.gathering && !now.optics, text = JSON.stringify(now), still = text === last; last = text;
    same = ok && still ? same + 1 : 0; if (!ok && still) await page.evaluate(() => window.__galaxySession.setCamera({})); if (Date.now() - told > 30000) { told = Date.now(); say(text); } } return same >= 10; };
  let atRest = await rest(LIMIT); say(atRest ? 'at rest' : 'NOT AT REST', last);
  if (atRest) { say('exposure', JSON.stringify(await page.evaluate(() => window.__galaxySession.holdExposure().catch(e => String(e))))); atRest = await rest(LIMIT + 120e3); }
  const drawn = await page.evaluate(async () => { const t0 = performance.now(); await window.__galaxySession.picture(); const ms = Math.round(performance.now() - t0), p = await globalThis.__offscreen.readOffscreen(document.getElementById('galaxy-canvas')), to = new OffscreenCanvas(p.width, p.height); let most = 0, sum = 0; for (let i = 0; i < p.data.length; i += 4) for (let c = 0; c < 3; c++) { most = Math.max(most, p.data[i + c]); sum += p.data[i + c]; }
    to.getContext('2d').putImageData(new ImageData(p.data, p.width, p.height), 0, 0); const b = new Uint8Array(await (await to.convertToBlob({ type: 'image/png' })).arrayBuffer()); let t = ''; for (let i = 0; i < b.length; i += 8192) t += String.fromCharCode(...b.subarray(i, i + 8192)); return { png: btoa(t), ms, size: [p.width, p.height], most, mean: +(sum / p.data.length * 4 / 3).toFixed(2) }; });
  writeFileSync(join(out, `${id}.png`), Buffer.from(drawn.png, 'base64')); delete drawn.png;
  say('PICTURE', JSON.stringify({ id, atRest, ...drawn, emptied: await page.evaluate(() => globalThis.__emptied ?? []), state: await state() }));
} catch (e) { bad++; say('FAILED', String(e.stack ?? e).slice(0, 1400)); } finally { await browser?.close().catch(() => {}); await server.close(); }
say(`done, ${bad} faults`); process.exit(bad ? 1 : 0);
