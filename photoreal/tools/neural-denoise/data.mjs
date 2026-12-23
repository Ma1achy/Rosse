#!/usr/bin/env node
/**
 * The denoiser's training and test data, made by the renderer itself.
 * README.md explains the whole; run from anywhere:
 *
 *   node data.mjs plan --set first --clips 100     draw what to capture
 *   node data.mjs render --set first               do whatever is missing or stale: recipes, checks, exact targets, inputs
 *   node data.mjs status --set first               count what is there
 *   node data.mjs refresh --set first --net new --start old   render, train on from a network, score both, picture
 *
 * `render` runs on the shared GPU in short turns, one at a time, and lets
 * others go first (--queue takes an ordinary place in the line instead); --software uses Chrome's CPU device instead. It may be
 * stopped at any moment and started again. --stage limits it to one of
 * recipes, check, targets, inputs; --tree renders another worktree.
 */
import { spawn } from 'node:child_process';
import { appendFileSync, mkdirSync, readdirSync, readFileSync, renameSync, existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { BANDS, GALAXIES, MOTION, PLACES, draws, opacity, path as flight } from './scenes.mjs';
import { basis, through } from './geometry.mjs';
import { half, head, loadJson, save, saveJson, sha, trim } from './pack.mjs';

const HOME = '$LAB/tmp/bakeoff/training-data', GPU = '$LAB/tmp';
const { values: o, positionals: [command] } = parseArgs({ allowPositionals: true, options: {
  set: { type: 'string', default: 'first' }, clips: { type: 'string', default: '100' }, seed: { type: 'string', default: '1' }, stage: { type: 'string' },
  tree: { type: 'string', default: join(import.meta.dirname, '../..') }, software: { type: 'boolean' }, seconds: { type: 'string', default: '420' }, child: { type: 'boolean' }, dist: { type: 'string' }, queue: { type: 'boolean' },
  net: { type: 'string' }, start: { type: 'string' }, steps: { type: 'string', default: '600' }, only: { type: 'string' }, keep: { type: 'boolean' }, 'max-gb': { type: 'string', default: '60' },
} });
const SIZE = 256, HALF = SIZE / 2, FRAMES = 40, HELD = 128, WIDE = [768, 480], NATIVE = 3024;
/** What "exact" means: see README.md for the measurement. */
export const EXACT = { filter: 0.12, few: 2, many: 4, full: 8 };
/** Phases in each of the two halves, and the step length: thin dust needs less. */
const exact = r => ({ filter: EXACT.filter, step: r.coarse.peak < 1 ? 1 / 16 : 1 / 32, phases: r.converge ? EXACT.full : r.split === 'train' ? EXACT.few : EXACT.many });
const LAYERS = [0.1, 0.35, 1.2];

const dir = join(HOME, 'sets', o.set), at = (kind, id) => join(dir, kind, id + (kind === 'recipes' ? '.json' : '.td'));

// ---------------------------------------------------------------- versions
// Scene content and march are told apart by file. A changed file only says
// where to look: the check stage then asks the renderer whether this clip changed.
const MARCH = ['shaders/photometric/dust-volume-march.wgsl', 'shaders/photometric/dust-volume-jitter.wgsl', 'shaders/photometric/dust-volume-integrate.wgsl',
  'shaders/photometric/dust-volume-spatial.wgsl', 'shaders/photometric/volume-layers.wgsl', 'photometric/dust-volume.ts', 'photometric/volume-layers.ts'];
function versions(tree) {
  const src = join(tree, 'src'), walk = d => readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(join(d, e.name)) : /\.(ts|wgsl|json|r16f)$/.test(e.name) ? [join(d, e.name)] : []);
  const all = ['photometric', 'rosse-core', 'shaders'].flatMap(d => walk(join(src, d))).map(f => f.slice(src.length + 1)).filter(f => !/photometric\/(film|observe)\//.test(f)).sort();
  const hash = files => sha(files.map(f => f + sha(readFileSync(join(src, f)))).join());
  return { content: hash(all.filter(f => !MARCH.includes(f))), march: hash(MARCH) };
}

// ---------------------------------------------------------------- plan
const wave = tree => {
  const s = readFileSync(join(tree, 'src/photometric/generated/config.ts'), 'utf8');
  return id => { const i = s.indexOf(`{"id":"${id}"`), m = i >= 0 && s.slice(i, i + 700).match(/"pivotWavelengthUm":([\d.]+)/); if (!m) throw Error('no band ' + id); return +m[1]; };
};
/** Repeat a list, reshuffled each time, so counts stay even. */
function* evenly(r, list) { for (;;) { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } yield* a; } }

