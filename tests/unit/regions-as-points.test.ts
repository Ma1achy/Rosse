import { expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import glow from '../../src/shaders/photometric/volume/sample/glow.wgsl?raw';
import cull from '../../src/shaders/photometric/tile-cull-count.wgsl?raw';
import { universeFrame } from '../../src/core/frames';
import { findScenario } from '../../src/photometric/presets';
import { generateProceduralSplats } from '../../src/photometric/procedural';
import { RADIATIVE_SPLAT_3D_FLOATS as STRIDE, Word } from '../../src/photometric/types';
import { hiiScene } from '../../src/photometric/volume/hii-gpu';
import { vtVoxel } from '../../src/photometric/volume/lattice';
import { VtFrameRows } from '../../src/photometric/volume/layout';
import { placedFrame } from '../../src/photometric/volume/origin';
import { regionSums, sumRecord, type VtPrimSource } from '../../src/photometric/volume/prims';
import { FAMILY_REGION, pointShare, regionRecords, regionWeights } from '../../src/photometric/volume/regions-as-points';

const fn = (src: string, name: string) => { const i = src.indexOf(`fn ${name}(`); return src.slice(i, src.indexOf('\n}', i) + 2); };
const sizes = (p: VtPrimSource) => [p.rows![1]![2]!, ...p.rows![2]!];
/** What the march keeps, as vt_in_march; px: pixels a unit of length covers there. */
const kept = (p: VtPrimSource, px: number) => sizes(p).reduce((s, r) => s + (1 - pointShare(r * px)) / 4, 0);
const milkyWay = (more = {}) => generateProceduralSplats({ ...findScenario('milky_way')!.params, ...more }).structureCtx;

it('takes over from the march between half a pixel and one, in the shader as here', () => {
  const radii = [.4, 1, 1.2, 1.5, 1.9, 2.2, 2.5, 4], fp = 2 / 3;   // three pixels a unit
  const code = `const VT_FRAME_STEPS = 0u;\nvar<private> vt_tables: array<vec4f, 1> = array<vec4f, 1>(vec4f(0.0, 0.0, 1.0, 0.0));
@group(0) @binding(0) var<storage, read_write> out: array<f32>;\n${fn(glow, 'vt_in_march')}
@compute @workgroup_size(1) fn main() {\n${radii.map((r, i) => `out[${i}] = vt_in_march(vec4f(${(r / 3).toFixed(6)}), ${fp.toFixed(6)});`).join('\n')}\n}`;
  const out = new Float32Array(radii.length);
  new WgslExec(new WgslParser().parse(code)).dispatchWorkgroups('main', 1, { 0: [out] });
  radii.forEach((r, i) => expect(out[i]).toBeCloseTo(1 - pointShare(r), 4));
  expect(pointShare(1)).toBe(1); expect(pointShare(2.3)).toBe(0);
  expect(VtFrameRows.float('steps', 'points')).toBe(4 * VtFrameRows.at.steps + 2);
});

it('gives a point its galaxy\'s colours in the filter layer asked for', () => {
  const galaxy = 2, table = 3, share = [.5, .25, .125, 2], amp = 1.75, tables = 1;   // the test's band tables are one row long
  const lut = new Float32Array(4 * (16 * tables + 1 + 64)), row = 4 * (16 * tables + 1 + 16 * galaxy + 4 * table);
  const colour = Array.from({ length: 16 }, (_, i) => i + 1); lut.set(colour, row);
  const code = `const BAND_LUT_TOTAL_VEC4S = ${tables}u;\n@group(0) @binding(0) var<storage, read_write> out: array<f32>;\n@group(0) @binding(1) var<storage, read> band_lut: array<vec4f>;
fn softplus_f32(x: f32) -> f32 { return x; }\n${fn(cull, 'region_flux')}
@compute @workgroup_size(1) fn main() { let f = region_flux(${galaxy}u, ${table}u, ${amp}, vec4f(${share.join()})); out[0] = f.x; out[1] = f.y; out[2] = f.z; }`;
  const out = new Float32Array(3);
  new WgslExec(new WgslParser().parse(code)).dispatchWorkgroups('main', 1, { 0: [out, lut] });
  for (let c = 0; c < 3; c++) expect(out[c]).toBeCloseTo(amp * (share[0]! * colour[c]! + colour[4 + c]! + share[1]! * colour[8 + c]! + share[2]! * colour[4 * c + 3]! + share[3]! * colour[12 + c]!), 4);
});

it.each(['showcase', 'today'] as const)('loses and doubles no light of the Milky Way\'s regions as %s makes them, whichever node the march reads', regionMaker => {
  const scene = hiiScene([{ ctx: milkyWay({ regionMaker }), kept: 1 }], 0), lights = scene.lights.map(l => l.light), all = lights.reduce((s, r) => s + r.light[1], 0);
  expect(lights).toHaveLength(scene.prims[0]!.length);
  let most = 0, seen = 0, together = 0;
  for (let level = 0; level < 14; level++) for (const wider of [1, 1.4, 1.9]) {
    // A node is read where two pixels cover half its voxel to a whole one.
    const px = 4 / (vtVoxel(level) * wider), { sums, kept: whole } = regionSums(lights, level, false);
    const points = lights.reduce((s, r) => s + r.light[1] * pointShare(r.radius * px), 0);
    const march = sums.reduce((s, p) => s + p.params![3]! * kept(p, px), 0) + [...whole].reduce((s, r) => s + r.light[1] * kept(sumRecord([r], 0), px), 0);
    together = Math.max(together, lights.length - sums.length - whole.size);
    most = Math.max(most, Math.abs((points + march) / all - 1));
    if (points > .05 * all && points < .95 * all) seen++;
  }
  console.log('most light lost or doubled', most, 'views in between', seen, 'regions', lights.length, 'most merged', together);
  expect(seen).toBeGreaterThan(3);
  expect(most).toBeLessThan(.01);
}, 120000);

it('puts a point where its region is, with its light, in a galaxy that is turned and scaled', () => {
  const scene = hiiScene([{ ctx: milkyWay(), kept: 1 }], 0), frame = { ...universeFrame('scene'), unitPc: 1000 };
  const place = { centre: [3, -2, 1] as [number, number, number], scale: .5, rotation: [0, -1, 0, 1, 0, 0, 0, 0, 1] };
  const { records, places, count } = regionRecords({ of: scene, frame, frames: [placedFrame(frame, place as never, 'a')] }), words = new Uint32Array(records.buffer);
  expect(count).toBe(scene.lights.length);
  scene.lights.slice(0, 20).forEach(({ light: r }, i) => {
    const o = i * STRIDE, p = [0, 1, 2].map(k => records[o + Word.pos + k]! + records[o + Word.quat + k]! - place.centre[k]!);
    expect(Math.hypot(...p)).toBeCloseTo(.5 * Math.hypot(...r.at), 9);
    expect(p[2]).toBeCloseTo(.5 * r.at[2], 9);
    expect(places[4 * i + 3]).toBeCloseTo(.5 * r.radius, 12);
    expect(Math.log1p(Math.exp(records[o + Word.log_amp]!)) / r.light[1]).toBeCloseTo(1, 4);
    expect(words[o + Word.meta]! >>> 23 & 7).toBe(FAMILY_REGION);
  });
  const w = new Float32Array(count + 2), eye: [number, number, number] = [3, -2, 1e4];
  regionWeights(places, count, eye, 1000, w, 2);
  expect(Math.min(...w.subarray(2))).toBe(1);
}, 120000);
