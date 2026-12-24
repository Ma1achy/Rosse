// Pictures of the ground by the real pass, one after another, in software graphics or on the chip: node tools/body/descent.mjs OUT SHOT.json FRAMES. A shot: tests/body/descent.ts.
import { chromium } from '@playwright/test';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const [out, shot, frames] = process.argv.slice(2);
if (process.env.SOFTWARE !== '1') throw Error('only in software graphics: on the chip these pictures go through the guard (capture.mjs)');
const server = await createServer({ root: fileURLToPath(new URL('../..', import.meta.url)), configFile: false, envFile: false, logLevel: 'error', cacheDir: join(tmpdir(), `vite-descent-${process.pid}`), server: { host: '127.0.0.1', port: 0, hmr: false, watch: null, fs: { strict: false } } });
let browser;
try {
  await server.listen(); mkdirSync(out, { recursive: true });
  browser = await chromium.launch({ channel: 'chrome', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--use-webgpu-adapter=swiftshader'] });
  const page = await browser.newPage(), url = server.resolvedUrls.local[0];
  page.on('console', m => { if (m.type() === 'error') console.log('page:', m.text().slice(0, 300)); });
  await page.route('**/blank', r => r.fulfill({ contentType: 'text/html', body: '<!doctype html>' }));
  await page.goto(url + 'blank');
  console.log('ready', JSON.stringify(await page.evaluate(async s => { globalThis.shot = await (await import('/tests/body/descent.ts')).open(s); return shot.settle(); }, JSON.parse(readFileSync(shot, 'utf8')))));
  for (let n = 0; n < +(frames ?? 1); n++) {
    const t = performance.now(), { rgba, height, made } = await page.evaluate(() => shot.next());
    writeFileSync(join(out, `${String(n).padStart(4, '0')}.png`), Buffer.from(rgba, 'base64'));
    console.log(JSON.stringify({ n, height: +height.toPrecision(4), late: made.late, read: made.read, coarser: made.coarser, texelPx: +made.texelPx.toFixed(2), onCard: made.onCard, pages: made.pages, s: +((performance.now() - t) / 1000).toFixed(1) }));
  }
  console.log('errors', JSON.stringify(await page.evaluate(() => shot.errors.slice(0, 4))));
} finally { await browser?.close(); await server.close(); }
