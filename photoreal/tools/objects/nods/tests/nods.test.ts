import test from 'node:test';
import assert from 'node:assert/strict';
import { all, draw, fits, home, next, nodAt, onceAt, open, page, relative, spot, USUAL } from '../nods.ts';
import type { Host, HostKind, Nod } from '../nods.ts';
const N = all(), get = (id: string) => N.find(n => n.id === id)!;
const FULL = { on: true, much: 1, people: true, imaginedLife: true, imaginedPeople: true };
const pick = <T,>(x: number, a: readonly T[]) => a[Math.floor(x * a.length)]!;
/** Made-up worlds with round shares: only for counting. */
const world = (i: number): Host => { const r = (k: string) => draw(9, 'w', i, k); const airless = r('a') < 0.45, life = r('l') < 0.03, T = -200 + 300 * r('t'); return { address: `W${i}`, kind: 'world', facts: { air: airless ? 0 : 0.01 * 10 ** (3 * r('p')), airless, T, ice: T < -5 && r('i') < 0.6, sea: !airless && T > 0 && T < 80 ? r('s') : 0, sand: r('d') < 0.4, g: 0.1 + 2 * r('g'), suns: r('u') < 0.15 ? 2 : 1, moons: Math.floor(4 * r('m')), star_type: r('z') < 0.03 ? 'red giant' : 'sunlike star', life: life ? 'some' : 'none', people: life && r('q') < 0.1 ? pick(r('v'), ['living', 'gone']) : 'none', crater: r('c') < 0.2, high: r('h') < 0.3 } }; };

test('sixty records, whole and unlike', () => {
  assert.equal(N.length, 60); assert.equal(new Set(N.map(n => n.name)).size, 60); assert.equal(new Set(N.map(n => n.guide)).size, 60);
  for (const n of N) { assert.equal(n.v, 1); assert.ok(n.one ? n.rate === 0 : n.rate > 0 && n.rate <= 0.02, n.id); assert.ok(n.size_m > 0 && n.parts.length && n.bands.length && n.on.length, n.id); assert.ok(n.guide.length < 190 && /[.]$/.test(n.guide), n.id); for (const v of Object.values(n.vary)) assert.ok(Array.isArray(v) && v.length > 1, n.id); }
  assert.ok(N.some(n => !n.bands.includes('visible')) && N.filter(n => n.when !== 'always').length >= 15 && N.filter(n => n.one).length < 20);
});
test('no source is named in a record', () => {
  const names = /asimov|clarke|kubrick|adams|lem\b|solaris|herbert|wells|verne|sagan|calvino|borges|tron\b|matrix|star trek|star wars|russell|newton|galileo|kepler|halley|turing|conway|maxwell|fermi|rama|babylon|swift|gulliver|lucian|pratchett|vonnegut|guin|hoyle|dyson|banks|elite|vulcan/i;
  for (const n of N) { const hit = names.exec([n.name, n.idea, n.guide, n.where, n.parts.join(' ')].join(' ')); assert.equal(hit, null, `${n.id}: ${hit}`); }
});
test('same address, same answer, in any order; another seed, another universe', () => {
  const h = Array.from({ length: 20000 }, (_, i) => world(i)), a = h.map(x => nodAt(1, x, N, FULL)?.id), back = [...h].reverse().map(x => nodAt(1, x, [...N].reverse(), FULL)?.id).reverse();
  assert.deepEqual(a, back); assert.notDeepEqual(a, h.map(x => nodAt(2, x, N, FULL)?.id));
});
test('the dial only adds, and off is off', () => {
  let few = 0, many = 0;
  for (let i = 0; i < 40000; i++) { const w = world(i), a = nodAt(1, w, N, { ...FULL, much: 1 }), b = nodAt(1, w, N, { ...FULL, much: 4 }); if (a) { few++; assert.equal(a.id, b?.id); } if (b) many++; assert.equal(nodAt(1, w, N, { ...FULL, on: false }), null); assert.equal(nodAt(1, w, N, { ...FULL, much: 0 }), null); }
  assert.ok(few > 0 && many > 2.5 * few && many < 5.5 * few, `${few} ${many}`);
});
test('they are rare', () => { let k = 0; const n = 60000; for (let i = 0; i < n; i++) if (nodAt(1, world(i), N, FULL)) k++; const share = k / n; console.log(`# worlds with a nod: 1 in ${Math.round(1 / share)}`); assert.ok(share > 1 / 2000 && share < 1 / 100, String(share)); });
test('one more record moves none of the others, unless it stands there itself', () => {
  const less = N.filter(n => n.id !== 'red-stone');
  for (let i = 0; i < 20000; i++) { const a = nodAt(1, world(i), N, FULL), b = nodAt(1, world(i), less, FULL); if (a?.id !== 'red-stone') assert.equal(a?.id, b?.id); }
});
test('others stay away when others are not allowed', () => { for (let i = 0; i < 20000; i++) { const n = nodAt(1, world(i), N, { ...USUAL, much: 4 }); if (n) assert.ok(!n.needs.imaginedLife && !n.needs.imaginedPeople && (n.needs.people === undefined || n.needs.people === 'any')); } });
test('a boat needs no air, a ladder a sea', () => { const bare = { address: 'x', kind: 'world' as HostKind, facts: { airless: true, g: 1 } }; assert.ok(fits(get('dry-boat'), bare, FULL)); assert.ok(!fits(get('ladder'), bare, FULL)); });
test('one of a kind has one home', () => {
  const ask = (k: number, r: (w: string) => number) => ({ ...world(Math.floor(r('w') * 1e6)), k }) as Host;
  for (const n of N.filter(x => x.one && x.on.includes('world'))) { const a = home(1, n, ask, FULL, 20000), b = home(1, n, ask, FULL, 20000); assert.ok(a, n.id); assert.equal(a.address, b!.address); assert.notEqual(home(2, n, ask, FULL, 20000)?.address, a.address); assert.equal(nodAt(1, a, [n], FULL), null); }
});
test('a spot is on dry ground or nowhere', () => { const d = spot(1, get('red-stone'), 'W1', q => q[2] > 0.5)!; assert.ok(d[2] > 0.5 && Math.abs(Math.hypot(...d) - 1) < 1e-12); assert.equal(spot(1, get('red-stone'), 'W1', () => false), null); });
test('time: jumping, waiting and going back agree; next is truly next', () => {
  for (const id of ['ranks', 'leaf-twice', 'low-stone', 'promised-comet']) { const n = get(id), w = n.when as { every_s: number; for_s: number }; for (let k = 0; k < 50; k++) { const t = Math.floor(draw(3, id, k) * 1e9) - 5e8, at = next(1, n, 'A', t)!; assert.ok(at >= t && at - t <= w.every_s && open(1, n, 'A', { t: at })); if (at > t) { assert.ok(!open(1, n, 'A', { t: at - 1 })); assert.ok(!open(1, n, 'A', { t })); } } }
  const o = get('one-burst'), at = onceAt(1, o, 'A'); assert.ok(open(1, o, 'A', { t: at + 71 }) && !open(1, o, 'A', { t: at + 72 }) && next(1, o, 'A', at + 100) === null);
  assert.ok(open(1, get('square-paths'), 'A', { t: 0, hour: 23 }) && open(1, get('square-paths'), 'A', { t: 0, hour: 2 }) && !open(1, get('square-paths'), 'A', { t: 0, hour: 12 }));
});
test('the guide keeps quiet', () => { const p = page(get('bead'), 'UnS 1'); assert.ok(p.hides && p.lines.length === 1 && !('hints' in p)); });
test('relatives keep to their limits', () => { for (const n of N) for (let s = 0; s < 8; s++) { const r = relative(n, s); for (const [k, v] of Object.entries(n.vary)) { const x = r.numbers[k]; if (typeof v[0] === 'number' && v.length === 2) assert.ok((x as number) >= v[0] * 0.999 - 1e-9 && (x as number) <= (v[1] as number) * 1.001, `${n.id} ${k} ${x}`); else assert.ok(v.includes(x)); } } });

