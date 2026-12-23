// node match.mjs PROGRAM WEATHERDIR LAND.f32 [TMP]: compiles the page passes in software WebGPU and holds them against the Rust code, in several kinds of weather.
import { execFileSync } from 'node:child_process'; import { readFileSync, mkdirSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { run } from './gpu.mjs';
const [prog, dir, land, tmp = tmpdir() + '/pc-wgsl'] = process.argv.slice(2), here = new URL('.', import.meta.url).pathname; mkdirSync(tmp, { recursive: true });
const code = readFileSync(here + 'column.wgsl', 'utf8') + readFileSync(here + 'shadow.wgsl', 'utf8'), rd = n => { const b = readFileSync(`${tmp}/${n}.f32`); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const LAY = [0, 3, 12, 6], tau = (a, o) => LAY.reduce((s, l) => s + a[o + l + 2] * (a[o + l + 1] - a[o + l]), 0), light = t => t / (t + 7.7); let bad = 0;
for (const [name, lon, lat, half, size] of [['stratocumulus', -96, -45, 60, 64], ['trade cumulus', -68, 7.5, 12, 64], ['storms', 97.3, 9, 160, 64], ['front', -118, -50, 400, 64]]) {
  execFileSync(prog, ['wgsl', '--out', dir, '--land', land, '--lon', lon, '--lat', lat, '--half', half, '--size', size, '--to', tmp].map(String), { stdio: ['ignore', 'ignore', 'ignore'] });
  const U = rd('uniform'), size_ = size, nx = 40, nz = 12, want = rd('columns'), page = rd('page'), span = rd('spans'), star = rd('star'), sides = [8, 32, 128].map(b => Math.floor(size_ / b) + 1), nsp = sides.reduce((s, m) => s + 16 * m * m, 0), g = Math.ceil(size / 8);
  const base = [{ data: U, kind: 'uniform' }, { data: rd('fine'), kind: 'read' }, { data: rd('land'), kind: 'read' }];
  const a = await run(code, [['pages', g, g]], [...base, { data: new Float32Array(want.length), kind: 'write' }, { data: new Float32Array(nsp), kind: 'write' }, { data: new Float32Array(nx * nx * nz + 1), kind: 'write' }]);
  let d = 0, m = 0, far = 0, worst = 0; const n = size * size, got = a.out[0]; for (let i = 0; i < n; i++) { const x = light(tau(want, i * 24)), y = light(tau(got, i * 24)), e = Math.abs(x - y); d += e; m += x; if (e > .02) far++; worst = Math.max(worst, e); }
  const down = []; for (let k = 0; k < nz - 1; k++) down.push(['lower', 1], ['fill', Math.ceil(nx / 8), Math.ceil(nx / 8)]);
  const b = await run(code, [['clear0', Math.ceil(sides[0] / 8), Math.ceil(sides[0] / 8)], ['clear1', 1, 1], ['clear2', 1, 1], ['widen', Math.ceil(sides[0] / 8), Math.ceil(sides[0] / 8), 3], ...down], [...base, { data: page, kind: 'write' }, { data: new Float32Array(nsp), kind: 'write' }, { data: new Float32Array(nx * nx * nz + 1), kind: 'write' }]);
  let ws = 0, o = 0, q = 0; for (const M of sides) { o += 8 * M * M; for (let i = 0; i < 8 * M * M; i++) ws = Math.max(ws, Math.abs(b.out[1][o + i] - span[q + i]) / Math.max(1, Math.abs(span[q + i]))); o += 8 * M * M; q += 8 * M * M; }
  let ds = 0, mx = 0, mm = 0; for (let i = 0; i < nx * nx * nz; i++) { const x = Math.exp(-.16 * star[i]), y = Math.exp(-.16 * b.out[2][i]); ds += Math.abs(x - y); mx = Math.max(mx, Math.abs(x - y)); mm += 1 - x; }
  const ok = d / n < .004 && far / n < .03 && ws < 1e-5 && ds / (nx * nx * nz) < .002; bad += !ok;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: light of a column differs by ${(d / n).toFixed(5)} of ${(m / n).toFixed(3)}, ${(100 * far / n).toFixed(2)} % of texels by over .02, worst ${worst.toFixed(3)}; clear table ${ws.toExponential(1)}; star light ${(ds / (nx * nx * nz)).toFixed(5)} (worst ${mx.toFixed(3)}) of ${(mm / (nx * nx * nz)).toFixed(3)}`);
}
process.exit(bad ? 1 : 0);
