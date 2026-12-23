// Draws the pictures: node draw.ts name[,name] [--scale 0.4] [--ss 2] [--out dir]. Solved pages are kept in <out>/cache, keyed by their recipe.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { done, parfor } from '../planet-lava/pool.ts';
import { PLANES, type Patch } from '../landforms/patch.ts';
import { VIEWS } from './views.ts';
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
export interface Ctx { scale: number; ss: number; out: string; par: typeof parfor; log: (s: string) => void; page: (name: string, version: number, make: () => Patch | Promise<Patch>) => Promise<Patch> }
const GROW = new URL('./grow.ts', import.meta.url).href, out = arg('out', 'out'); mkdirSync(out + '/cache', { recursive: true });
const page: Ctx['page'] = async (name, version, make) => {
  const f = `${out}/cache/${name}-${version}.page`; if (!existsSync(f)) { const p = await make(); await parfor(GROW, 'openRows', { p }, p.n, 32); writeFileSync(f, Buffer.concat([Buffer.from(new Float64Array([p.n, p.size]).buffer), ...PLANES.map(k => Buffer.from(p[k].buffer as ArrayBuffer, p[k].byteOffset, p[k].byteLength))])); return p; }
  const b = readFileSync(f), n = b.readDoubleLE(0), p = { n, size: b.readDoubleLE(8) } as Patch; PLANES.forEach((k, i) => { const a = new Float32Array(new SharedArrayBuffer(n * n * 4)); new Uint8Array(a.buffer).set(b.subarray(16 + i * n * n * 4, 16 + (i + 1) * n * n * 4)); p[k] = a; }); return p;
};
for (const name of process.argv[2]!.split(',')) { const t0 = performance.now(), v = VIEWS[name]; if (!v) throw new Error('no view ' + name + ' of ' + Object.keys(VIEWS)); await v({ scale: +arg('scale', '1'), ss: +arg('ss', '2'), out, par: parfor, page, log: s => console.log(`${name} ${((performance.now() - t0) / 1000).toFixed(1)}s ${s}`) }, name); }
done();
