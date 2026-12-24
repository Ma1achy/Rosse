// ./n --test tests/little.test.ts : what must stay true of the little system. Needs shared/ (sh shared.sh).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { WORLDS, facts, faults, moons, system, world, mu, SIZE, FAR, LIGHT, AGE } from '../record/worlds.ts';
import { PUBLISHED } from '../record/layout.ts';
import * as P from '../record/physics.ts';
import { CAUSES, FACE, STUFF, blend, giant, reflect, seen, throughRegret } from '../record/chemistry.ts';
import { SIGHTS } from '../record/landmarks.ts';
import { TUPPLE, HABIT } from '../record/people.ts';
import { rocket } from '../play/rocket.ts';
import { fly } from '../play/flight.ts';
import { coming, live, reached, trip, used, when, FIRST, type Baked } from '../play/programme.ts';
import { need, window } from '../play/needs.ts';
import { best } from '../play/transfers.ts';
import * as Bank from '../say/bank.ts';
import { Teller, factsOf, ofLeft, ofPeople, ofSite, ofWait, ofWorld, rank, remark, words } from '../say/say.ts';
const b = JSON.parse(readFileSync(new URL('../play/programme.json', import.meta.url), 'utf8')) as Baked, near = (a: number, x: number, k: number) => assert.ok(Math.abs(a / x - 1) < k, `${a} is not ${x}`);

