// The same moments in WebAssembly as natively, reached by a jump, by waiting and backwards. Run `sh web.sh`.
import { readFileSync } from 'node:fs';
const { instance: { exports: e } } = await WebAssembly.instantiate(readFileSync(process.argv[2]), { env: { land: () => { throw new Error('the page must not be asked for ground'); } } });
let bad = 0;
for (const line of readFileSync(process.argv[3], 'utf8').trim().split('\n')) {
  const [kind, year, seed, want] = line.split(' ');
  const got = [0, 1, 2].map((how) => BigInt.asUintN(64, e.fingerprint(+kind, BigInt(year), BigInt(seed), how)).toString(16).padStart(16, '0'));
  const ok = got.every((g) => g === want); bad += !ok;
  console.log(ok ? 'same ' : 'OTHER', ['herd', 'hunt', 'flock', 'leaves', 'gust'][kind], 'year', year, want, ok ? '' : got.join(' '));
}
process.exit(bad ? 1 : 0);
