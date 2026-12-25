// Light of a lamp that walls send on (src/engine/light/lamp-lands.wgsl and `item_back` in surface/item-light.wgsl) against many rays: a room with a table and a cupboard, and a dark room beside it, joined by a
// door. The shaders' own text runs in the wgsl_reflect interpreter; the lamp's picture is the room itself, looked at through its texels. No graphics chip has run it.
import { describe, expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import struct from '../../../src/engine/light/view-struct.wgsl?raw';
import lampView from '../../../src/engine/light/lamp-view.wgsl?raw';
import landsWgsl from '../../../src/engine/light/lamp-lands.wgsl?raw';
import itemWgsl from '../../../src/engine/surface/item-light.wgsl?raw';
import { LAMP_BACKS, LAMP_BACK_BYTES, lampWords, lookAxes, type LampView } from '../../../src/engine/light/lamp-view';

type V = readonly [number, number, number];
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], add = (a: V, b: V, t = 1): V => [a[0] + b[0] * t, a[1] + b[1] * t, a[2] + b[2] * t];
/** Floor, roof, four walls, the wall between with its door, a table's top, a cupboard. m, z up. */
const BOXES: readonly (readonly [V, V])[] = [[[-.2, -.2, -.2], [9.2, 4.2, 0]], [[-.2, -.2, 2.6], [9.2, 4.2, 2.8]], [[-.2, -.2, 0], [0, 4.2, 2.6]], [[9, -.2, 0], [9.2, 4.2, 2.6]], [[0, -.2, 0], [9, 0, 2.6]], [[0, 4, 0], [9, 4.2, 2.6]],
  [[5, 0, 0], [5.15, .5, 2.6]], [[5, 1.4, 0], [5.15, 4, 2.6]], [[5, .5, 2], [5.15, 1.4, 2.6]], [[1.2, 1.4, .7], [2.8, 2.4, .75]], [[3.8, 2.8, 0], [4.6, 3.8, 1.8]]];
const LAMP: V = [2.3, 2, 2.2], GIVES = .45;
function hit(o: V, d: V): { t: number; n: V } {
  let t = 1e9, n: V = [0, 0, 1];
  for (const [lo, hi] of BOXES) { let a = -1e9, b = 1e9, k = 0; for (let i = 0; i < 3; i++) { const q = 1 / (d[i]! || 1e-12), u = (lo[i]! - o[i]!) * q, v = (hi[i]! - o[i]!) * q; if (Math.min(u, v) > a) { a = Math.min(u, v); k = i; } b = Math.min(b, Math.max(u, v)); } if (a > 1e-5 && a < b && a < t) { t = a; n = [0, 1, 2].map(i => i === k ? -Math.sign(d[i]!) : 0) as unknown as V; } }
  return { t, n };
}
let state = 11; const random = () => (state = (state * 48271) % 2147483647) / 2147483647;
/** A way over a face, more of them near its normal. */
function way(n: V): V { const u = random(), a = 2 * Math.PI * random(), r = Math.sqrt(u), { x, y } = lookAxes(n); return add(add([n[0] * Math.sqrt(1 - u), n[1] * Math.sqrt(1 - u), n[2] * Math.sqrt(1 - u)], x, r * Math.cos(a)), y, r * Math.sin(a)); }
function straight(p: V, n: V): number { const to = add(LAMP, p, -1), far = Math.hypot(...to), d: V = [to[0] / far, to[1] / far, to[2] / far], c = dot(n, d); return c > 0 && hit(add(p, n, 1e-4), d).t > far - 1e-3 ? c / far ** 2 : 0; }
/** What walls send on to a face, for a lamp of 1 W sr-1. */
function truth(p: V, n: V, rays: number): number { let sum = 0; for (let i = 0; i < rays; i++) { let o = p, m = n, w = 1; for (let k = 0; k < 6; k++) { const d = way(m), h = hit(o, d); o = add(add(o, d, h.t), h.n, 1e-4); m = h.n; w *= GIVES; sum += w * straight(o, m); } } return sum / rays; }

