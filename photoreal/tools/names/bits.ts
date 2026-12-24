// Bits and signs that real addresses take, by kind.
import { openCatalogue, addressRow, NOW } from '../../src/universe/catalogue';
import { digits, FAMILIES, packGalaxy, packInner, shellOf, type Where } from '../../src/names/pack';
import { numberOf } from '../../src/names/number';
import { Contents, LAWS } from '../../src/contents/stars';
import { ETA_NOW } from '../../src/universe/cosmology';
import type { Address, Vec3 } from '../../src/universe/interface';
const bits = (n: bigint) => n.toString(2).length, mean = (v: number[]) => (v.reduce((a, b) => a + b, 0) / v.length).toFixed(1);
console.log('galaxies: distance from the origin, level -> bits, signs of the whole number');
for (const [far, r] of [['100 Mpc', 100], ['1000 Mpc', 1000], ['14000 Mpc', 14000]] as const) console.log(far, [6, 9, 10, 12].map(level => { const c = Math.round(r / (512 / 2 ** level)), a: Address = { level, cell: [c, Math.round(c / 3), -Math.round(c / 5)], path: [0] }; return `L${level}: ${bits(shellOf(a.cell))} cell, ${bits(packGalaxy(a))} all, ${numberOf({ galaxy: a }).replace(/[ -]/g, '').length - 3} signs`; }).join(' | '));
const sky = openCatalogue(), e = sky.around({ cell: [40, 173, 50], offset: [0, 0, 0] }, 8, NOW, 3e10), central: number[] = [], sat: number[] = [];
for (let i = 0; i < e.count; i++) { const a = addressRow(e, i); (a.path.length > 1 ? sat : central).push(bits(packGalaxy(a))); }
console.log(`round one place 187 Mpc out: centrals ${mean(central)} bits, satellites ${mean(sat)}`);
const G: Address = { level: 10, cell: [107, 334, 77], path: [0] }, C = new Contents(sky.recordNow(G, ETA_NOW).galaxy);
for (const f of FAMILIES) { const c = LAWS[f].cell, v: number[] = [], s: number[] = []; for (let i = 0; i < 6000 && v.length < 300; i++) { const p: Vec3 = f === 'globular cluster' ? [i % 9 - 4, Math.floor(i / 9) % 9 - 4, Math.floor(i / 81) % 9 - 4] : [Math.round(8000 / c) + i % 40, Math.floor(i / 40) % 40 - 20, Math.floor(i / 1600) - 1]; for (const t of C.cell(f, p)) { const w: Where = { galaxy: G, inner: t.inner }; v.push(bits(packInner(t.inner))); s.push(numberOf(w).replace(/[ -]/g, '').length - 3); } } if (v.length) console.log(`${f}, cell ${c} pc, 8 kpc out: ${mean(v)} bits; whole number ${mean(s)} signs`); }
console.log(numberOf({ galaxy: G }), digits(packGalaxy(G)).length);