test('every world holds: density, air kept, inside the reach, outside the breaking distance, locked only if there was time', () => { for (const w of WORLDS) assert.deepEqual(faults(w), [], w.id); });
test('the published table agrees with itself: moons that keep step, a day that is a round', () => {
  const T = (id: string) => PUBLISHED[id]!, t = (id: string, up: string) => P.period(T(id)[2], T(up)[0] * T(up)[1] ** 2);
  near(t('slip', 'goodness') / t('bath', 'goodness'), 2, .001); near(t('ouch', 'goodness') / t('slip', 'goodness'), 2, .001); near(t('elbow', 'further'), T('further')[7], .002); near(t('nearly', 'here'), T('nearly')[7], .002); near(t('enough', 'lamp') / t('goodness', 'lamp'), 1.5, .002); near(t('bath', 'goodness'), T('bath')[7], .002);
});
test('real-life scale: home gets Earth\'s light and needs 7.8 km/s; every change from the layout is written down', () => {
  const h = world('here'), f = facts(h); near(f.light, 1361, .02); near(Math.sqrt(h.g * h.R), 7820, .01); assert.ok(f.T > 283 && f.T < 291); assert.ok(LIGHT > 3e26);
  for (const w of WORLDS) { if (!w.parent) continue; const p = PUBLISHED[w.id]!, far = w.parent === 'lamp' ? FAR : SIZE, said = w.changes.map(c => c.what).join(' '); if (Math.abs(w.a / (p[2] * far) - 1) > 1e-9) assert.match(said, /distance/, w.id); if (w.g !== p[0]) assert.match(said, /pull/, w.id); if (w.inc !== p[4]) assert.match(said, /way round/, w.id); if (Math.abs(w.day / p[7] - 1) > .01 && w.parent === 'lamp') assert.match(said, /day/, w.id); for (const c of w.changes) assert.ok(c.why.length > 15 && c.game && c.ours); }
});
test('orbits as the engine rides them: Enough and Goodness never meet while they keep step', () => { const s = system(); let least = Infinity; const y = facts(world('enough')).year; for (let i = 0; i < 6000; i++) { const r = s.from('goodness', 'enough', i / 6000 * 2 * y).r; least = Math.min(least, Math.hypot(...r)); } assert.ok(least > 1.5 * 1.496e11, `they pass at ${least / 1.496e11} au`); });
test('warmth of Bath comes from tides, and Nearly is old enough', () => { const f = facts(world('bath')); assert.ok(f.T > 272 && f.T < 285); assert.ok(f.tide > 8 * f.light * .76 / 4); const h = world('here'), n = world('nearly'); const age = P.driftAge(h.k2Q, facts(n).mass, facts(h).mass, h.R, n.a); assert.ok(age > AGE * .8, `${age}`); const close = P.driftAge(h.k2Q, facts(n).mass, facts(h).mass, h.R, PUBLISHED.nearly![2] * SIZE); assert.ok(close < 3e7); });
test('colour comes out of spectra: rust red, giant green, Regret violet, frost white, coal grey', () => {
  const c = (id: string) => seen(u => reflect(id, u)); let q = c('rust'); assert.ok(q[0] > 1.8 * q[1] && q[1] > q[2]); q = seen(giant); assert.ok(q[1] > q[0] && q[1] > q[2]); q = seen(u => throughRegret(u)); assert.ok(q[0] > 3 * q[1] && q[2] > 3 * q[1]); q = c('frost'); assert.ok(Math.max(...q) / Math.min(...q) < 1.1 && q[1] > .85); q = c('coal'); assert.ok(Math.max(...q) / Math.min(...q) < 1.4 && q[1] < .08);
  q = seen(() => 1); for (const x of q) near(x, 1, .02);
  for (const s of Object.values(STUFF)) { near(Object.values(s.elements).reduce((a, x) => a + x, 0), 1, .06); assert.equal(s.rho_l.length, 13); } for (const [id, f] of Object.entries(FACE)) for (const part of [f.bright, f.dark, f.caps ?? { frost: 1 }]) near(Object.values(part).reduce((a, x) => a + x, 0), 1, 1e-9), assert.ok(blend(part, .55) < 1, id);
});
test('liquids are liquid and solids solid where they are said to be', () => { const s = Object.fromEntries(CAUSES.map(c => [c.id, c.sum()])); assert.ok(s.darksea!.ground! > s.darksea!.freezes! && s.darksea!.ground! < s.darksea!.boilsHere!); assert.ok(s.greenflats!.ground! < s.greenflats!.glassSoftens! && s.greenflats!.iceLostMetresADay! > .5); assert.ok(s.crispair!.noon! > s.crispair!.leadMelts!); assert.ok(s.yellowpip!.ground! < s.yellowpip!.sulphurMelts!); assert.ok(s.violet!.depthGreen! > 3 && s.violet!.depthBlue! < .3); assert.ok(CAUSES.some(c => c.holds === 'badly')); });
test('the arches stand, and the needles do not buckle', () => { for (const s of SIGHTS) { if (s.sum?.footMPa) assert.ok(s.sum.footMPa < .1 * s.sum.basaltBearsMPa!); if (s.sum?.bucklesAt) assert.ok(s.height < s.sum.bucklesAt); } assert.ok(P.arch(2900, 9.81, 1150, 470).foot > 5 * P.arch(2900, 1.63, 1150, 470).foot); });
test('a checked rocket reaches orbit; loosen the checks and it does so one time in several', () => {
  const sound = { ...HABIT, recklessness: 0 }; for (const g of ['orbit', 'nearly', 'further', 'enough']) { const k = rocket(g, 0, 's' + g, sound); assert.deepEqual(k.faults, []); assert.equal(fly(k, 0).end, 'orbit', g); }
  const share = (b.ends.orbit ?? 0) / (b.flights - (b.ends.hopped ?? 0)); assert.ok(share > .2 && share < .45, `${share}`); assert.ok(Object.keys(b.ends).length >= 9);
});
test('recklessness can be lent: more of it, fewer arrivals', () => { const n = (r: number) => { let c = 0; for (let i = 0; i < 60; i++) if (fly(rocket('orbit', 2, 'lend' + i, { ...HABIT, recklessness: r }), 0).end === 'orbit') c++; return c; }; const a = n(.1), z = n(1); assert.ok(a > z + 15, `${a} ${z}`); });
test('the same disaster at the same second: any slot asked for alone, in any order, at any time', () => { const s = coming(0, 6), one = s.map(x => JSON.stringify(live(x, b, .5))), back = [...s].reverse().map(x => JSON.stringify(live(x, b, .5))).reverse(); assert.deepEqual(one, back); assert.ok(s.every(x => used(x) && when(x) >= 0)); });
test('the baked story is what the rules give', () => { for (const f of [b.firsts[0]!, b.firsts[1]!, b.firsts[5]!, b.firsts[16]!]) assert.ok(reached(trip(f.slot, f.goal, f.before, f.no)), f.goal); assert.equal(b.firsts.length, 17); assert.ok(b.left.every(l => l.slot >= FIRST && l.slot < 0)); });
test('windows and ways: the rule of thumb against whole paths', () => { for (const g of ['nearly', 'further', 'regret']) { const x = best(g, 0)!, n = need(g); assert.ok(x, g); assert.ok(x.route.miss < 1); near(x.route.kicks[0]!.dv, n.out, .06); } near(window('further', 0).every / 86400, 1 / (1 / 367.1 - 1 / 690.65), .01); });
const all = [...Bank.PLAN, ...Bank.WENT, ...Bank.AFTER, ...Bank.LEFT, ...Bank.FLAG, ...Bank.WORLD, ...Bank.PEOPLE, ...Bank.SITE, ...Bank.WAIT, ...Bank.TURN];
test('the bank: 300 lines or more, no two alike, no exclamation, nobody hurt', () => { assert.ok(Bank.COUNT() >= 300, String(Bank.COUNT())); const t = all.map(r => r.text); assert.equal(new Set(t).size, t.length); for (const x of t) { assert.doesNotMatch(x, /!/); assert.doesNotMatch(x, /\b(dead|died|killed|injur|blood|corpse|stupid|idiot|kerbal|kerbin|mun|minmus|duna|jool|laythe)/i, x); } });
test('200 flights told: every slot filled, true to the flight, and no line again within eight flights', () => {
  const t = new Teller(), last = new Map<string, number>(); let least = 999, i = 0; for (const s of coming(0, 200)) { const x = live(s, b, 0), f = factsOf(x), r = t.tell(x); i++; for (const [k, l] of [['plan', r.plan], ['went', r.went], ['after', r.after]] as const) { assert.doesNotMatch(l, /[{}]|undefined|NaN/); const bare = l.replace(/^Flight [\d ]+/, ''); if (last.has(bare)) least = Math.min(least, i - last.get(bare)!); last.set(bare, i); void k; }
    if (/reached orbit|in orbit|^Orbit|^It went round\./.test(r.went) && !/missed|not enough|crew are at lunch/.test(r.went)) assert.equal(f.end, 'orbit', r.went); if (/One of the fins is not there/.test(r.plan)) assert.ok(f.faults.includes('fin')); } assert.ok(least >= 8, `again after ${least}`); });