function plan() {
  if (existsSync(join(dir, 'plan.json')) && !o.keep) throw Error('this set has a plan; choose another --set, or --keep to add to it');
  const old = o.keep ? loadJson(join(dir, 'plan.json')) : { clips: [], galaxies: {} };
  const r = draws(`${o.set}/${o.seed}/${old.clips.length}`), um = wave(o.tree), n = +o.clips, galaxies = { ...old.galaxies }, clips = [...old.clips];
  const kinds = evenly(r, Object.keys(GALAXIES)), places = evenly(r, Object.keys(PLACES)), motion = evenly(r, Object.keys(MOTION)), range = evenly(r, [...Object.keys(BANDS), 'line', 'optical']);
  // Whole galaxies go to one split. Three clips a galaxy: building it costs more than a clip.
  const splits = evenly(r, ['train', 'train', 'train', 'train', 'train', 'train', 'train', 'val', 'test', 'test']), turn = new Map();
  while (clips.length - old.clips.length < n) {
    const kind = kinds.next().value, seed = 1 + Math.floor(r() * 899999), gid = `${o.set}-g${String(Object.keys(galaxies).length).padStart(4, '0')}`;
    // The first few of every kind hold one that is kept out of training.
    if (!turn.has(kind)) turn.set(kind, evenly(draws(kind + o.seed), ['train', 'train', turn.size % 2 ? 'val' : 'test']));
    const split = clips.length < 100 ? turn.get(kind).next().value : splits.next().value;
    galaxies[gid] = { kind, split, preset: 'spiral', patch: { ...GALAXIES[kind](draws(gid + seed)), seed } };
    for (let c = 0; c < 3 && clips.length - old.clips.length < n; c++) {
      const bands = range.next().value, b = r.pick(BANDS[bands]), own = r() < .35, move = motion.next().value, held = split !== 'train' && move === 'still';
      const same = own && r() < .25; // one band at three opacities
      const ids = same ? b.ids.map(() => b.ids[0]) : b.ids;
      clips.push({ id: `${gid}-c${c}`, galaxy: gid, place: places.next().value, motion: move, range: bands, bands: ids, um: ids.map(um), z: b.z, lines: b.lines, k: own ? [0, 1, 2].map(() => opacity(r)) : null,
        crop: r() < .3 ? 'random' : 'chosen', frames: held ? HELD : FRAMES, targets: 2 });
    }
  }
  saveJson(join(dir, 'plan.json'), { set: o.set, galaxies, clips });
  console.log(`${clips.length} clips from ${Object.keys(galaxies).length} galaxies`);
}

// ---------------------------------------------------------------- recipes
/** Transport conditions of one window of the coarse picture. */
function window_(map, x, y, k) {
  const { w, h, tau, light, knots, cam } = map, n = 16, t = [], shares = [0, 0, 0, 0], lit = [0, 0, 0];
  let near = [], grad = 0;
  for (let j = -n; j < n; j++) for (let i = -n; i < n; i++) {
    const px = x + i, py = y + j, p = py * w + px;
    if (px < 1 || py < 1 || px >= w - 1 || py >= h - 1) return null;
    t.push(tau[p]); grad += Math.abs(tau[p + 1] - tau[p - 1]) + Math.abs(tau[p + w] - tau[p - w]);
    for (let c = 0; c < 3; c++) lit[c] += light[3 * p + c];
    const slant = Math.hypot((2 * px + 1 - cam[3]) / cam[49], (2 * py + 1 - cam[7]) / cam[49], 1);
    if (tau[p] > 0) for (let q = 0; q < 7; q++) { const s = (0.5 * (knots[8 * p + q] + knots[8 * p + q + 1]) + cam[26]) * slant; shares[LAYERS.filter(e => s >= e).length] += tau[p] / 7; if (q === 1) near.push(s); }
  }
  const sorted = Float64Array.from(t).sort(), mean = t.reduce((a, b) => a + b, 0) / t.length, all = shares.reduce((a, b) => a + b, 0) || 1;
  near.sort((a, b) => a - b);
  return { tau: sorted[t.length >> 1], structure: grad / t.length / Math.max(mean, 1e-6), depth: 1 - Math.max(...shares) / all, near: near[near.length >> 2] ?? 5, lit: Math.max(...lit) > 0, k: Math.max(...k) * sorted[t.length >> 1], peak: Math.max(...k) * sorted[Math.floor(t.length * .95)] };
}
const bin = (x, edges) => edges.filter(e => x >= e).length;
const cell = c => [bin(c.tau, [.1, 1, 5]), bin(c.k, [.05, .7, 4]), bin(c.depth, [.1, .4]), bin(c.structure, [.1, .4])];

