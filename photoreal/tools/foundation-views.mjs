// Settled pictures of the live engine, drawn by the processor, for a checkout under test (docs/tests/foundation-next-2.md):
//   node tools/foundation-views.mjs --root DIR/photoreal --out DIR --size 480x300 --views sun-plane,sun-pole [--set '{"smallNebulae":false}'] [--tag NEW]
// One page for all views; each is written with a line of numbers in <out>/<tag>.jsonl. Times are of the processor: no speed of the engine.
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from '@playwright/test';
import { createServer, transformWithEsbuild } from 'vite';
import { freePort } from './free-port.mjs';
import { softBrowser } from './soft-browser.mjs';
import { VIEWS } from './foundation-views-list.mjs';

const here = resolve(dirname(fileURLToPath(import.meta.url)), '..'), args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(`--${n}`); return i < 0 ? d : args[i + 1]; };
const root = resolve(opt('root', here)), out = resolve(opt('out', 'views')), tag = opt('tag', 'NEW'), [width, height] = opt('size', '480x300').split('x').map(Number);
const params = JSON.parse(opt('set', '{}')), names = opt('views', Object.keys(VIEWS).join(',')).split(','), most = +opt('minutes', 15) * 60000;
for (const n of names) if (!VIEWS[n]) throw Error(`no view '${n}'`);
mkdirSync(out, { recursive: true });
const t0 = Date.now(), say = (...a) => console.log(`[${Math.round((Date.now() - t0) / 1000)} s]`, ...a);
const plugins = [{ name: 'slow-chip', enforce: 'pre', transform(code, id) {
  // The starlight fill sizes its slices by the clock: aimed at a graphics chip, they never grow on a processor.
  if (id.split('?')[0].endsWith('/volume/starlight.ts')) { const c = code.replace(/const SLICE_MS = \d+, LOADING_SLICE_MS = \d+;/, 'const SLICE_MS = 1500, LOADING_SLICE_MS = 1500;'); if (c === code) throw Error('the slice times are written differently here'); return c; }
} }];
const server = await createServer({ root, configFile: join(root, 'vite.config.ts'), envFile: false, logLevel: 'error', plugins, cacheDir: join(tmpdir(), `vite-views-${process.pid}`), optimizeDeps: { noDiscovery: true },
  server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null } });
