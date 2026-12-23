// Keeps the live renderer open on headless.html and runs page scripts sent to it, so a machine without a graphics card
// compiles the shaders once.
//   LIVE_DIR=<out> node tools/observer/live.mjs [width height]     then   node tools/observer/send.mjs script.js '<json>'
// HARDWARE=1 uses the machine's own GPU. SAMPLES=n stops the march's running mean after n of its 16 frames (drafts).
// The page scripts see `session` (RendererSession) and the helpers of page.js.
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = fileURLToPath(new URL('.', import.meta.url)), root = join(here, '../..');
const DIR = process.env.LIVE_DIR ?? join(tmpdir(), 'live');
const PORT = +(process.env.LIVE_PORT ?? 9341), W = +(process.argv[2] ?? 256), H = +(process.argv[3] ?? 160);
mkdirSync(DIR, { recursive: true });
process.chdir(root);
const { chromium } = createRequire(import.meta.url)('@playwright/test');
const { build, preview } = await import('vite');
const dist = mkdtempSync(join(tmpdir(), 'live-'));
const swap = (id, a, b) => {
  const s = readFileSync(id.split('?')[0], 'utf8'), t = s.replace(a, b);
  if (s === t) throw Error(`nothing to patch in ${id}`);
  return t;
};
const cfg = {
  root, logLevel: 'error', build: { outDir: dist, emptyOutDir: true, sourcemap: false, target: 'es2022', minify: false },
  plugins: [{ name: 'live', enforce: 'pre', load(id) {
    // Software start-up is slow; the scripts need the session itself and draw frames when they want.
    if (id.endsWith('/gpu/context.ts')) return swap(id, 'resolve(); }, 15000)', 'resolve(); }, 900000)');
    if (process.env.SAMPLES && id.endsWith('/photometric/dust-volume.ts')) return swap(id, 'export const DV_ACC_FRAMES = 16;', `export const DV_ACC_FRAMES = ${+process.env.SAMPLES};`);
    if (id.endsWith('/src/headless.ts')) return `import * as liveFall from './photometric/observer/fall';\n${swap(id, "session.renderer.setProfiling('headless', true);", '(window as any).__live = session; (window as any).__fall = liveFall; session.scriptedRafActive = true;')}`;
  } }],
};
await build(cfg);
const server = await preview({ ...cfg, preview: { host: '127.0.0.1', port: 0 } });
const exe = '/opt/pw-browsers/chromium';
const browser = await chromium.launch({
  executablePath: existsSync(exe) ? exe : undefined, channel: existsSync(exe) ? undefined : 'chrome', headless: !process.env.HARDWARE,
  args: process.env.HARDWARE ? ['--enable-unsafe-webgpu', '--enable-webgpu-developer-features'] :
    ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan',
      '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'],
});
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.setDefaultTimeout(0);
page.on('pageerror', e => console.log('pageerror', e.message));
page.on('console', m => console.log(m.type(), m.text().slice(0, 3000)));
await page.exposeFunction('__put', (n, x) => writeFileSync(join(DIR, n), Buffer.from(x, 'base64')));
await page.goto(`${server.resolvedUrls.local[0]}headless.html${process.env.QUERY ?? ''}`);
await page.waitForFunction(() => window.__live?.renderer);
let turn = Promise.resolve();     // one script at a time
const http = createServer((q, r) => {
  let t = '';
  const stop = q.url === '/stop';
  q.on('data', x => t += x).on('end', () => { turn = turn.then(async () => {
    const t0 = Date.now(), out = (o) => r.end(`${JSON.stringify({ s: (Date.now() - t0) / 1000, ...o })}\n`);
    if (stop) { out({}); await browser.close(); await server.close(); rmSync(dist, { recursive: true, force: true }); process.exit(0); }
    try {
      const { src, args } = JSON.parse(t);
      out({ v: await page.evaluate(({ src, args }) => new Function('args', `return (async () => {${src}\n})()`)(args), { src: readFileSync(join(here, 'page.js'), 'utf8') + src, args }) });
    } catch (e) { out({ error: e.message.slice(0, 3000) }); }
  }); });
}).listen(PORT, '127.0.0.1', () => console.log('ready', dist));
http.requestTimeout = http.headersTimeout = http.timeout = 0;
