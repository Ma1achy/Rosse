// Linear pictures of galaxies on a machine without a graphics card (docs/cloud-render.md):
//   node tools/galaxy-real/shoot.mjs OUTPUT_DIR jobs.json [--only REGEX]
// A job: {id, preset, params?, camera?, width, height, pixelScaleArcsec?, stage?, bands: {name: [b, b, b]}, obs?, picture?}.
// Writes ID.BANDSET.f32 (planar float32, nMgy per pixel, 3 x h x w) and ID.json. `picture` also saves the engine's own picture.
// Finished jobs are skipped. The start-up deadline is raised in the served build only, never in the source.
import { chromium } from '@playwright/test';
import { createServer } from 'vite';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { freePort } from '../free-port.mjs';

const args = process.argv.slice(2).filter((a) => a !== '--split'), split = process.argv.includes('--split'), at = args.indexOf('--only'), only = new RegExp(at < 0 ? '.' : args.splice(at, 2)[1]);
const [out, jobFile] = args;
if (!jobFile) throw Error('usage: shoot.mjs OUTPUT_DIR jobs.json [--only REGEX]');
mkdirSync(out, { recursive: true });
const root = fileURLToPath(new URL('../..', import.meta.url)), t0 = Date.now(), since = () => ((Date.now() - t0) / 1000).toFixed(0) + ' s';
const patient = { name: 'patient-start', enforce: 'pre', transform(code, id) {
  if (!id.includes('photometric/gpu/context.ts')) return;
  if (!code.includes('}, 15000)')) throw Error('start-up deadline not found');
  return code.replace('}, 15000)', '}, 900000)');
} };
const server = await createServer({ root, configFile: false, envFile: false, plugins: [patient], cacheDir: join(tmpdir(), 'vite-galaxy-real-' + process.pid),
  define: { __ROSSE_VERSION__: '"0"', __ROSSE_BUILD_SOURCE__: JSON.stringify({ mode: 'development' }) },
  server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null, fs: { strict: false } }, logLevel: 'error' });
await server.listen();
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog',
  '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader', '--no-sandbox'] });
let failed = 0;
try {
  const jobs = JSON.parse(readFileSync(jobFile, 'utf8')).filter((j) => only.test(j.id) && !existsSync(join(out, j.id + '.json')));
  const page = await browser.newPage({ viewport: { width: 256, height: 256 } });
  page.setDefaultTimeout(1500000);
  // The kernels that hand rays on through a buffer lose light here; `--split` puts them back (see docs/objects/galaxy-real.md).
  if (!split) await page.addInitScript(() => { globalThis.__dispatch11 = true; });
  const faults = [];
  page.on('pageerror', (e) => { faults.push(e.message); console.error('page', e.message.slice(0, 800)); });
  page.on('console', (m) => { if (m.type() === 'error' && !m.text().includes('404')) { faults.push(m.text()); console.error('page', m.text().slice(0, 1200)); } });
  await page.goto(`${server.resolvedUrls.local[0]}headless.html?scenario=${jobs[0]?.preset ?? 'spiral'}`);
  await page.waitForFunction(() => window.__galaxySession);
  console.log('session up', since());
  for (const j of jobs) {
    try {
      await page.evaluate((j) => {
        const s = window.__galaxySession;
        s.setScene({ preset: j.preset }); if (j.params) s.setScene({ params: j.params });
        s.setInstrument({ obs: { enableDeepField: false, enableForegroundStars: false, cirrusStrength: 0, freezeDetectorNoise: true, ...j.obs } });
        s.setCamera({ mode: 'orbit', panGal: [0, 0, 0], paDeg: 0, ...j.camera });
      }, j);
      const images = {};
      for (const [name, bandIds] of Object.entries(j.bands ?? {})) {
        const r = await page.evaluate((o) => window.__galaxySession.readback(o), { stage: j.stage ?? 'raster', bandIds, width: j.width, height: j.height, ...(j.pixelScaleArcsec && { pixelScaleArcsec: j.pixelScaleArcsec }) });
        writeFileSync(join(out, `${j.id}.${name}.f32`), Buffer.from(r.b64, 'base64'));
        images[name] = { bandIds, shape: r.shape, unit: r.fluxUnit, pixelScaleArcsec: r.pixelScaleArcsec, stage: r.stage };
        console.log(j.id, name, since());
      }
      if (j.picture) writeFileSync(join(out, j.id + '.png'), Buffer.from(await page.evaluate(() => window.__galaxySession.picture()), 'base64'));
      const state = await page.evaluate(() => structuredClone(window.__galaxySession.state()));
      writeFileSync(join(out, j.id + '.json'), JSON.stringify({ job: j, images, params: state.params, camera: state.camera, distanceMpc: state.obs.distanceMpc }, null, 1));
    } catch (e) { failed++; console.error(j.id, 'FAILED', e.message.slice(0, 1500)); }
  }
} finally { await browser.close(); await server.close(); console.log('done', since()); }
process.exit(failed ? 1 : 0);
