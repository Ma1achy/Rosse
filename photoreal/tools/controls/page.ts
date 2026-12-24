/**
 * For trying the controls without the renderer: what every device does now, and a small world of lines to fly, circle and walk in. It is also the
 * shortest example of a page that uses src/controls: devices in, actions out, one camera.
 */
import { hash, scripted } from '../../tests/unit/controls/script';
import { SLOTS, action, type ActionId, type Context } from '../../src/controls/actions';
import { listenKeys, listenPointer } from '../../src/controls/browser';
import { axis, stick, type Said } from '../../src/controls/hands';
import { DEVICES, deviceOf, nature, type Device } from '../../src/controls/inputs';
import { ControlsMenu } from '../../src/controls/menu';
import { identify } from '../../src/controls/pads';
import { Bits, drawing, hintFor, line, picture, svg } from '../../src/controls/picture';
import { Pilot, type World } from '../../src/controls/pilot';
import { hands, keep, layout, loadNote, pads, setContext } from '../../src/controls/shared';
import { Recorder, read, replay, saidAt, write, type Track } from '../../src/controls/track';
import { AllActions, ScreenKeys } from '../../src/controls/tray';
import { wish } from '../../src/controls/wish';
import { cameraRotationMatrix, defaultCamera, enterFlyFromOrbit, projectPoint3DToScreen, stepFlyCamera, type CameraState } from '../../src/rosse-core/camera';
import { atan2, exp, tan } from '../../src/universe/det';

const canvas = document.querySelector('canvas')!, bar = document.getElementById('bar')!, g = canvas.getContext('2d')!;
const INK = 0xf0f0ec, DIM = 0x94948c, FAINT = 0x3a3a37, MARK = 0xff9e1a;

// ---- the world: a flat spiral of rings, some balls, and posts to walk between
type P = [number, number, number]; const lines: { a: P; b: P; c: number }[] = [], balls = [{ x: 1.2, y: 0.5, z: 0.1, radius: 0.06 }, { x: -1.6, y: 1.1, z: 0.3, radius: 0.16 }, { x: -0.6, y: -1.7, z: -0.2, radius: 0.1 }, { x: 0, y: 0, z: 0, radius: 0.2 }];
const path = (n: number, f: (u: number) => P, c: number) => { for (let i = 0; i < n; i++) lines.push({ a: f(i / n), b: f((i + 1) / n), c }); }, T = 2 * Math.PI;
for (let r = 0.5; r <= 4; r += 0.5) path(72, u => [r * Math.cos(T * u), r * Math.sin(T * u), 0], FAINT);
for (let k = 0; k < 2; k++) path(120, u => { const r = 0.25 * Math.exp(2.7 * u), a = Math.PI * k + 5.2 * u; return [r * Math.cos(a), r * Math.sin(a), 0]; }, DIM);
for (const b of balls) for (let k = 0; k < 6; k++) { const a = Math.PI * k / 6; path(28, u => [b.x + b.radius * Math.cos(T * u) * Math.cos(a), b.y + b.radius * Math.cos(T * u) * Math.sin(a), b.z + b.radius * Math.sin(T * u)], INK); if (k) path(28, u => [b.x + b.radius * Math.sin(a) * Math.cos(T * u), b.y + b.radius * Math.sin(a) * Math.sin(T * u), b.z + b.radius * Math.cos(a)], INK); }
for (let i = -10; i <= 10; i++) { path(20, u => [2 + i / 10, -1 + 2 * u, 0], FAINT); path(20, u => [1 + 2 * u, i / 10, 0], FAINT); }
for (let i = 0; i < 60; i++) { const x = 1 + (i * 0.6180339 % 1) * 2, y = -1 + (i * 0.7548776 % 1) * 2, h = 0.04 + 0.1 * (i * 0.5698403 % 1); lines.push({ a: [x, y, 0], b: [x, y, h], c: INK }, { a: [x - 0.012, y, h], b: [x + 0.012, y, h], c: INK }); }

