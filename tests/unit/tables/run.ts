import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';

/** Not a test of anything: runs tools that write tables, again and again until a run changes nothing or an hour is over (each stops itself after eight minutes), and prints the tables, packed, for the branch that asked. On that branch only. */
export async function measure(runs: string[][], files: string[]): Promise<string> {
  const near = readFileSync('src/fauna/cast/casts.ts', 'utf8').match(/near-[a-z]+/g) ?? [], read = () => files.map(f => readFileSync(f, 'utf8')), t0 = Date.now(); let bad = '';
  for (const run of runs) for (let i = 0; i < 30 && Date.now() - t0 < 60 * 60e3; i++) {
    const was = read().join(), args = run.flatMap(w => w === 'NEAR' ? [...new Set(near)] : [w]), code = await new Promise<number | null>(ok => { const p = spawn(process.execPath, ['--max-old-space-size=4000', 'tools/fauna/run.mjs', ...args], { stdio: ['ignore', 'inherit', 'inherit'] }); p.on('close', ok); });
    if (code !== 0) { bad += `${run.join(' ')}: ${code}\n`; break; }
    if (read().join() === was) break;
  }
  files.forEach((f, i) => { const s = gzipSync(read()[i]!, { level: 9 }).toString('base64'), n = Math.ceil(s.length / 900); for (let k = 0; k < n; k++) process.stdout.write(`TABLE ${f} ${k} ${n} ${s.slice(900 * k, 900 * (k + 1))}\n`); });
  return bad;
}
