// Grows many shapes at once on four threads and keeps them on disk, as the engine's background worker would. A shape is a pure function of its order, so a kept one may be thrown away at any time.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import { deserialize, serialize } from 'node:v8';
import { Mesh, Scene, UNIT } from '../living-ground/kit.ts';
import { thin } from './thin.ts';
import { CORALS, type Colony, type Env, type State, colony, pieces } from './coral.ts';
import { SOFT } from './soft.ts';
import './weed.ts';
import { type Stuff, stuff, table } from './stuff.ts';
import { type Swell, sway } from './surge.ts';
import type { V3 } from '../living-ground/kit.ts';
export interface Order { kind: string; seed: number; size: number; fine: number; env?: Env; state?: State; swell?: Swell; /** Phase of the swell 0..1 and depth, for what bends. */ phase?: number; z?: number }
interface Raw { nv: number; p: Float32Array; q: Float32Array; t: Float32Array; c: Float32Array; f: Float32Array; m: Int32Array; name?: string }
interface Grown { mats: { name: string; s: Stuff }[]; mesh: Raw[]; parts: { mesh: number; m: number[]; tint?: V3 }[]; r: number; h: number; tris: number; kind: string }
/** Cells across a far form; nearer ones are used as grown. */
export const FAR = [0, 0, 0, 22, 10, 5];
export function growOne(sc: Scene, o: Order): Colony { if (FAR[o.fine]) { const t = new Scene(), c = growOne(t, { ...o, fine: 2 }), names = table(t).map(m => stuff(sc, m.name, () => m.s)), M = thin(t, c.parts, FAR[o.fine]!); M.m = M.m.map(x => names[x]!); return { ...c, parts: [{ mesh: sc.add(M), m: UNIT }], tris: M.nt }; } const c = CORALS[o.kind]; if (c) return colony(sc, c, o.seed, o.size, o.env, o.fine, o.state); const s = SOFT[o.kind]!, limp = s.limp ?? 0; return s.make(sc, o.seed, o.size, o.fine, limp && o.swell ? sway({ ...o.swell, drift: o.swell.drift }, [-(o.phase ?? 0) * 60 * Math.cos(o.swell.to), 0, o.z ?? -6] as V3, o.size * 0.8, limp, 0) : p => p); }
const mark = (f: string[]) => { const h = createHash('sha1'); for (const x of f) h.update(readFileSync(`${import.meta.dirname}/${x}`, 'utf8').replace(/export const CORALS[^]*?\]\.map\(/, '')); return h.digest('hex').slice(0, 12); }, HARD = mark(['coral.ts', 'field.ts', 'stuff.ts']), THIN = mark(['thin.ts']) + FAR.join(), SOFTV = mark(['coral.ts', 'field.ts', 'stuff.ts', 'soft.ts', 'weed.ts', 'surge.ts']), DIR = process.env.REEF_CACHE ?? `${import.meta.dirname}/out/cache`;
const file = (o: Order) => `${DIR}/${o.kind}-${createHash('sha1').update((CORALS[o.kind] ? HARD + JSON.stringify(CORALS[o.kind]) : SOFTV) + (FAR[o.fine] ? THIN : '') + JSON.stringify(o)).digest('hex').slice(0, 16)}`;
function make(o: Order): void { const f = file(o); if (existsSync(f)) return; const sc = new Scene(), c = growOne(sc, o), names = new Map([...pieces(sc)].map(([a, b]) => [b, a])), g: Grown = { mats: table(sc), mesh: sc.mesh.map((m, i) => ({ nv: m.nv, p: m.p.get().slice(), q: m.q.get().slice(), t: m.t.get().slice(), c: m.c.get().slice(), f: m.f.get().slice(), m: Int32Array.from(m.m), name: names.get(i) })), parts: c.parts.map(p => ({ mesh: p.mesh!, m: p.m, tint: p.tint })), r: c.r, h: c.h, tris: c.tris, kind: c.kind }; const tmp = `${f}.${process.pid}.${Math.random()}`; writeFileSync(tmp, serialize(g)); renameSync(tmp, f); }
if (!isMainThread) parentPort!.on('message', (o: Order) => { let e = ''; try { make(o); } catch (x) { e = `${o.kind}: ${(x as Error).stack}`; } parentPort!.postMessage(e); });
/** Makes sure every ordered shape is on disk. */
export async function raise(all: Order[]): Promise<number> { mkdirSync(DIR, { recursive: true }); const uniq = [...new Map(all.map(o => [file(o), o])).values()].filter(o => !existsSync(file(o))).sort((a, b) => a.fine - b.fine || b.size - a.size), n = uniq.length; if (!n) return 0; if (process.env.TELL) console.log(`growing ${n} shapes`, [0, 1, 2, 3].map(f => uniq.filter(o => o.fine === f).length)); await Promise.all([0, 1, 2, 3].slice(0, n).map(() => new Promise<void>((ok, bad) => { const w = new Worker(import.meta.filename, { resourceLimits: { maxOldGenerationSizeMb: 2600 } }), next = () => { const o = uniq.shift(); if (o) w.postMessage(o); else void w.terminate().then(() => ok()); }; w.on('message', e => { if (e) console.log('failed', e); next(); }); w.on('error', bad); next(); }))); return n; }
/** Brings one kept shape into a scene. Small shared parts are taken once. */
export function fetchOne(sc: Scene, o: Order): Colony { const g = deserialize(readFileSync(file(o))) as Grown, mat = g.mats.map(m => stuff(sc, m.name, () => m.s)), P = pieces(sc), id = g.mesh.map(r => { if (r.name && P.has(r.name)) return P.get(r.name)!; const M = new Mesh(); for (const k of ['p', 'q', 't', 'c', 'f'] as const) { M[k].a = r[k]; M[k].n = r[k].length; } M.nv = r.nv; M.m = r.m.map(x => mat[x]!) as never; const i = sc.add(M); if (r.name) P.set(r.name, i); return i; }); return { parts: g.parts.map(p => ({ ...p, mesh: id[p.mesh]! })), r: g.r, h: g.h, tris: g.tris, kind: g.kind }; }
