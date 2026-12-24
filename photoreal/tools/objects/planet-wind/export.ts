// Writes the wind as plain arrays for jobs in other languages.
//   node export.ts globe earth 7 1024 0 out.f32         -> lon-lat grid, rows from the south, columns from longitude 0
//   node export.ts patch earth 7 512 0 out.f32 -40 33 20000 10   -> square page, half size in m, height in m, with gusts
// Six float32 a texel: east, north, up (m/s), friction speed (m/s), surface minus air temperature sign as 1/L (1/m), cold pool 0..1.
import { writeFileSync } from 'node:fs';
import { BODIES, Wind, eastNorth, lonlat, windOut } from './wind.ts';
import { type V3, basis, dot, unit } from '../planet-surfaces/core.ts';
const [, , kind, name, seed, size, time, path, lon = '0', lat = '0', half = '10000', z = '10'] = process.argv, n = +size!, w = new Wind(BODIES[name!]!, +seed!), o = windOut();
const ny = kind === 'globe' ? n / 2 : n, out = new Float32Array(n * ny * 6), c = lonlat(+lon, +lat), [ax, ay] = kind === 'globe' ? basis(c) : eastNorth(c), dx = 2 * +half / n;
for (let j = 0; j < ny; j++) for (let i = 0; i < n; i++) {
  let d: V3; if (kind === 'globe') { d = lonlat((i + 0.5) / n * 360, (j + 0.5) / ny * 180 - 90); w.mean(d, +time!, o); } else { const x = (i + 0.5) * dx - +half, y = (j + 0.5) * dx - +half; d = unit([c[0] + (ax[0] * x + ay[0] * y) / w.b.R, c[1] + (ax[1] * x + ay[1] * y) / w.b.R, c[2] + (ax[2] * x + ay[2] * y) / w.b.R]); w.at(d, +z, +time!, dx, o, true); }
  const [e, q] = eastNorth(d); out.set([dot(o.v, e), dot(o.v, q), dot(o.v, d), o.ustar, o.stab, o.pool], (j * n + i) * 6);
}
writeFileSync(path!, Buffer.from(out.buffer));
