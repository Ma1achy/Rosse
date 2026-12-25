// Never joins: prints how much ground the pebbles' row touches.
import { expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import wgsl from '../../src/shaders/photometric/body/ground-matter.wgsl?raw';
import { groundEye, groundMatterCode, groundWords } from '../../src/engine/matter/ground';
import { placeOf } from '../../src/photometric/body/land/close';
import { faceOf, texelM } from '../../src/photometric/body/land/cube';
import { makePage, shareOf } from '../../src/photometric/body/land/page';
import { listOf, world } from '../../src/photometric/body/land/relief';
import { reflectance } from '../../src/photometric/body/land/spectra';
import { livingScene } from '../../src/photometric/body/living/scenes';
import { exact } from './engine/twin';
const BANDS = { channels: [[[.65, 1]], [[.55, 1]], [[.45, 1]]] as [number, number][][], z: 0 }, UM = [.65, .55, .45];
for (const name of ['wet', 'dry'] as const) it(name, () => {
  const s = livingScene(name).spheres.find(x => x.id === 'world')!, land = s.land!, R = s.radiusM, w = world(land, R), list = listOf(land), level = Math.round(Math.log2(texelM(R, 0) / .5)), words = groundWords(list, placeOf(s), BANDS); words.set(groundEye([0, 0, 1], R, 0, placeOf(s)));
  const look = (lat: number, lon: number) => {
    const a = lat * Math.PI / 180, b = lon * Math.PI / 180, { face, u, v } = faceOf([Math.cos(a) * Math.cos(b), Math.cos(a) * Math.sin(b), Math.sin(a)]), n = 2 ** level, at = (x: number) => Math.min(n - 1, Math.floor((x + 1) / 2 * n)), p = makePage(w, face, level, at(u), at(v)), soils = Array<number>(8).fill(0); let pebbles = 0;
    for (let k = 0; k < 68 * 68; k += 17) { let rest = 1; p.names.forEach((q, c) => { const x = shareOf(p, k, c); soils[q]! += x / 272; rest -= x; }); p.rest.forEach((x, q) => { soils[q]! += Math.max(rest, 0) * x / 272; }); pebbles += (p.cover[4 * k + 3]! / 255) ** 2 / 272; }
    return { lat, lon, h: p.midM, soils, pebbles };
  };
  const all = Array.from({ length: 160 }, (_, i) => { const z = 1 - 2 * (i + .5) / 160; return look(Math.asin(z) * 180 / Math.PI, (i * 137.508) % 360 - 180); }).filter(x => x.h > 0), some = all.filter(x => x.pebbles > .01);
  console.log(`${name}: ${all.length} places on land, ${some.length} with over 1 % of pebbles; their mean share ${(some.reduce((a, x) => a + x.pebbles, 0) / some.length).toFixed(3)}`);
  const code = exact(groundMatterCode(wgsl)).replaceAll('0xffffffffu', '0xffff00u').replace('@group(0) @binding(23) var<uniform> near_ground', '@group(0) @binding(0) var<storage, read> near_ground'), given = words.map(x => x === 0xffffffff ? 0xffff00 : x), sent = Array.from({ length: 8 }, (_, i) => UM.map(um => list[i] ? reflectance(list[i]!, um) : .3));
  for (const x of [look(0, -170), ...some.slice(0, 8)]) {
    const N = 300, out = new Float32Array(4 * N), of = UM.map((_, c) => x.soils.reduce((a, v, i) => a + v * sent[i]![c]!, 0));
    new WgslExec(new WgslParser().parse(`struct Lie { slope: vec3f, spread: f32, sent: vec3f, high: f32, strewn: vec4f, soils: array<f32, 8>, grain: vec3f, sand: vec3f }
struct SoilHere { sent: vec3f, inertia: f32 }
struct BodyHere { under: vec3f, radius: f32, above: f32, pixel: f32, pad0: f32, pad1: f32, soils: array<SoilHere, 8> }
struct LandsHere { bodies: array<BodyHere, 1> }
@group(0) @binding(3) var<storage, read> lands: LandsHere;
var<private> ground: u32;
${code}
@group(0) @binding(2) var<storage, read_write> out: array<vec4f>;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) { ground = 0u; var s: array<f32, 8>; ${x.soils.map((v, k) => `s[${k}] = ${v.toFixed(5)};`).join(' ')}
  let g = vec2f(fract(f32(id.x) * 0.7548777), fract(f32(id.x) * 0.5698403)) * 40.0; out[id.x] = vec4f(ground_pattern(s, ${x.pebbles.toFixed(5)}, vec3f(g, 0.0), vec3f(0.0, 0.0, 1.0), 0.003, 5u).sent, 0.0); }`)).dispatchWorkgroups('main', [N, 1, 1], { 0: { 0: given, 2: out, 3: new Float32Array([0, 0, 1, R / 1e3, .002, .0005, 0, 0, ...sent.flatMap(v => [...v, 0])]) } });
    const near = [0, 1, 2].map(c => { let a = 0; for (let i = 0; i < N; i++) a += out[4 * i + c]! / N; return a; });
    console.log(`${name} ${x.lat.toFixed(0)}, ${x.lon.toFixed(0)}, ${x.h.toFixed(0)} m: pebbles ${(100 * x.pebbles).toFixed(1)} %, pages ${of.map(v => v.toFixed(3)).join(' ')}, near over pages ${near.map((v, c) => (v / of[c]!).toFixed(2)).join(' ')}; soils ${x.soils.map((v, i) => v > .02 ? `${list[i]} ${v.toFixed(2)}` : '').filter(Boolean).join(', ')}`);
  }
  // Ground that a maker painted green: does the grain keep its colour? As lie_on has it: the page's colour, and all of it `stained soil`.
  const out = new Float32Array(4 * 200);
  new WgslExec(new WgslParser().parse(`struct Lie { slope: vec3f, spread: f32, sent: vec3f, high: f32, strewn: vec4f, soils: array<f32, 8>, grain: vec3f, sand: vec3f }
struct SoilHere { sent: vec3f, inertia: f32 }
struct BodyHere { under: vec3f, radius: f32, above: f32, pixel: f32, pad0: f32, pad1: f32, soils: array<SoilHere, 8> }
struct LandsHere { bodies: array<BodyHere, 1> }
@group(0) @binding(3) var<storage, read> lands: LandsHere;
var<private> ground: u32;
${code}
@group(0) @binding(2) var<storage, read_write> out: array<vec4f>;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) { ground = 0u; var l: Lie; l.sent = vec3f(0.05, 0.12, 0.03); l.soils[3] = 1.0;
  let g = vec2f(fract(f32(id.x) * 0.7548777), fract(f32(id.x) * 0.5698403)) * 6.0 / ${R.toFixed(1)}; out[id.x] = vec4f(ground_near(l, vec3f(g, 0.0)).sent, 0.0); }`)).dispatchWorkgroups('main', [200, 1, 1], { 0: { 0: given, 2: out, 3: new Float32Array([0, 0, 1, R / 1e3, .002, .0005, 0, 0, ...sent.flatMap(v => [...v, 0])]) } });
  console.log(`${name}, painted 0.050 0.120 0.030: near by ${[0, 1, 2].map(c => { let a = 0; for (let i = 0; i < 200; i++) a += out[4 * i + c]! / 200; return a.toFixed(3); }).join(' ')}`);
  expect(out).toHaveLength(800);
}, 600000);
