// Opens places by name in a real headless browser as far as "the ground stands", and draws nothing: node tools/page/open-place.mjs [name ...]
// Playwright's headless shell on its software adapter, the graphics chip refused (soft-browser.mjs). The world is given to the living planet's own code as the renderer gives it when it is
// shown; the map comes from the real worker. What it does not test is the renderer's part: that a shown world is handed on.
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { chromium } from '@playwright/test';
import { createServer } from 'vite';
import { softBrowser } from '../soft-browser.mjs';

const root = resolve(import.meta.dirname, '../..'), dir = mkdtempSync(join(tmpdir(), 'open-place-')), names = process.argv.slice(2), ids = names.length ? names : ['place-l-meadow', 'ground-valley', 'ground-mars'];
const server = await createServer({ root, configFile: false, envFile: false, logLevel: 'error', cacheDir: join(dir, 'vite'), server: { host: '127.0.0.1', port: 0, hmr: false, watch: null }, optimizeDeps: { noDiscovery: true } });
let bad = 0, browser;
try {
  await server.listen(); const { port } = server.httpServer.address(), url = `http://127.0.0.1:${port}/open-place`;
  browser = await softBrowser(chromium);
  for (const id of ids) {
    const page = await browser.newPage(); page.on('pageerror', e => console.log(`  ${id}: ${e.message}`.slice(0, 300)));
    await page.route(url, r => r.fulfill({ contentType: 'text/html', body: '<!doctype html>' })); await page.goto(url);
    const got = await page.evaluate(async id => {
      const [{ namedPlace, stands }, { LivingStore }, { broadAt, viewOf }, { systemFrames }, { oldView }] = await Promise.all(['/src/ui/by-name.ts', '/src/photometric/body/living/living.ts', '/src/ground/makers.ts', '/src/photometric/body/scene.ts', '/src/alien/places.ts'].map(x => import(x)));
      const adapter = await navigator.gpu.requestAdapter(), device = await adapter.requestDevice(), n = namedPlace(id); if (!n) return { error: 'no such name' };
      await n.soon(); const scene = n.make(0n), w = scene.spheres.find(s => s.id === 'world'), waited = !stands(scene), from = performance.now();
      const up = n.up(scene), eye = w.position.map((x, i) => x + up[i] * (w.radiusM + 3e4)), living = new LivingStore(device, () => {});
      // Before it is shown nothing makes its map.
      await new Promise(r => setTimeout(r, 1500)); const alone = stands(scene);
      living.choose({ order: scene.spheres, eyeKm: scene.spheres.map(s => s.position.map((x, i) => (x - eye[i]) / 1e3)) });
      while (!stands(scene)) { if (performance.now() - from > 180000) return { waited, alone, error: 'its ground did not come in 180 s' }; await new Promise(r => setTimeout(r, 50)); }
      const mapS = (performance.now() - from - 1500) / 1e3, at = performance.now(), c = n.camera(scene, 1), pageMs = performance.now() - at, g = systemFrames(scene).solid.find(s => s.ground.id.endsWith('/world/ground')), l = Math.hypot(...c.place.at.offset);
      // The old eye need not stand over the middle of its place: the land right under it counts. A giant has none: there the height is the picture's own.
      const place = w.land?.place, old = place ? place.alien ? oldView(place.alien) : viewOf(place.maker) : null, over = l - g.radius - (g.height?.(c.place.at.offset.map(x => x / l)) ?? 0), wanted = old ? old.eye[2] - broadAt(place.maker, old.eye.slice(0, 2))[0] : over;
      return { waited, alone, mapS, pageMs, over, wanted, land: !!place };
    }, id);
    const ok = !got.error && Math.abs(got.over - got.wanted) < 0.1; if (!ok) bad++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${id}: ${got.error ?? `${got.waited ? `waited; standing before it was shown: ${got.alone}; map after ${got.mapS.toFixed(1)} s` : 'no map to wait for'}${got.land ? '' : '; no land here'}; camera ${got.pageMs.toFixed(0)} ms on the page; eye ${got.over.toFixed(2)} m over the land, wanted ${got.wanted.toFixed(2)}`}`);
    await page.close();
  }
} finally { await browser?.close(); await server.close(); rmSync(dir, { recursive: true, force: true }); }
process.exit(bad ? 1 : 0);