// ---- one camera, and what moves it
const cam: CameraState = { ...defaultCamera(innerWidth, innerHeight), nearClip: 0.002 }; enterFlyFromOrbit(cam); cam.fovYDeg = 55; cam.focalLength_mm = undefined; { const k = 4.2 / Math.hypot(...cam.flyPos!); cam.flyPos = cam.flyPos!.map(x => x * k) as P; }
const world: World = { anchors: () => balls, zoom: (c, by) => { const half = (c.fovYDeg ?? 55) * Math.PI / 360, to = 360 / Math.PI * atan2(tan(half) * exp(-by), 1); if (to < 1 || to > 120) return false; c.fovYDeg = to; return true; } };
let pilot = new Pilot(world), foot: { v: P; low: number } | undefined, slow = false, clock = 0, rate = 1, light = 1;
const EYE = 0.03;
/** On foot, in a few lines: the real one is solid/visitor.ts, which takes the same wish. */
function walk(s: Said, dt: number): void {
  const w = wish(s, false, pilot.state.cruise), f = foot!, p = cam.flyPos!;
  stepFlyCamera(cam, { forward: 0, right: 0, up: 0, roll: 0, yawDeltaRad: w.turn, pitchDeltaRad: -w.tilt }, 0);
  const r = cameraRotationMatrix(cam), n = (x: number, y: number): [number, number] => { const l = Math.hypot(x, y) || 1; return [x / l, y / l]; }, a = n(-r[6]!, -r[7]!), b = n(r[0]!, r[1]!), k = w.run ? 0.3 : 0.11, e = 1 - Math.exp(-dt / 0.08);
  for (const i of [0, 1] as const) { f.v[i] += (k * (a[i] * w.ahead + b[i] * w.aside) - f.v[i]) * e; p[i] += f.v[i] * dt; }
  f.low += ((w.crouch ? 0.45 : 1) - f.low) * e; const ground = EYE * f.low, stands = p[2] <= ground + 1e-4;
  if (stands && f.v[2] <= 0) { p[2] = ground; f.v[2] = w.jump ? 0.16 : 0; } else f.v[2] -= 0.42 * dt; p[2] = Math.max(ground, p[2] + f.v[2] * dt);
}
const land = () => {
  if (foot) { foot = undefined; return; }
  if (cam.mode !== 'fly') enterFlyFromOrbit(cam); stopRecord(); const p = cam.flyPos!; foot = { v: [0, 0, 0], low: 1 }; cam.flyVel = [0, 0, 0]; cam.flyBankRad = 0;
  if (Math.abs(p[0] - 2) > 1 || Math.abs(p[1]) > 1) { p[0] = 2; p[1] = 0; } p[2] = Math.min(Math.max(p[2], EYE), 0.3);
  const down = cameraRotationMatrix(cam)[8]!; stepFlyCamera(cam, { forward: 0, right: 0, up: 0, roll: 0, yawDeltaRad: 1e-6, pitchDeltaRad: -Math.asin(Math.min(1, Math.max(-1, down))) }, 0);
};

// ---- devices in
const where = (): Context => foot ? 'foot' : cam.mode === 'fly' ? 'fly' : 'orbit', menu = new ControlsMenu({ hands, pads, layout, changed: () => { listenPointer.doubleMs = hands.profile.feel.doubleMs; return keep(); } }), all = new AllActions({ hands, pads, layout }), inMenu = () => menu.open || all.open;
const openMenu = () => { document.exitPointerLock?.(); hands.let(); all.hide(); menu.show(); }, openAll = () => { if (all.open) { all.hide(); return; } document.exitPointerLock?.(); hands.let(); all.show(where()); }, keys = new ScreenKeys(hands, where, openAll);
setContext(() => inMenu() ? 'menu' : where()); listenPointer.doubleMs = hands.profile.feel.doubleMs;
listenPointer(canvas, e => hands.say(e), { thumb: () => where() !== 'orbit', place: (x, y) => [x, y] }); listenKeys({ hands, layout, context: () => inMenu() ? 'menu' : where() });
canvas.addEventListener('pointerdown', () => all.hide());
addEventListener('keydown', e => { if (menu.open && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && !hands.grab && !hands.uses(e.code, 'menu') && !/^(Tab|Space|Shift|Alt|Control|Meta|F\d)/.test(e.code)) menu.seek(e.code, e.shiftKey ? 'Shift' : undefined); });
let told = loadNote ?? '', until = told ? performance.now() + 4000 : 0; const tell = (s: string) => { told = s; until = performance.now() + 3000; }; pads.onChange = (what, p) => tell(what === 'came' ? p.name : `${p.name} has gone`);

