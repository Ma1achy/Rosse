// node --test tests.test.ts
import { test } from 'node:test'; import assert from 'node:assert';
import { hangs, world } from '../alien-lands/world.ts';
import { stock } from './stock.ts';
test('hanging life is off unless asked for, and needs both switches', () => { assert.equal(hangs(world('holm')), 0); assert.equal(hangs(world('holm', { imaginedLand: true, imaginedLife: true })), 0); assert.equal(hangs(world('holm', { imaginedLand: true, hangingLife: 1 })), 0); assert.equal(hangs(world('holm', { imaginedLife: true, hangingLife: 1 })), 0); assert.equal(hangs(world('holm', { imaginedLand: true, imaginedLife: true, hangingLife: 3 })), 1); assert.equal(hangs(world('moon', { imaginedLand: true, imaginedLife: true, hangingLife: 1 })), 0); });
test('without imagined land nothing is made', () => { assert.deepEqual(stock(import.meta.dirname + '/out/none', { imaginedLand: false, imaginedLife: true, hangingLife: 1 }), {}); });
