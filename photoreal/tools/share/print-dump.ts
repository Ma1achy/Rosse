// Prints designs on raw RGBA pictures, or reads them: npx vite-node tools/share/print-dump.ts jobs.json
//   { make: [{ in, w, h, out, design, name, scene }], read: [{ in, w, h, scene }] } -> prints one JSON line with sizes and what was read
import { readFileSync, writeFileSync } from 'node:fs';
import { addressKey } from '../../src/share/address';
import { print, type Design } from '../../src/share/print';
import { readPicture } from '../../src/share/incoming';
import { EXAMPLES } from '../../src/share/scenes';

type Job = { in: string; w: number; h: number; scene: number; out?: string; design?: Design; name?: string };
const jobs = JSON.parse(readFileSync(process.argv[2]!, 'utf8')) as { make?: Job[]; read?: Job[] };
const load = (j: Job) => ({ w: j.w, h: j.h, data: new Uint8ClampedArray(readFileSync(j.in)) });
const made = (jobs.make ?? []).map(j => { const p = print(load(j), { design: j.design!, name: j.name!, short: EXAMPLES[j.scene]!.short! }); writeFileSync(j.out!, p.data); return [p.w, p.h]; });
const read = (jobs.read ?? []).map(j => { const t = performance.now(), got = readPicture(load(j)); return { got: !got ? 'none' : addressKey(got.short?.at ?? {}) === addressKey(EXAMPLES[j.scene]!.short!.at) ? 'right' : 'WRONG', ms: Math.round(performance.now() - t) }; });
console.log(JSON.stringify({ made, read }));
