// What a voyage asks of a ship, from the worlds' own numbers: kicks by round orbits and Hohmann's way (within a few hundredths of the full answer of the shared journey module; see tests).
import { facts, mu, world, type World } from '../record/worlds.ts';
import { PI, TAU, pow } from '../record/num.ts';
export type Goal = 'hop' | 'orbit' | 'near' | string;
export interface Need { goal: string; world: string; /** kicks after low orbit, m/s */ out: number; stop: number; down: number; up: number; home: number; /** s on the way */ time: number }
const LOW = 2e5;
/** Speed added in a low orbit (height h) to leave a world with speed v left over. */
export const leave = (w: World, h: number, v: number) => Math.sqrt(v * v + 2 * mu(w) / (w.R + h)) - Math.sqrt(mu(w) / (w.R + h));
const hohmann = (m: number, a: number, b: number) => { const s = (a + b) / 2; return { first: Math.abs(Math.sqrt(m * (2 / a - 1 / s)) - Math.sqrt(m / a)), last: Math.abs(Math.sqrt(m / b) - Math.sqrt(m * (2 / b - 1 / s))), time: PI * Math.sqrt(s * s * s / m) }; };
const chute = (w: World) => { const f = facts(w); return f.pressure > 3e4 ? 0 : f.pressure > 3e3 ? 700 : 1.12 * Math.sqrt(w.g * w.R); };
export function need(id: string): Need {
  const h = world('here'), low = h.R + LOW, w = world(id), to = Math.sqrt(w.g * w.R);
  if (w.parent === 'here') { const t = hohmann(mu(h), low, w.a), stop = leave(w, 2e4, t.last); return { goal: id, world: id, out: t.first, stop, down: 1.12 * to, up: 1.08 * to, home: stop, time: t.time }; }
  const p = w.parent === 'lamp' ? w : world(w.parent!), sun = mu(world('lamp')), t = hohmann(sun, h.a, p.a), out = leave(h, LOW, t.first), lift = facts(w).pressure > 5e5 ? 1.6 : facts(w).pressure > 3e4 ? 1.25 : 1.08;
  if (p === w) { const stop = facts(w).pressure > 3e3 ? 150 : leave(w, 5e4, t.last); return { goal: id, world: id, out, stop, down: chute(w), up: lift * to, home: leave(w, 5e4, t.last), time: t.time }; }
  const at = leave(p, w.a - p.R, t.last) + 0, stop = facts(w).pressure > 3e4 ? 200 : leave(w, 2e4, at * .7); return { goal: id, world: id, out, stop, down: chute(w), up: lift * to, home: stop, time: t.time };
}
/** Days between good moments to leave, and how far off the best one t is, as a share of a turn (-.5 to .5). */
export function window(id: string, t: number) {
  let w = world(id); while (w.parent !== 'lamp') { if (w.parent === 'here') return { every: 0, off: 0, wait: 0 }; w = world(w.parent!); }
  const h = world('here'), yh = facts(h).year, y = facts(w).year, way = need(w.id).time, rate = 1 / y - 1 / yh; // turns a second the other gains on us
  const lon = (q: World, yr: number) => (q.node + q.peri + q.mean) / 360 + t / yr, lead = lon(w, y) - lon(h, yh), best = .5 - way / y; let off = lead - best; off -= Math.round(off); let wait = -off / rate; if (wait < 0) wait += 1 / Math.abs(rate); return { every: 1 / Math.abs(rate), off, wait };
}
void TAU; void pow;
