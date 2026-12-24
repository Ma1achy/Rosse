import { describe, expect, it } from 'vitest';
import type { Context } from '../../../src/controls/actions';
import { Hands, STEP_MS, STEPS, type Event, type Said } from '../../../src/controls/hands';
import { Pilot, type World } from '../../../src/controls/pilot';
import { Profile } from '../../../src/controls/profile';
import { Recorder, read, replay, saidAt, write } from '../../../src/controls/track';
import { wish } from '../../../src/controls/wish';
import { cameraEye, cameraRotationMatrix, defaultCamera, enterFlyFromOrbit, type CameraState } from '../../../src/rosse-core/camera';

const anchors = [{ x: 1, y: 0.4, z: 0, radius: 0.05 }, { x: -2, y: 1, z: 0.1, radius: 0.2 }], world: World = { anchors: () => anchors };
const flying = () => { const c = defaultCamera(1280, 800); enterFlyFromOrbit(c); c.fovYDeg = 55; c.focalLength_mm = undefined; return c; };
/** Forty hands' worth of things to do, at times that lie on no step. */
const session = (T = 6000): Event[] => {
  const e: Event[] = []; let r = 11; const next = () => (r = (r * 48271) % 2147483647) / 2147483647, keys = ['KeyW', 'KeyA', 'KeyD', 'Space', 'Shift', 'KeyE', 'ArrowLeft', 'KeyZ', 'KeyB'];
  for (let i = 0; i < 40; i++) { const at = next() * T, input = keys[Math.floor(next() * keys.length)]!; e.push({ at: at + 0.123, kind: 'down', input }, { at: at + 40 + next() * 900 + 0.123, kind: 'up', input }); }
  for (let i = 0; i < 300; i++) e.push({ at: next() * T, kind: 'drag', input: 'mouse:move', x: Math.round(40 * (next() - 0.5)), y: Math.round(30 * (next() - 0.5)) });
  for (let i = 0; i < 60; i++) { const a = next() * 6.28, l = next(); e.push({ at: next() * T, kind: 'stick', input: i % 2 ? 'pad:rs' : 'pad:ls', x: l * Math.cos(a), y: l * Math.sin(a) }); }
  for (let i = 0; i < 20; i++) e.push({ at: next() * T, kind: 'step', input: next() > 0.5 ? 'wheel:up' : 'wheel:down', x: 100 });
  e.push({ at: 2500.3, kind: 'down', input: 'KeyG' }, { at: 2560.3, kind: 'up', input: 'KeyG' }, { at: 2400.1, kind: 'point', x: 700, y: 390 });
  return e.sort((a, b) => a.at - b.at);
};
/** Lives through the events with frames at the given times and draws each: the way on whole steps, and every drawn eye. */
function live(events: Event[], frames: (i: number) => number, cam: CameraState, context: Context = 'fly') {
  const hands = new Hands(new Profile(), () => context), pilot = new Pilot(world), way: string[] = [], drawn: [number, number[]][] = [], rec = new Recorder(cam, pilot.state), said: Said[] = []; let n = 0;
  hands.frame(0, () => undefined);
  for (let i = 1; ; i++) {
    const t = frames(i); if (t > 6500) break;
    while (n < events.length && events[n]!.at <= t) hands.say(events[n++]!);
    pilot.frame(cam, hands, t, s => { rec.add(s, cam, pilot.state); way.push(JSON.stringify(cam)); said.push(s); });
    drawn.push([t, [...cameraEye(cam)]]); pilot.settle(cam);
  }
  return { way, drawn, track: rec.track, said, cam };
}

