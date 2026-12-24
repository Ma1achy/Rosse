/** The clips: `node clips.mjs <name> <folder> [part] [parts] [width] [every] [only frame]` writes pictures; clips.sh runs the parts and joins them. */
import { mkdirSync, writeFileSync } from 'node:fs';
import { world as landWorld } from '../../../src/photometric/body/land/relief';
import { landRelief } from '../../../src/solid/land';
import { Ground } from '../../../src/solid/ground';
import { upright, type Shape } from '../../../src/solid/shapes';
import { Space, type Cave, type Contents } from '../../../src/solid/space';
import { DT, SETTINGS, STAND, STILL, step, viewOf, visitor, type Visitor, type Wish, type World } from '../../../src/solid/visitor';
import { add, along, clamp, cross, dot, flat, len, mul, sub, unit, type V3 } from '../../../src/solid/vec';
import { MAT, Painter, type Look, type Props, type RGB } from './draw';
import { EARTH_R, MadeRelief, Stones, Wood, compass, roll, town, values } from './worlds';

interface Clip { seconds: number; fov: number; world: World; look: Look; props: Props; start: Visitor; wish: (k: number, s: Visitor) => Wish; before?: number }
const lerp = (a: RGB, b: RGB, t: number): RGB => { t = clamp(t, 0, 1); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
const day = (length: number): Look['haze'] => ({ length, height: 7000, zenith: [0.075, 0.17, 0.42], horizon: [0.5, 0.6, 0.72] });
const sunAt = (d: V3, east: number, north: number, high: number): V3 => { const [E, N] = compass(d); return unit(add(add(mul(E, east), mul(N, north)), mul(d, high))); };
const at = (R: number, m: V3, x: number, y: number): V3 => { const [E, N] = compass(m); return unit(add(mul(m, R), add(mul(E, x), mul(N, y)))); };
/** Hands of someone who looks towards `to`, unhurried: turns by a share of what is missing, no faster than a person does. */
function towards(s: Visitor, to: V3, quick = 1.6): Pick<Wish, 'turn' | 'tilt'> {
  const up = unit(s.eye), side = unit(cross(s.ahead, s.top)), f = unit(cross(up, side)), t = unit(to), x = dot(t, side), y = dot(t, f), yaw = Math.atan2(x, y), tilt = Math.asin(clamp(dot(t, up), -1, 1)) - Math.asin(clamp(dot(s.ahead, up), -1, 1));
  return { turn: clamp(yaw * quick, -1.1, 1.1) * DT, tilt: clamp(tilt * quick, -0.8, 0.8) * DT };
}
const mid = unit([0.4, 0.55, 0.5]);
const starts = (space: Space, d: V3, ahead: V3): Visitor => visitor(mul(d, space.contents.relief.radiusM + space.ground.height(d) + STAND + 0.02), ahead);
const green = (h: number, steep: number, n: number): RGB => lerp(lerp([0.075, 0.095, 0.03], [0.13, 0.115, 0.055], 0.5 + 0.7 * n), [0.24, 0.22, 0.19], (steep - 0.12) * 7 + 0.5 * n);
const shore = (level: number) => (_: V3, h: number, steep: number, n: number): RGB => lerp(lerp([0.42, 0.35, 0.24], [0.36, 0.3, 0.2], 0.5 + n), green(h, steep, n), (h - level - 1.8 - 0.8 * n) * 1.2);

/** Dry ground of the live renderer itself, strewn with stones. */
function rough(): Clip {
  const relief = landRelief(landWorld({ seed: 4, gravity: 3.71, oldestGyr: 3.85 }, 3.3895e6)), g = new Ground(relief), m = unit([0.0127, -0.99992, 0.0008]), stones = new Stones(g, 31, 0.5, 0.75), small = new Stones(g, 32, 0.5, 0.3), space = new Space({ relief, strewn: [stones, small] }), sun = sunAt(m, -0.9, 0.55, 0.33), [E, N] = compass(m);
  return { seconds: 10, fov: 1.05, world: { space, gravity: 3.71, air: 0.02 }, start: starts(space, m, add(N, mul(E, 0.3))), props: { stones: (d, r) => [...stones.near(d, Math.min(r, 160)), ...small.near(d, Math.min(r, 45))] },
    look: { sun, sunLight: [1.9, 1.55, 1.2], haze: { length: 26000, height: 11000, zenith: [0.2, 0.15, 0.11], horizon: [0.52, 0.36, 0.23] }, land: (_, h, steep, n) => { void h; return lerp(lerp([0.3, 0.155, 0.08], [0.21, 0.115, 0.07], 0.5 + n), [0.17, 0.115, 0.085], steep * 4 + n * 0.6); }, gain: 1.05, bump: 1 },
    wish: (k, s) => ({ ...STILL, ahead: 1, run: k > 620 && k < 1000, ...towards(s, add(add(N, mul(E, 0.3 + 0.5 * Math.sin(k / 400))), mul(unit(s.eye), -0.13))) }) };
}
/** The edge of a cliff over the sea. */
function cliff(): Clip {
  const relief = new MadeRelief({ seed: 21, radiusM: EARTH_R, base: -7, sea: 0, waves: roll(21, 300, 5, 6, 0.42), cliffs: [{ l: 420, height: 46, from: 0, width: 0.014, seed: 77 }] }), space = new Space({ relief, strewn: [] }), high = (x: number, y: number) => space.ground.height(at(EARTH_R, mid, x, y));
  // Search for an edge with land to the west, and stand 3 m from it.
  let x0 = 0, y0 = 0; search: for (let y = 0; y < 3000; y += 40) for (let x = 0; x < 900; x += 3) if (high(x, y) > 34 && high(x + 14, y) < 2 && high(x - 40, y) > 34 && high(x + 60, y) < -1) { x0 = x - 3; y0 = y; break search; }
  const d = at(EARTH_R, mid, x0, y0), [E, N] = compass(d), sun = sunAt(d, -0.7, -0.6, 0.4), g = new Ground(relief), stones = new Stones(g, 51, 0.35, 1.3, (_, h) => h < 1.5), sp = new Space({ relief, strewn: [stones] });
  return { seconds: 11, fov: 1.05, world: { space: sp, gravity: 9.81, air: 1.2 }, start: starts(sp, d, add(N, mul(E, 0.2))), props: { stones: (q, r) => stones.near(q, r) },
    look: { sun, sunLight: [2.1, 1.6, 1.05], haze: { ...day(17000)!, horizon: [0.62, 0.56, 0.5] }, land: (p, h, steep, n) => { const bed = values(0.5, 0.5, h / 1.9 + 0.25 * values(p[0] / 25, p[1] / 25, p[2] / 25, 4), 12); return lerp(lerp(green(h, 0, n), [0.36 + 0.09 * bed, 0.3 + 0.07 * bed, 0.225 + 0.05 * bed], (steep - 0.18) * 7), [0.3, 0.26, 0.2], (2.5 - h) / 2); }, water: true, grass: true, gain: 1.0, bump: 0.9 },
    // Keeps beside the edge: leans to it when the ground 5 m to the right is still high.
    wish: (k, s) => { const up = unit(s.eye), side = unit(cross(s.ahead, s.top)), f = unit(cross(up, side)), h = (a: number, b: number) => sp.ground.height(unit(along(along(s.eye, side, a), f, b))), here = h(0, 0), open = h(1.6, 2.5) < here - 5 || h(0, 2.4) < here - 5 || h(1.6, 0.5) < here - 5, near = h(4, 2) < here - 5, look = k > 560 && k < 960; return { ...STILL, ahead: look ? 0 : 1, aside: open ? -0.7 : near ? 0 : 0.35, ...(look ? towards(s, add(E, add(mul(N, 0.35), mul(up, -0.75))), 1.5) : { turn: (open ? -0.5 : near ? 0 : 0.35) * DT, tilt: clamp(-0.16 - dot(s.ahead, up), -0.4, 0.4) * 1.5 * DT }) }; } };
}
/** From a beach into the water, and under it. */
function water(): Clip {
  const relief = new MadeRelief({ seed: 23, radiusM: EARTH_R, base: 4, sea: 0, waves: [{ l: 500, a: 30 }, ...roll(23, 60, 1.1, 5, 0.42)] }), g = new Ground(relief), stones = new Stones(g, 61, 0.42, 1.2, (_, h) => h < 0.3), wood = new Wood(g, 62, 0.45, (_, h) => h > 4), space = new Space({ relief, strewn: [stones, wood] }), high = (x: number, y: number) => space.ground.height(at(EARTH_R, mid, x, y));
  let x0 = 0, y0 = 0; search: for (let y = 0; y < 4000; y += 50) for (let x = 0; x < 2000; x += 4) if (Math.abs(high(x, y) - 0.5) < 0.2 && high(x + 16, y) < -1.2 && high(x + 40, y) < -4) { x0 = x - 6; y0 = y; break search; }
  const d = at(EARTH_R, mid, x0, y0), [E, N] = compass(d);
  return { seconds: 15, fov: 1.05, world: { space, gravity: 9.81, air: 1.2 }, start: starts(space, d, add(E, mul(N, 0.25))), props: { stones: (q, r) => stones.near(q, Math.min(r, 120)), trees: (q, r) => wood.near(q, r) },
    look: { sun: sunAt(d, 0.55, 0.65, 0.62), sunLight: [2, 1.8, 1.45], haze: day(24000), land: shore(0), water: true, gain: 1, bump: 0.5 },
    wish: (k, s) => { const up = unit(s.eye), dive = k > 1130, over = s.eye && len(s.eye) - EARTH_R - space.ground.height(up); return { ...STILL, ahead: 1, run: true, ...towards(s, add(add(E, mul(N, 0.25 + 0.3 * Math.sin(k / 500))), mul(up, dive ? (over < 1.7 ? 0.05 : -0.75) : -0.1)), dive ? 1.3 : 1) }; } };
}
/** Leaps among boulders on a small, light world. */
function leap(): Clip {
  const relief = new MadeRelief({ seed: 5, radiusM: 1.7374e6, waves: [{ l: 4e5, a: 1300 }, { l: 9000, a: 260 }, ...roll(5, 700, 9, 8, 0.4)], bowls: [{ D: 900, share: 0.3 }, { D: 220, share: 0.35 }, { D: 60, share: 0.4 }, { D: 18, share: 0.4 }, { D: 7, share: 0.35 }] }), g = new Ground(relief), stones = new Stones(g, 71, 0.4, 1.7), small = new Stones(g, 72, 0.5, 0.35), space = new Space({ relief, strewn: [stones, small] }), d = at(relief.radiusM, unit([0.5, -0.4, 0.45]), 40, 25), [E, N] = compass(d);
  return { seconds: 12, fov: 1.1, world: { space, gravity: 1.62 }, start: starts(space, d, add(N, mul(E, 0.4))), props: { stones: (q, r) => [...stones.near(q, r), ...small.near(q, Math.min(r, 50))] },
    look: { sun: sunAt(d, -0.8, 0.35, 0.3), sunLight: [2.6, 2.5, 2.35], land: (_, h, steep, n) => { void h; void steep; return lerp([0.12, 0.118, 0.112], [0.17, 0.165, 0.155], 0.5 + n); }, gain: 1.05, bump: 0.9 },
    wish: (k, s) => { const up = unit(s.eye), air = !s.on, falls = dot(s.v, up); return { ...STILL, ahead: 1, run: true, jump: s.on && (k > 200 && k < 260 || k > 760 && k < 860), ...towards(s, add(add(N, mul(E, 0.4)), mul(up, air ? (falls < 0.8 ? -0.75 : -0.2) : -0.1)), 1.1) }; } };
}
/** From space at the live renderer's own world, to a skim over its ground. */
function dive(): Clip {
  const relief = landRelief(landWorld({ seed: 4, gravity: 3.71, oldestGyr: 3.85 }, 3.3895e6)), space = new Space({ relief }), d = unit([0.0127, -0.99992, 0.0008]), [E, N] = compass(d), R = relief.radiusM;
  return { seconds: 13, fov: 1.05, world: { space, gravity: 3.71, air: 0.02 }, start: visitor(mul(unit(add(d, mul(E, -0.35))), 2.1 * R), sub(mul(d, R), mul(unit(add(d, mul(E, -0.35))), 2.1 * R)), 'fly'), props: {},
    look: { sun: sunAt(d, -0.75, -0.5, 0.42), sunLight: [1.9, 1.6, 1.25], haze: { length: 30000, height: 11000, zenith: [0.2, 0.15, 0.11], horizon: [0.52, 0.36, 0.23] }, land: (p, h, steep, n) => { const b = 0.5 * values(p[0] / 4e5, p[1] / 4e5, p[2] / 4e5, 3) + 0.3 * values(p[0] / 9e4, p[1] / 9e4, p[2] / 9e4, 4); return lerp(lerp([0.31, 0.165, 0.085], [0.16, 0.1, 0.075], 0.45 + 0.35 * n + 1.8 * b + h / 2e4), [0.17, 0.115, 0.085], steep * 3); }, gain: 1.05, bump: 1 },
    wish: (_, s) => { const up = unit(s.eye), h = len(s.eye) - R - relief.top(up, 0), low = clamp(1 - Math.log10(Math.max(h, 10) / 30) / 3.2, 0, 1); return { ...STILL, ahead: 1, haste: 1.6 + 5 * low * low, ...towards(s, unit(add(mul(E, 0.25 + low * 1.2), mul(up, -(1 - low) - 0.09))), 1.8) }; } };
}
function woodland(seed: number): { c: Contents; wood: Wood; stones: Stones; d: V3 } {
  const relief = new MadeRelief({ seed, radiusM: EARTH_R, base: 60, waves: [{ l: 1.2e6, a: 40 }, ...roll(seed, 260, 13, 6, 0.4)] }), g = new Ground(relief), wood = new Wood(g, seed + 1, 0.55), stones = new Stones(g, seed + 2, 0.25, 1.1);
  return { c: { relief, strewn: [wood, stones] }, wood, stones, d: mid };
}
/** Between the trunks of a wood, at the pace of a hawk. */
function trees(): Clip {
  const { c, wood, stones, d } = woodland(8), space = new Space(c), [E, N] = compass(d), way = unit(add(E, mul(N, 0.5)));
  const s0 = visitor(mul(d, EARTH_R + space.ground.height(d) + 3), way, 'fly');
  return { seconds: 11, fov: 1.15, world: { space, gravity: 9.81, air: 1.2 }, start: s0, props: { trees: (q, r) => wood.near(q, r), stones: (q, r) => stones.near(q, Math.min(r, 70)) },
    look: { sun: sunAt(d, 0.8, 0.75, 0.62), sunLight: [2.5, 2.05, 1.35], haze: { ...day(900)!, height: 160, zenith: [0.1, 0.17, 0.3], horizon: [0.42, 0.45, 0.4] }, land: (_, h, steep, n) => lerp([0.07, 0.055, 0.03], green(h, steep, n), 0.4 + n), grass: true, gain: 1.35, bump: 0.7 },
    // Looks for the freest of nine ways ahead and leans into it: the same question a body asks.
    wish: (() => { let aim = way; return (k: number, s: Visitor) => { const up = unit(s.eye); if (k % 12 === 0) { let best = -1, to = aim; for (let i = -6; i <= 6; i++) { const f = unit(flat(way, up)), q = cross(f, up), w = unit(add(mul(f, Math.cos(i * 0.13)), mul(q, Math.sin(i * 0.13)))), hit = space.sweep(s.eye, mul(w, 26), { r: 0.75, tall: 0, up }), far = (hit ? hit.t : 1) * 26 + 5 * dot(w, unit(flat(s.ahead, up))) + 2 * dot(w, f); if (far > best) { best = far; to = w; } } aim = to; } const h = len(s.eye) - EARTH_R - space.ground.height(up); return { ...STILL, ahead: 1, rise: clamp((2.6 - h) * 0.4, -0.4, 0.4), haste: 1.9, ...towards(s, add(aim, mul(up, -0.05)), 2.6) }; }; })() };
}
/** Through a village and one of its houses, or against a wall of it. */
function houses(): Clip {
  const relief = new MadeRelief({ seed: 9, radiusM: EARTH_R, base: 60, waves: [{ l: 1.2e6, a: 40 }, ...roll(9, 700, 7, 6, 0.4)] }), g = new Ground(relief), groups = town(g, mid, 9, 9), wood = new Wood(g, 92, 0.12, d => len(sub(d, mid)) * EARTH_R > 95), space = new Space({ relief, groups, strewn: [wood] }), [E, N] = compass(mid), d = at(EARTH_R, mid, 9, -78);
  return { seconds: 12, fov: 1.1, world: { space, gravity: 9.81, air: 1.2 }, start: starts(space, d, N), props: { trees: (q, r) => wood.near(q, r) },
    look: { sun: sunAt(mid, -0.75, -0.5, 0.42), sunLight: [2.3, 1.8, 1.2], haze: day(9000), land: (_, h, steep, n) => lerp(green(h, steep, n), [0.23, 0.18, 0.12], 0.35 + n), grass: true, gain: 1, bump: 0.7 },
    wish: (k, s) => ({ ...STILL, ahead: 1, run: k > 100, jump: k > 900 && k < 906, ...towards(s, add(add(N, mul(E, 0.22 * Math.sin(k / 170))), mul(unit(s.eye), 0.02)), 1.6) }) };
}
/** In at one end of a hill and out at the other, flying. */
function cave(): Clip {
  const relief = new MadeRelief({ seed: 27, radiusM: EARTH_R, base: 10, waves: roll(27, 220, 26, 7, 0.42), cliffs: [{ l: 300, height: 30, from: 0.05, width: 0.05, seed: 78 }] }), g = new Ground(relief), high = (x: number, y: number) => g.height(at(EARTH_R, mid, x, y));
  let x0 = 0, y0 = 0, L = 60; search: for (let y = 0; y < 4000; y += 30) for (let x = 0; x < 1500; x += 4) if (high(x + 16, y) > high(x, y) + 22) for (L = 50; L < 130; L += 6) if (high(x + L, y) < high(x, y) + 3 && high(x + L, y) > high(x, y) - 8) { x0 = x; y0 = y; break search; }
  const p = (x: number, y: number, h: number): V3 => mul(at(EARTH_R, mid, x0 + x, y0 + y), EARTH_R + h), a = high(x0, y0) + 2.2, b = high(x0 + L, y0) + 2.2, line: [number, number, number, number][] = [[-9, 0, a, 2.6], [8, 1, a + 0.3, 2.4], [L * 0.3, 7, a + 1, 3], [L * 0.52, 5, (a + b) / 2 + 2, 4.6], [L * 0.75, -3, b + 1, 2.8], [L + 9, 0, b, 2.6]];
  const hollows = line.slice(1).map((q, i) => { const o = line[i]!; return { form: 'cone' as const, what: 'cave', a: p(o[0], o[1], o[2]), b: p(q[0], q[1], q[2]), ra: o[3], rb: q[3] }; }), c: Cave = { c: p(L / 2, 0, (a + b) / 2), r: L / 2 + 16, hollows, what: 'cave' }, space = new Space({ relief, caves: [c] }), d = at(EARTH_R, mid, x0 - 34, y0 + 4), pts = line.map(q => p(q[0], q[1], q[2])); pts.push(p(L + 60, 0, b + 9));
  let n = 0; void hollows;
  return { seconds: 11, fov: 1.15, world: { space, gravity: 9.81, air: 1.2 }, start: visitor(mul(d, EARTH_R + Math.max(space.ground.height(d) + 5, a + 3)), sub(pts[0]!, mul(d, EARTH_R + a + 3)), 'fly'), props: {},
    look: { sun: sunAt(mid, -0.7, 0.5, 0.5), sunLight: [2.2, 1.85, 1.35], haze: day(9000), land: (_, h, steep, m) => green(h, steep, m), grass: true, lamp: 1.3, gain: 1.1, bump: 1 },
    wish: (_, s) => { while (n < pts.length - 1 && len(sub(pts[n]!, s.eye)) < 4) n++; return { ...STILL, ahead: 1, haste: 1.7, ...towards(s, sub(pts[n]!, s.eye), 3) }; } };
}

export const CLIPS: Record<string, () => Clip> = { rough, cliff, water, leap, dive, trees, houses, cave };
void upright; void ((): Shape | undefined => undefined); void MAT;
if (typeof process !== 'undefined' && process.argv[1]?.endsWith('clips.mjs')) {
  const [name, folder, part = '0', parts = '1', width = '640', every = '1', only] = process.argv.slice(2), c = CLIPS[name!]!(), w = Number(width), h = Math.round(w * 9 / 32) * 2, set = SETTINGS, s = c.start;
  const paint = only === 'log' ? undefined : new Painter(c.world.space, c.look, c.props, w, h), buf = new Uint8Array(3 * w * h); if (paint) mkdirSync(folder!, { recursive: true });
  let last = s.eye, worst = 0, ms = 0;
  for (let f = 0, k = 0; f < c.seconds * 24; f++) {
    for (; k < (f + 1) * 5; k++) { const t0 = performance.now(), v0 = s.v; step(c.world, s, c.wish(k, s), set); ms += performance.now() - t0; worst = Math.max(worst, len(sub(s.v, v0)) * 120 / 9.81); if (s.tell) console.log(name, k, s.tell); }
    if (only === 'log') { if (f % 12 === 0) { const R = c.world.space.contents.relief.radiusM, up = unit(s.eye); console.log(`${(f / 24).toFixed(1)} s ${s.mode} on ${s.on} ${s.stands ?? ''} swims ${s.swims} under ${s.under} over ${(len(s.eye) - R - c.world.space.ground.height(up)).toFixed(2)} speed ${len(s.v).toFixed(2)} went ${len(sub(s.eye, last)).toFixed(1)} pitch ${dot(s.ahead, up).toFixed(2)} g ${worst.toFixed(1)}`); worst = 0; last = s.eye; } continue; }
    if (f % Number(every) || only !== undefined && f !== Number(only) || only === undefined && Math.floor(f / Number(every)) % Number(parts) !== Number(part)) continue;
    const t0 = performance.now(); paint!.paint(viewOf(s, set), c.fov, s.step, buf);
    writeFileSync(`${folder}/${name}_${String(Math.floor(f / Number(every))).padStart(4, '0')}.ppm`, Buffer.concat([Buffer.from(`P6 ${w} ${h} 255\n`), buf])); if (f % 48 === 0) console.log(name, f, `${((performance.now() - t0) / 1000).toFixed(1)} s`);
  }
  if (only === 'log') console.log(name, 'ms a step', (ms / (c.seconds * 120)).toFixed(3));
}
