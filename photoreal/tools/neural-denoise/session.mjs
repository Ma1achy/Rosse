// One Chrome page running a built worktree of the renderer, driven from node.
// Files the page writes arrive in memory (take), so nothing half-written reaches disk.
import { chromium } from 'playwright';
import { build, preview } from 'vite';
import { mkdirSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';

export const HOME = '$LAB/tmp/bakeoff/training-data';
const here = import.meta.dirname;

/** Swap text in a source file as it is built; fails if the text is no longer there. */
function patches(list) {
  return { name: 'training-data', enforce: 'pre', load(id) {
    for (const [file, from, to] of list) {
      if (!id.endsWith(file)) continue;
      const a = readFileSync(id.split('?')[0], 'utf8'), b = a.replace(from, to);
      if (a === b) throw Error(`${file} no longer holds ${from}`);
      return file.endsWith('?raw') ? 'export default ' + JSON.stringify(b) : b;
    }
  } };
}

const config = (root, outDir) => ({ root, envDir: false, cacheDir: join(HOME, 'tmp', 'vite'), configLoader: 'runner', logLevel: 'error', build: { outDir, sourcemap: false, emptyOutDir: true } });

/** Build the worktree's renderer into a fresh folder: done before the GPU is asked for. */
export async function bundle(root) {
  mkdirSync(join(HOME, 'tmp'), { recursive: true });
  const outDir = mkdtempSync(join(HOME, 'tmp', 'build-')), cfg = config(root, outDir);
  process.chdir(root);
  await build({ ...cfg, plugins: [
    // Fine steps need more of them than the live hang guard allows.
    patches([['/dust-volume-march.wgsl?raw', 'const DV_MAX_STEPS: u32 = 1024u', 'const DV_MAX_STEPS: u32 = 65536u'],
      ['/gpu/context.ts', ', 15000)', ', 1500000)']])] });
  return outDir;
}

export async function open({ root, software = false, dist }) {
  const own = !dist, outDir = dist ?? await bundle(root), files = new Map();
  let browser, server;
  const close = async () => {
    await browser?.close().catch(() => {});
    await server?.close().catch(() => {});
    if (own) rmSync(outDir, { recursive: true, force: true });
  };
  // A kill from the job's timer must not leave Chrome behind.
  for (const s of ['SIGTERM', 'SIGINT', 'SIGALRM', 'SIGHUP']) process.once(s, () => { close().finally(() => process.exit(143)); });
  try {
    process.chdir(root);
    const sink = { name: 'sink', configurePreviewServer(s) {
      s.middlewares.use('/td-write/', (q, res) => {
        const parts = [];
        q.on('data', x => parts.push(x)).on('end', () => { files.set(q.url.slice(1), Buffer.concat(parts)); res.end('ok'); }).on('error', () => { res.statusCode = 500; res.end('failed'); });
      });
    } };
    server = await preview({ ...config(root, outDir), plugins: [sink], preview: { host: '127.0.0.1', port: 0 } });
    browser = await chromium.launch({ channel: 'chrome', headless: true, args: [...software ? ['--use-webgpu-adapter=swiftshader'] : [], '--enable-unsafe-webgpu', '--ignore-gpu-blocklist',
      '--enable-gpu-rasterization', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
    const page = await browser.newPage({ viewport: { width: 128, height: 128 }, deviceScaleFactor: 2 });
    page.setDefaultTimeout(0);
    page.on('pageerror', e => console.error('page:', e.message));
    page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text().slice(0, 600)); });
    await page.goto(server.resolvedUrls.local[0]);
    await page.waitForFunction(() => window.__galaxyViewer?.getState().lastTelemetry, null, { timeout: software ? 1200000 : 120000 });
    await page.evaluate(src => new Function('return (async()=>{' + src + '})()')(), readFileSync(join(here, 'render-page.js'), 'utf8'));
    return {
      page, close,
      call: (fn, ...args) => page.evaluate(({ fn, args }) => window.__td[fn](...args), { fn, args }),
      take(name) { const b = files.get(name); files.delete(name); if (!b) throw Error('page sent no ' + name); return b; },
      gpu: () => page.evaluate(() => navigator.gpu.requestAdapter().then(a => `${a.info.vendor} ${a.info.architecture} ${a.info.description}`)),
    };
  } catch (e) { await close(); throw e; }
}
