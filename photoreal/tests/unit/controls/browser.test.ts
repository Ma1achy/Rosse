import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import type { Context } from '../../../src/controls/actions';
import { listenKeys, listenPointer } from '../../../src/controls/browser';
import { Hands, STEP_MS, axis, pair, type Said } from '../../../src/controls/hands';
import { Layout } from '../../../src/controls/picture';
import { Profile } from '../../../src/controls/profile';
import { page, type Page } from './fakes';

let p: Page, hands: Hands, where: Context, off: (() => void)[], layout: Layout;
beforeEach(() => {
  p = page(); where = 'fly'; layout = new Layout(); hands = new Hands(new Profile(), () => where);
  off = [listenPointer(p.el, e => hands.say(e), { thumb: () => where === 'fly', place: (x, y) => [x, y] }), listenKeys({ hands, layout, context: () => where })]; hands.frame(p.now, () => undefined);
});
afterEach(() => { for (const f of off) f(); });
/** Lets `ms` go by, and gives what was asked for meanwhile. */
const wait = (ms = 50): Said[] => { const out: Said[] = [], end = p.now + ms; while (p.now < end) { p.now += STEP_MS; hands.frame(p.now, s => out.push(s)); } return out; };
const key = (code: string, more = {}, to: EventTarget | 'window' = 'window') => p.fire(to, 'keydown', { code, key: code.replace('Key', '').toLowerCase(), repeat: false, isComposing: false, ...more }).stopped, lift = (code: string, more = {}) => p.fire('window', 'keyup', { code, ...more });
const struck = (s: Said[]) => s.flatMap(x => x.struck), turned = (s: Said[]) => s.reduce((a, x) => a + pair(x, 'turn')[0], 0);
const mouse = (type: string, x: number, y: number, buttons: number, more = {}) => p.fire(p.el, type, { pointerType: 'mouse', clientX: x, clientY: y, buttons, movementX: 0, movementY: 0, ...more });
const finger = (type: string, id: number, x: number, y: number) => p.fire(p.el, type, { pointerType: 'touch', pointerId: id, clientX: x, clientY: y, buttons: 1 });