const cut = (text: string, name: string) => { const i = text.indexOf(`fn ${name}(`); return text.slice(i, text.indexOf('\n}\n', i) + 3); };
const places = lampView.slice(0, lampView.indexOf('// Share of lamp i seen from p')), read = (text: string) => text.replaceAll(/textureLoad\(sun_depth, vec2i\((clamp\(s\.uv, s\.lo, s\.hi\)) \* SUN_TEXELS\), s\.layer, 0\)/g, 'at_room($1)');
const common = `${struct}
const SUN_TEXELS = 1024.0;
var<private> sun_view: SunView;
fn lamp_aims(i: u32, way: vec3f) -> f32 { return 1.0; }
fn lo_of(i: u32) -> vec3f { switch i { ${BOXES.map(([a], i) => `case ${i}u: { return vec3f(${a.map(x => x.toFixed(3)).join(', ')}); }`).join(' ')} default: { return vec3f(0.0); } } }
fn hi_of(i: u32) -> vec3f { switch i { ${BOXES.map(([, b], i) => `case ${i}u: { return vec3f(${b.map(x => x.toFixed(3)).join(', ')}); }`).join(' ')} default: { return vec3f(0.0); } } }
fn at_room(uv: vec2f) -> f32 {
  let v = sun_view.lamps[0]; var l = vec3f(0.0);
  if (v.tan_half > 0.0) { l = vec3f((uv * 2.0 - 1.0) * v.tan_half, 1.0); }
  else { let q = uv * 1024.0 / 341.0; let c = floor(q); let t = fract(q) * 2.0 - 1.0; let f = u32(c.x + 3.0 * c.y); let s = select(1.0, -1.0, (f & 1u) == 1u); if (f < 2u) { l = vec3f(s, t.x, t.y); } else if (f < 4u) { l = vec3f(t.y, s, t.x); } else { l = vec3f(t.x, t.y, s); } }
  let w = v.x * l.x + v.y * l.y + v.z * l.z + vec3f(1e-7, 1e-7, 1e-7);
  var best = 1e9;
  for (var i = 0u; i < ${BOXES.length}u; i++) { let a = (lo_of(i) - v.at) / w; let b = (hi_of(i) - v.at) / w; let n = min(a, b); let m = max(a, b); let near_ = max(n.x, max(n.y, n.z)); if (near_ > v.near && near_ < min(m.x, min(m.y, m.z))) { best = min(best, near_); } }
  return select(0.0, v.near / best, best < 1e8);
}
${read(places)}
@group(0) @binding(1) var<storage, read> words: array<vec4f>;
fn begin() { sun_view.lamps[0] = LampView(words[0].xyz, words[0].w, words[1].xyz, words[1].w, words[2].xyz, words[2].w, words[3].xyz, words[3].w); sun_view.most = vec4f(0.0, 0.0, 0.0, 1.0); }`;
const lamp = (tan: number, z: V = [0, 0, 1]): LampView => ({ key: 'a', at: LAMP, ...lookAxes(z), tan, near: .05 });
function lands(v: LampView): Float32Array {
  const out = new Float32Array(LAMP_BACK_BYTES / 4), text = read(landsWgsl.slice(landsWgsl.indexOf('// Even ways over a ball'))); expect(text).not.toContain('sun_depth');
  new WgslExec(new WgslParser().parse(`${common}\n@group(0) @binding(0) var<storage, read_write> lands_at: array<LampBack>;\n${text.replace('  let i = id.x / LAMP_BACKS;', '  begin();\n  let i = id.x / LAMP_BACKS;')}`)).dispatchWorkgroups('lamp_lands', [4, 1, 1], { 0: { 0: out, 1: lampWords([v]) } });
  return out;
}
function back(v: LampView, at: Float32Array, faces: readonly (readonly [V, V])[]): number[] {
  const out = new Float32Array(faces.length), text = read(cut(itemWgsl, 'item_back')); expect(text).not.toContain('sun_depth');
  new WgslExec(new WgslParser().parse(`${common}
struct Air { lamps: array<vec4f, 8> }
var<private> air: Air;
var<private> corner_sky: f32 = 0.0;
const ITEM_GIVES = ${GIVES};
@group(0) @binding(0) var<storage, read> given: array<vec4f>;
@group(0) @binding(2) var<storage, read> faces: array<vec4f>;
@group(0) @binding(3) var<storage, read_write> out: array<f32>;
${text}
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) {
  begin(); air.lamps[1] = vec4f(1.0);
  for (var k = 0u; k < LAMP_BACKS; k++) { sun_view.backs[k] = LampBack(given[2u * k].xyz, given[2u * k].w, given[2u * k + 1u].xyz, given[2u * k + 1u].w); }
  out[id.x] = item_back(faces[2u * id.x].xyz, faces[2u * id.x + 1u].xyz).x;
}`)).dispatchWorkgroups('main', [faces.length, 1, 1], { 0: { 0: at, 1: lampWords([v]), 2: new Float32Array(faces.flatMap(([p, n]) => [...p, 0, ...n, 0])), 3: out } });
  return [...out];
}
const some = (n: number, make: () => readonly [V, V]) => Array.from({ length: n }, make), mean = (a: readonly number[]) => a.reduce((s, x) => s + x, 0) / a.length;

