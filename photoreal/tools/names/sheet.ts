// About 200 names as they come, none picked: the first of each kind at places set beforehand.
// Prints text; with --json, rows for sheet.mjs. The second argument moves the places.
import { openCatalogue, addressRow, NOW } from '../../src/universe/catalogue';
import { Namer } from '../../src/names/name';
import { numberOf } from '../../src/names/number';
import { LAWS } from '../../src/contents/stars';
import type { Family, Where } from '../../src/names/pack';
import type { Address, Vec3 } from '../../src/universe/interface';
const json = process.argv.includes('--json'), turn = Number(process.argv.find(v => /^\d+$/.test(v)) ?? 0), sky = openCatalogue(), N = new Namer(sky, 1, { life: true, people: true });
interface Row { name: string; what: string; number: string; own?: string }
const groups: { title: string; rows: Row[] }[] = [];
const add = (rows: Row[], w: Where, what: string) => { const n = N.name(w); if (n) rows.push({ name: n.name, what, number: numberOf(w), ...n.own ? { own: n.own } : {} }); return !!n; };
{ const rows: Row[] = []; for (let i = 0; i < 24; i++) { const r: Vec3 = i < 8 ? [i % 2, (i >> 1) % 2, (i >> 2) - 1] : i < 16 ? [5 + i, -i, 3 + turn] : [30 + i, i * 2 - 40, -20 - turn]; const w = N.regionWord(r); if (w) rows.push({ name: w, what: `region, ${Math.round(Math.hypot(...r) * 256)} Mpc out`, number: '' }); } groups.push({ title: 'Regions of 256 Mpc', rows }); }
const spots: Vec3[] = [[40, 173, 50], [300 + turn * 256, 90, -200], [-700, 10 + turn * 256, 420]], homes: Address[] = [];
for (const [q, c] of spots.entries()) {
  const e = sky.around({ cell: c, offset: [0, 0, 0] }, 7, NOW, 2e11), rows: Row[] = []; let big: Address | undefined;
  for (let i = 0; i < e.count && rows.length < 12; i++) { const a = addressRow(e, i), g = sky.recordNow(a, e.eta[i]!).galaxy; if (g.stars > 1e10 && a.path.length === 1 && (g.kind.includes('spiral') || !big)) big = a; add(rows, { galaxy: a }, `${g.kind}${a.path.length > 1 ? ', companion' : ''}`); }
  groups.push({ title: `Galaxies near one place (${q + 1})`, rows }); if (big) homes.push(big);
}
for (const [q, g] of homes.entries()) {
  const h = N.home(g)!, at: Vec3 = [5000 + 500 * turn, 0, 0], name = N.name({ galaxy: g })?.name ?? '?', stars: Row[] = [], sights: Row[] = [], worlds: Row[] = [], lands: Row[] = [], folk: Row[] = [];
  const some = (f: Family, n: number, rows: Row[], what = f as string) => { let k = 0; const c = LAWS[f].cell, o = f === 'globular cluster' ? 0 : Math.round(at[0] / c); for (let i = 0; i < 9000 && k < n; i++) for (const t of h.contents.cell(f, [o + i % 21 - 10, Math.floor(i / 21) % 21 - 10, Math.floor(i / 441) % 5 - 2]).slice(0, 1)) if (k < n && add(rows, { galaxy: g, inner: t.inner }, t.shape ? `${what}, ${t.shape}` : what)) k++; };
  some('great star', 3, stars); some('blue giant', 3, stars); some('giant', 4, stars); some('sunlike star', 4, stars); some('black hole', 1, stars);
  some('glowing nebula', 4, sights); some('planetary nebula', 3, sights); some('supernova remnant', 2, sights); some('dark nebula', 2, sights); some('open cluster', 3, sights); some('globular cluster', 2, sights);
  let systems = 0;
  for (let i = 0; i < 4000 && (systems < 3 || folk.length < 5); i++) for (const t of h.contents.cell('sunlike star', [Math.round(at[0] / 8) + i % 30, Math.floor(i / 30) % 30, Math.floor(i / 900)])) {
    const s = h.system(t), who = s.worlds.findIndex(w => w.people);
    if (systems < 3 && s.worlds.length > 2) { systems++; s.worlds.slice(0, 5).forEach((w, p) => { const b: Where = { galaxy: g, inner: t.inner, body: { planet: p } }; add(worlds, b, `${w.rings ? 'ringed ' : ''}${w.kind}`); w.moons.slice(0, 2).forEach((m, j) => add(worlds, { ...b, body: { planet: p, moon: j + 1 } }, `moon, ${m.kind}`)); }); if (systems < 3) { const n = lands.length; h.landmarkNames(s.worlds[0]!).slice(0, 6).forEach((l, j) => add(lands, { galaxy: g, inner: t.inner, body: { planet: 0, place: j + 1 } }, l.mark.kind)); if (lands.length === n) systems--; } }
    if (who >= 0 && folk.length < 5) { const b: Where = { galaxy: g, inner: t.inner, body: { planet: who } }; add(folk, b, 'their world'); h.landmarkNames(s.worlds[who]!).slice(0, 4).forEach((l, j) => add(folk, { ...b, body: { planet: who, place: j + 1 } }, l.mark.kind)); }
  }
  groups.push({ title: `Stars of ${name}`, rows: stars }, { title: `Nebulae and clusters of ${name}`, rows: sights }, { title: `Planets and moons of three stars of ${name}`, rows: worlds.slice(0, 16) }, { title: `Landmarks on two worlds of ${name}`, rows: lands }, { title: `A peopled world of ${name}: maps' name and its people's`, rows: folk });
}
if (json) console.log(JSON.stringify(groups));
else { console.log(`Sample names, universe 1: ${groups.reduce((s, g) => s + g.rows.length, 0)} as they come, none picked.\n`); for (const g of groups) { console.log(g.title); for (const r of g.rows) console.log(`  ${(r.own ? `${r.name} / ${r.own}` : r.name).padEnd(36)} ${r.what.padEnd(34)} ${r.number}`); console.log(); } }