async function recipe(s, plan, clip, places) {
  const r = draws(clip.id), kinds = Object.keys(PLACES), order = [clip.place, clip.place, clip.place, ...kinds.filter(k => !!PLACES[k].nebula === !!PLACES[clip.place].nebula), ...kinds];
  for (const [tries, place] of order.entries()) {
    if (tries > 7) break;
    const view = PLACES[place].go(r, places);
    if (!view) continue;
    const focal = view.focal ?? NATIVE / 1890 * 945 / Math.tan(r.in(35, 60) * Math.PI / 360) * 1890 / NATIVE, rows = basis(view.to), wide = [...view.eye, ...flight(r, 'still', view.eye, view.to, focal, 1, 1).poses[0].slice(3)];
    const [W, H] = WIDE, name = clip.id + '-wide', m = await s.call('wide', name, wide, W, H, focal * W / NATIVE), a = new Float32Array(Uint8Array.from(s.take(name)).buffer), w = W / 2, h = H / 2, P = w * h;
    const map = { w, h, cam: m.cam, tau: new Float32Array(P), light: new Float32Array(3 * P), knots: new Float32Array(8 * P) };
    for (let p = 0; p < P; p++) { map.tau[p] = a[4 * p]; for (let c = 0; c < 3; c++) map.light[3 * p + c] = a[4 * p + 1 + c]; for (let q = 0; q < 4; q++) { map.knots[8 * p + q] = a[4 * P + 4 * p + q]; map.knots[8 * p + 4 + q] = a[8 * P + 4 * p + q]; } }
    const spots = view.aim ? [[w >> 1, h >> 1]] : Array.from({ length: 80 }, () => [Math.floor(r.in(18, w - 18)), Math.floor(r.in(18, h - 18))]);
    const found = spots.map(([x, y]) => ({ x, y, ...window_(map, x, y, m.k) })).filter(c => c.lit && (c.tau > 1e-4 || clip.crop === 'random'));
    if (!found.length) continue;
    // Chosen crops go where the set is thinnest, then where the dust has most structure.
    const score = c => (c.structure + c.depth) * .1 - cell(c).reduce((sum, b, i) => sum + (plan.cover[i]?.[b] ?? 0), 0);
    const best = clip.crop === 'random' ? found[0] : found.reduce((a, b) => score(b) > score(a) ? b : a);
    // Most views hold little dust in band; look again a few times where the bands could show more.
    if (clip.crop === 'chosen' && tries < 5 && best.peak < .7 && Math.max(...m.k) > .3 && r() < .8) continue;
    cell(best).forEach((b, i) => { (plan.cover[i] ??= {})[b] = (plan.cover[i][b] ?? 0) + 1 / plan.clips.length * 4; });
    const f = through(rows, (2 * best.x + 1 - W / 2) / (focal * W / NATIVE), (2 * best.y + 1 - H / 2) / (focal * W / NATIVE));
    const { poses, speed } = flight(r, clip.motion, view.eye, f, focal, Math.min(Math.max(best.near, .003), 60), clip.frames);
    const g = plan.galaxies[clip.galaxy], seed = () => [r(), r(), r()];
    return { ...clip, place, split: g.split, kind: g.kind, side: PLACES[place].side, distance: PLACES[place].distance, nebula: !!PLACES[place].nebula, size: SIZE, focal, poses, speed,
      galaxyParams: { preset: g.preset, patch: g.patch }, obs: { bands: clip.bands, um: clip.um, z: clip.z },
      at: Array.from({ length: clip.targets }, (_, i) => clip.frames - clip.targets + i), seeds: Array.from({ length: clip.targets }, () => [seed(), seed()]), frame0: Math.floor(r() * 4096),
      coarse: { tau: best.tau, structure: best.structure, depth: best.depth, near: best.near, peak: best.peak } };
  }
  return { ...clip, empty: true };
}