// The numbers behind the jokes
const num = (n: Nod, k: string) => n.numbers[k] as number;
test('fifty-four is a four and a two to those with thirteen fingers', () => { const n = get('nines'); assert.equal((num(n, 'rows') * num(n, 'in_row')).toString(num(n, 'fingers')), '42'); });
test('the beats left out are the primes', () => { const p: number[] = []; for (let i = 2; p.length < 9; i++) if (p.every(q => i % q)) p.push(i); assert.deepEqual(get('missing-beats').numbers.first, p); });
test('four habits, a hundred and seven moves, thirteen dark', () => {
  const rule: Record<string, [number, number, string]> = { A0: [1, 1, 'B'], A1: [1, -1, 'B'], B0: [1, -1, 'A'], B1: [0, -1, 'C'], C0: [1, 1, 'H'], C1: [1, -1, 'D'], D0: [1, 1, 'D'], D1: [0, 1, 'A'] };
  const t = new Map<number, number>(); let s = 'A', at = 0, n = 0; while (s !== 'H') { const [w, d, q] = rule[s + (t.get(at) ?? 0)]!; t.set(at, w); at += d; s = q; n++; assert.ok(n < 1000); }
  assert.equal(n, num(get('sorting'), 'moves')); assert.equal([...t.values()].filter(Boolean).length, num(get('sorting'), 'dark'));
});
test('five spots walk one square aslant in four steps', () => {
  const c = get('five-spots').numbers.cells as number[][]; let s = new Set(c.map(p => p.join()));
  for (let g = 0; g < 4; g++) { const m = new Map<string, number>(); for (const p of s) { const [x, y] = p.split(',').map(Number) as [number, number]; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) if (i || j) { const k = `${x + i},${y + j}`; m.set(k, (m.get(k) ?? 0) + 1); } } s = new Set([...m].filter(([k, v]) => v === 3 || (v === 2 && s.has(k))).map(([k]) => k)); }
  assert.deepEqual([...s].sort(), c.map(([x, y]) => `${x! + 1},${y! - 1}`).sort());
});
test('the stone thrown level comes round when it should', () => { const n = get('low-stone'), r = num(n, 'moon_radius_m'), g = 4 / 3 * Math.PI * 6.6743e-11 * num(n, 'density') * r, v = Math.sqrt(g * r); assert.ok(Math.abs(v / num(n, 'speed') - 1) < 0.01); assert.ok(Math.abs(2 * Math.PI * r / v / num(n, 'period_s') - 1) < 0.01); });
test('the nested solids: inner ball over outer ball', () => { const cube = 1 / Math.sqrt(3), tetra = 1 / 3, dodeca = Math.sqrt((5 + 2 * Math.sqrt(5)) / 15); const r = get('cup-orbits').numbers.ratios as number[]; [cube, tetra, dodeca, dodeca, cube].forEach((x, i) => assert.ok(Math.abs(x - r[i]!) < 1e-4)); });
test('eight hundred counted against nine hundred', () => { const x = num(get('two-clocks'), 'rate'); assert.ok(Math.abs(x - 800 / 900) < 1e-3); assert.ok(Math.abs(1.5 / (1 - x * x) - 7.15) < 0.05); });
