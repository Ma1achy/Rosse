import { describe, expect, it } from 'vitest';
import { ACTIONS, SLOTS, type Context } from '../../../src/controls/actions';
import { DEVICES, binding, deviceOf, nature, text, type Device } from '../../../src/controls/inputs';
import { DT, Hands, STEP_MS, axis, pair, stick, type Event, type Said } from '../../../src/controls/hands';
import { Profile } from '../../../src/controls/profile';

const make = (context: Context = 'fly', profile = new Profile()) => { const c = { now: context }; return { c, profile, hands: new Hands(profile, () => c.now) }; };
let clock = 0;
/** Events at the start of the next step, then `n` steps. */
type Loose = Event extends infer E ? E extends Event ? Omit<E, 'at'> : never : never;
const run = (h: Hands, n: number, ...e: Loose[]): Said[] => { for (const x of e) h.say({ at: clock, ...x } as Event); return Array.from({ length: n }, () => h.one(clock += STEP_MS)); };
const down = (input: string): Loose => ({ kind: 'down', input }), up = (input: string): Loose => ({ kind: 'up', input });
const struck = (s: Said[]) => s.flatMap(x => x.struck);

/** Touches one input as a hand would, the held one first, and gives what was asked for. */
function touch(h: Hands, t: string): Said[] {
  const b = binding(t)!, out: Said[] = [];
  const press = (i: string) => run(h, 3, nature(i) === 'push' ? i.length > 6 ? { kind: 'stick', input: i.slice(0, 6), x: i[7] === 'x' ? Number(i[6] + '1') : 0, y: i[7] === 'y' ? Number(i[6] + '1') : 0 } : { kind: 'push', input: i, x: 1 } : down(i));
  const let_ = (i: string) => run(h, 3, nature(i) === 'push' ? i.length > 6 ? { kind: 'stick', input: i.slice(0, 6), x: 0, y: 0 } : { kind: 'push', input: i, x: 0 } : up(i));
  if (b.mod) out.push(...press(b.mod));
  switch (nature(b.input)) {
    case 'tap': out.push(...run(h, 2, { kind: 'tap', input: b.input })); break;
    case 'step': out.push(...run(h, 2, { kind: 'step', input: b.input, x: 120 })); break;
    case 'drag': out.push(...run(h, 2, { kind: 'drag', input: b.input, x: 9, y: 7 })); break;
    case 'stick': out.push(...run(h, 2, { kind: 'stick', input: b.input, x: 0.9, y: 0.3 }), ...run(h, 2, { kind: 'stick', input: b.input, x: 0, y: 0 })); break;
    default: out.push(...press(b.input), ...let_(b.input));
  }
  if (b.mod) out.push(...let_(b.mod));
  return out;
}
const asks = (said: Said[], id: string) => { const s = SLOTS.find(x => x.id === id)!, a = s.action.id; return said.some(x => x.struck.includes(a) || x.held.includes(a) || (s.end === 'whole' ? !!x.pairs[a] : s.action.kind === 'pair' ? Math.sign(pair(x, a)[s.axis]) === s.sign : Math.sign(axis(x, a)) === s.sign)); };