// ---------------------------------------------------------------- targets, inputs, checks
const floats = b => new Float32Array(Uint8Array.from(b).buffer);
async function target(s, r, v) {
  const e = exact(r), m = await s.call('exact', r.id, r.poses, r.at, SIZE, SIZE, r.focal, { ...e, seeds: r.seeds }), a = floats(s.take(r.id)), P = 4 * HALF * HALF, T = r.at.length;
  if (m.stats.stepCaps) throw Error(`${r.id}: ${m.stats.stepCaps} rays hit the step cap`);
  const bytes = save(at('targets', r.id), { id: r.id, versions: v, exact: e, k: m.k, light: m.light, tree: m.version, ms: m.ms, missed: m.stats.contentMiss, recipe: sha(JSON.stringify(r)) },
    [['halves', trim(a.subarray(0, 2 * T * P)), [T, 2, HALF, HALF, 4]], ['print', trim(a.subarray(2 * T * P)), [HALF, HALF, 4]]]);
  return { ms: m.ms, bytes };
}
async function input(s, r, v) {
  const m = await s.call('inputs', r.id, r.poses, r.at, SIZE, SIZE, r.focal, r.frame0), b = Uint8Array.from(s.take(r.id)).buffer, T = r.poses.length, P = HALF * HALF, z = HALF / 8, frame = P * 32 + z * z * 16;
  if (m.versions.length > 1) throw Error(`${r.id}: the tree changed during the clip`);
  const t = head(at('targets', r.id));
  if (t && t.tree !== m.versions[0] && t.versions.content === v.content && t.tree.split('|')[0] !== m.versions[0].split('|')[0]) throw Error(`${r.id}: input and target saw different trees`);
  const tau = new Float32Array(T * P * 4), light = new Uint32Array(T * P * 4), depth = new Uint16Array(T * z * z * 8);
  for (let i = 0; i < T; i++) { tau.set(new Float32Array(b, i * frame, P * 4), i * P * 4); light.set(new Uint32Array(b, i * frame + P * 16, P * 4), i * P * 4); depth.set(new Uint16Array(b, i * frame + P * 32, z * z * 8), i * z * z * 8); }
  const bytes = save(at('inputs', r.id), { id: r.id, versions: v, k: m.k, scale: m.scale, settings: m.settings, cams: m.cams, at: r.at, ms: m.ms, recipe: sha(JSON.stringify(r)) },
    [['tau', half(tau), [T, HALF, HALF, 4]], ['light', light, [T, HALF, HALF, 4]], ['depth', depth, [T, 2, z, z, 4]], ['hand', trim(new Float32Array(b, T * frame)), [r.at.length, HALF, HALF, 4]]]);
  return { ms: m.ms, bytes };
}
/** Difference of two single exact marches along the same rays, over 8 x 8 blocks, in display levels (60 a factor e). */
export function drift(a, b, k) {
  const n = HALF / 8, d = [], floor = [0, 0, 0, 0], A = new Float64Array(n * n * 4), B = new Float64Array(n * n * 4);
  for (let p = 0; p < HALF * HALF; p++) { const q = Math.floor(p / HALF / 8) * n + Math.floor(p % HALF / 8); for (let c = 0; c < 4; c++) { A[4 * q + c] += a[4 * p + c] / 64; B[4 * q + c] += b[4 * p + c] / 64; } }
  for (let q = 0; q < n * n; q++) for (let c = 0; c < 4; c++) floor[c] += A[4 * q + c] / n / n * .02;
  for (let q = 0; q < n * n; q++) { d.push(60 * Math.abs(A[4 * q] - B[4 * q]) * Math.max(...k, .3) / (1 + A[4 * q] * Math.max(...k, .3))); for (let c = 1; c < 4; c++) if (floor[c] > 0) d.push(60 * Math.abs(Math.log((A[4 * q + c] + floor[c]) / (B[4 * q + c] + floor[c])))); }
  d.sort((x, y) => x - y);
  return { rms: Math.sqrt(d.reduce((s, x) => s + x * x, 0) / d.length), p95: d[Math.floor(.95 * d.length)] };
}
/** Above this the scene itself changed (README.md: what a march change and a content change measure). */
const DRIFT = 1.5;
async function check(s, r) {
  const m = await s.call('print', r.id, r.poses, r.at, SIZE, SIZE, r.focal, exact(r)), now = floats(s.take(r.id));
  const { read } = await import('./pack-read.mjs'), was = read(at('targets', r.id)).arrays.print;
  return { ...drift(was, now, m.k), k: m.k };
}

