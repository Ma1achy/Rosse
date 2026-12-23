// A real frame of the renderer in software WebGPU: node frame.mjs CHECKOUT OUT.png PRESET SIZE [x,y,z,distance]
// CHECKOUT is a working copy whose start-up deadline in gpu/context.ts was raised (docs/cloud-render.md). With a place (scene units) the
// camera looks straight down on it; without, the scenario's own view is kept, face-on.
import { createRequire } from 'node:module';
import { createServer } from 'node:http'; void createServer;
const [, , root, out, preset, size = '256', near] = process.argv, need = createRequire(root + '/package.json');
const { createServer: vite } = need('vite'), { chromium } = need('@playwright/test');
const server = await vite({ root, configFile: false, envFile: false, cacheDir: out + '-cache', define: { __ROSSE_BUILD_SOURCE__: JSON.stringify({ mode: 'development' }) }, server: { host: '127.0.0.1', port: 0, hmr: false, watch: null, fs: { strict: false } }, logLevel: 'error' });
await server.listen();
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader', '--no-sandbox'] });
try {
  const n = +size, page = await browser.newPage({ viewport: { width: n, height: n } }), t0 = Date.now(), errors = []; page.setDefaultTimeout(1500000);
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (['error', 'warning'].includes(m.type()) && !m.text().includes('404')) errors.push(m.text().slice(0, 500)); });
  await page.goto(server.resolvedUrls.local[0] + 'headless.html');
  await page.waitForFunction(() => window.__galaxySession);
  await page.evaluate(({ preset, n, near }) => {
    const s = window.__galaxySession; s.setScene({ preset }); s.setInstrument({ obs: { freezeDetectorNoise: true } });
    if (near) { const [x, y, z, d] = near.split(',').map(Number); s.setCamera({ mode: 'fly', flyPos: [x, y, z + d], flyQuat: [1, 0, 0, 0], fovYDeg: 40, flyVel: [0, 0, 0] }); }
    s.setCamera({ width: n, height: n });
  }, { preset, n, near });
  for (let i = 0; i < 40; i++) {
    await page.waitForTimeout(15000);
    const t = await page.evaluate(() => { const x = window.__galaxySession.telemetry(); return x && { dust: x.dustAccumulating, vt: globalThis.__vtReady }; });
    console.log(((Date.now() - t0) / 1000).toFixed(0), 's', JSON.stringify(t)); if (t && !t.dust && t.vt !== false && i > 5) break;
  }
  await page.screenshot({ path: out }); console.log('errors', errors.length, errors.slice(0, 6).join('\n'));
} finally { await browser.close(); await server.close(); }
