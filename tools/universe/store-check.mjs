// Keeps and recalls the tiles of a small search in a real browser's store: node tools/universe/store-check.mjs
import { chromium } from '@playwright/test';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createServer } from 'vite';
import { freePort } from '../free-port.mjs';
import { softBrowser } from '../soft-browser.mjs';

const server = await createServer({ root: '.', configFile: false, envFile: false, cacheDir: join(tmpdir(), `vite-store-${process.pid}`), server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
const browser = await softBrowser(chromium), page = await browser.newPage();
try {
  await page.route('**/empty', r => r.fulfill({ contentType: 'text/html', body: '<!doctype html>' }));
  await page.goto(server.resolvedUrls.local[0] + 'empty');
  const r = await page.evaluate(async () => {
    const { keep, recall } = await import('/src/universe/store.ts'), { openCatalogue } = await import('/src/universe/catalogue.ts');
    const at = { cell: [40, 173, 50], offset: [0, 0, 0] }, ask = s => { const t = performance.now(), e = s.around(at, 6, { etaNow: s.cosmology.etaNow, s: 0, origin: at }, 1e11); return [e.count, Array.from(e.name), performance.now() - t]; };
    const a = openCatalogue(), first = ask(a), saved = a.save();
    await keep('old/0', new ArrayBuffer(8), 'old'); const kept = await keep('new/0', saved, 'new'), back = await recall('new/0'), gone = await recall('old/0'), none = await recall('new/9');
    const b = openCatalogue(); b.load(back); const second = ask(b);
    return { kept, bytes: back.byteLength, gone, none, galaxies: first[0], same: JSON.stringify(first[1]) === JSON.stringify(second[1]), firstMs: Math.round(first[2]), secondMs: Math.round(second[2]) };
  });
  console.log(JSON.stringify(r));
  if (!r.kept || r.gone !== null || r.none !== null || !r.same) throw Error('the store does not keep');
} finally { await browser.close(); await server.close(); }