// ---------------------------------------------------------------- what is to do
/** A recipe whose camera path is broken is drawn again. */
const sound = r => r.poses.every(p => p.length === 7 && p.every(Number.isFinite));
function state() {
  const plan = loadJson(join(dir, 'plan.json')); if (!plan) throw Error('no plan: ' + dir);
  const v = versions(o.tree), checked = loadJson(join(dir, 'checked.json'), {}), key = v.content + v.march, only = o.only && new RegExp(o.only);
  const todo = plan.clips.filter(c => !only || only.test(c.id)).map(c => {
    const r = loadJson(at('recipes', c.id)); if (!r || (r.poses && !sound(r))) return { c, need: 'recipes' };
    if (r.empty) return { c, need: null, empty: true };
    const t = head(at('targets', c.id)), i = head(at('inputs', c.id)), rk = sha(JSON.stringify(r));
    if (!t || t.recipe !== rk || JSON.stringify(t.exact) !== JSON.stringify(exact(r))) return { c, r, need: 'targets' };
    if (t.versions.content + t.versions.march !== key && !checked[c.id]?.includes(key)) return { c, r, need: 'check' };
    if (!i || i.recipe !== rk || i.versions.march !== v.march || (i.versions.content !== v.content && !checked[c.id]?.includes(key))) return { c, r, need: 'inputs' };
    return { c, r, need: null };
  });
  return { plan, v, key, todo, checked };
}
function status() {
  const { todo, v } = state(), n = {};
  for (const t of todo) { const k = t.empty ? 'empty view' : t.need ? 'needs ' + t.need : 'ready'; n[k] = (n[k] ?? 0) + 1; }
  console.log(JSON.stringify({ set: o.set, ...n, versions: v }));
  return todo.filter(t => t.need && (!o.stage || t.need === o.stage)).length;
}