describe('actions', () => {
  it('are all asked for by every binding they have, in every place they work', () => {
    let n = 0;
    for (const set of [undefined, 'left', 'right'] as const) for (const s of SLOTS) for (const context of s.action.in) {
      const p = new Profile(); p.useSet(set);
      for (const b of p.all(s.id)) { const { hands } = make(context, p), said = touch(hands, text(b)); expect(asks(said, s.id), `${set} ${s.id} by ${text(b)} in ${context}: ${JSON.stringify(said.filter(x => x.struck.length || x.held.length || Object.keys(x.axes).length))}`).toBe(true); n++; }
    }
    expect(n).toBeGreaterThan(400);
  });
  it('do not bring another one along', () => {
    for (const s of SLOTS) for (const context of s.action.in) for (const b of new Profile().all(s.id)) {
      const { hands } = make(context), said = touch(hands, text(b));
      const others = new Set(said.flatMap(x => [...x.struck, ...Object.keys(x.axes), ...Object.keys(x.pairs), ...x.held])); others.delete(s.action.id);
      // What the held key means alone goes on if it is a held thing itself: Shift sinks, a trigger rises.
      const mod = b.mod && ACTIONS.filter(a => a.kind !== 'press' && [...SLOTS].some(o => o.action === a && new Profile().all(o.id).some(x => !x.mod && x.input === b.mod))).map(a => a.id as string);
      for (const o of mod || []) others.delete(o);
      expect([...others], `${s.id} by ${text(b)} in ${context}`).toEqual([]);
    }
  });
  it('can all be reached from keyboard and mouse, from a pad alone, and by touch', () => {
    const p = new Profile(), has = (ids: string[], d: Device[]) => ids.every(id => d.some(x => p.list(id, x).length));
    for (const a of ACTIONS) {
      const slots = SLOTS.filter(s => s.action === a), ends = slots.filter(s => s.end !== 'whole').map(s => s.id), whole = slots.filter(s => s.end === 'whole').map(s => s.id);
      expect(has(ends, ['keys']), `${a.id} by keys`).toBe(true);
      expect(has(whole.length ? whole : ends, ['pad']), `${a.id} by pad`).toBe(true);
      // By touch what has no finger or key of its own is in the list of all actions, which shows every slot (tray.ts).
      if (a.in.some(c => c !== 'menu' && c !== 'typing')) expect(has(['all'], ['touch'])).toBe(true);
    }
    for (const id of ['turn:whole', 'move:whole', 'pan:whole', 'dolly:+', 'dolly:-', 'speed:+', 'speed:-', 'rise:+', 'rise:-', 'jump', 'run', 'crouch', 'land', 'circle', 'centre', 'shutter']) expect(p.list(id, 'touch').length, id).toBeGreaterThan(0);
  });
  it('need no three keys, and have at most two bindings a device', () => {
    for (const set of [undefined, 'left', 'right'] as const) { const p = new Profile(); p.useSet(set); for (const s of SLOTS) for (const d of DEVICES) { const l = p.list(s.id, d); expect(l.length).toBeLessThanOrEqual(2); for (const t of l) { expect(t.split('&').length).toBeLessThanOrEqual(2); expect(deviceOf(binding(t)!.input)).toBe(d); } } }
  });
});

describe('steps', () => {
  it('strikes a key that is also held for something else on letting go, and not if it was used', () => {
    const { hands } = make('orbit');
    expect(struck(run(hands, 3, down('KeyF')))).toEqual([]);
    expect(struck(run(hands, 1, up('KeyF')))).toEqual(['circle']);
    run(hands, 2, down('KeyF')); const w = run(hands, 1, { kind: 'step', input: 'wheel:up', x: 120 });
    expect(axis(w[0]!, 'wave')).toBeCloseTo(120 * 0.0008, 5); expect(w[0]!.axes.dolly).toBeUndefined();
    expect(struck(run(hands, 2, up('KeyF')))).toEqual([]);
  });
  it('leaves keys with Ctrl to the browser, but undoes', () => {
    const { hands } = make();
    const s = run(hands, 3, down('Mod'), down('KeyW'), down('KeyZ')); expect(s.every(x => !x.pairs.move)).toBe(true); expect(struck(s)).toEqual(['undo']);
    expect(run(hands, 2, up('Mod')).every(x => !x.held.length)).toBe(true);
  });
  it('gives two quick clicks a meaning, slower ones if asked, and none to a drag', () => {
    const { hands, profile } = make('fly'), click = [down('mouse:0'), up('mouse:0')];
    run(hands, 2, ...click); expect(struck(run(hands, 2, ...click))).toEqual(['centre']);
    run(hands, 80); run(hands, 2, ...click); run(hands, 80); expect(struck(run(hands, 2, ...click))).toEqual([]);
    profile.feel.doubleMs = 1000; run(hands, 200); run(hands, 2, ...click); run(hands, 80); expect(struck(run(hands, 2, ...click))).toEqual(['centre']);
    run(hands, 200); run(hands, 2, ...click); expect(struck(run(hands, 2, down('mouse:0'), { kind: 'drag', input: 'mouse:drag0', x: 30, y: 0 }, up('mouse:0')))).toEqual([]);
  });
  it('holds or toggles', () => {
    const { hands, profile } = make('foot');
    expect(run(hands, 2, down('Shift'))[1]!.held).toEqual(['run']); expect(run(hands, 2, up('Shift'))[1]!.held).toEqual([]);
    profile.feel.toggle.run = true;
    run(hands, 2, down('Shift'), up('Shift')); expect(run(hands, 5)[4]!.held).toEqual(['run']);
    run(hands, 2, down('Shift'), up('Shift')); expect(run(hands, 1)[0]!.held).toEqual([]);
  });
  it('turns while the button that looks about is dragged', () => {
    const { hands } = make(); run(hands, 1, down('mouse:2'));
    const s = run(hands, 1, { kind: 'drag', input: 'mouse:drag2', x: 10, y: 0 })[0]!; expect(s.held).toEqual(['look']); expect(pair(s, 'turn')[0]).toBeCloseTo(0.024, 5);
  });
  it('takes hold of what it circles, and turns the eye when it flies', () => {
    const d: Loose = { kind: 'drag', input: 'mouse:drag0', x: 10, y: 0 };
    expect(pair(run(make('orbit').hands, 1, d)[0]!, 'turn')[0]).toBeLessThan(0); expect(pair(run(make('fly').hands, 1, d)[0]!, 'turn')[0]).toBeGreaterThan(0);
  });
  it('does not carry a press from a menu into the world', () => {
    const { hands, c } = make('menu'); expect(struck(run(hands, 2, down('pad:0')))).toEqual(['accept']);
    c.now = 'foot'; const s = run(hands, 5); expect(s.every(x => !x.held.length)).toBe(true); expect(struck(run(hands, 2, up('pad:0')))).toEqual([]);
  });
  it('walks through a list while a key is held', () => { expect(struck(run(make('menu').hands, 120, down('ArrowDown'))).length).toBe(1 + Math.floor((119 - 48) / 11) + 1); });
  it('stops at once when the pad goes in the middle of a turn', () => {
    const { hands } = make(); const s = run(hands, 60, { kind: 'stick', input: 'pad:rs', x: 1, y: 0 });
    expect(pair(s[59]!, 'turn')[0]).toBeCloseTo(2.4 * DT, 4);
    for (const x of run(hands, 5, { kind: 'gone', device: 'pad' })) expect(x).toEqual({ axes: {}, pairs: {}, struck: [], held: [] });
  });
  it('lets go of everything when the page is left', () => {
    const { hands } = make(); run(hands, 5, down('KeyW'), down('KeyZ'), { kind: 'push', input: 'pad:7', x: 0.7 });
    expect(run(hands, 1, { kind: 'gone' })[0]).toEqual({ axes: {}, pairs: {}, struck: [], held: [] });
  });
});

