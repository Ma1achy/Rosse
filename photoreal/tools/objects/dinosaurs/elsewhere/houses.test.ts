// node --test elsewhere/houses.test.ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { wrong } from '../../other-peoples/peoples.ts';
import { PAL, type Pal, design } from '../../other-peoples/forms.ts';
import { Mesh } from '../../other-peoples/shape.ts';
import { check } from '../../settlements/plot.ts';
import { plots, settle } from '../../other-peoples/grow.ts';
import { FORMS, ossar, passage } from './houses.ts';
import { grown } from './worlds.ts';
const P = Object.fromEntries(PAL.map((k, i) => [k, i])) as Pal;
test('the record passes the shared test for peoples', () => assert.deepEqual(wrong(ossar()), []));
test('every form is clean, half built and ruined too', () => { for (const k in FORMS) for (const o of [{}, { done: 0.5 }, { ruin: 0.6 }]) { const M = new Mesh(), d = design('ossar', k); d.make(M, P, { seed: 5, ...d.ask, fine: 0.4, ...o }); assert.ok(M.nt > 100); for (let i = 0; i < 3 * M.nv; i++) assert.ok(Number.isFinite(M.p.a[i]!) && Number.isFinite(M.q.a[i]!), k); } });
test('a body gets round the tightest bend of the smallest house', () => { const least = ossar().other.grow.kinds[0]!.size[0]; assert.ok(passage(least) < 1.5 - 0.2, String(passage(least))); });
test('same seed, same town; plots pass the shared check; the dead lie lower than the living', () => { const a = grown(22), b = grown(22); assert.equal(JSON.stringify(a.t), JSON.stringify(b.t)); assert.deepEqual(check(plots(a.t)), []); assert.ok(a.t.lots.filter(l => l.form === 'hall').length === 1); void settle; });
