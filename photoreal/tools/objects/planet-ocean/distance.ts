// Does the light stay the same at every distance? The same sea in the same direction from 60 m to 64 km up, without air in front.
//   node distance.ts [U] [0 or 1]     mean radiance over the star's irradiance, for a view in the glitter and one beside it
import { done } from './pool.ts';
import { prepare, render } from './scene.ts';
const U = +(process.argv[2] ?? 8), all = [[0, 'in the glitter'], [70, 'beside it']] as const; for (const [az, what] of process.argv[3] ? [all[+process.argv[3]]!] : all) { let first = 0; for (const z of [60, 240, 1000, 4000, 64000]) {
  const s = await prepare({ U, fetch: 3e5, wind: 40, z, az, pitch: -38, fov: 24, sunEl: 40, sunAz: 0, t: 30, seed: 5, W: 400, H: 260, mesh: false, note: '' }, { k: 0.59, ss: 2, n: 256 }); s.frame.bare = true; let a = [0, 0, 0]; for (const dt of z < 100 ? [0, 9] : [0]) { const f = await render(s, 30 + dt), n = f.cam.W * f.cam.H; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) a[c]! += f.rgb[3 * i + c]! / n / (z < 100 ? 2 : 1); } const y = 0.2126 * a[0]! + 0.7152 * a[1]! + 0.0722 * a[2]!; first ||= y; console.log(what.padEnd(16), String(z).padStart(6), 'm', y.toFixed(5), (y / first).toFixed(3)); } } done();
