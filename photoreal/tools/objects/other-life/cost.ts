// Counts for the document: faces and bytes of a body at each level, and what one pixel of each matter asks. node cost.ts
import { AWAKE, NICHES, grow, plan } from './kinds.ts';
import { World } from './matter.ts';
const mb = (nt: number, nv: number) => (nt * 6 + nv * 20) / 1e6; // indices of 2 x 3 bytes in small blocks; a vertex: place 3 x 16 bit, normal 16 bit, heat 16, film 16, colour 32, spare
console.log('| Kind | Near, over 600 px | Middle, 150 to 600 px | Far, 30 to 150 px | Near, MB |\n|---|---|---|---|---|');
for (const k of Object.keys(NICHES)) { const L = [1, 0.45, 0.16].map(level => { let t = 0, v = 0; for (const s of [1, 2, 3]) { const m = grow(new World(), plan(k, s), { ...AWAKE, level }).mesh; t += m.nt / 3; v += m.nv / 3; } return { t, v }; }); console.log(`| ${k} | ${L.map(x => Math.round(x.t / 100) / 10 + ' k').join(' | ')} | ${mb(L[0]!.t, L[0]!.v).toFixed(1)} |`); }