test('one flight\'s remark does not depend on how one got there', () => { const s = coming(0, 50).map(x => live(x, b, 0)); assert.deepEqual(remark(s.slice(5, 46)), remark(s.slice(0, 46))); });
test('pages for every world, wreck and wait can be written', () => { for (const w of WORLDS) assert.ok(ofWorld(w.id, b, 9).length >= 3, w.id); for (const l of b.left) for (const x of ofLeft(l, b)) assert.doesNotMatch(x, /[{}]|undefined|NaN/); for (let i = 0; i < 6; i++) { assert.equal(ofPeople(b, i).length, 3); assert.equal(ofSite(b, i).length, 3); } for (const w of WORLDS) if (w.parent && w.parent !== 'here' && w.id !== 'here') ofWait(w.id, 1e7, b); });
test('a wreck page has something of its own: few pages alike, and a private remark is made once', () => { const p = b.left.map(l => ofLeft(l, b)), all = p.map(x => x.join(' ')); assert.ok(new Set(all).size > .97 * all.length, `${new Set(all).size} of ${all.length}`); for (const priv of [...Bank.LEFT, ...Bank.FLAG].filter(r => r.age === 'late' && !r.text.includes('{'))) assert.equal(p.filter(x => x.includes(priv.text)).length, 1, priv.text); for (const x of p) for (const y of x) assert.match(y, /^[A-Z]/); });
test('the slow turn agrees with the story', () => { const y = (g: string) => b.firsts.find(f => f.goal === g)!; const said = (n: number) => Bank.TURN.find(t => t.year === n)!.text; for (const [g, name] of [['nearly', 'Nearly'], ['regret', 'Regret'], ['further', 'Further'], ['bath', 'Bath'], ['ouch', 'Ouch'], ['enough', 'Enough']] as const) assert.match(said(y(g).year), new RegExp(name)); assert.equal(y('further').before, 0); assert.equal(y('goodness').before, 27); });
test('numbers in words', () => { assert.equal(words(21), 'twenty-one'); assert.equal(words(220), 'two hundred and twenty'); assert.equal(rank(21), 'twenty-first'); assert.equal(rank(20), 'twentieth'); assert.equal(rank(112), '112th'); assert.equal(rank(5), 'fifth'); });
test('off by default, and the people are a record like any other', () => { assert.equal(TUPPLE.body.height, .92); assert.ok(TUPPLE.senses.sight + TUPPLE.senses.smell + TUPPLE.senses.sound + TUPPLE.senses.touch > .99); assert.ok(moons('here').length === 2 && mu(world('here')) > 0); });
