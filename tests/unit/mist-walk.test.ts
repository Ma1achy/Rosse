/**
 * The walk through one body of mist (body/mist.wgsl, mist_walk), its own text run by the wgsl_reflect interpreter, against numbers of the text before its looks were laid into one loop:
 * every sort of body on three rays each, under two suns. The numbers lie in mist-walk.json; MIST_WALK=write makes them anew from the text that is there, which only an edit that is meant to change the picture may do.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import mistWgsl from '../../src/shaders/photometric/body/mist.wgsl?raw';

const TABLE = fileURLToPath(new URL('./mist-walk.json', import.meta.url)), RAYS = 3;
/** sort, half, loss, size, seed, wind, pull, there: rows as mist_body reads them. Each stands 80 m before the eye; x, y, z are the view's right, back and up. */
interface Body { name: string; sort: number; half: number[]; loss: number; size: number; seed: number; wind?: number[]; pull?: number; there?: number }
const BODIES: Body[] = [
  { name: 'puff', sort: 0, half: [14, 10, 8], loss: 0.12, size: 9, seed: 5, wind: [0.9, 0] }, { name: 'fall', sort: 1, half: [6, 18, 40], loss: 0.6, size: 2, seed: 3, wind: [0.4, 0.2], pull: 9.81 },
  { name: 'layer', sort: 2, half: [30, 30, 6], loss: 0.04, size: 12, seed: 2 }, { name: 'even', sort: 3, half: [9, 9, 9], loss: 0.05, size: 0.6, seed: 0 }, { name: 'old cloud', sort: 4, half: [16, 16, 16], loss: 0.2, size: 0, seed: 0, pull: 16 },
  { name: 'low', sort: 5, half: [40, 40, 30], loss: 0.004, size: 5, seed: 0 }, { name: 'drop', sort: 6, half: [5, 12, 14], loss: 0.8, size: 2, seed: 7, wind: [0, 6145], pull: 9.81 }, { name: 'deck', sort: 7, half: [60, 60, 20], loss: 0.05, size: 30, seed: 4, wind: [0.6, 1e-5] },
  ...[1, 2, 3, 4, 5, 7].map(seed => ({ name: `law ${seed}`, sort: 8, half: [12, 12, 12], loss: seed === 5 ? 0.02 : 0.3, size: seed === 4 ? 12 : seed === 1 ? 0.2 : 2, seed, there: 0.8, pull: seed === 1 ? -9 : 0 })),
];
/** The store of an old cloud: 8 cells a side of 4 m, light at 3 nodes a side. */
const cloudStore = () => { const w = new Uint32Array(200), f = new Float32Array(w.buffer); w.set([8, 8, 8, 4, 3, 3, 3, 144]); f.set([0.9, 0.8, 0.7, 0.5, 4, 0], 8); const b = new Uint8Array(w.buffer); for (let i = 0; i < 512; i++) b[64 + i] = 60 + (i * 37) % 180; for (let i = 0; i < 27; i++) w[144 + i] = (9000 + 1700 * i) | (30000 + 900 * i) << 16; return w; };
/** The store of a place: ground of 16 x 16 nodes, a steady wind, no gusts and no melt. */
const placeStore = () => { const w = new Uint32Array(300), f = new Float32Array(w.buffer); w[0] = 16; f.set([8, -60, -60], 1); f.set([3, 1.5, 0.9, 0.8, 0.7], 10); for (let i = 0; i < 256; i++) f[28 + i] = 0.8 * Math.sin(i * 0.7) - 12; return w; };