describe('feel', () => {
  it('has a round middle and a full edge on every side', () => {
    for (let i = 0; i < 360; i += 7) {
      const c = Math.cos(i / 57.3), s = Math.sin(i / 57.3), [x, y] = stick(c, s, 0.12, 2), [a, b] = stick(0.119 * c, 0.119 * s, 0.12, 2), [u, v] = stick(0.5 * c, 0.5 * s, 0.12, 2);
      expect(Math.hypot(x, y)).toBeCloseTo(1, 9); expect([a, b]).toEqual([0, 0]); expect(Math.hypot(u, v)).toBeCloseTo(((0.5 - 0.12) / 0.84) ** 2, 9); expect(u * s - v * c).toBeCloseTo(0, 9);
    }
  });
  it('spreads a great turn after a long frame and loses nothing of it', () => {
    const { hands } = make(), s = run(hands, 40, { kind: 'drag', input: 'mouse:move', x: 400, y: 0 }), t = s.map(x => pair(x, 'turn')[0]);
    expect(Math.max(...t)).toBeLessThanOrEqual(0.1200001); expect(t.reduce((a, b) => a + b)).toBeCloseTo(0.96, 5); expect(t[1]).toBeGreaterThan(0.1);
  });
  it('counts a long frame as a tenth of a second', () => {
    const { hands } = make(); let n = 0; hands.frame(0, () => n++); hands.frame(3000, () => n++); expect(n).toBe(12); hands.frame(3016.7, () => n++); expect(n).toBe(14);
  });
  it('gives every frame of a steady screen the same number of steps although its times shiver', () => {
    for (const [hz, want] of [[30, 4], [60, 2], [120, 1], [40, 3]] as const) {
      const { hands } = make(); let t = 1000; hands.frame(t, () => undefined);
      for (let i = 1; i < 2000; i++) { t = 1000 + i * 1000 / hz + 0.4 * Math.sin(i * 12.9898); expect(hands.frame(t, () => undefined), `${hz} at ${i}`).toBe(want); }
    }
  });
});