describe('light of a lamp that walls send on', () => {
  const ball = lamp(0), at = lands(ball);
  it('begins where the lamp shines: on the walls of its room, turned to it, and gives on all that it sends', () => {
    let all = 0;
    for (let k = 0; k < LAMP_BACKS; k++) {
      const [x, y, z, , a, b, c, gives] = at.subarray(8 * k, 8 * k + 8) as unknown as number[]; if (!gives) continue; all += gives!;
      const p: V = [x!, y!, z!], n: V = [a!, b!, c!], to = add(p, LAMP, -1), far = Math.hypot(...to), h = hit(LAMP, [to[0] / far, to[1] / far, to[2] / far]); expect(Math.abs(h.t - far)).toBeLessThan(.03 * far); expect(dot(n, to)).toBeLessThan(0);
    }
    expect(all).toBeCloseTo(4, 1);   // 4 pi over pi
  });
  it('lights what the lamp itself does not reach, near to many rays, and the room beside it hardly', () => {
    state = 11; const u = random, faces = {
      roof: some(16, () => [[.1 + 4.8 * u(), .1 + 3.8 * u(), 2.599], [0, 0, -1]]), wall: some(16, () => [[.1 + 4.8 * u(), .001, .1 + 2.4 * u()], [0, 1, 0]]), 'under the table': some(16, () => [[1.3 + 1.4 * u(), 1.5 + .8 * u(), .001], [0, 0, 1]]),
      'floor next door': some(16, () => [[5.3 + 3.6 * u(), .1 + 3.8 * u(), .001], [0, 0, 1]]), 'far wall next door': some(16, () => [[8.999, .1 + 3.8 * u(), .1 + 2.4 * u()], [-1, 0, 0]]) } as const;
    const rows: string[] = [], got: Record<string, [is: number, is_: number, off: number]> = {};
    for (const [name, list] of Object.entries(faces)) { const now = back(ball, at, list), want = list.map(([p, n]) => truth(p, n, 1500)); got[name] = [mean(now), mean(want), mean(now.map((x, i) => Math.abs(x - want[i]!)))]; rows.push(`${name}: ${mean(now).toFixed(4)}, true ${mean(want).toFixed(4)}, off by ${got[name]![2].toFixed(4)}`); }
    console.log(rows.join('\n'));
    // Before it was none at all: the error was the whole of the truth.
    for (const name of ['roof', 'wall', 'under the table']) expect(got[name]![2], rows.join('\n')).toBeLessThan(.65 * got[name]![1]);
    for (const name of ['floor next door', 'far wall next door']) expect(got[name]![0], rows.join('\n')).toBeLessThan(.15 * got.wall![1]);
  }, 300000);
  it('of a lamp that points somewhere begins in its light alone', () => {
    const down = lands(lamp(.6, [0, 0, -1])); let n = 0;
    for (let k = 0; k < LAMP_BACKS; k++) if (down[8 * k + 7]) { n++; expect(down[8 * k + 2]!).toBeLessThan(.8); expect(Math.hypot(down[8 * k]! - LAMP[0], down[8 * k + 1]! - LAMP[1])).toBeLessThan(.6 * 2.25); }
    expect(n).toBeGreaterThan(.8 * LAMP_BACKS);
  });
});