// ---- a flight kept and flown again
let rec: Recorder | undefined, kept: Track | undefined, again: { cam: CameraState; pilot: Pilot; n: number } | undefined;
const stopRecord = () => { if (rec) { kept = rec.track; rec = undefined; tell(`${(kept.steps / 120).toFixed(1)} s kept in ${write(kept).length} letters`); } };
const button = (name: () => string, act: () => void, on = () => false) => { const b = document.createElement('button'); b.type = 'button'; b.onclick = () => { act(); draw(); canvas.focus(); }; let was = ''; const draw = () => { b.classList.toggle('on', on()); if (was !== name()) { was = name(); b.innerHTML = svg(line(was), 2, was); } }; draw(); bar.append(b); return draw; };
const buttons = [
  button(() => rec ? 'Stop' : 'Record', () => { if (rec) stopRecord(); else { foot = undefined; again = undefined; rec = new Recorder(cam, pilot.state); tell('Fly, then press Stop'); } }, () => !!rec),
  button(() => 'Fly again', () => { stopRecord(); if (!kept?.steps) { tell('Record a flight first'); return; } foot = undefined; const m = kept.marks[0]!; again = { cam: structuredClone(m.camera), pilot: new Pilot(world), n: 0 }; again.pilot.state = structuredClone(m.pilot); }),
  button(() => 'Slow frames', () => { slow = !slow; }, () => slow), button(() => 'Controls', openMenu),
];

// ---- actions out
let last: { id: ActionId; at: number }[] = [], now: Said | undefined;
const DOES: Partial<Record<ActionId, () => void>> = { controls: openMenu, settings: openMenu, all: openAll, land, lock: () => { if (document.pointerLockElement) document.exitPointerLock(); else void canvas.requestPointerLock?.(); }, leave: () => { again = undefined; }, slower: () => { rate /= 2; }, faster: () => { rate = Math.min(64, (rate || 0.5) * 2); }, stop: () => { rate = rate ? 0 : 1; } };
function each(s: Said): void {
  now = s; clock += rate / 120;
  for (const id of s.struck) { if (action(id).in.includes('menu')) { if (menu.open) menu.act(id); else if (all.open) all.act(id); } else { last = [{ id, at: performance.now() }, ...last].slice(0, 4); DOES[id]?.(); } }
  light = Math.min(3, Math.max(0.3, light * exp(axis(s, 'exposure'))));
}
function step(at: number): void {
  if (again) {
    const a = again, end = kept!; hands.frame(at, each); if (again !== a) return; const go = Math.min(end.steps, a.n + 2);
    for (; a.n < go; a.n++) a.pilot.step(a.cam, saidAt(end, a.n)); Object.assign(cam, structuredClone(a.cam), { width: cam.width, height: cam.height });
    if (a.n >= end.steps) { again = undefined; const same = text(replay(read(write(end)), world, end.steps, undefined, end.marks[0])) === text(a.cam) && text(a.cam) === endOf; tell(same ? 'The same flight, bit for bit' : 'NOT THE SAME'); pilot = new Pilot(world); }
    return;
  }
  if (foot) { hands.frame(at, s => { if (foot) { if (s.struck.includes('cruise')) pilot.state.cruise = !pilot.state.cruise; if (s.axes.zoom) world.zoom!(cam, s.axes.zoom); walk(s, 1 / 120); } each(s); }); return; }
  pilot.frame(cam, hands, at, s => { if (rec) { rec.add(s, cam, pilot.state); endOf = text(cam); } each(s); });
}
let endOf = ''; const text = (c: CameraState) => JSON.stringify(Object.entries(c).filter(([, v]) => v !== undefined).sort(([a], [b]) => a < b ? -1 : 1));

