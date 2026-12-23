// node draw.ts name[,name] [--k 0.5] [--ss 2] [--n 512] [--out dir] [--linear]   draws named views; --frames N --fps 24 makes a numbered series.
import { mkdirSync, writeFileSync } from 'node:fs';
import { writePng } from '../planet-surfaces/png.ts';
import { balance, develop, glare, level } from './develop.ts';
import { done } from './pool.ts';
import { prepare, render } from './scene.ts';
import { VIEWS } from './views.ts';
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; }, has = (k: string) => process.argv.includes('--' + k), dir = arg('out', 'out'), N = +arg('frames', '1'), fps = +arg('fps', '24'); mkdirSync(dir, { recursive: true });
for (const name of process.argv[2]!.split(',')) {
  const v = VIEWS[name]; if (!v) throw new Error('no view ' + name); const t0 = performance.now(), s = await prepare(v, { k: +arg('k', '1'), ss: +arg('ss', '2'), n: +arg('n', '512'), log: has('log') }); let mid = 0;
  for (let f = 0; f < N; f++) { const fr = await render(s, v.t + f / fps, has('log')), I = { W: fr.cam.W, H: fr.cam.H, rgb: fr.rgb }, G = glare(I); if (!mid) mid = Math.max(level(G, 0.5), 0.12 * level(G, 0.98)) / 2 ** ((v.ev ?? 0) - 0.1); const p = `${dir}/${name}${N > 1 ? '-' + String(f).padStart(4, '0') : ''}`; writePng(p + '.png', I.W, I.H, develop(G, mid, balance(s.sky.light, s.sky.sun[2], v.wb ?? 0.9, v.warm ?? 1))); if (has('linear')) writeFileSync(p + '.f32', Buffer.from(I.rgb.buffer as ArrayBuffer, 0, 12 * I.W * I.H)); }
  console.log(name, 'Hs', s.sea.Hs.toFixed(2), 'm,', ((performance.now() - t0) / 1000).toFixed(1), 's');
}
done();
