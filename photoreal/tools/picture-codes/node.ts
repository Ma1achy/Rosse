// Helper of harm.py. `mark <in.png> <out.png> <seed> <strength>` marks a picture; `serve` reads pictures from standard input
// (8 bytes: width, height; then the pixels) and answers one line of JSON each.
//   node --experimental-strip-types tools/picture-codes/node.ts serve
import { readFileSync, writeFileSync } from 'node:fs';
import { chance } from '../../src/picture-codes/bits.ts';
import { markColours, tileSize } from '../../src/picture-codes/mark.ts';
import { decodePng, encodePng } from '../../src/picture-codes/png.ts';
import { readHidden } from '../../src/picture-codes/read.ts';
import { drawTile, spectrum } from '../../src/picture-codes/tile.ts';
import { codeWords } from '../../src/picture-codes/words.ts';

const bytes = (n: number, seed: number) => { const c = chance(seed); return Uint8Array.from({ length: n }, () => c() >>> 24); };
export const layersFor = (seed: number) => ({ core: bytes(60, seed), view: bytes(36, seed + 1000), edits: bytes(40, seed + 2000) });
const hex = (b?: Uint8Array) => b ? Buffer.from(b).toString('hex') : null;

const [, , what, ...a] = process.argv;
if (what === 'mark') {
  const list = JSON.parse(readFileSync(0, 'utf8')) as [string, string, number, number][], said = [];
  for (const [from, to, seed, strength] of list) {
    const p = (await decodePng(readFileSync(from)))!, size = tileSize(p.width, p.height), l = layersFor(seed);
    const t = performance.now(); markColours(p.data, p.width, p.height, drawTile(spectrum(codeWords(l)), size), size, strength);
    said.push([to, performance.now() - t, hex(l.core), hex(l.view), hex(l.edits)]);
    writeFileSync(to, await encodePng(p));
  }
  console.log(JSON.stringify(said));
} else if (what === 'serve') {
  const effort = (a[0] === '1' ? 1 : 0) as 0 | 1;
  let have: Buffer[] = [], n = 0;
  for await (const b of process.stdin) {
    have.push(b as Buffer); n += (b as Buffer).length;
    if (n < 8) continue;
    if (have[0]!.length < 8) have = [Buffer.concat(have)];
    const w = have[0]!.readUInt32LE(0), h = have[0]!.readUInt32LE(4), need = 8 + w * h * 4;
    if (n < need) continue;
    const all = Buffer.concat(have); have = n > need ? [all.subarray(need)] : []; n -= need;
    const t = performance.now(), trace = { guesses: [] as { score: number; sure?: number }[], ms: {} };
    const f = readHidden(new Uint8ClampedArray(all.buffer, all.byteOffset + 8, w * h * 4), w, h, { effort, trace: trace as never });
    console.log(JSON.stringify({ ms: Math.round(performance.now() - t), core: hex(f?.core), view: hex(f?.view), edits: hex(f?.edits), sure: f?.sure ?? 0,
      best: Math.max(0, ...trace.guesses.map(g => g.sure ?? 0)), score: Math.max(0, ...trace.guesses.map(g => g.score)) }));
  }
}
