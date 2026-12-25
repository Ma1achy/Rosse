// Pieces of the home coast as the page's maker gives them, coarse to fine, and how long each takes. node coast.mts KIND
import { writeFileSync } from 'node:fs';
import { madeWorld, onOld } from '../../src/photometric/body/land/made.ts';
import { madeHeights, madePage } from '../../src/photometric/body/land/made-page.ts';
import { CELLS, faceOf, texelM } from '../../src/photometric/body/land/cube.ts';
import { EAST, NORTH, SITE, type Home } from '../../src/land-makers/one-world/ground.ts';
const kind = process.argv[2] as Home, R = 6.371e6, m = madeWorld(kind, R), t = () => performance.now() / 1e3;
const place = (x: number, y: number) => { const l = Math.hypot(x, y) / R, k = Math.sin(l) / l, q = Math.cos(l); return onOld([0, 1, 2].map(i => SITE[i]! * q + (EAST[i]! * x + NORTH[i]! * y) / R * k) as never); };
for (const [level, n, x, y] of [[11, 640, 6e3, -1e4], [13, 768, 6500, -20000], [16, 1024, 8300, -23300], [17, 1024, 8080, -22980]] as const) {
  const t0 = t(), f = faceOf(place(x, y)), half = CELLS / 2 * 2 ** level, X = Math.round((f.u + 1) * half - n / 2), Y = Math.round((f.v + 1) * half - n / 2), s = madeHeights(m, f.face, level, X, Y, n, n) as unknown as { h: Float64Array; sent: Float32Array; second: Float32Array };
  const o = new Float32Array(5 * n * n); for (let i = 0; i < n * n; i++) { o[5 * i] = s.h[i]!; o.set(s.sent.subarray(3 * i, 3 * i + 3), 5 * i + 1); o[5 * i + 4] = s.second[i]!; }
  writeFileSync(`out/${kind}-${level}.f32`, o); writeFileSync(`out/${kind}-${level}.json`, JSON.stringify({ face: f.face, level, X, Y, n })); console.log(kind, 'level', level, 'texel', texelM(R, level).toFixed(2), 'm,', n, 'a side:', (t() - t0).toFixed(1), 's; under the sea', (s.h.filter(h => h < 0).length / n / n).toFixed(3));
}
