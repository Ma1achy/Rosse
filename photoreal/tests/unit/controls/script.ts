/** A flight with everything in it, made from a fixed list of events: for the tests here and for the same sum in a browser. */
import { Hands, STEP_MS, type Event } from '../../../src/controls/hands';
import { Pilot, type World } from '../../../src/controls/pilot';
import { Profile } from '../../../src/controls/profile';
import { cos, sin } from '../../../src/universe/det';
import { defaultCamera, enterFlyFromOrbit, type CameraState } from '../../../src/rosse-core/camera';

const anchors = [{ x: 1, y: 0.4, z: 0, radius: 0.05 }, { x: -2, y: 1, z: 0.1, radius: 0.2 }] as const;
export const world: World = { anchors: () => [...anchors] };
export const flying = () => { const c = defaultCamera(1280, 800); enterFlyFromOrbit(c); c.fovYDeg = 55; c.focalLength_mm = undefined; return c; };
/** Forty hands' worth of things to do, at times that lie on no step. */
export const session = (T = 6000): Event[] => {
  const e: Event[] = []; let r = 11; const next = () => (r = (r * 48271) % 2147483647) / 2147483647, keys = ['KeyW', 'KeyA', 'KeyD', 'Space', 'Shift', 'KeyE', 'ArrowLeft', 'KeyZ', 'KeyB'];
  for (let i = 0; i < 40; i++) { const at = next() * T, input = keys[Math.floor(next() * keys.length)]!; e.push({ at: at + 0.123, kind: 'down', input }, { at: at + 40 + next() * 900 + 0.123, kind: 'up', input }); }
  for (let i = 0; i < 300; i++) e.push({ at: next() * T, kind: 'drag', input: 'mouse:move', x: Math.round(40 * (next() - 0.5)), y: Math.round(30 * (next() - 0.5)) });
  for (let i = 0; i < 60; i++) { const a = next() * 6.28, l = next(); e.push({ at: next() * T, kind: 'stick', input: i % 2 ? 'pad:rs' : 'pad:ls', x: l * cos(a), y: l * sin(a) }); }
  for (let i = 0; i < 20; i++) e.push({ at: next() * T, kind: 'step', input: next() > 0.5 ? 'wheel:up' : 'wheel:down', x: 100 });
  e.push({ at: 2500.3, kind: 'down', input: 'KeyG' }, { at: 2560.3, kind: 'up', input: 'KeyG' }, { at: 2400.1, kind: 'point', x: 700, y: 390 });
  return e.sort((a, b) => a.at - b.at);
};

/** Flown, mapped, circled, flown on: the camera after every step, as text. */
export function scripted(): string[] {
  const cam: CameraState = flying(), pilot = new Pilot(world), hands = new Hands(new Profile(), () => cam.mode === 'fly' ? 'fly' : 'orbit'), out: string[] = [];
  const more: Event[] = [[4000, 'KeyF'], [4600, 'KeyF'], [4900, 'KeyM'], [6200, 'KeyM']].flatMap(([at, input]): Event[] => [{ at: Number(at) + 0.4, kind: 'down', input: String(input) }, { at: Number(at) + 30.4, kind: 'up', input: String(input) }]);
  for (const e of [...session(), ...more].sort((a, b) => a.at - b.at)) hands.say(e);
  for (let n = 1; n <= 1000; n++) { pilot.step(cam, hands.one(n * STEP_MS)); out.push(JSON.stringify(cam)); }
  return out;
}
export function hash(lines: readonly string[]): string { let h = 0x811c9dc5; for (const l of lines) for (let i = 0; i < l.length; i++) h = Math.imul(h ^ l.charCodeAt(i), 16777619) >>> 0; return h.toString(16).padStart(8, '0'); }
