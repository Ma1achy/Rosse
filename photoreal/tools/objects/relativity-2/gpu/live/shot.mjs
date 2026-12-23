// Still pictures of live.html from software WebGPU. node gpu/live/shot.mjs live.html OUT
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; const require = createRequire(import.meta.url), { chromium } = require('playwright'); const [, , page, out] = process.argv; fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => { r.setHeader('content-type', 'text/html'); r.end(fs.readFileSync(page)); }).listen(0);
const b = await chromium.launch({ args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] });
const p = await b.newPage({ viewport: { width: 720, height: 420 } }); p.on('console', m => console.log(m.text())); p.on('pageerror', e => console.log('ERROR ' + e.message)); await p.goto(`http://localhost:${srv.address().port}/`);
try { await p.waitForFunction(() => window.live?.metered > 0, null, { timeout: 60000 }); } catch { console.log(await p.evaluate(() => document.getElementById('e').textContent)); }
const at = (r, a) => a ? Math.log((40 - .5641) / (r - .5641)) / Math.log((40 - .5641) / .0025) : Math.log(40 / r) / Math.log(40 / .016);
for (const [n, v] of Object.entries({ 'far': { u: 0 }, 'near': { u: at(5) }, 'horizon': { u: at(1.9), yaw: 28 }, 'inside': { u: at(1), yaw: 58 }, 'out': { u: at(.5), yaw: 180, pitch: 8 }, 'deep': { u: at(.12), yaw: 285 }, 'near-off': { u: at(5), yaw: 0, pitch: 0, on: 0 }, 'near-reference': { u: at(5), on: 1, q: 1 }, 'spin': { hole: 1, u: at(2.2, 1), yaw: 10, q: 8 } })) {
  await p.evaluate(v => { live.set({ playing: false, ...v }); live.metered = 0; }, v); await p.waitForFunction(() => live.metered > 4, null, { timeout: 90000 }); await p.screenshot({ path: `${out}/${n}.png` });
}
await b.close(); srv.close();