describe('a flight', () => {
  it('is the same bit for bit at 30, 60, 120, 144 and uneven frames', () => {
    const e = session(), at = (hz: number) => (i: number) => i * 1000 / hz, ref = live(e, at(120), flying()).way; expect(ref.length).toBe(780); expect(new Set(ref).size).toBeGreaterThan(700);
    let u = 0; const uneven = (i: number) => { if (i === 1) u = 0; return u += 5 + (i * 7919 % 83); };
    for (const f of [at(60), at(30), at(144), at(90), uneven]) { const w = live(e, f, flying()).way; const n = Math.min(w.length, ref.length); expect(n).toBeGreaterThan(760); const first = w.slice(0, n).findIndex((x, i) => x !== ref[i]); expect(first).toBe(-1); }
  });
  it('is flown again from its record, from the start and from a mark, after a trip through a file', () => {
    const start = flying(), before = structuredClone(start), { way, track } = live(session(), i => i * 16.7, start), text = write(track), t = read(text), again: string[] = [];
    replay(t, world, t.steps, c => again.push(JSON.stringify(c)), t.marks[0]); expect(again).toEqual(way); expect(before).toEqual(t.marks[0]!.camera);
    expect(t).toEqual(track); expect(text.length / track.said.length).toBeLessThan(75);
    const long = { ...t, marks: [...t.marks, { step: 300, camera: JSON.parse(way[299]!) as CameraState, pilot: { cruise: false } }] };
    const p = new Pilot(world), c = structuredClone(before); for (let i = 0; i < 300; i++) p.step(c, saidAt(t, i)); long.marks[1]!.pilot = structuredClone(p.state) as never;
    expect(JSON.stringify(replay(long, world, 700))).toBe(way[699]);
  });
  it('circles the same at every frame rate too', () => {
    const e = session(), a = live(e, i => i * 1000 / 120, defaultCamera(1280, 800), 'orbit').way, b = live(e, i => i * 1000 / 30, defaultCamera(1280, 800), 'orbit').way; expect(b).toEqual(a.slice(0, b.length)); expect(new Set(a).size).toBeGreaterThan(300);
  });
  it('is drawn smoothly between steps on a 144 Hz screen', () => {
    const e: Event[] = [{ at: 0.1, kind: 'down', input: 'KeyW' }], { drawn } = live(e, i => i * 1000 / 144, flying()), v = drawn.slice(300, 400).map(([t, p], i, a) => i ? Math.hypot(...p.map((x, k) => x - a[i - 1]![1][k]!)) / (t - a[i - 1]![0]) : NaN).slice(1);
    expect(Math.max(...v) / Math.min(...v)).toBeLessThan(1.03);
  });
  it('does not jump over a long frame', () => {
    const e: Event[] = [{ at: 0.1, kind: 'down', input: 'KeyW' }], times = [...Array.from({ length: 120 }, (_, i) => (i + 1) * 16.6667), 4000, 4016.7], { drawn } = live(e, i => times[i - 1] ?? 9999, flying());
    const d = drawn.map(([, p], i) => i ? Math.hypot(...p.map((x, k) => x - drawn[i - 1]![1][k]!)) : 0); expect(d[120]! / d[119]!).toBeLessThan(6.8);
  });
  it('stops when the pad goes, within half a second and without another turn', () => {
    const c = flying(), h = new Hands(new Profile(), () => 'fly'), p = new Pilot(world); h.frame(0, () => undefined);
    h.say({ at: 1, kind: 'stick', input: 'pad:rs', x: 1, y: 0 }); h.say({ at: 1, kind: 'stick', input: 'pad:ls', x: 0, y: -1 });
    for (let i = 1; i < 60; i++) { p.frame(c, h, i * 16.7); p.settle(c); }
    h.say({ at: 990, kind: 'gone', device: 'pad' }); p.frame(c, h, 60 * 16.7); p.settle(c); const q = [...c.flyQuat!];
    let moved = true; for (let i = 61; i < 300; i++) { moved = p.frame(c, h, i * 16.7); p.settle(c); } expect(moved).toBe(false); c.flyQuat!.forEach((v, i) => expect(v).toBeCloseTo(q[i]!, 9));
  });
  it('looks about without leaving its way, and looks ahead again', () => {
    const c = flying(), h = new Hands(new Profile(), () => 'fly'), p = new Pilot(world), go = (n: number) => { for (let i = 0; i < n; i++) p.step(c, h.one(h.step * STEP_MS + STEP_MS)); }, dir = () => { const v = c.flyVel!, l = Math.hypot(...v); return v.map(x => x / l); };
    const at = () => h.step * STEP_MS; h.say({ at: at(), kind: 'down', input: 'KeyW' }); go(120); const way = dir(), q = [...c.flyQuat!];
    h.say({ at: at(), kind: 'down', input: 'KeyZ' }); h.say({ at: at(), kind: 'drag', input: 'mouse:move', x: 300, y: 40 }); go(60);
    expect(way[0]! * -cameraRotationMatrix(c)[6]! + way[1]! * -cameraRotationMatrix(c)[7]! + way[2]! * -cameraRotationMatrix(c)[8]!).toBeLessThan(0.9); dir().forEach((x, i) => expect(x).toBeCloseTo(way[i]!, 6));
    h.say({ at: at(), kind: 'up', input: 'KeyZ' }); go(60); expect(c.flyQuat).toEqual(q);
  });
  it('turns less through a long lens', () => {
    const turn = (f: number) => { const c = flying(); c.fovYDeg = f; const a = [...cameraRotationMatrix(c)]; new Pilot(world).step(c, { axes: {}, pairs: { turn: [0.02, 0] }, struck: [], held: [] }); const b = cameraRotationMatrix(c); return Math.acos(Math.min(1, a[6]! * b[6]! + a[7]! * b[7]! + a[8]! * b[8]!)); };
    expect(turn(5) / turn(55)).toBeCloseTo(Math.tan(2.5 / 57.29578) / Math.tan(27.5 / 57.29578), 1);
  });
});
describe('the map', () => {
  it('goes out and up, and the same action leads back to where you stood, exactly', () => {
    for (const make of [flying, () => defaultCamera(1280, 800)]) {
      const c = make(), stood = structuredClone(c), h = new Hands(new Profile(), () => c.mode === 'fly' ? 'fly' : 'orbit'), p = new Pilot(world), ways: number[] = [];
      const go = (n: number, input?: string) => { for (let i = 0; i < n; i++) { if (i < 2 && input) h.say({ at: h.step * STEP_MS, kind: i ? 'up' : 'down', input }); const a = cameraEye(c); p.step(c, h.one(h.step * STEP_MS + STEP_MS)); const b = cameraEye(c); ways.push(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])); } };
      const far = () => c.orbitDistance ?? 0;
      go(1); const near = far(); go(200, 'KeyM'); expect(c.mode).not.toBe('fly'); if (near) expect(far() / near).toBeGreaterThan(4);
      h.say({ at: h.step * STEP_MS, kind: 'drag', input: 'mouse:drag0', x: 200, y: 30 }); go(60);
      const most = Math.max(...ways); go(200, 'KeyM'); expect(c).toEqual(stood); expect(p.state).toEqual({ cruise: false }); expect(ways.at(-1)).toBe(0); expect(Math.max(...ways)).toBeLessThan(most * 4);
    }
  });
});
it('gives the visitor on foot his wishes', () => {
  const s: Said = { axes: {}, pairs: { move: [0.5, -1], turn: [0.01, 0.02] }, struck: ['land'], held: ['run', 'jump'] };
  expect(wish(s, false)).toEqual({ ahead: 1, aside: 0.5, rise: 1, turn: 0.01, tilt: -0.02, run: true, jump: true, crouch: false, fly: true, land: false }); expect(STEPS).toBe(120);
});
