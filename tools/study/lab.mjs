// The engine's own shader of a studied nebula beside the old program's picture, light by light:
//   node tools/study/lab.mjs NAME OLD.f32 OUT.f32 CHANNELS [steps, 0: as the old one] [directions radii of a planetary nebula's grid, 256 128]
// OLD: the old picture's floats, W x W x CHANNELS. Draws the same view with parallel rays in software WebGPU and prints, for each light, the
// ratio of the totals, the mean difference and the mean difference after a blur of 2 pixels, all over the old one's total.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { chromium } from '@playwright/test';
import { createServer } from 'vite';
import { softBrowser } from '../soft-browser.mjs';
import { freePort } from '../free-port.mjs';
const [, , name, oldFile, out, channels, steps = '0', dirs = '256', radii = '128'] = process.argv, root = path.resolve(import.meta.dirname, '../..'), K = +channels;
const raw = fs.readFileSync(oldFile), old = new Float32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length)), W = Math.round(Math.sqrt(old.length / K));
const server = await createServer({ root, configFile: false, envFile: false, logLevel: 'error', cacheDir: path.join(os.tmpdir(), `vite-study-${process.pid}`), server: { host: '127.0.0.1', port: await freePort(), strictPort: true, hmr: false, watch: null }, optimizeDeps: { noDiscovery: true, include: [] }, appType: 'custom' });
server.middlewares.use('/lab-page', (_, s) => { s.setHeader('content-type', 'text/html'); s.end('<!doctype html>'); });
await server.listen();
const browser = await softBrowser(chromium), page = await browser.newPage(); page.setDefaultTimeout(1200000);
page.on('console', m => console.log(m.text())); await page.goto(`http://127.0.0.1:${server.config.server.port}/lab-page`);
const r = await page.evaluate(async a => (await import('/tools/study/job.ts')).draw(...a), [name, W, K, +steps, [+dirs, +radii]]);
await browser.close(); await server.close();
const b = Buffer.from(r.b64, 'base64'), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); for (let i = 0; i < a.length; i++) a[i] *= r.scale[i % K];
fs.writeFileSync(out, Buffer.from(a.buffer));
const blur = (x, c) => { const g = [.054, .244, .403, .244, .054]; let p = Float64Array.from({ length: W * W }, (_, i) => x[K * i + c]); for (const st of [1, W]) p = p.map((_, i) => g.reduce((t, w, k) => { const x0 = i % W, q = i + (k - 2) * st; return t + w * (q < 0 || q >= W * W || (st === 1 && (x0 + k - 2 < 0 || x0 + k - 2 >= W)) ? 0 : p[q]); }, 0)); return p; };
console.log(`${name} ${W} x ${W}`);
for (let c = 0; c < K; c++) { let A = 0, B = 0, D = 0, E = 0; for (let i = c; i < a.length; i += K) { A += a[i]; B += old[i]; D += Math.abs(a[i] - old[i]); } if (!(B > 0)) continue; const p = blur(a, c), q = blur(old, c); for (let i = 0; i < p.length; i++) E += Math.abs(p[i] - q[i]); console.log(`${r.names[c].padEnd(16)} total ${(A / B).toFixed(4)}  difference ${(D / B).toFixed(4)}  blurred ${(E / B).toFixed(4)}`); }
