// One flight, from its rocket alone. A stiff rod in the plane of its climb, with thrust, a nozzle that swings, drag, side force where fins and nose put it, one bending wave, tanks that empty,
// stages that part when they are told to and not when they should. Fixed steps from the moment of launch, so the same rocket always does the same (COMMON.md, "Exactly the same every time").
// EXACT: gravity falling with height, the ground's own speed, mass, balance point, turning weight. ROUGH: drag curve, one bending wave, guidance. NOT IN IT: wind, sloshing, roll.
import { chance, clamp, cos, exp, PI, pow, sin, atan2, between } from '../record/num.ts';
import { facts, mu, world } from '../record/worlds.ts';
import { FUEL, type Rocket } from './rocket.ts';
import { landing } from '../record/people.ts';
const H = world('here'), F = facts(H), MU = mu(H), R0 = H.R, SPIN = 2 * PI / H.day, RHO = F.air, HS = F.H, C = 340;
export type What = 'light' | 'lift' | 'tilt' | 'fastest-air' | 'burnout' | 'part' | 'booster-off' | 'break' | 'fire' | 'chute' | 'top' | 'ground' | 'orbit' | 'left-behind' | 'clamp' | 'stop' | 'escape';
export interface Event { t: number; what: What; h: number; v: number; note?: string }
export type End = 'orbit' | 'stood' | 'tipped' | 'headless' | 'spun' | 'bent' | 'torn' | 'short' | 'far' | 'lost' | 'dropped' | 'hopped';
export interface Sample { t: number; h: number; east: number; v: number; vy: number; lean: number; bend: number; thrust: number; stage: number; mass: number; boosters: number }
export interface Flight { end: End; events: Event[]; path: Sample[]; /** s until it was over */ lasts: number; high: number; east: number; fast: number; /** peak push in g */ push: number; stage: number; /** fuel still aboard when it ended, kg */ fire: number; orbit?: { low: number; high: number; period: number; left: number }; cause: string; /** m/s the crew came down at */ down: number; turns: number }
const cd = (M: number) => M < .8 ? .32 : M < 1.15 ? .32 + (M - .8) * 1.0 : .67 * exp(-(M - 1.15) * .35) + .05;
interface Part { m: number; z: number; l: number }
export function fly(k: Rocket, keep = .5): Flight {
  const S = k.stages.slice(0, k.goal === 'hop' ? 1 : k.stages.findIndex(s => s.use === 'push') + 1), has = (f: string) => k.faults.includes(f as never), c = (n: string) => chance(k.seed, 'fly', n), hop = k.goal === 'hop';
  const fuel = S.map(s => s.prop), nb = k.boosters?.n ?? 0, B = k.boosters?.stage; let bFuel = B ? B.prop : 0, bOn = nb, cur = 0, topMass = k.payload; const ev: Event[] = [], path: Sample[] = [];
  let orb: Flight['orbit']; let r = R0, a = 0, vr = 0, va = SPIN * R0, th = 0, om = 0, bend = 0, bv = 0, t = 0, lit = false, liftAt = -1, high = 0, fast = 0, push = 0, qMax = 0, qTold = false, turns = 0, end: End | null = null, cause = '', crewDown = 0, dead = false, still = false, headless = false, separated = -99, apoTold = false, thruNow = 0; const lengths = S.map(s => s.len), topLen = Math.max(3, k.height - k.stages.reduce((q, s) => q + s.len, 0) + k.stages.slice(S.length).reduce((q, s) => q + s.len, 0));
  // stiffness: struts help; soft joints hurt. Lowest wave of a free rod goes down with length.
  const wave0 = (3.4 + 1.1 * Math.min(1, k.struts / 40)) * (45 / Math.max(20, k.height)) * (has('soft') ? .30 + .12 * c('soft') : 1) * 2 * PI, bias = has('fin') ? .05 + .22 * c('fin') : .002 * (c('b') - .5), deadB = has('booster-dead') ? 1 : 0, sign = has('gyro') ? -1 : 1;
  const say = (what: What, note?: string) => { ev.push({ t: Math.round(t * 100) / 100, what, h: r - R0, v: Math.sqrt(vr * vr + (va - SPIN * r) ** 2), ...(note && { note }) }); };
  const shape = () => { const p: Part[] = []; let z = 0; for (let i = cur; i < S.length; i++) { p.push({ m: S[i]!.dry + fuel[i]!, z: z + lengths[i]! * (.12 + .38 * (S[i]!.dry * .5 + fuel[i]!) / (S[i]!.dry + S[i]!.prop)), l: lengths[i]! }); z += lengths[i]!; } if (!headless) p.push({ m: topMass, z: z + topLen * .4, l: topLen }); if (bOn && B) p.push({ m: bOn * (B.dry + bFuel), z: B.len * .5, l: B.len });
    let m = 0, mz = 0; for (const q of p) { m += q.m; mz += q.m * q.z; } const cm = mz / m; let I = 0; for (const q of p) I += q.m * ((q.z - cm) ** 2 + q.l * q.l / 12); return { m, cm, I, L: z + (headless ? 0 : topLen) }; };
  let g = shape(), tick = 0; const area = PI * Math.max(S[0]!.r, S[S.length - 1]!.r) ** 2;
  // where air pushes from the side: nose, shoulders, fins (Barrowman's sums for thin bodies)
  const side = () => { const rr = S[cur]!.r, n = 2, zn = g.L - topLen * .3, nf = cur === 0 ? k.fins * 1.9 * (k.finSpan / rr) * (k.finSpan / rr) / (1 + Math.sqrt(1 + pow(2 * k.finSpan / (rr * 2.2), 2))) * .5 : 0, A = PI * rr * rr; return { cn: (n + nf) * A, z: (n * zn + nf * lengths[cur]! * .1) / (n + nf) }; };
  let sd = side(); const total = () => S[cur]!.thrust * (FUEL[S[cur]!.fuel].sea + (FUEL[S[cur]!.fuel].vac - FUEL[S[cur]!.fuel].sea) * (1 - exp(-(r - R0) / HS))) / FUEL[S[cur]!.fuel].vac;
  const over = (e: End, why: string) => { end = e; cause = why; };
  // on the pad: things that go wrong before anything moves
  say('light'); lit = true;
  if (has('order-chute')) { headless = true; topMass = k.payload * .75; say('chute', 'the cabin was let go first'); say('left-behind'); }
  if (has('order-drop') && !hop) { say('part', 'the first stage was dropped where it stood'); over('dropped', 'the first order in the list was the third'); }
  if (has('order-second') && S.length > 1) say('part', 'both stages were lit at once');
  const both = has('order-second') && S.length > 1; let bothAt = 1.6 + 5 * c('both');
  const dt = .02; const target = R0 + (hop ? 0 : 1.9e5 + 3e4 * c('h')); let dtNow = dt, down = false, coastHigh = false; const lateral = has('clamp') ? .02 + .11 * c('cl') : 0;
  while (!end && t < 5400) {
    const h = r - R0, rho = h < 1.2e5 ? RHO * exp(-h / HS) : 0, wa = va - SPIN * r, w2 = vr * vr + wa * wa, w = Math.sqrt(w2), q = .5 * rho * w2; dtNow = rho > 1e-5 && !still ? dt : h > 2e5 && !lit ? 1 : .1;
    if (tick % 25 === 0) { g = shape(); sd = side(); }
    let T = 0, off = 0; const s = S[cur]!, st = Math.sqrt(vr * vr + va * va);
    if (lit && !dead && fuel[cur]! > 0) { T = total() * (hop ? 1 : clamp(4.2 * 9.81 * g.m / Math.max(1, total()), .45, 1)); const use = T / (FUEL[s.fuel].sea + (FUEL[s.fuel].vac - FUEL[s.fuel].sea) * (1 - rho / RHO)) * dtNow; fuel[cur]! -= use; if (fuel[cur]! <= 0) { fuel[cur] = 0; say('burnout'); } }
    if (B && bOn && bFuel > 0 && !dead) { const tb = B.thrust * (.9 + .1 * (1 - rho / RHO)); T += tb * (bOn - deadB); off = deadB ? tb * (S[0]!.r + B.r) : 0; bFuel -= B.thrust / FUEL.solid.vac * dtNow; if (bFuel <= 0) { bFuel = 0; } }
    // parting
    if (bOn && (bFuel <= 0 || has('booster-early') && t > 14 + 22 * c('early'))) { if (bFuel > 0) say('booster-off', 'still burning'); else say('booster-off'); bOn = 0; g = shape(); sd = side(); if (has('booster-early') && bFuel > 0 && c('hit') < .6) { over('torn', 'a booster let go while it was still burning and went through the first stage'); say('fire'); } }
    if (both && t > bothAt && liftAt >= 0) { say('fire', 'the second stage burned through the first'); if (c('live') < .35) { cur = 1; g = shape(); sd = side(); bothAt = 1e9; bOn = 0; } else over('torn', 'the second stage was lit inside the first'); }
    if (fuel[cur]! <= 0 && lit && cur < S.length - 1 && !dead) { say('part'); if (has('hose')) { fuel[cur + 1]! *= .3 + .5 * c('hoseq'); } cur++; separated = t; g = shape(); sd = side(); }
    const cut = (fuel[cur]! <= 0 && cur === S.length - 1); if (cut && !still) { still = true; }
    // guidance: straight up, a lean, then the lean that will bring it level at the wished height
    const T0 = T, gr = MU / (r * r); let want = 0; if (!hop && liftAt >= 0) { const near = target - r; if (h < 1200) want = 0; else if (rho > 2e-4 && cur === 0) want = clamp(1.40 * pow(clamp((h - 1200) / 62e3, 0, 1), .52), 0, 1.35); else { const ask = clamp(near * .00016 - vr * .024, -18, 24) + gr - va * va / r; want = PI / 2 - (T > 0 ? asinc(clamp(ask * g.m / T, -.6, .95)) : 0); } }
    const feel = 3 / k.height * (has('soft') || has('filter') ? 1 : .12), seen = th + bend * feel; let err = want - seen * 1; err -= 2 * PI * Math.round(err / (2 * PI)); const swing = hop ? 0 : clamp(sign * (err * 1.1 - (om + bv * feel) * 1.5) * (g.I / Math.max(1, T * g.cm)) * .8, -.10, .10); thruNow = T;
    // side push of the air
    const al = w > 3 ? angle(th - atan2(wa, vr)) : 0, N = q * sd.cn * sin(al + (cur === 0 && h < 4e4 ? bias : 0)) * (Math.abs(al) > 1.57 ? .7 : 1), D = q * (area * cd(w / C) * (1 + 6 * sin(al) * sin(al)) + (bOn && B ? bOn * PI * B.r * B.r * .5 : 0));
    // near the ground the rocket stands on it until it can go
    if (liftAt < 0) {
      if (T > g.m * 9.81 && !dead) { liftAt = t; say(has('clamp') ? 'clamp' : 'lift', has('clamp') ? 'one clamp held on' : undefined); om = lateral * 2.2; if (T > g.m * 9.81 * 2.6) push = T / g.m / 9.81; }
      else if (fuel[cur]! <= 0 || t > 600) { over('stood', 'it was heavier than its own push from beginning to end'); say('stop'); break; }
      a += SPIN * dtNow; t += dtNow; tick++; keepIt(); continue;
    }
    const sT = sin(th), cT = cos(th), ux = w > 1 ? wa / w : 0, uy = w > 1 ? vr / w : 0, m = g.m;
    if (!still) { const torque = T0 * swing * g.cm + off + N * (sd.z - g.cm) - om * q * sd.cn * .5 * g.L * g.L * .08 / Math.max(20, w); om += torque / g.I * dtNow; const ww = wave0 * Math.sqrt(1 / (1 + .3 * cur)), accB = -ww * ww * bend - 2 * .012 * ww * bv - T0 * swing / m * 1.9 + N / m * .5; if (dtNow <= dt) { bv += accB * dtNow; bend += bv * dtNow; } else bend = bv = 0; th += om * dtNow; }
    const ax = (T * sin(th - swing) + N * cT - D * ux) / m, ay = (T * cos(th - swing) - N * sT - D * uy) / m; if (T > 0) push = Math.max(push, T / m / 9.81);
    vr += (ay - gr + va * va / r) * dtNow; va += (ax - vr * va / r) * dtNow; r += vr * dtNow; a += va / r * dtNow; t += dtNow; tick++; turns = Math.max(turns, Math.abs(th) / (2 * PI));
    high = Math.max(high, r - R0); fast = Math.max(fast, w); if (q > qMax) qMax = q; else if (!qTold && q < qMax * .97 && h > 4000) { qTold = true; say('fastest-air'); }
    // what breaks it
    if (!still && rho > 0) { if (Math.abs(bend) > .055 * k.height * (.6 + .4 * Math.min(1, k.struts / 40))) { say('break'); over('bent', 'the middle went one way and both ends the other'); } else if (q * Math.abs(sin(al)) * (.4 + g.L / S[cur]!.r / 40) > (has('soft') ? 2.2e4 : 6.5e4) * (hop ? 4 : 1)) { say('break'); over(Math.abs(th - want) > 1.2 || turns > .6 ? 'spun' : 'torn', Math.abs(th - want) > 1.2 ? 'it turned over, and the air took it apart' : 'it met the air side-on'); } }
    if (!end && r <= R0 && t > liftAt + .5) { r = R0; const fresh = t - liftAt < 25; say('ground'); over(headless ? 'headless' : fresh ? 'tipped' : hop ? 'hopped' : 'far', fresh ? 'it leaned, and went on leaning' : 'it came down'); }
    if (!down && vr < 0 && h > 300 && !apoTold) { apoTold = true; say('top'); }
    if (still && !end) { const E = (vr * vr + va * va) / 2 - MU / r, sma = -MU / (2 * E), hh = r * va, e = Math.sqrt(Math.max(0, 1 - hh * hh / (MU * sma))); if (E < 0 && sma * (1 - e) > R0 + 9e4) orbitNow(sma, e); else if (E >= 0) { say('escape'); over('lost', 'it went too fast to come back'); } else if (vr < 0 && rho > .4 && hop) { say('chute'); r = R0; crewDown = 6; over('hopped', 'as planned'); say('ground'); } }
    if (!still && !hop && cur === S.length - 1 && T > 0) { const E = (vr * vr + va * va) / 2 - MU / r; if (E < 0) { const sma = -MU / (2 * E), hh = r * va, e = Math.sqrt(Math.max(0, 1 - hh * hh / (MU * sma))); if (sma * (1 - e) > R0 + 1.55e5) orbitNow(sma, e); } }
    void st; void coastHigh; keepIt();
  }
  function orbitNow(sma: number, e: number) { say('orbit'); const left = fuel[cur]!; over(headless ? 'headless' : 'orbit', headless ? 'everything went to orbit but the crew' : 'nobody has been able to say'); orb = { low: sma * (1 - e) - R0, high: sma * (1 + e) - R0, period: 2 * PI * Math.sqrt(sma * sma * sma / MU), left }; }
  function keepIt() { if (keep && Math.floor(t / keep) !== Math.floor((t - dtNow) / keep)) path.push({ t, h: r - R0, east: (a - SPIN * t) * R0, v: Math.sqrt(vr * vr + (va - SPIN * r) ** 2), vy: vr, lean: th, bend, thrust: thruNow, stage: cur, mass: g.m, boosters: bOn }); }
  // hoisted for orbitNow
  if (!end) over('far', 'it was still falling when the observer had to turn the page');
  if ((end as End | null) === 'far' && high < 9e4) end = 'short';
  const fire = fuel.slice(cur).reduce((x, y) => x + y, 0) + bOn * bFuel; crewDown = end === 'orbit' || end === 'lost' ? 0 : crewDown || landing(H.g, RHO) * between(.85, 1.1, k.seed, 'down');
  return { end: end!, events: ev, path, lasts: t, high, east: (a - SPIN * t) * R0, fast, push, stage: cur + 1, fire, ...(orb && { orbit: orb }), cause, down: crewDown, turns };
}
const angle = (x: number) => x - 2 * PI * Math.round(x / (2 * PI));
const asinc = (x: number) => atan2(x, Math.sqrt(1 - x * x));