// ---- the picture, in hard pixels: two of the screen's to one of ours
let W = 0, H = 0, img: ImageData, dots: Uint32Array;
const size = () => { cam.width = innerWidth; cam.height = innerHeight; W = canvas.width = Math.ceil(innerWidth / 2); H = canvas.height = Math.ceil(innerHeight / 2); img = g.createImageData(W, H); dots = new Uint32Array(img.data.buffer); }; size(); addEventListener('resize', size);
const abgr = (c: number, k = 1) => { const f = (v: number) => Math.min(255, Math.round(v * k)); return 0xff000000 | f(c & 255) << 16 | f(c >> 8 & 255) << 8 | f(c >> 16); };
const dot = (x: number, y: number, c: number) => { if (x >= 0 && y >= 0 && x < W && y < H) dots[y * W + x] = c; };
function stroke(x: number, y: number, u: number, v: number, c: number): void {
  // Cut to the picture first, so that a line past the eye does not take forever.
  let a = 0, b = 1; const dx = u - x, dy = v - y; for (const [p, q] of [[-dx, x], [dx, W - 1 - x], [-dy, y], [dy, H - 1 - y]] as const) { if (p === 0) { if (q < 0) return; } else { const t = q / p; if (p < 0) a = Math.max(a, t); else b = Math.min(b, t); } } if (a > b) return;
  let x0 = Math.round(x + a * dx), y0 = Math.round(y + a * dy); const x1 = Math.round(x + b * dx), y1 = Math.round(y + b * dy), mx = Math.abs(x1 - x0), my = -Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1; let e = mx + my;
  for (;;) { dot(x0, y0, c); if (x0 === x1 && y0 === y1) return; const t = 2 * e; if (t >= my) { e += my; x0 += sx; } if (t <= mx) { e += mx; y0 += sy; } }
}
const bits = (b: Bits, x: number, y: number, c: number) => { for (let j = 0; j < b.h; j++) for (let i = 0; i < b.w; i++) if (b.at(i, j)) dot(x + i, y + j, abgr(c)); return x + b.w; };
const words = (s: string, x: number, y: number, c = DIM) => bits(line(s), x, y, c), fill = (x: number, y: number, w: number, h: number, c: number) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) dot(x + i, y + j, abgr(c)); };

