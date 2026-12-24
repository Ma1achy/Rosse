/**
 * Does this machine give the sums of cases.txt? From photoreal/, after npm ci:
 *   node tools/objects/exact-ground/check.mjs               every sum, TypeScript and WebAssembly, on workers; some seconds
 *   node tools/objects/exact-ground/check.mjs --bundle F    writes one script F with all of it in, for any other engine: qjs --std F, bun F, a page
 */
import { build } from 'esbuild';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { availableParallelism, cpus, tmpdir } from 'node:os';
import { join } from 'node:path';
import { Worker } from 'node:worker_threads';

const here = import.meta.dirname, text = readFileSync(join(here, 'cases.txt'), 'utf8'), wasm = readFileSync(join(here, '../../../src/photometric/body/land/ground.wasm'));
const body = async (entry, platform = 'neutral') => (await build({ stdin: { contents: entry, resolveDir: here, loader: 'ts' }, bundle: true, write: false, format: 'iife', platform, target: 'es2022' })).outputFiles[0].text;
const at = process.argv.indexOf('--bundle');
if (at > 0) {
  writeFileSync(process.argv[at + 1], await body(`import { run } from './run'; run(${JSON.stringify(text)}, (s: string) => (globalThis as any).console.log(s));`));
} else {
  const dir = mkdtempSync(join(tmpdir(), 'ground-')), file = join(dir, 'job.cjs'), t = performance.now();
  writeFileSync(file, await body(`import { one } from './run'; declare const require: any; const { parentPort, workerData } = require('node:worker_threads'); parentPort.on('message', async (j: any) => parentPort.postMessage({ ...j, got: await one(workerData.text, j.world, j.kind, j.wasm ? workerData.wasm : undefined, j.stride) }));`, 'node'));
  const worlds = text.split('\n').filter(l => l.startsWith('world ')).map(l => l.split(' ')[1]), sums = text.split('\n').filter(l => l.startsWith('sums ')).map(l => l.split(' ').slice(1)), jobs = [];
  // Each sum twice in TypeScript, in two orders of reading, and once in WebAssembly.
  for (let world = 0; world < worlds.length; world++) for (let kind = 0; kind < sums[world].length; kind++) for (const [w, stride] of [[false, 7919], [false, 104729], [true, 7919]]) jobs.push({ world, kind, wasm: w, stride });
  const all = jobs.length; let off = 0, reads = 0;
  await Promise.all(Array.from({ length: Math.min(availableParallelism(), 8) }, () => new Promise((done, fail) => {
    const w = new Worker(file, { workerData: { text, wasm } }), next = () => { const j = jobs.shift(); if (j) w.postMessage(j); else { void w.terminate(); done(); } };
    w.on('error', fail);
    w.on('message', ({ got, ...j }) => { reads += got.reads; if (got.sum !== sums[j.world][j.kind]) { off++; console.log(`DIFFERS ${worlds[j.world]} kind ${j.kind} ${j.wasm ? 'wasm' : 'ts'} stride ${j.stride}: ${got.sum}, not ${sums[j.world][j.kind]}`); } next(); });
    next();
  })));
  rmSync(dir, { recursive: true });
  console.log(`${process.arch} ${process.platform} node ${process.version} ${cpus()[0]?.model ?? ''}: ${all - off} of ${all} sums agree, ${(reads / 1e6).toFixed(1)} million reads, ${((performance.now() - t) / 1000).toFixed(1)} s`);
  process.exitCode = off ? 1 : 0;
}
