// Is the tracer still the tracer? node same.ts OLD NEW [views]: draws plain views with two builds of draw/ and compares every byte. Used before each change of draw/ is kept.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { VIEWS } from './views.ts';
const [a, b, names = 'leaf-oak,tree-saguaro,plants'] = process.argv.slice(2), dir = mkdtempSync(tmpdir() + '/same-'); let bad = 0;
for (const n of names.split(',')) { const v = VIEWS[n]!(); v.scene.write(dir + '/s'); const k = { ...v.view, size: [320, 200], spp: 6 }; writeFileSync(dir + '/v', Object.entries(k).map(([q, w]) => `${q} ${Array.isArray(w) ? w.join(' ') : w}`).join('\n')); const o = [a!, b!].map((x, i) => { execFileSync(x, [dir + '/s', dir + '/v', `${dir}/o${i}`]); return readFileSync(`${dir}/o${i}`); }), same = o[0]!.equals(o[1]!); if (!same) bad++; console.log(n, same ? 'same' : 'DIFFERS', o[0]!.length); }
rmSync(dir, { recursive: true }); process.exit(bad ? 1 : 0);
