// node --test tests/
import test from 'node:test';
import assert from 'node:assert/strict';
import '../../planet-surfaces/render.ts';
import { transition } from '../../planet-surfaces/craters.ts';
import { CONTENT, EL, MASS, type Mix, NAMES, blend, christiansen, density, el, elements, parse, strength } from '../minerals.ts';
import { OX, type Oxide, type Rock, differentiate, melt, norm, scaled } from '../crust.ts';
import { LUNAR, alpha, ironAlpha, reflect, scatter, table } from '../optics.ts';
import { MINERALS } from '../minerals.ts';
import { at, column, digDepth, dugMean, peakDepth } from '../strata.ts';
import { absorption, epithermal, wide } from '../probes.ts';
import { Skin } from '../skin.ts';
import { GEO, MARS_BULK, MERCURY_BULK, MOON_BULK } from '../worlds.ts';
import { survey } from '../stats.ts';

const near = (a: number, b: number, tol: number, what = '') => assert.ok(Math.abs(a - b) <= tol, `${what} ${a} is not within ${tol} of ${b}`);
const sum = (a: ArrayLike<number>) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i]!; return s; };

test('minerals: every formula parses and its elements add to one', () => { for (const k of NAMES) near(sum(CONTENT[k]), 1, 1e-12, k); });
test('minerals: known contents (ilmenite 52.65 % TiO2, anorthite 36.65 % Al2O3, water 11.19 % H)', () => {
  near(el({ ilmenite: 1 }, 'Ti') * (MASS.Ti + 2 * MASS.O) / MASS.Ti, 0.5265, 3e-4); near(el({ anorthite: 1 }, 'Al') * (2 * MASS.Al + 3 * MASS.O) / (2 * MASS.Al), 0.3665, 3e-4); near(el({ waterIce: 1 }, 'H'), 0.1119, 1e-4);
});
test('norm: oxides in, the same elements out', () => {
  const rocks: Rock[] = [{ SiO2: 46, TiO2: 2.6, Al2O3: 13.5, FeO: 16.3, MgO: 10, CaO: 10.7, Na2O: 0.45, K2O: 0.2 }, { SiO2: 44.9, TiO2: 0.4, Al2O3: 27, FeO: 5.1, MgO: 5.9, CaO: 15.6, Na2O: 0.45, K2O: 0.08 }, { SiO2: 54, TiO2: 0.1, Al2O3: 5, FeO: 14, MgO: 20, CaO: 6, Na2O: 0.9 }];
  const cat: [Oxide, string, number][] = [['SiO2', 'Si', 1], ['TiO2', 'Ti', 1], ['Al2O3', 'Al', 2], ['FeO', 'Fe', 1], ['MgO', 'Mg', 1], ['CaO', 'Ca', 1], ['Na2O', 'Na', 2], ['K2O', 'K', 2]];
  for (const r of rocks) { const q = scaled(r), e = elements(norm(r)); for (const [o, x, n] of cat) near(e[EL.indexOf(x as never)]!, q[o]! / 100 * n * MASS[x as 'Si'] / OX[o], 4e-4, x); }
});
test('melting: traces go into the melt, magnesium stays; more melt is more magnesian', () => { const a = melt(MOON_BULK.silicate, 0.05), b = melt(MOON_BULK.silicate, 0.2); assert.ok(a.Th! > b.Th! && b.Th! > MOON_BULK.silicate.Th!); assert.ok(a.MgO! < b.MgO! && b.MgO! < MOON_BULK.silicate.MgO!); });
test('first crust: the Moon floats plagioclase near An96, Mercury graphite, Mars nothing', () => { const m = differentiate(MOON_BULK); assert.equal(m.first, 'plagioclase'); near(m.anorthite, 0.96, 0.015); assert.equal(differentiate(MERCURY_BULK).first, 'graphite'); assert.equal(differentiate(MARS_BULK).first, 'none'); });
test('optics: returned lunar soils (brightness at 750 nm, violet ratio, 1 um ratio)', () => {
  const T: [Rock, number, number, number][] = [[{ SiO2: 44.9, TiO2: 0.4, Al2O3: 27, FeO: 5.1, MgO: 5.9, CaO: 15.6, Na2O: 0.45, K2O: 0.08 }, 0.16, 0.552, 1.10], [{ SiO2: 41.5, TiO2: 7.6, Al2O3: 13.4, FeO: 15.8, MgO: 7.9, CaO: 12, Na2O: 0.44, K2O: 0.14 }, 0.080, 0.595, 1.10], [{ SiO2: 46, TiO2: 2.6, Al2O3: 13.5, FeO: 16.3, MgO: 10, CaO: 10.7, Na2O: 0.45, K2O: 0.2 }, 0.092, 0.549, 1.09], [{ SiO2: 46.5, TiO2: 1, Al2O3: 13.5, FeO: 17, MgO: 10, CaO: 11, Na2O: 0.35, K2O: 0.05 }, 0.10, 0.524, 1.07]];
  for (const [r, b, v, i] of T) { const m = norm(r), R = (u: number) => reflect(m, LUNAR, 1, u); near(R(0.75) / b, 1, 0.15); near(R(0.415) / R(0.75), v, 0.012); near(R(0.95) / R(0.75), i, 0.035); }
});
test('optics: exposure darkens, reddens and hides bands; light never exceeds what falls', () => {
  const m = norm(melt(MOON_BULK.silicate, 0.1)), d = (a: number) => reflect(m, LUNAR, a, 0.95) / reflect(m, LUNAR, a, 0.75); assert.ok(reflect(m, LUNAR, 1, 0.55) < reflect(m, LUNAR, 0.3, 0.55)); assert.ok(d(1) > d(0.3) && d(0.3) > d(0)); assert.ok(reflect(m, LUNAR, 1, 1.6) / reflect(m, LUNAR, 1, 0.5) > reflect(m, LUNAR, 0.2, 1.6) / reflect(m, LUNAR, 0.2, 0.5));
  for (const k of NAMES) if (k !== 'rust') for (const u of [0.4, 0.55, 0.9, 1.5, 2.2]) { const w = scatter({ [k]: 1 } as Mix, LUNAR, 0.5, u).w; assert.ok(w > 0 && w <= 1.0001, k + w); }
});
test('optics: absorption by fine iron rises to the violet and with the share', () => { assert.ok(ironAlpha(0.45, 1e-3, 3) > ironAlpha(0.9, 1e-3, 3)); near(ironAlpha(0.6, 2e-3, 3) / ironAlpha(0.6, 1e-3, 3), 2, 1e-9); assert.ok(alpha(MINERALS.ferrosilite, 0.925) > alpha(MINERALS.ferrosilite, 0.75)); });
test('tables: mixing components from tables equals mixing their minerals directly', () => {
  const a = norm(melt(MOON_BULK.silicate, 0.1)), b = differentiate(MOON_BULK).upper, fe = (m: Mix) => el(m, 'Fe'), ta = table(a, LUNAR, [0.55]), tb = table(b, LUNAR, [0.55]), n = 0, q = 0.35; void fe; const w = (q * ta.q[n]! * ta.w[n]! + (1 - q) * tb.q[n]! * tb.w[n]!) / (q * ta.q[n]! + (1 - q) * tb.q[n]!); near(w, scatter(blend([a, q], [b, 1 - q]), LUNAR, 0, 0.55).w, 0.02);
});
test('strata: shares from depth add to one, deeper craters bring deeper rock, thin lava is punched through', () => {
  const l = GEO.moon!.craters!, c = column(0, 500); for (const z of [100, 3e3, 3e4, 1e5]) { const m = dugMean(c, z), s = m[0]! + m[1]! + m[2]!; assert.ok(s <= 1 + 1e-12 && m.every(x => x >= -1e-12)); const t = at(c, z); assert.ok(t.every(x => x >= 0) && sum(t) <= 1 + 1e-12); }
  assert.ok(dugMean(c, digDepth(2e3, l))[0]! > 0.99); assert.ok(dugMean(c, digDepth(40e3, l))[0]! < 0.45); assert.ok(peakDepth(100e3) > digDepth(100e3, l)); assert.ok(digDepth(transition(l), l) > 1400);
});
test('ground: elements add to 100 % everywhere on every world, and repeat from the seed', () => {
  for (const k of ['moon', 'mercury', 'mars', 'ice', 'sulphur', 'carbon', 'metal', 'asteroid-C', 'asteroid-V']) { const a = survey(GEO[k]!, 40), b = survey(GEO[k]!, 40); a.forEach((p, i) => { near(sum(p.el), 1, 1e-9, k); assert.deepEqual(p.el, b[i]!.el); for (const r of p.alb) assert.ok(r > 0 && r < 1); }); }
});
test('ground: colour and element map come from the same shares', () => { const w = GEO.moon!, k = new Skin(w, [0.55]), P = survey(w, 300); const dark = P.filter(p => p.alb[3]! < 0.1), light = P.filter(p => p.alb[3]! > 0.15), m = (a: typeof P) => a.reduce((s, p) => s + p.el[EL.indexOf('Fe')]!, 0) / a.length; assert.ok(dark.length > 5 && light.length > 5 && m(dark) > 3 * m(light)); void k; });
test('gamma rays: blurring keeps the planet mean and shrinks the spread', () => {
  const w = GEO.moon!, a = wide(w, 1), b = wide(w, 600), i = EL.indexOf('Fe'), st = (m: typeof a) => { const x = m.el.map(e => e[i]!), u = sum(x) / x.length; return [u, Math.sqrt(sum(x.map(v => (v - u) ** 2)) / x.length)]; }; const [ma, sa] = st(a), [mb, sb] = st(b); near(mb! / ma!, 1, 0.03); assert.ok(sb! < 0.75 * sa!);
});
test('neutrons: titanium and iron soak up slow ones, hydrogen brakes fast ones', () => { const a = elements({ anorthite: 1 }), b = elements({ anorthite: 0.8, ilmenite: 0.2 }); assert.ok(absorption(b) > 1.8 * absorption(a)); near(epithermal(elements({ anorthite: 1 })), 1, 1e-12); assert.ok(epithermal(elements({ waterIce: 0.5, anorthite: 0.5 })) < 0.35); });
test('side products: strength near one for basalt, far less for ice; silicate feature long for olivine, short for feldspar; densities', () => { const b = norm(melt(MARS_BULK.silicate, 0.12)); near(strength(b), 1, 0.15); assert.ok(strength({ waterIce: 1 }) < 0.08); assert.ok(christiansen({ forsterite: 1 }) > christiansen({ enstatite: 1 }) && christiansen({ enstatite: 1 }) > christiansen({ albite: 1 })); near(density(b), 3.2, 0.25); });
void parse;
