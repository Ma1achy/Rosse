// A real frame of one region through the renderer, on software Vulkan (docs/cloud-render.md):
//   node frame.mjs SHEET/10b.json OUT.f32 [size=256] [zoom=1]
// Run it in a working copy whose connect() start-up deadline is raised. Same region and view as the CPU sheet.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const { buildAndServe } = await import(pathToFileURL(path.resolve('tools/perf/lib.mjs')).href);
const [meta, out, sizeArg, zoomArg] = process.argv.slice(2), m = JSON.parse(fs.readFileSync(meta, 'utf8')), size = Number(sizeArg ?? 256), zoom = Number(zoomArg ?? 1);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a); return a.map(x => x / l); };
const fov = 40, D = m.half / zoom / Math.tan(fov * Math.PI / 360) / m.pc, d = m.dir, eye = m.centre.map((x, a) => x - d[a] * D);
const right = unit(cross(d, Math.abs(d[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0])), up = cross(right, d), start = Date.now(), say = t => console.log(`${((Date.now() - start) / 1000).toFixed(0)} s: ${t}`);
const quat = r => { // rows of a rotation to [x, y, z, w]
  const t = r[0][0] + r[1][1] + r[2][2], w = Math.sqrt(Math.max(0, 1 + t)) / 2;
  if (w > 1e-3) return [(r[2][1] - r[1][2]) / (4 * w), (r[0][2] - r[2][0]) / (4 * w), (r[1][0] - r[0][1]) / (4 * w), w];
  const x = Math.sqrt(Math.max(0, 1 + r[0][0] - r[1][1] - r[2][2])) / 2; return [x, (r[0][1] + r[1][0]) / (4 * x), (r[0][2] + r[2][0]) / (4 * x), 0]; };
const server = await buildAndServe(); say('built');
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM ?? '/opt/pw-browsers/chromium', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--enable-features=Vulkan', '--use-webgpu-adapter=swiftshader', '--use-angle=swiftshader', '--use-vulkan=swiftshader'] });
try {
  const page = await browser.newPage({ viewport: { width: size, height: size } });
  page.setDefaultTimeout(1500000);
  page.on('console', c => { if (c.type() === 'error' || c.type() === 'warning') say(`[page] ${c.text().slice(0, 600)}`); });
  await page.goto(`${server.url}headless.html`);
  await page.waitForFunction(() => window.__galaxySession, undefined, { timeout: 1500000 }); say('session');
  // A left-handed camera flips the scene's x: its rows carry the flip, and the picture comes out mirrored.
  const winding = await page.evaluate(() => window.__galaxySession.state().camera.winding), back = d.map(x => -x);
  const rows = winding < 0 ? [right.map(x => -x), up, back].map(r => [-r[0], r[1], r[2]]) : [right, up, back];
  await page.evaluate(({ eye, q, fov, size }) => { const s = window.__galaxySession; s.setCameraMode('fly'); s.setCamera({ flyPos: eye, flyQuat: q, fovYDeg: fov, width: size, height: size, flyBankRad: 0, nearClip: 1e-5 }); }, { eye, q: quat(rows), fov, size });
  const t = await page.evaluate(async () => {
    const s = window.__galaxySession; let still = 0;
    for (let i = 0; i < 4000 && still < 4; i++) { await new Promise(requestAnimationFrame); const l = s.telemetry(); still = l && !l.dustAccumulating ? still + 1 : 0; }
    return { winding: s.state().camera.winding, mode: s.state().camera.mode, eye: s.state().camera.flyPos };
  });
  say(`settled ${JSON.stringify(t)}`);
  const r = await page.evaluate(({ size }) => window.__galaxySession.readback({ width: size, height: size }), { size });
  const planar = new Float32Array(Uint8Array.from(Buffer.from(r.b64, 'base64')).buffer), n = size * size, rgb = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) rgb[3 * i + c] = planar[c * n + i];
  fs.writeFileSync(out, Buffer.from(rgb.buffer));
  fs.writeFileSync(out.replace(/f32$/, 'json'), JSON.stringify({ size, half: m.half / zoom, ageMyr: m.ageMyr, stars: [] }));
  await page.screenshot({ path: out.replace(/f32$/, 'screen.png') });
  say('done');
} finally { await browser.close(); await server.close(); }
