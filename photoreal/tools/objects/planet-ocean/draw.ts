// node draw.ts name[,name] [--k 0.5] [--ss 2] [--n 512] [--out dir] [--tier 0|1|2] [--linear] [--set '{"sunEl":30}']   draws named views; --frames N --fps 24 makes a numbered series.
import { gzipSync } from 'node:zlib';
import { mkdirSync, writeFileSync } from 'node:fs';
import { writePng } from '../planet-surfaces/png.ts';
import { balance, develop, glare, level } from './develop.ts';
import { done } from './pool.ts';
import { prepare, render, trough } from './scene.ts';
import { VIEWS } from './views.ts';
/** Radiance picture (shared exponent, 1 % steps) of the light before glare and film, over the star's irradiance. */
function hdr(a: Float32Array, W: number, H: number): Buffer { const b = Buffer.alloc(4 * W * H); for (let i = 0; i < W * H; i++) { const m = Math.max(a[3 * i]!, a[3 * i + 1]!, a[3 * i + 2]!); if (m < 1e-30) continue; const e = Math.ceil(Math.log2(m) + 1e-9), k = 256 / 2 ** e; for (let c = 0; c < 3; c++) b[4 * i + c] = Math.max(0, Math.min(255, a[3 * i + c]! * k)); b[4 * i + 3] = e + 128; } return gzipSync(Buffer.concat([Buffer.from(`#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y ${H} +X ${W}\n`), b])); }
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; }, has = (k: string) => process.argv.includes('--' + k), dir = arg('out', 'out'), N = +arg('frames', '1'), fps = +arg('fps', '24'); mkdirSync(dir, { recursive: true });
for (const name of process.argv[2]!.split(',')) {
  const v0 = VIEWS[name]; if (!v0) throw new Error('no view ' + name); const v = { ...v0, ...JSON.parse(arg('set', '{}')) } as typeof v0; const t0 = performance.now(), s = await prepare(v, { k: +arg('k', '1'), ss: +arg('ss', '2'), n: has('n') ? +arg('n', '512') : undefined, tier: +arg('tier', '0'), log: has('log') }); let mid = 0; const start = v.low && N === 1 ? await trough(s, v.t) : v.t;
  for (let f = 0; f < N; f++) { const fr = await render(s, start + f / fps, has('log')), I = { W: fr.cam.W, H: fr.cam.H, rgb: fr.rgb }, G = glare(I); if (!mid) mid = Math.max(level(G, 0.5), 0.12 * level(G, 0.98)) / 2 ** ((v.ev ?? 0) - 0.1); const p = `${dir}/${arg('as', name)}${N > 1 ? '-' + String(f).padStart(4, '0') : ''}`; writePng(p + '.png', I.W, I.H, develop(G, mid, balance(s.sky.light, s.sky.sun[2], v.wb ?? 0.9, v.warm ?? 1))); if (has('linear')) writeFileSync(p + '.hdr.gz', hdr(I.rgb, I.W, I.H)); }
  console.log(name, 'Hs', s.sea.Hs.toFixed(2), 'm,', ((performance.now() - t0) / 1000).toFixed(1), 's');
}
done();