function scene(): void {
  const eye = { ...cam }, seg = (a: P, b: P, c: number) => { const p = projectPoint3DToScreen(eye, ...a), q = projectPoint3DToScreen(eye, ...b); if (p && q) stroke(p[0] / 2, p[1] / 2, q[0] / 2, q[1] / 2, c); };
  for (const c of [FAINT, DIM, INK]) { const ink = abgr(c, light); for (const l of lines) if (l.c === c) seg(l.a, l.b, ink); }
  const a = clock * 0.6, r = 0.75, m: P = [r * Math.cos(a), r * Math.sin(a), 0.05]; for (let k = 0; k < 3; k++) { const d: P = [0, 0, 0]; d[k] = 0.03; seg([m[0] - d[0], m[1] - d[1], m[2] - d[2]], [m[0] + d[0], m[1] + d[1], m[2] + d[2]], abgr(MARK)); }
  const x = W >> 1, y = H >> 1; if (hands.device === 'pad' || document.pointerLockElement) for (const [i, j] of [[-3, 0], [3, 0], [0, -3], [0, 3]] as const) dot(x + i, y + j, abgr(INK));
}
/** Every device: what is down or pushed is amber. */
const TITLES: Record<Device, string> = { keys: 'Keys', mouse: 'Mouse', pad: 'Pad', touch: 'Touch' };
function devices(): void {
  const s = hands.state(), family = pads.latest ? identify(pads.latest.id).family : 'letters'; let y = W < 330 ? 58 : 8; const x0 = 9;
  for (const d of DEVICES) {
    let x = words(d === 'pad' && pads.latest ? identify(pads.latest.id).name + (pads.count > 1 ? ` +${pads.count - 1}` : '') : TITLES[d], x0, y, hands.device === d ? MARK : DIM) + 8;
    if (d !== 'pad') { for (const k of Object.keys(s.down).filter(k => deviceOf(k) === d)) x = bits(picture(k, layout, family), x, y - 2, MARK) + 3; if (d === 'touch' && s.sticks['touch:thumb']) dial(s.sticks['touch:thumb'], x, y - 5); y += d === 'touch' ? 22 : 20; continue; }
    if (!pads.count) { if (pads.strange.length === 0) words('press a button to wake it', x, y, FAINT); y += 20; continue; } y += 16; x = x0;
    for (const n of [0, 1, 2, 3, 4, 5, 8, 9, 12, 13, 14, 15]) x = bits(picture(`pad:${n}`, layout, family), x, y, s.down[`pad:${n}`] ? MARK : DIM) + 3;
    y += 19; x = x0; for (const n of ['ls', 'rs']) { dial(s.sticks[`pad:${n}`] ?? [0, 0], x, y, !!s.down[n === 'ls' ? 'pad:10' : 'pad:11']); x += 34; }
    for (const n of [6, 7]) { const v = s.down[`pad:${n}`] ?? 0; bits(picture(`pad:${n}`, layout, family), x, y, v ? MARK : DIM); fill(x + 20, y + 2, 40, 2, FAINT); fill(x + 20, y + 2, Math.round(40 * v), 2, MARK); y += 16; } y += 4;
  }
}
/** The round middle that counts as rest, where the stick is, and what it gives. */
function dial(p: readonly number[], x: number, y: number, pressed = false): void {
  const f = hands.profile.feel, c = 14, [u, v] = stick(p[0]!, p[1]!, f.dead, f.curve); for (let i = 0; i < 64; i++) { const a = T * i / 64; dot(Math.round(x + c + c * Math.cos(a)), Math.round(y + c + c * Math.sin(a)), abgr(pressed ? MARK : FAINT)); dot(Math.round(x + c + c * f.dead * Math.cos(a)), Math.round(y + c + c * f.dead * Math.sin(a)), abgr(FAINT)); }
  fill(Math.round(x + c + c * p[0]!) - 1, Math.round(y + c + c * p[1]!) - 1, 2, 2, DIM); fill(Math.round(x + c + c * u) - 1, Math.round(y + c + c * v) - 1, 3, 3, MARK);
}
/** What was asked for: levels and amounts as bars, strokes by name. */
function said(): void {
  let y = H - 34; const x = 9, bar = (n: string, v: number) => { words(n, x, y, INK); fill(x + 70, y + 6, 61, 1, FAINT); const w = Math.round(30 * Math.max(-1, Math.min(1, v))); fill(x + 100 + Math.min(0, w), y + 5, Math.abs(w) + 1, 3, MARK); y -= 13; }, full = (id: ActionId, v: number) => { const a = action(id); return a.rate ? v * 120 / a.rate : v; };
  const s = now; if (s && !inMenu()) { for (const [id, v] of Object.entries(s.pairs) as [ActionId, readonly [number, number]][]) { bar(`${action(id).label} ↓`, full(id, v[1])); bar(`${action(id).label} →`, full(id, v[0])); } for (const [id, v] of Object.entries(s.axes) as [ActionId, number][]) bar(action(id).label, full(id, v)); for (const id of s.held) { words(action(id).label, x, y, MARK); y -= 13; } }
  const t = performance.now(); for (const l of last) if (t - l.at < 1600) { words(action(l.id).label, x, y, MARK); y -= 13; }
}
const HINTS: Record<'orbit' | 'fly' | 'foot', readonly string[]> = { orbit: ['turn:whole', 'dolly:+', 'circle', 'map', 'all'], fly: ['turn:whole', 'move:up', 'move:whole', 'rise:+', 'land', 'map', 'all'], foot: ['move:up', 'move:whole', 'run', 'jump', 'land', 'all'] };
function hints(): void {
  const c = where(), d = hands.device, family = pads.latest ? identify(pads.latest.id).family : 'letters'; if (inMenu() || d === 'touch') return; let x = 9; fill(0, H - 23, W, 23, 0x080809);
  for (const id of HINTS[c as 'fly'] ?? []) { const s = SLOTS.find(s => s.id === id)!, b = hintFor(hands.profile.all(id), d); if (!b || nature(b.input) === undefined || (id === 'move:whole') !== (d === 'pad') && id.startsWith('move')) continue; const p = drawing(b, layout, family), l = line(id === 'move:up' ? 'Go' : s.label); if (x + p.w + l.w > W - 9) break; x = bits(p, x, H - 20, INK) + 5; x = bits(l, x, H - 18, DIM) + 12; }
}
let next = 0, touchWas = false;
function frame(at: number): void {
  requestAnimationFrame(frame); if (slow && at < next) return; next = at + 180 + 160 * Math.sin(at);
  pads.read(navigator.getGamepads?.() ?? [], at - 1); step(at); const was = where();
  dots.fill(abgr(0x080809)); scene(); if (!menu.open) { devices(); said(); } hints(); if (!menu.open && told && at < until) { const l = line(told); bits(l, (W - l.w) >> 1, H - 44, MARK); }
  g.putImageData(img, 0, 0); if (was !== 'foot' && !again) pilot.settle(cam); for (const b of buttons) if (!inMenu()) b();
  const touch = hands.device === 'touch' && !inMenu(); if (touch || touch !== touchWas) { touchWas = touch; keys.update(touch); }
}
requestAnimationFrame(frame); canvas.focus();
/** For check.mjs. */
Object.assign(window, { controlsTest: { cam, hands, pads, state: () => ({ context: where(), menu: menu.open, all: all.open, camera: structuredClone(cam), told, last: last.map(l => l.id) }), flown: () => hash(scripted()) } });
