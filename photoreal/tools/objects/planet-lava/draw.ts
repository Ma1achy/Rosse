// Draws the pictures: node draw.ts name[,name] [--scale 0.4] [--ss 2] [--out dir]. Maps are kept in <out>/cache.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { done, parfor } from './pool.ts';
import { VIEWS } from './views.ts';
const arg = (k: string, d: string) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1]! : d; };
export interface Ctx { scale: number; ss: number; out: string; opt: string; par: typeof parfor; log: (s: string) => void; keep: (name: string, spec: unknown, make: () => Float32Array[]) => Float32Array[] }
const out = arg('out', 'out'); mkdirSync(out + '/cache', { recursive: true });
/** Solved maps are pure functions of their spec, so they can be kept on disk. */
const keep: Ctx['keep'] = (name, spec, make) => {
  const f = `${out}/cache/${name}-${createHash('sha1').update(JSON.stringify(spec)).digest('hex').slice(0, 12)}.bin`; if (!existsSync(f)) { const a = make(), head = Buffer.alloc(4 + a.length * 4); head.writeUInt32LE(a.length, 0); a.forEach((x, i) => head.writeUInt32LE(x.length, 4 + i * 4)); writeFileSync(f, Buffer.concat([head, ...a.map(x => Buffer.from(x.buffer as ArrayBuffer, x.byteOffset, x.byteLength))])); return a; }
  const b = readFileSync(f), k = b.readUInt32LE(0), r: Float32Array[] = []; let o = 4 + k * 4; for (let i = 0; i < k; i++) { const n = b.readUInt32LE(4 + i * 4), a = new Float32Array(new SharedArrayBuffer(n * 4)); new Uint8Array(a.buffer).set(b.subarray(o, o + n * 4)); o += n * 4; r.push(a); } return r;
};
for (const name of process.argv[2]!.split(',')) { const t0 = performance.now(), v = VIEWS[name]; if (!v) throw new Error('no view ' + name); await v({ scale: +arg('scale', '1'), ss: +arg('ss', '2'), out, opt: arg('opt', ''), par: parfor, keep, log: s => console.log(`${name} ${((performance.now() - t0) / 1000).toFixed(1)}s ${s}`) }, name); }
done();