function walk(b: Body): number[] {
  const mists = new Float32Array(24), at = [6, 3, -80]; mists.set([...at, b.sort, ...b.half, b.loss, 1, 0, 0, b.size, 0, 0, -1, b.seed, 0, 1, 0, 60, ...b.wind ?? [0, 0], b.pull ?? 0, b.there ?? 1]);
  const out = new Float32Array(8 * RAYS), code = mistWgsl;
  new WgslExec(new WgslParser().parse(`struct AirData { mist: vec4f, gas: vec4f, taken: vec4f, scatter: vec4f, dust: vec4f, scale: f32, top: f32, body: u32, low: f32, mists: array<vec4f, 6>, lamps: array<vec4f, 2> }
struct View { focal: f32, sources: u32 }
struct Ball { dir: vec3f, dist: f32, radius: f32, id: u32, albedo: vec3f }
struct BodyPoint { body: u32, normal: vec3f, edge: f32, rise: f32 }
struct Lit { dir: vec3f, width: f32, light: vec3f, share: vec3f, whole: vec3f, soft: vec3f, later: vec3f }
struct Haze { light: vec3f, soft: vec3f, sharp: vec3f }
@group(0) @binding(0) var<storage, read> mist_rows: array<vec4f>;
@group(0) @binding(1) var<storage, read> stored: array<u32>;
@group(0) @binding(2) var<storage, read_write> out: array<vec4f>;
var<private> view: View;
fn light_at(p: BodyPoint, k: u32) -> Lit { let way = select(normalize(vec3f(-0.5, 0.3, -0.6)), normalize(vec3f(0.4, 0.8, 0.3)), k == 0u); let l = select(vec3f(0.3, 0.5, 0.9), vec3f(3.0, 2.6, 2.0), k == 0u); return Lit(way, 0.005, l, vec3f(1.0), l, l, l); }
fn air_beam(h: f32, mu: f32, radius: f32) -> vec3f { return exp(-vec3f(0.1, 0.2, 0.4) / max(mu, 0.1)); }
fn air_sky(h: f32, mu: f32) -> vec3f { return vec3f(0.1, 0.2, 0.4) * max(mu, 0.02); }
fn air_dust(h: f32) -> f32 { return 1.0; }
fn air_phase(mu: f32) -> vec3f { return vec3f(0.08); }
${code.replaceAll('air.store[', 'stored[').replaceAll('air.mists[', 'mist_rows[').replaceAll('air.mist.x', '1.0').replaceAll('air.mist.y', '100.0').replaceAll('air.mist.z', '0.0').replace(/air\.lamps\[/g, 'mist_rows[').replace(/\bair\.(gas|taken|scatter|dust)\.rgb/g, 'vec3f(0.1)').replaceAll('air.scale', '8.0').replaceAll('air.body', '0u')}
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) {
  view.focal = 500.0; view.sources = 2u;
  let m = mist_body(0u);
  let b = Ball(vec3f(0.0, -1.0, 0.0), 6000.01, 6000.0, 0u, vec3f(0.3));
  let aim = m.at + m.x * (f32(id.x) - 1.0) * 0.35 * min(m.half.x, 12.0) + m.z * select((f32(id.x) - 0.7) * 0.2 * m.half.z, -(0.2 + 0.25 * f32(id.x)) * m.half.z, m.sort == 1u || m.sort == 6u);
  let d = normalize(aim);
  let span = mist_span(m, mist_own(m, -m.at), mist_own(m, d));
  let r = mist_walk(b, m, vec3f(0.0), d, span.x, span.y, 0.37, vec4f(1.0, 0.7, 1.0, 1.0));
  out[2u * id.x] = vec4f(r.light, r.left); out[2u * id.x + 1u] = vec4f(r.at, span, 0.0);
}`)).dispatchWorkgroups('main', [RAYS, 1, 1], { 0: { 0: mists, 1: b.sort === 4 ? cloudStore() : placeStore(), 2: out } });
  return [...out];
}

it('gives through every sort of mist the light, the share left and the place that it gave before', () => {
  const now = Object.fromEntries(BODIES.map(b => [b.name, walk(b)]));
  if (process.env.MIST_WALK === 'write') writeFileSync(TABLE, `{\n${Object.entries(now).map(([k, v]) => `  ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
  const was = JSON.parse(readFileSync(TABLE, 'utf8')) as Record<string, number[]>;
  expect(Object.keys(now)).toEqual(Object.keys(was));
  for (const [name, a] of Object.entries(now)) {
    // Something is met: a body that no ray sees proves nothing.
    expect(Math.min(...[0, 1, 2].map(r => a[8 * r + 3]!)), name).toBeLessThan(0.9999);
    a.forEach((x, i) => { expect(Number.isFinite(x), `${name} ${i}`).toBe(true); expect(Math.abs(x - was[name]![i]!), `${name} ${i}: ${x} was ${was[name]![i]}`).toBeLessThanOrEqual(1e-5 * Math.abs(was[name]![i]!) + 1e-9); });
  }
}, 600000);
