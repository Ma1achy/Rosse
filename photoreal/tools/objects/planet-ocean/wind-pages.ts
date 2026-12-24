// node wind-pages.ts SPEC.json OUT.f32   The shared wind around a camera as nested pages, for the Rust sea.
import { readFileSync, writeFileSync } from 'node:fs';
import { type V3, unit } from '../planet-surfaces/core.ts';
import { BODIES, lonlat } from '../planet-wind/wind.ts';
import { fillWinds, planWinds } from './winds.ts';
const s = JSON.parse(readFileSync(process.argv[2]!, 'utf8')), body = BODIES[s.body ?? 'earth']!, c: V3 = s.lonlat ? lonlat(s.lonlat[0], s.lonlat[1]) : [0.5, -0.6, 0.6244998];
const w = planWinds({ body, seed: s.seed, set: s.weather ? undefined : { U: s.U, dir: s.dir }, film: 0 }, c, 5e5, s.halves, s.n ?? 192, s.mid ?? []);
if (s.pool) { const p = s.pool, d = unit([0, 1, 2].map(i => w.c[i]! + (w.ax[i]! * p.x + w.ay[i]! * p.y) / body.R) as V3); w.src.pools = [{ c: d, born: 5e5 - p.age, life: p.life, jump: p.jump, reach: p.reach }]; }
if (s.vortex) { const q = s.vortex, d = unit([0, 1, 2].map(i => w.c[i]! + (w.ax[i]! * q.x + w.ay[i]! * q.y) / body.R) as V3); w.src.vortices = [{ c: d, rm: q.rm, vm: q.vm, kind: 2, turn: Math.sign(d[2]) || 1, front: 0 }]; }
fillWinds(w, 0, w.lv.length * w.lv[0]!.n); const out: Buffer[] = [Buffer.from(Float32Array.of(w.lv.length).buffer)];
for (const l of w.lv) { out.push(Buffer.from(Float32Array.of(l.cx, l.cy, l.half, l.n).buffer)); const d = Float32Array.from(l.d); out.push(Buffer.from(d.buffer)); } writeFileSync(process.argv[3]!, Buffer.concat(out));
