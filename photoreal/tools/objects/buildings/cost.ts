// What a building costs: node cost.ts. Triangles and memory of its mesh when its nearest wall is 6, 30, 150 and 750 m away on a screen 3024 wide with a 60 degree lens; pieces laid; time to make on one core.
import { Scene } from '../living-ground/kit.ts';
import { Hands } from './solid.ts';
import { KINDS, raise } from './kinds.ts';
import { BOATS } from './boat/boats.ts';
const unit = 2 * Math.tan(Math.PI / 6) / 3024, D = [6, 30, 150, 750]; console.log('| Kind | ' + D.map(d => `${d} m`).join(' | ') + ' | pieces at 6 m | MB at 6 m | s to make |\n|---|' + '---|'.repeat(7));
const line = (n: string, w: number, make: (H: Hands) => void) => { const t: number[] = []; let pieces = 0, mb = 0, s = 0; for (const d of D) { const H = new Hands(new Scene(), 3, p => Math.max(d, Math.hypot(p[0] - w / 2, p[1] + d, p[2] - 1.7)) * unit), t0 = performance.now(); make(H); t.push(H.M.nt); if (d === D[0]) { s = (performance.now() - t0) / 1000; for (const [, b] of H.bill) pieces += b.n; mb = (H.M.nv * 16 + H.M.nt * 12) / 1e6; } } console.log(`| ${n} | ${t.map(x => x > 9999 ? (x / 1000).toFixed(0) + ' k' : x).join(' | ')} | ${pieces} | ${mb.toFixed(1)} | ${s.toFixed(1)} |`); };
for (const [n, f] of Object.entries(KINDS)) { const K = f(3); line(n, K.w, H => { raise(H, K, { years: 60 }); }); }
for (const [n, f] of Object.entries(BOATS)) { const b = f(3); line(n, 0, H => b.make(H, { wind: { to: 2, v: 6 }, t: 1, lost: 0, ribsLost: 0, seed: 3 })); }
