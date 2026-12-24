import { describe, expect, it } from 'vitest';
import { ACTIONS, SLOTS, groupOf, slot } from '../../../src/controls/actions';
import { DEFAULTS, FIXED, SETS } from '../../../src/controls/defaults';
import { DEVICES, binding, deviceOf, kept, text, unfit } from '../../../src/controls/inputs';
import { Profile, load, save } from '../../../src/controls/profile';

const b = (t: string) => binding(t)!;
describe('defaults', () => {
  it('name real slots, fit them, are free in the browser and never clash', () => {
    for (const table of [DEFAULTS, SETS.left, SETS.right, FIXED]) for (const id of Object.keys(table)) expect(slot(id), id).toBeDefined();
    for (const s of SLOTS) expect(DEFAULTS[s.id] ?? {}, s.id).toBeTypeOf('object');
    const bad: string[] = [];
    for (const set of [undefined, 'left', 'right'] as const) {
      const p = new Profile(); p.useSet(set);
      for (const s of SLOTS) for (const x of p.all(s.id)) {
        if (unfit(s, x.input)) bad.push(`${set} ${s.id} ${text(x)} unfit`);
        if (kept(x) && !FIXED[s.id]?.includes(text(x))) bad.push(`${set} ${s.id} ${text(x)} kept`);
        for (const c of p.clashes(s.id, x)) if (s.id < c.slot.id) bad.push(`${set} ${s.id} and ${c.slot.id} on ${text(x)}`);
      }
    }
    expect(bad).toEqual([]);
  });
  it('every action has a heading', () => { for (const a of ACTIONS) expect(groupOf(a), a.id).toBeGreaterThanOrEqual(0); });
  it('one-handed sets keep to their side and reach the main things', () => {
    const left = new Set('Backquote Digit1 Digit2 Digit3 Digit4 Digit5 KeyQ KeyW KeyE KeyR KeyT KeyA KeyS KeyD KeyF KeyG KeyZ KeyX KeyC KeyV KeyB Shift Space Escape Mod'.split(' '));
    const right = new Set('Digit6 Digit7 Digit8 Digit9 Digit0 Minus Equal KeyY KeyU KeyI KeyO KeyP BracketLeft BracketRight KeyH KeyJ KeyK KeyL Semicolon Quote Backslash KeyB KeyN KeyM Comma Period Slash Shift Space Enter ArrowUp ArrowDown ArrowLeft ArrowRight PageUp PageDown Delete Backspace Escape Mod'.split(' '));
    const main = ['move:left', 'move:right', 'move:up', 'move:down', 'turn:left', 'turn:right', 'turn:up', 'turn:down', 'rise:-', 'rise:+', 'roll:-', 'roll:+', 'pan:left', 'pan:up', 'dolly:-', 'dolly:+', 'speed:-', 'speed:+', 'zoom:-', 'zoom:+', 'jump', 'run', 'crouch', 'land', 'circle', 'shutter', 'pullback', 'journey', 'settings', 'all'];
    const thumbs = ['move:whole', 'turn:whole', 'pan:whole', 'rise:-', 'rise:+', 'dolly:-', 'dolly:+', 'jump', 'run', 'crouch', 'all', 'settings', 'menuup', 'menudown', 'accept', 'back'];
    const missing: string[] = [];
    for (const [set, side, near] of [['left', left, /^pad:(ls|4$|6$|8$|9$|10$|1[2-5]$)/], ['right', right, /^pad:(rs|[01235]$|7$|9$|11$)/]] as const) {
      const p = new Profile(); p.useSet(set);
      for (const id of main) if (!p.list(id, 'keys').some(t => t.split('&').every(i => side.has(i)))) missing.push(`${set} ${id} keys`);
      for (const id of thumbs) if (!p.all(id).some(x => deviceOf(x.input) === 'pad' && text(x).split('&').every(i => near.test(i)))) missing.push(`${set} ${id} pad`);
    }
    expect(missing).toEqual([]);
  });
});
describe('changing', () => {
  it('shows who has a key, and trades', () => {
    const p = new Profile(); expect(p.clashes('find', b('KeyI')).map(c => c.slot.id)).toEqual(['inspect']);
    expect(p.swap('find', b('KeyI'), 0, true)).toMatchObject([{ got: 'Slash' }]); expect(p.list('find', 'keys')).toEqual(['Slash']);
    p.swap('find', b('KeyI')); expect(p.list('find', 'keys')).toEqual(['KeyI']); expect(p.list('inspect', 'keys')).toEqual(['Slash']);
  });
  it('leaves the other without one when the old one does not fit it', () => {
    const p = new Profile(); p.clear('find', 'keys');
    const got = p.swap('find', b('KeyI')); expect(got).toHaveLength(1); expect(got[0]!.got).toBeUndefined(); expect(p.list('inspect', 'keys')).toEqual([]);
  });
  it('sees a clash only where both work, and with the same key held', () => {
    const p = new Profile(); expect(p.clashes('jump', b('Space'))).toEqual([]); expect(p.clashes('rise:+', b('KeyC')).map(c => c.slot.id)).toEqual(['centre']); expect(p.clashes('crouch', b('Shift&KeyC'))).toEqual([]);
    expect(p.clashes('roll:+', b('pad:rs+x')).map(c => c.slot.id)).toEqual(['turn:whole']);
  });
  it('refuses what the browser keeps, what cannot fit, and what must always work, with a reason', () => {
    const p = new Profile();
    for (const [id, t] of [['find', 'Escape'], ['find', 'Tab'], ['find', 'F5'], ['find', 'Mod&KeyW'], ['jump', 'Mod'], ['jump', 'wheel:up'], ['find', 'pad:ls'], ['turn:whole', 'pad:0'], ['move:whole', 'mouse:move'], ['erase', 'Enter'], ['accept', 'ArrowUp'], ['shutter', 'pad:9'], ['find', 'pad:16']] as const) expect(p.refuse(id, b(t)), `${id} ${t}`).toMatch(/\.$/);
    expect(p.refuse('find', b('KeyI'))).toBeUndefined(); expect(p.refuse('undo', b('Mod&KeyY'))).toBeUndefined();
  });
  it('never keeps a clash, whatever is pressed', () => {
    const p = new Profile(), keys = ['KeyA', 'KeyW', 'Space', 'Shift', 'Shift&KeyC', 'pad:0', 'pad:rs', 'pad:4&pad:0', 'wheel:up', 'KeyQ', 'Slash', 'pad:ls+x', 'mouse:drag0', 'pad:7']; let n = 7;
    for (let i = 0; i < 3000; i++) {
      n = (n * 48271) % 2147483647; const s = SLOTS[n % SLOTS.length]!, k = b(keys[(n >> 8) % keys.length]!), place = (n >> 16) % 2;
      if (i % 11 === 10) p.reset(s.id); else if (i % 7 === 6) p.clear(s.id, deviceOf(k.input), place); else if (!p.refuse(s.id, k)) p.swap(s.id, k, place);
    }
    for (const s of SLOTS) for (const x of p.all(s.id)) expect(p.clashes(s.id, x).map(c => c.slot.id), `${s.id} ${text(x)}`).toEqual([]);
    for (const s of SLOTS) for (const d of DEVICES) expect(p.list(s.id, d).length).toBeLessThanOrEqual(2);
  });
  it('clears one, resets one, resets all', () => {
    const p = new Profile(); p.bind('find', b('KeyN'), 1); expect(p.list('find', 'keys')).toEqual(['Slash', 'KeyN']);
    p.clear('find', 'keys', 0); expect(p.list('find', 'keys')).toEqual(['KeyN']); p.reset('find'); expect(p.list('find', 'keys')).toEqual(['Slash']); expect(p.touched).toBe(false);
    p.swap('find', b('KeyI')); p.reset('inspect'); expect(p.list('inspect', 'keys')).toEqual(['KeyI']); expect(p.list('find', 'keys')).toEqual([]);
    p.feel.curve = 3; p.useSet('left'); p.resetAll(); expect(p.file()).toBe(new Profile().file());
  });
});
describe('the file', () => {
  it('gives back what was put in, and is small', () => {
    const p = new Profile(); p.useSet('right'); p.swap('find', b('KeyG')); p.feel.dead = 0.2; p.feel.toggle.run = true; p.pads['odd pad'] = { buttons: { 0: { b: 3 }, 12: { a: 9, on: -1, off: 1.286 } }, axes: { 0: { a: 0, sign: 1 } } };
    const q = Profile.read(p.file()); expect(q).toMatchObject({ dropped: 0, broken: false }); expect(q.profile.file()).toBe(p.file()); expect(p.file().length).toBeLessThan(1500);
  });
  it('never throws, and falls back', () => {
    const ok = '{"rosse":"controls","version":1,';
    for (const t of ['', '{', 'null', '[]', '7', '{"rosse":"controls"}', '{"rosse":"controls","version":2}', 'x'.repeat(70000), ok + '"bindings":7}', ok + '"bindings":{"find":{"keys":["KeyI"]}}}', ok + '"bindings":{"find":{"keys":[7,"Nope","A&B&C","Escape"]},"__proto__":{"keys":["KeyA"]},"constructor":{}}}', ok + '"feel":{"dead":"x","curve":99,"toggle":{"find":true,"nope":true}},"pads":{"a":{"buttons":{"99":{"b":1}}}}}']) {
      const { profile } = Profile.read(t); for (const s of SLOTS) for (const x of profile.all(s.id)) expect(profile.clashes(s.id, x)).toEqual([]);
      expect(profile.feel.curve).toBeLessThanOrEqual(3); expect(profile.list('back', 'keys')).toEqual(['Escape']);
    }
    expect(load(() => { throw new Error('shut'); }).note).toMatch(/keeps no settings/); expect(load(() => ({ getItem: () => '{oops', setItem() {} })).profile.touched).toBe(false);
    expect(save(() => ({ getItem: () => null, setItem() { throw new Error('full'); } }), new Profile())).toBe(false);
  });
});
