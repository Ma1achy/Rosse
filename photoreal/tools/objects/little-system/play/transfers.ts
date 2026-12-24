// Voyages by the shared orbit maths (journey/transfer.ts): real windows, real waits, whole paths that the interface can draw. Nothing about orbits is worked out twice here.
import { transfer, type Route } from '../shared/journey/transfer.ts';
import { system, world, facts } from '../record/worlds.ts';
import { need, window } from './needs.ts';
import { pow } from '../record/num.ts';
export interface Chance { goal: string; /** s after the clock's zero */ leave: number; arrive: number; dv: number; route: Route }
const sys = system();
/** Path from low orbit about Here to low orbit about the goal, both kicks. For a moon of another planet the way ends in a wide orbit about that planet. */
export function go(goal: string, leave: number, arrive: number): Route | null { const w = world(goal), to = w.parent === 'lamp' || w.parent === 'here' ? w : world(w.parent!), h = world('here'), top = facts(to).top;
  return transfer(sys, { from: { world: 'here', q: h.R + 2e5, pole: [0, 0, 1] }, to: { world: to.id, q: to.R + Math.max(5e4, top) + (to.id === 'goodness' ? 2e8 : 0), pole: [0, 0, to.inc > 90 ? -1 : 1] }, leave, arrive, pole: [0, 0, 1] }); }
/** The best leaving time within one round of chances after t: a net over leaving and lasting, closed in five times. */
export function best(goal: string, t: number): Chance | null {
  const w = window(goal, t), n = need(goal), mid = t + (w.every ? w.wait : 86400), wide = w.every ? w.every * .12 : 12 * 86400; let a = mid, d = n.time, sa = wide, sd = n.time * .3, top: Chance | null = null;
  for (let k = 0; k < 6; k++) { let at: [number, number] = [a, d]; for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) { const l = a + i / 4 * sa, long = d + j / 4 * sd; if (l < t || long < n.time * .2) continue; const r = go(goal, l, l + long); if (r && (!top || r.dv < top.dv)) { top = { goal, leave: l, arrive: l + long, dv: r.dv, route: r }; at = [l, long]; } } a = at[0]; d = at[1]; sa *= .38; sd *= .38; }
  return top;
}
/** What it costs to leave today instead, m/s, for a table of days. */
export const calendar = (goal: string, t: number, days: number, step: number) => { const n = need(goal), out: { day: number; dv: number | null }[] = []; for (let x = 0; x <= days; x += step) { let m = Infinity; for (const k of [.45, .6, .75, .9, 1.05, 1.2, 1.4]) { const r = go(goal, t + x * 86400, t + x * 86400 + n.time * k); if (r && r.dv < m) m = r.dv; } out.push({ day: x, dv: m === Infinity ? null : m }); } return out; };
void pow;
