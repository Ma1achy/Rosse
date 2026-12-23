#!/usr/bin/env node
/**
 * Production verification & hardware timestamp benchmark for volume-layers-neural.wgsl vs volume-layers.wgsl.
 * Run from photoreal/ under GPU_EXCLUSIVE=1 gpulock.sh:
 *   GPU_EXCLUSIVE=1 zsh "$LAB/tmp/gpulock.sh" perl -e 'alarm shift; exec @ARGV' 300 \
 *     node tools/neural-denoise/bench-wgsl.mjs --out "$LAB/tmp/bakeoff/neural-denoise/wgsl_timings.json"
 */
import { chromium } from 'playwright';
import { build, preview } from 'vite';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

let outPath = '$LAB/tmp/bakeoff/neural-denoise/wgsl_timings.json';
for (let i = 2; i < process.argv.length; i++) {
  if (process.argv[i] === '--out') outPath = process.argv[++i];
}

const root = process.cwd();
const tmpBase = '$LAB/tmp/bakeoff/neural-denoise/tmp';
mkdirSync(tmpBase, { recursive: true });
const outDir = mkdtempSync(join(tmpBase, 'prod-bench-'));

// Ordinary production build with NO custom plugins, NO query flags, NO global overrides!
const cfg = {
  root,
  envDir: false,
  cacheDir: join(tmpBase, 'vite-cache'),
  configLoader: 'runner',
  logLevel: 'error',
  build: { outDir, sourcemap: false },
};

const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: [
    '--enable-unsafe-webgpu',
    '--ignore-gpu-blocklist',
    '--enable-gpu-rasterization',
    '--disable-background-timer-throttling',
    '--disable-renderer-backgrounding',
    '--disable-backgrounding-occluded-windows',
  ],
});