async function work() {
  const { plan, v, key, checked } = state(), end = Date.now() + 1000 * +o.seconds, { open } = await import('./session.mjs');
  plan.cover = loadJson(join(dir, 'cover.json'), []);
  const s = await open({ root: o.tree, software: o.software, dist: o.dist }), log = x => appendFileSync(join(dir, 'log.jsonl'), JSON.stringify({ at: new Date().toISOString(), device: o.software ? 'software' : 'gpu', ...x }) + '\n');
  try {
    const failed = new Set(); let slowest = 20000;
    for (const gid of Object.keys(plan.galaxies)) {
      let built = null;
      for (const c of plan.clips.filter(c => c.galaxy === gid)) for (;;) {
        const job = state().todo.find(t => t.c.id === c.id);
        if (!job?.need || failed.has(c.id) || (o.stage && job.need !== o.stage)) break;
        if (Date.now() + slowest > end) return false;
        const t0 = Date.now(), g = plan.galaxies[gid]; let did = {};
        try {
          const same = JSON.stringify([c.bands, c.k, c.z]);
          if (built?.key !== same) { const b = await s.call('build', { preset: g.preset, patch: g.patch }, { bands: c.bands, um: c.um, z: c.z }, c.k); built = { key: same, places: b }; log({ do: 'build', id: gid, ms: Date.now() - t0, prims: b.prims, systems: b.systems, k: b.k }); }
          const t1 = Date.now();
          if (job.need === 'recipes') { saveJson(at('recipes', c.id), await recipe(s, plan, c, built.places)); saveJson(join(dir, 'cover.json'), plan.cover); }
          else if (job.need === 'targets') did = await target(s, job.r, v);
          else if (job.need === 'inputs') did = await input(s, job.r, v);
          else {
            did = await check(s, job.r);
            if (did.rms <= DRIFT) { (checked[c.id] ??= []).push(key); saveJson(join(dir, 'checked.json'), checked); }
            else for (const kind of ['targets', 'inputs']) if (existsSync(at(kind, c.id))) { // a matched pair of an older scene: kept apart
              const h = head(at(kind, c.id)), to = join(dir, 'old', kind, `${c.id}-${h.versions.content.slice(0, 6)}.td`); mkdirSync(join(dir, 'old', kind), { recursive: true }); renameSync(at(kind, c.id), to);
            }
          }
          log({ do: job.need, id: c.id, all: Date.now() - t1, ...did }); slowest = Math.max(slowest * .8, 1.5 * (Date.now() - t0));
        } catch (e) { failed.add(c.id); log({ do: job.need, id: c.id, failed: e.message.slice(0, 500) }); console.log('failed', c.id, e.message.slice(0, 300)); if (/closed|crashed/.test(e.message)) throw e; }
      }
    }
    return true;
  } finally { await s.close(); }
}

/** Others waiting for the GPU now (their tickets carry a process id). */
const waiting = () => readdirSync(join(GPU, 'gpuq')).filter(t => { const p = +t.split('-').pop(); try { process.kill(p, 0); return p !== process.pid; } catch { return false; } }).length;
const sleep = s => new Promise(f => setTimeout(f, 1000 * s));
async function render() {
  if (o.child || o.software) { const done = await work(); console.log(done ? 'finished' : 'turn over'); return; }
  let last = Infinity, same = 0, turn = null;
  if (!status()) return;
  const dist = await (await import('./session.mjs')).bundle(o.tree);
  process.on('exit', () => rmSync(dist, { recursive: true, force: true }));
  for (const s of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.once(s, () => { turn?.kill('SIGTERM'); process.exit(143); });
  while (status()) {
    const used = Number((await import('node:child_process')).execFileSync('du', ['-sk', HOME]).toString().split('\t')[0]) / 1e6;
    if (used > +o['max-gb']) throw Error(`the data take ${used.toFixed(1)} GB`);
    while (!o.queue && waiting()) await sleep(20);
    const secs = +o.seconds, args = [join(import.meta.dirname, 'data.mjs'), 'render', ...process.argv.slice(3), '--child', '--dist', dist];
    await new Promise(f => (turn = spawn('zsh', [join(GPU, 'gpulock.sh'), 'perl', '-e', 'alarm shift; exec @ARGV', String(secs + 120), 'nice', '-n', '5', process.execPath, ...args], { stdio: ['ignore', 'inherit', 'inherit'] })).on('exit', f));
    const left = status(); same = left === last ? same + 1 : 0; last = left;
    if (same > 1) { console.log(`${left} clips cannot be done; see log.jsonl`); return; }
    await sleep(5);
  }
}

/** The whole loop after the renderer changed. Each line also runs alone. */
async function refresh() {
  if (!o.net) throw Error('--net names the new network');
  await render();
  const learn = (...args) => new Promise((f, no) => spawn('nice', ['-n', '15', join(GPU, 'bakeoff/neural-denoise/.venv/bin/python'), join(import.meta.dirname, 'learn.py'), ...args, '--set', o.set], { stdio: 'inherit' })
    .on('exit', c => c ? no(Error('learn.py ' + args[0])) : f()));
  if (!existsSync(join(HOME, 'nets', o.net + '.pt'))) await learn('train', o.net, '--steps', o.steps, ...(o.start ? ['--start', o.start] : []));
  await learn('score', o.net, ...(o.start ? [o.start] : []));
  await learn('cover');
}

if (command === 'plan') plan();
else if (command === 'refresh') await refresh();
else if (command === 'status') status();
else if (command === 'render') await render();
else throw Error('plan, render, status or refresh');