await server.listen();
const browser = await softBrowser(chromium); let bad = 0;
try {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 }); page.setDefaultTimeout(0);
  const own = 'src/measure/offscreen.ts', { code } = await transformWithEsbuild(readFileSync(join(here, own), 'utf8'), own, { format: 'iife', globalName: '__offscreen', sourcemap: false });
  // `var`: a const of a page script is not a property of the window.
  await page.addInitScript(`${code}\n;globalThis.__offscreen = __offscreen; __offscreen.drawOffscreen();
    { const wait = window.setTimeout; window.setTimeout = (f, ms, ...a) => wait(f, ms === 15000 ? 9e5 : ms, ...a); }
    // The page's own frames stop while a picture is taken: on a processor they would keep the queue full for ever.
    { const raf = window.requestAnimationFrame.bind(window), kept = []; window.__hold = false; window.requestAnimationFrame = f => raf(t => window.__hold ? kept.push(f) : f(t)); window.__go = () => { window.__hold = false; for (const f of kept.splice(0)) window.requestAnimationFrame(f); }; }
    window.__faults = []; window.__sent = [0, 0]; window.__making = new Set();
    { const q = GPUQueue.prototype.submit; GPUQueue.prototype.submit = function (x) { window.__sent[0]++; q.call(this, x); this.onSubmittedWorkDone().then(() => window.__sent[1]++, () => {}); }; }
    for (const n of ['createComputePipelineAsync', 'createRenderPipelineAsync']) { const real = GPUDevice.prototype[n]; GPUDevice.prototype[n] = function (d) { const key = {}; key.name = (d.label ?? '') + ' ' + (d.compute?.entryPoint ?? ''); window.__making.add(key); const p = real.call(this, d); p.catch(() => {}).finally(() => window.__making.delete(key)); return p; }; }
    { const ask = GPUAdapter.prototype.requestDevice; GPUAdapter.prototype.requestDevice = async function (...a) { const d = await ask.apply(this, a); d.addEventListener('uncapturederror', e => window.__faults.push(e.error.message.slice(0, 600))); d.lost.then(l => { if (l.reason !== 'destroyed') window.__faults.push('device lost: ' + l.message); }); return d; }; }`);
  const heard = []; page.on('pageerror', e => { heard.push(e.message.slice(0, 400)); say('page error:', e.message.slice(0, 400)); });
  page.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/404/.test(m.text())) { heard.push(m.text().slice(0, 400)); say(`${m.type()}:`, m.text().slice(0, 400)); } });
  await page.goto(`${server.resolvedUrls.local[0]}headless.html?scenario=${VIEWS[names[0]].preset ?? 'milky_way'}`);
  await page.waitForFunction(() => window.__galaxySession || window.__faults.length, null, { timeout: 900000 }); say('engine up');
  let preset = null;
  const watch = setInterval(() => page.evaluate(() => window.__state?.()).then(x => x && say('  ', JSON.stringify(x))).catch(() => {}), 30000); watch.unref();
  for (const name of names) {
    const v = VIEWS[name], began = Date.now(); heard.length = 0;
    try {
      const why = await page.evaluate(async ({ v, params, fresh, width, height }) => {
        const g = window.__galaxySession, [cam, units] = await Promise.all(['/src/rosse-core/camera.ts', '/src/photometric/scene/units.ts'].map(f => import(f)));
        window.__state = () => ({ vt: globalThis.__vtReady, light: globalThis.__vtLight, dust: globalThis.__dustFieldReady, summing: g.telemetry()?.dustAccumulating, sent: window.__sent, making: [...window.__making].map(x => x.name).slice(0, 6), size: [g.state().camera.width, g.state().camera.height] }); const ready = () => globalThis.__vtReady !== false && globalThis.__dustFieldReady !== false && g.telemetry()?.dustAccumulating !== true;
        window.__settle = async ms => { const end = Date.now() + ms; let quiet = 0; while (Date.now() < end) { await new Promise(r => setTimeout(r, 250)); if (window.__faults.some(f => /device lost/.test(f))) throw Error(window.__faults.join(' | ')); quiet = ready() ? quiet + 1 : 0; if (quiet > 5) return true; } return false; };
        // Frames drawn while the scene is made stand in the way of its making: tiny ones until it is there.
        window.__built = async ms => { g.setCamera({ width: 256, height: 160 }); await new Promise(r => setTimeout(r, 1500)); const end = Date.now() + ms; while (globalThis.__vtReady !== true && Date.now() < end) await new Promise(r => setTimeout(r, 250)); g.setCamera({ width, height }); };
        if (fresh) { g.setBodies(null); g.setScene({ preset: v.preset ?? 'milky_way', params: { ...v.params, ...params } }); }
        g.setInstrument({ obs: { freezeDetectorNoise: true, preferHdrDisplay: false, exposureGlide: false, exposureProgram: undefined, ...v.obs } });
        const norm = a => { const l = Math.hypot(...a); return a.map(x => x / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
        const look = (eye, at, fov) => { const back = norm(eye.map((x, i) => x - at[i])), right = norm(Math.hypot(back[0], back[1]) < 1e-6 ? [1, 0, 0] : [back[1], -back[0], 0]), down = cross(back, right);
          g.setCamera({ mode: 'fly', flyPos: eye, flyQuat: cam.mat3ToQuat([...right, ...down, ...back]), flyBankRad: 0, fovYDeg: fov, flyVel: [0, 0, 0], place: undefined, aim: undefined, goToFlight: null, width, height }); };
        if (v.orbit) g.setCamera({ mode: 'orbit', inclDeg: v.orbit[0], azDeg: v.orbit[1], zoom: v.orbit[2], paDeg: 0, panGal: [0, 0, 0], orbitDistance: undefined, place: undefined, aim: undefined, width, height });
        if (v.eye) look(v.eye, v.look, v.fov);
        if (v.body) { const [p, b] = await Promise.all(['/tests/body/poses.ts', '/src/photometric/body/scene.ts'].map(f => import(f))), s = b.twoSuns(); g.setBodies(s); g.setCamera({ ...p.poses(s, units.galaxyScale(g.state().params))[v.body], width, height }); } else if (!fresh) g.setBodies(null);
        if (v.find) {
          await window.__built(900000);
          const sc = g.renderer.resources?.dustVolume?.vt?.scene, regions = sc?.hii?.regions;
          if (!regions?.length) return 'no regions with maps'; const all = [...regions].sort((a, b) => b.c.q - a.c.q), r = all[Math.min(v.nth ?? 0, all.length - 1)], centre = r.c.centre, radius = r.radius / r.pc;
          const u = norm(v.from ?? [.6, -.7, .39]); look(centre.map((x, i) => x + v.radii * radius * u[i]), centre, v.fov);
        }
        return null;
      }, { v: { ...v, find: v.find === 'shell' ? undefined : v.find }, params: { ...params }, fresh: preset !== `${v.preset}${JSON.stringify(v.params)}`, width, height });
      preset = `${v.preset}${JSON.stringify(v.params)}`;
      say(`${name}: camera set`); if (why) { say(`${name}: ${why}`); appendFileSync(join(out, `${tag}.jsonl`), JSON.stringify({ name, tag, why }) + '\n'); continue; }
      if (v.find === 'shell') {
        const found = await page.evaluate(async ({ v, width, height }) => {
          const g = window.__galaxySession; await window.__built(900000); const cam = await import('/src/rosse-core/camera.ts');
          const sc = g.renderer.resources?.dustVolume?.vt?.scene;
          const placed = g.renderer.resources?.dustVolume?.vt?.shells?.scene?.shells; if (!placed?.length) return 'this engine has no shells here';
          const list = placed.filter(x => x.s.kind === v.kind).sort((a, b) => b.s.ha + b.s.o3 + b.s.synchrotron * 1e33 - a.s.ha - a.s.o3 - a.s.synchrotron * 1e33); if (!list.length) return 'none of that kind';
          const x = list[Math.min(v.nth ?? 0, list.length - 1)], s = x.s, c = s.centre, r = s.radiusPc / x.pc;
          const u = [.6, -.7, .39], l = Math.hypot(...u), back = u.map(a => a / l), right = [back[1], -back[0], 0], m = Math.hypot(...right), R = right.map(a => a / m), D = [back[1] * R[2] - back[2] * R[1], back[2] * R[0] - back[0] * R[2], back[0] * R[1] - back[1] * R[0]];
          g.setCamera({ mode: 'fly', flyPos: c.map((a, i) => a + v.radii * r * back[i]), flyQuat: cam.mat3ToQuat([...R, ...D, ...back]), flyBankRad: 0, fovYDeg: v.fov, flyVel: [0, 0, 0], place: undefined, aim: undefined, goToFlight: null, width, height });
          return { id: s.id, kind: s.kind, radiusPc: s.radiusPc, ageKyr: s.ageKyr, ha: s.ha, o3: s.o3, of: list.length };
        }, { v, width, height });
        say(`${name}:`, JSON.stringify(found).slice(0, 900)); if (typeof found === 'string') { appendFileSync(join(out, `${tag}.jsonl`), JSON.stringify({ name, tag, why: found }) + '\n'); continue; }
      }
      await page.evaluate(ms => window.__built(ms), most); const builtS = Math.round((Date.now() - began) / 1000);
      await page.waitForTimeout(1500);
      const settled = await page.evaluate(ms => window.__settle(ms), most);
      const r = await page.evaluate(async () => {
        const g = window.__galaxySession, canvas = document.getElementById('galaxy-canvas');
        // `picture` draws one settled frame and asks the canvas for it, which is empty here; the frame itself is off screen.
        window.__hold = true; const at = Date.now(); await g.renderer.waitForGpuIdle(); await g.picture(); const p = await __offscreen.readOffscreen(canvas), frameS = (Date.now() - at) / 1000; window.__go(); const c = new OffscreenCanvas(p.width, p.height); c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(p.data), p.width, p.height), 0, 0);
        const b = new Uint8Array(await (await c.convertToBlob({ type: 'image/png' })).arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768));
        const mean = [0, 0, 0]; let lin = 0, black = 0; const f = x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
        for (let i = 0; i < p.data.length; i += 4) { const l = [0, 1, 2].map(k => p.data[i + k]); l.forEach((x, k) => mean[k] += x); lin += .2126 * f(l[0]) + .7152 * f(l[1]) + .0722 * f(l[2]); if (Math.max(...l) < 2) black++; }
        const n = p.data.length / 4; return { png: btoa(s), mean: mean.map(x => +(x / n).toFixed(2)), linear: +(lin / n).toPrecision(4), black: +(black / n).toFixed(4), exposure: await g.exposure(), telemetry: g.telemetry(), faults: window.__faults.splice(0), frameS };
      });
      const { png, telemetry, ...line } = r; writeFileSync(join(out, `${name}-${tag}.png`), Buffer.from(png, 'base64'));
      const row = { name, tag, width, height, settled, seconds: Math.round((Date.now() - began) / 1000), builtS, ...line, heard: [...new Set(heard)] };
      appendFileSync(join(out, `${tag}.jsonl`), JSON.stringify(row) + '\n'); say(JSON.stringify(row).slice(0, 700));
    } catch (e) { bad++; say(`${name} FAILED: ${e.message.slice(0, 600)}`); appendFileSync(join(out, `${tag}.jsonl`), JSON.stringify({ name, tag, failed: e.message.slice(0, 600) }) + '\n'); if (/device lost|Target.*closed|crash/i.test(e.message)) break; }
  }
} finally { await browser.close(); await server.close(); }
process.exit(bad ? 1 : 0);