let server;
try {
  await build(cfg);
  server = await preview({ ...cfg, preview: { host: '127.0.0.1', port: 0 } });
  // 3024x1890 full-res canvas -> exact 1512x945 half-res volume march!
  const page = await browser.newPage({ viewport: { width: 1512, height: 945 }, deviceScaleFactor: 2 });
  const pageErrors = [];
  page.on('pageerror', (e) => pageErrors.push(e.message));
  await page.goto(server.resolvedUrls.local[0]);
  await page.waitForFunction(() => window.__galaxyViewer?.getState().lastTelemetry, null, { timeout: 90000 });

  const result = await page.evaluate(async () => {
    const v = window.__galaxyViewer;
    const r = window.__galaxyRenderer;
    const d = r.dustVolume ?? r.resources?.dustVolume;
    const dev = r.device;
    const Q = dev.queue;
    const gpuErrors = [];
    dev.addEventListener('uncapturederror', (e) => gpuErrors.push(e.error.message));

    // 1. Verify production defaults BEFORE touching anything!
    const prodDefaults = {
      layeredOn: Boolean(d.layered?.on),
      layeredActive: Boolean(d.layered?.active),
      layersMode: d.layers?.mode ?? 'unknown',
      halfW: d.halfW,
      halfH: d.halfH,
      hasTimestampQuery: dev.features.has('timestamp-query'),
    };

    // Stop RAF loop for deterministic timing
    const origRender = r.render.bind(r);
    r.render = () => v.getState().lastTelemetry;
    const draw = (st, pose) => origRender(st.params, pose, st.obs, false, false, false, undefined, undefined, false, null, true);

    // 2. Verify raw mode (presentMode === 2) switches layered denoiser OFF!
    v.setObs({ presentMode: 2 });
    const stRaw = structuredClone(v.getState());
    draw(stRaw, stRaw.camera);
    await Q.onSubmittedWorkDone();
    const rawModeActive = Boolean(d.layered?.active);

    // Restore normal display mode (presentMode === 0)
    v.setObs({ presentMode: 0, freezeDetectorNoise: true, autoExposure: false, motionBlurStrength: 0 });
    const st = structuredClone(v.getState());
    for (let i = 0; i < 6; i++) {
      draw(st, st.camera);
      await Q.onSubmittedWorkDone();
    }
    const restoredActive = Boolean(d.layered?.active);

    // 3. Hardware timestamp benchmark of the filter passes ONLY (depths + accumulate + resolve) at 1512x945!
    const hasTs = dev.features.has('timestamp-query');
    const qs = hasTs ? dev.createQuerySet({ type: 'timestamp', count: 2 }) : null;
    const rb = hasTs ? dev.createBuffer({ size: 16, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC }) : null;
    const mb = hasTs ? dev.createBuffer({ size: 16, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }) : null;

    async function timeFilterMode(modeName, warmup = 10, iters = 40) {
      d.layers.setMode(modeName);
      d.layers.reset();
      const o = d.obsNow;
      const row = (i) => [o[i], o[i + 1], o[i + 2]];
      const cam = { rows: [row(0), row(4), row(8)], eye: [...d.eye], cx: o[3], cy: o[7], focal: o[49], shift: o[26] };
      const march = [...d.mean, d.layerLight];
      const out = d.half;
      const edges = d.layered.edges;
      const kExt = [o[36], o[37], o[38]];
      const scale = d.layered.scale;

      const msList = [];
      for (let i = 0; i < warmup + iters; i++) {
        // Small synthetic camera shift each frame so reprojection exercises non-trivial motion
        const camI = { ...cam, eye: [cam.eye[0] + i * 1e-4, cam.eye[1] + i * 5e-5, cam.eye[2]] };
        const enc = dev.createCommandEncoder();
        const passDesc = hasTs
          ? { timestampWrites: { querySet: qs, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1 } }
          : undefined;
        const pass = enc.beginComputePass(passDesc);
        d.layers.encode(pass, march, out, camI, edges, kExt, scale);
        pass.end();
        if (hasTs) {
          enc.resolveQuerySet(qs, 0, 2, rb, 0);
          enc.copyBufferToBuffer(rb, 0, mb, 0, 16);
        }
        const t0 = performance.now();
        Q.submit([enc.finish()]);
        await Q.onSubmittedWorkDone();
        const wallMs = performance.now() - t0;
        let gpuMs = wallMs;
        if (hasTs) {
          await mb.mapAsync(GPUMapMode.READ);
          const u64 = new BigUint64Array(mb.getMappedRange());
          gpuMs = Number(u64[1] - u64[0]) / 1e6;
          mb.unmap();
        }
        if (i >= warmup) msList.push(gpuMs);
      }
      msList.sort((a, b) => a - b);
      const med = msList[Math.floor(msList.length / 2)];
      const p90 = msList[Math.floor(msList.length * 0.9)];
      const mean = msList.reduce((a, b) => a + b, 0) / msList.length;
      return {
        mode: modeName,
        halfW: d.halfW,
        halfH: d.halfH,
        samples: msList.length,
        median_ms: Number(med.toFixed(3)),
        mean_ms: Number(mean.toFixed(3)),
        p90_ms: Number(p90.toFixed(3)),
        min_ms: Number(msList[0].toFixed(3)),
        ns_per_texel: Number(((med * 1e6) / (d.halfW * d.halfH)).toFixed(3)),
        history_bytes: d.layers.bytes,
      };
    }

    const handTiming = await timeFilterMode('hand');
    const neuralTiming = await timeFilterMode('neural');
    // Restore default neural mode
    d.layers.setMode('neural');
    return {
      prodDefaults,
      rawModeActive,
      restoredActive,
      handTiming,
      neuralTiming,
      gpuErrors,
    };
  });

  result.pageErrors = pageErrors;
  writeFileSync(resolve(outPath), JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result, null, 2));
} finally {
  await server?.close();
  await browser.close();
  rmSync(outDir, { recursive: true, force: true });
}
