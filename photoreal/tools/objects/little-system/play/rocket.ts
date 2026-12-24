// The shared way to a rocket (task, then stages, then a form), and then the same with the checks turned loose. The sound rocket always exists first: every fault is a change to it,
// with a name, so a page can say what was meant and what was built. When cloud/spacecraft has its maker, `sound` should be its answer; the faults stay here.
import { between, chance, clamp, exp, log, PI, pow } from '../record/num.ts';
import { need, type Need } from './needs.ts';
import { HABIT, type Habit } from '../record/people.ts';
export type Fuel = 'solid' | 'oil' | 'hydrogen' | 'tar';
/** speed of the jet at sea level and in space, m/s; dry over fuel; fuel kg/m3 */
export const FUEL: Record<Fuel, { sea: number; vac: number; dry: number; rho: number; /** K at the nozzle's end */ T: number }> = { solid: { sea: 2350, vac: 2630, dry: .13, rho: 1700, T: 2300 }, oil: { sea: 2650, vac: 3050, dry: .068, rho: 1020, T: 1900 }, hydrogen: { sea: 3300, vac: 4400, dry: .13, rho: 360, T: 1300 }, tar: { sea: 2200, vac: 2900, dry: .08, rho: 1150, T: 1500 } };
export interface Stage { fuel: Fuel; prop: number; dry: number; /** N, in space */ thrust: number; r: number; len: number; engines: number; use: string }
export type Fault = 'fin' | 'gyro' | 'order-chute' | 'order-second' | 'order-drop' | 'clamp' | 'booster-dead' | 'booster-early' | 'thrust' | 'soft' | 'upside' | 'filter' | 'hose' | 'heavy' | 'ladder' | 'panel';
export interface Rocket { goal: string; crew: number; payload: number; stages: Stage[]; boosters: { n: number; stage: Stage } | null; fins: number; finSpan: number; struts: number; faults: Fault[]; /** cargo over the weight agreed, as a share */ over: number; /** rockets this voyage takes; the ship's whole weight in low orbit, kg */ parts: number; whole: number; /** what the sums ask and give, m/s */ asked: number; gives: number; mass: number; height: number; reckless: number; seed: number; attempt: number; back: boolean }
export const TO_ORBIT = 9350;
/** Heaviest load they put on one rocket, kg. */ export const HAUL = 95e3;
function stage(up: number, dv: number, fuel: Fuel, push: number, r: number, use: string, sea = false): Stage {
  const F = FUEL[fuel], v = sea ? .6 * F.sea + .4 * F.vac : F.vac, R = exp(dv / v), prop = up * (R - 1) / Math.max(.02, 1 - F.dry * (R - 1)), dry = prop * F.dry, len = prop / F.rho / (PI * r * r) + r * 1.6;
  return { fuel, prop, dry, thrust: push * 9.81 * (up + prop + dry) * (sea ? F.vac / F.sea : 1), r, len, engines: use === 'climb' ? 5 : 1, use };
}
const dvOf = (s: Stage, up: number, sea = false) => (sea ? .6 * FUEL[s.fuel].sea + .4 * FUEL[s.fuel].vac : FUEL[s.fuel].vac) * log((up + s.prop + s.dry) / (up + s.dry));
/** p: how likely each slip is at recklessness 1. */
const SLIPS: [Fault, number][] = [['fin', .20], ['gyro', .08], ['order-chute', .04], ['order-second', .06], ['order-drop', .025], ['clamp', .09], ['booster-dead', .20], ['booster-early', .09], ['thrust', .17], ['soft', .20], ['upside', .02], ['filter', .06], ['hose', .11], ['heavy', .24], ['ladder', .12], ['panel', .10]];
export function rocket(goal: string, attempt: number, seed: string, habit: Habit = HABIT): Rocket {
  const c = (k: string) => chance(seed, k), k = habit.recklessness, hop = goal === 'hop', orbit = goal === 'orbit', n: Need | null = hop || orbit ? null : need(goal);
  const crew = hop ? 1 : 1 + Math.floor(c('crew') * 3), cabin = hop ? 420 : 900 + 260 * crew, back = !n || goal !== 'goodness' && n.up + n.home < 7000 && c('back') > .35 + .3 * k;
  // from the top down: cabin, the way home, the lander's legs, the way out, then the climb
  const st: Stage[] = []; let m = cabin; const add = (dv: number, f: Fuel, push: number, use: string) => { if (dv < 30) return; for (let left = dv; left > 1; ) { const d = Math.min(left, FUEL[f].vac * 1.05); const s = stage(m, d, f, push, .3 + .34 * pow(m / 1000, 1 / 3), use); st.unshift(s); m += s.prop + s.dry; left -= d; } };
  if (n) { if (back) add((n.up + n.home) * 1.05, 'tar', n.down > 100 ? .9 : .5, 'up'); add((n.down + n.stop) * 1.06, 'tar', .8, 'down'); add(n.out * 1.03, 'hydrogen', .55, 'out'); }
  // what is too heavy for one rocket goes up in parts and is tied together there
  const whole = m, parts = Math.max(1, Math.ceil(m / HAUL)); if (parts > 1) { st.length = 0; m /= parts; } const payload = m; const r = clamp(.62 * pow(m / 1000, 1 / 3), .55, 5.5);
  if (hop) { const s = stage(m, 1500 + 500 * c('hop'), 'solid', 2.6, .27, 'climb', true); st.unshift(s); m += s.prop + s.dry; }
  else { const s2 = stage(m, TO_ORBIT * .56, 'hydrogen', .95, r, 'push'); st.unshift(s2); m += s2.prop + s2.dry; const s1 = stage(m, TO_ORBIT * .47, 'oil', 1.32, r * 1.22, 'climb', true); st.unshift(s1); m += s1.prop + s1.dry; }
  let faults: Fault[] = SLIPS.filter(([f, p]) => c('slip ' + f) < p * k * 1.9 * (hop && f.startsWith('order') ? .5 : 1)).map(x => x[0]);
  if (hop) faults = faults.filter(f => !['order-second', 'order-drop', 'booster-dead', 'booster-early', 'hose', 'gyro', 'panel'].includes(f));
  // their own way of learning: another booster, and more rods
  const want = hop ? 0 : Math.floor(c('want') * 3.2 * k + Math.min(6, attempt * habit.boosters * .4)), nb = want ? Math.min(8, Math.max(2, want)) : 0; let boosters: Rocket['boosters'] = null;
  if (nb) { const s = stage(0, 0, 'solid', 1, r * .52, 'boost'); s.prop = st[0]!.prop * .11; s.dry = s.prop * FUEL.solid.dry; s.thrust = FUEL.solid.vac * s.prop / 72; s.len = s.prop / FUEL.solid.rho / (PI * s.r * s.r) + s.r * 3; boosters = { n: nb, stage: s }; m += nb * (s.prop + s.dry); }
  if (!nb) faults = faults.filter(f => !f.startsWith('booster')); const struts = Math.round((nb * 4 + 6 + attempt * habit.struts * (.4 + .6 * c('rods'))) * k);
  if (faults.includes('thrust')) st[0]!.thrust *= 1.5 + 1.2 * c('toomuch'); const over = faults.includes('heavy') ? .2 + 1.3 * c('cargo') : 0, extra = struts * 38 + payload * over;
  m += extra;
  const height = st.reduce((h, s) => h + s.len, 0) + (hop ? 2.4 : 5.5), fins = hop ? 3 : 4; const load = payload + extra; let gives = 0, up = m - (nb ? nb * (boosters!.stage.prop + boosters!.stage.dry) : 0);
  if (parts > 1) gives = n!.out + n!.stop + n!.down + (back ? n!.up + n!.home : 0);
  for (const [i, s] of st.entries()) { up -= s.prop + s.dry; gives += dvOf(s, up, i === 0); } if (nb) { const b = boosters!.stage; gives += FUEL.solid.sea * log(m / (m - nb * b.prop)) * .8; }
  return { goal, crew, payload: load, stages: st, boosters, fins: fins - (faults.includes('fin') ? 1 : 0), finSpan: hop ? .62 : r * 1.35, struts, faults, over, parts, whole, asked: (hop ? 1500 : TO_ORBIT) + (n ? n.out + n.stop + n.down + (back ? n.up + n.home : 0) : 0), gives, mass: m, height, reckless: k, seed: Math.floor(c('n') * 1e9), attempt, back };
}
void between;