describe('the keyboard', () => {
  it('goes by the place on the board, holds until let go, and does not count repeats', () => {
    expect(key('KeyW', { key: 'z' })).toBe(true); expect(pair(wait().at(-1)!, 'move')[1]).toBeCloseTo(-1, 2); expect(layout.label('KeyW')).toBe('Z');
    key('KeyW', { repeat: true }); expect(pair(wait().at(-1)!, 'move')[1]).toBeCloseTo(-1, 2); lift('KeyW'); wait(); expect(pair(wait().at(-1)!, 'move')[1]).toBe(0);
    key('KeyM'); key('KeyM', { repeat: true }); expect(struck(wait())).toEqual(['map']);
  });
  it('leaves the browser its own keys, and text to the text field', () => {
    // Ctrl and R within one frame, as fast hands or a slow frame bring them; then Ctrl from before the page had the keys.
    key('ControlLeft', { ctrlKey: true }); expect(key('KeyR', { ctrlKey: true })).toBe(false); expect(struck(wait())).toEqual([]); lift('KeyR', { ctrlKey: true }); lift('ControlLeft');
    expect(key('KeyR', { ctrlKey: true })).toBe(false); lift('KeyR'); expect(struck(wait())).toEqual([]);
    key('MetaLeft', { metaKey: true }); expect(key('KeyZ', { metaKey: true })).toBe(true); expect(struck(wait())).toEqual(['undo']); lift('MetaLeft'); wait();
    expect(key('F5')).toBe(false); lift('F5'); const text = p.input('search'); expect(key('KeyM', {}, text)).toBe(false); expect(struck(wait())).toEqual([]);
    const slide = p.input('range'); expect(key('KeyM', {}, slide)).toBe(false); expect(key('Space', {}, p.button)).toBe(false); expect(struck(wait())).toEqual([]);
  });
  it('counts both Shift keys as one, and forgives a Shift whose end was never told', () => {
    key('ShiftLeft', { shiftKey: true }); key('ShiftRight', { shiftKey: true }); lift('ShiftLeft', { shiftKey: true }); expect(axis(wait().at(-1)!, 'rise')).toBeLessThan(-0.9); lift('ShiftRight'); wait(); expect(axis(wait().at(-1)!, 'rise')).toBe(0);
    key('ShiftLeft', { shiftKey: true }); wait(); key('KeyC'); expect(struck(wait())).toEqual(['centre']); expect(axis(wait().at(-1)!, 'rise')).toBe(0);
  });
  it('lets go when the window loses the keys or is hidden', () => {
    for (const leave of [() => p.fire('window', 'blur', { timeStamp: performance.now() }), () => p.hide()]) { key('KeyD'); expect(pair(wait().at(-1)!, 'move')[0]).toBeGreaterThan(0.9); const now = performance.now; performance.now = () => p.now; leave(); performance.now = now; expect(wait().at(-1)).toEqual({ axes: {}, pairs: {}, struck: [], held: [] }); }
  });
});
describe('the mouse', () => {
  it('turns by dragging, and by moving while the pointer is held', () => {
    mouse('pointerdown', 100, 100, 1); mouse('pointermove', 150, 100, 1); mouse('pointerup', 150, 100, 0); expect(turned(wait(200))).toBeCloseTo(50 * 0.0024, 5);
    mouse('pointermove', 200, 100, 0); expect(turned(wait())).toBe(0);
    p.lock(true); for (const movementX of [300, 300, 10, 10]) mouse('pointermove', 0, 0, 0, { movementX }); expect(turned(wait(200))).toBeCloseTo(20 * 0.0024, 5);
  });
  it('tells wheel, sideways wheel and trackpad pinch apart, in any unit', () => {
    where = 'orbit'; const wheel = (o: object) => { p.fire(p.el, 'wheel', { deltaMode: 0, deltaX: 0, deltaY: 0, clientX: 5, clientY: 5, ...o }); return wait(900).reduce((a, s) => a + axis(s, 'dolly'), 0); };
    expect(wheel({ deltaY: -120 })).toBeCloseTo(120 * 0.00145, 3); expect(wheel({ deltaY: 3, deltaMode: 1 })).toBeCloseTo(-48 * 0.00145, 3); expect(wheel({ deltaY: -30, ctrlKey: true })).toBeCloseTo(30 * 0.00145, 3); expect(wheel({ deltaX: 90 })).toBe(0);
    expect(wheel({ deltaX: -90, shiftKey: true })).toBeCloseTo(90 * 0.00145, 3);
  });
});
describe('fingers', () => {
  it('turn with one, slide and pinch with two, and tap', () => {
    where = 'orbit'; finger('pointerdown', 1, 600, 200); finger('pointermove', 1, 640, 200); expect(Math.abs(turned(wait(200)))).toBeCloseTo(40 * 0.0024, 5);
    finger('pointerdown', 2, 740, 200); finger('pointermove', 2, 840, 200); const s = wait(900); expect(s.reduce((a, x) => a + axis(x, 'dolly'), 0)).toBeCloseTo(Math.log(2), 2); expect(s.some(x => x.pairs.pan)).toBe(true); expect(turned(s)).toBe(0);
    finger('pointerup', 1, 640, 200); finger('pointerup', 2, 840, 200); expect(struck(wait())).toEqual([]);
    finger('pointerdown', 3, 700, 100); finger('pointerdown', 4, 760, 100); p.now += 30; finger('pointerup', 3, 700, 100); finger('pointerup', 4, 760, 100); expect(struck(wait())).toEqual(['all']);
    for (let i = 0; i < 2; i++) { finger('pointerdown', 5, 700, 100); p.now += 30; finger('pointerup', 5, 700, 100); p.now += 60; } expect(struck(wait())).toContain('centre');
  });
  it('fly: the left thumb goes while the other looks', () => {
    finger('pointerdown', 1, 100, 400); finger('pointermove', 1, 100, 300); finger('pointerdown', 2, 800, 200); finger('pointermove', 2, 820, 200); const s = wait(100);
    expect(pair(s.at(-1)!, 'move')[1]).toBeCloseTo(-1, 2); expect(turned(s)).toBeCloseTo(20 * 0.0024, 5);
    p.fire(p.el, 'pointercancel', { pointerType: 'touch', pointerId: 1, clientX: 100, clientY: 300, buttons: 0 }); wait(); expect(pair(wait().at(-1)!, 'move')[1]).toBe(0);
  });
});
