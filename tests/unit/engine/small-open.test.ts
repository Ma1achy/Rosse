// Soft light in a hollow (matter/matter-light.wgsl, sky_in) against many rays: a round hollow whose mouth is a share of its wall as seen from inside, all its wall of one paleness.
import { describe, expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import wgsl from '../../../src/engine/matter/matter-light.wgsl?raw';

let state = 9; const random = () => (state = (state * 48271) % 2147483647) / 2147483647;
/** A matt point in a ball lights all of its wall evenly, so where a ray ends is a place at random on it: above the mouth's height it has left. */
const rays = (open: number, pale: number, n = 60000) => { let sum = 0; for (let i = 0; i < n; i++) { let kept = 1; for (let b = 0; b < 60; b++) { if (random() < open) { sum += kept; break; } kept *= pale; } } return sum / n; };
describe('soft light in a crack', () => {
  it('is what many rays find: less in a dark one, more in a pale one', () => {
    const at = [.05, .2, .5, .8, 1].flatMap(o => [.05, .3, .8].map(p => [o, p] as const)), out = new Float32Array(at.length);
    new WgslExec(new WgslParser().parse(`${wgsl.match(/fn sky_in\(.*\n/)![0]}
@group(0) @binding(0) var<storage, read> at: array<vec2f>;
@group(0) @binding(1) var<storage, read_write> out: array<f32>;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) { out[id.x] = sky_in(at[id.x].x, at[id.x].y); }`)).dispatchWorkgroups('main', [at.length, 1, 1], { 0: { 0: new Float32Array(at.flat()), 1: out } });
    at.forEach(([o, p], i) => { expect(Math.abs(out[i]! - rays(o, p)), `${o} open, ${p} pale`).toBeLessThan(.012); });
  });
});
