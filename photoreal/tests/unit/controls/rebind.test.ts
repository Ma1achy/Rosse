import { beforeEach, describe, expect, it } from 'vitest';
import { SLOTS, slot, type ActionId } from '../../../src/controls/actions';
import { Hands, STEP_MS, type Event } from '../../../src/controls/hands';
import { DEVICES, text } from '../../../src/controls/inputs';
import { Layout, words } from '../../../src/controls/picture';
import { Profile } from '../../../src/controls/profile';
import { PATIENCE, Rebind, choices, type Ask } from '../../../src/controls/rebind';

let hands: Hands, r: Rebind, notes: string[], last: Ask | undefined, now = 0;
beforeEach(() => { hands = new Hands(new Profile(), () => 'menu'); notes = []; last = undefined; r = new Rebind({ hands, words: b => words(b, new Layout(), 'letters'), asked: a => { last = a; }, ended: n => notes.push(n) }); });
type Loose = Event extends infer E ? E extends Event ? Omit<E, 'at'> : never : never;
const say = (...e: Loose[]) => { const struck: ActionId[] = []; for (const x of e) { hands.say({ at: now, ...x } as Event); struck.push(...hands.one(now += STEP_MS).struck); } return struck; };
const press = (input: string) => say({ kind: 'down', input }, { kind: 'up', input }), list = (id: string, d: typeof DEVICES[number] = 'keys') => hands.profile.list(id, d);

describe('changing a binding', () => {
  it('takes the next key, and that key does nothing else', () => {
    r.start(slot('map')!, 'keys'); expect(press('KeyY')).toEqual([]); expect(list('map')).toEqual(['KeyY']); expect(notes).toEqual(['Map is now Y']); expect(r.ask).toBeUndefined(); expect(hands.grab).toBeUndefined();
    r.start(slot('map')!, 'keys', 1); say({ kind: 'down', input: 'Shift' }, { kind: 'down', input: 'KeyY' }); expect(list('map')).toEqual(['KeyY', 'Shift&KeyY']);
  });
  it('says who has it, and swaps or leaves it', () => {
    r.start(slot('map')!, 'keys'); press('KeyI'); expect(last!.clash!.has.map(h => [h.slot.id, h.got])).toEqual([['inspect', 'KeyM']]); expect(list('map')).toEqual(['KeyM']); expect(last!.listens).toBe(false);
    r.cancel(); expect(list('map')).toEqual(['KeyM']); expect(notes).toEqual(['']);
    r.start(slot('map')!, 'keys'); press('KeyI'); r.swap(); expect([list('map'), list('inspect')]).toEqual([['KeyI'], ['KeyM']]); expect(notes[1]).toBe('Swapped with Inspect');
  });
  it('goes on listening after a key that cannot be had, or another device, and says why', () => {
    r.start(slot('map')!, 'keys'); press('F5'); expect(last!.note).toMatch(/loads the page/); press('pad:3'); expect(last!.note).toMatch(/That is the pad/); press('Enter'); expect(notes).toEqual(['Map is now Enter']);
    r.start(slot('map')!, 'keys'); press('Escape'); expect(notes[1]).toBe('');
  });
  it('is done with the pad alone: the button that began it does not count, and waiting keeps the old one', () => {
    hands.say({ at: now, kind: 'down', input: 'pad:0' }); expect(hands.one(now += STEP_MS).struck).toEqual(['accept']);
    r.start(slot('jump')!, 'pad', 0, 0); say({ kind: 'up', input: 'pad:0' }); expect(r.ask!.listens).toBe(true); press('pad:2'); expect(last!.clash!.has[0]!.slot.id).toBe('inspect'); expect(press('pad:0')).toEqual(['accept']); r.swap(); expect([list('jump', 'pad'), list('inspect', 'pad')]).toEqual([['pad:2'], ['pad:0']]);
    r.start(slot('jump')!, 'pad', 0, 0); expect(r.tick(PATIENCE / 2)).toBe(0.5); expect(r.tick(PATIENCE)).toBe(1); expect(r.ask).toBeUndefined();
    r.start(slot('turn:whole')!, 'pad'); say({ kind: 'stick', input: 'pad:ls', x: 1, y: 0 }); expect(text(last!.clash!.b)).toBe('pad:ls');
    r.cancel(); say({ kind: 'stick', input: 'pad:ls', x: 1, y: 0 }); r.start(slot('jump')!, 'pad'); press('pad:3'); expect(r.ask!.listens).toBe(true); say({ kind: 'stick', input: 'pad:ls', x: 0, y: 0 }); press('pad:3'); expect(last!.clash!.has[0]!.slot.id).toBe('land');
    r.cancel(); r.start(slot('jump')!, 'pad'); r.clear(); expect(list('jump', 'pad')).toEqual([]);
  });
  it('hears the next key even when the press that began it was over within one slow frame', () => {
    hands.say({ at: now, kind: 'down', input: 'Enter' }); hands.say({ at: now + 30, kind: 'up', input: 'Enter' }); expect(hands.one(now += STEP_MS).struck).toEqual(['accept']);
    r.start(slot('map')!, 'keys'); press('KeyU'); expect(list('map')).toEqual(['KeyU']);
  });
  it('offers gestures that fit, for fingers and mouse', () => {
    for (const s of SLOTS) for (const d of ['touch', 'mouse'] as const) for (const b of choices(s, d)) { r.start(s, d); r.give(b); if (r.ask) { expect(r.ask.clash ?? r.ask.note, `${s.id} ${text(b)}`).toBeTruthy(); r.cancel(); } }
    expect(choices(slot('map')!, 'keys')).toEqual([]);
  });
});
