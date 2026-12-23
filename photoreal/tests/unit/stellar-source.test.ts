import { expect, it } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import { findScenario } from '../../src/photometric/presets';
import { STELLAR_PATTERN_FLOATS, stellarPattern } from '../../src/photometric/stellar-volume';
import { buildGalaxyStructureContext } from '../../src/photometric/subsystems/galaxy-field';
import common from '../../src/shaders/photometric/dust-volume-common.wgsl?raw';
import field from '../../src/shaders/photometric/stellar-field.wgsl?raw';
import source from '../../src/shaders/photometric/stellar-source.wgsl?raw';

it('rebuilds only the integrals of a system whose local model changed', () => {
  const code = [
    common.slice(0, common.indexOf('fn dv_index')),
    source.slice(source.indexOf('@group(0) @binding(0)'), source.indexOf('@group(0) @binding(1)')),
    source.slice(source.indexOf('struct ModelKey'), source.indexOf('var<workgroup> volumes')),
  ].join('\n');
  const shader = new WgslParser().parse(code);
  const stride = 28 + STELLAR_PATTERN_FLOATS;
  const model = new Float32Array(4 * stride);
  const keys = new Uint32Array(4 * 34);
  const check = () => {
    new WgslExec(shader).dispatchWorkgroups('check_model', 4, {
      0: { 0: model, 7: keys },
    });
    return [0, 1, 2, 3].map(i => keys[34 * i + 1]);
  };
  expect(check()).toEqual([1, 1, 1, 1]);
  expect(check()).toEqual([0, 0, 0, 0]);
  model[2 * stride + 27] = 8;
  model[4 * stride - 2] = 1;
  expect(check()).toEqual([0, 0, 1, 1]);
  model[12] = 3; // Rigid translation leaves the local integral invariant.
  expect(check()).toEqual([0, 0, 0, 0]);
  keys.fill(0); // Host invalidation on star map regeneration.
  expect(check()).toEqual([1, 1, 1, 1]);
});

// The light groups must hold the light the march paints: each population has
// unit luminosity, so its integrals over the sixteen regions sum to the share
// inside the galaxy box.
it('gives the light groups all of the bulge and the bar', () => {
  const at = (name: string) => source.indexOf(name);
  const code = new WgslParser().parse(`
    ${common.slice(0, common.indexOf('fn dv_index'))}
    var<private> stellar_sys: u32;
    @group(0) @binding(0) var<uniform> clips: array<DustClip,4>;
    @group(0) @binding(1) var<storage, read_write> data: array<vec4f>;
    ${field.match(/fn sheet\([\s\S]*?\n}/)![0]}
    ${field.slice(field.indexOf('fn bulge_scale()'), field.indexOf('fn halo_density('))}
    const SS_COLS: u32 = 256u;
    const SS_ZS: u32 = 64u;
    fn ss_half() -> f32 { return clips[stellar_sys].cfg.w; }
    ${source.slice(at('const SB_RADII'), at('// Whether a column'))}
    @compute @workgroup_size(1) fn main(@builtin(global_invocation_id) g: vec3u) {
      let k = g.x / 256u;
      let bar = k >= SB_RADII;
      let n = select(bulge_node(g.x % 256u, k), bar_node(g.x % 256u, k - SB_RADII), bar);
      let l = select(bulge_density(n.xyz, 0., 1e-4), bar_density(n.xyz, 2. * ss_half() / f32(SS_ZS)), bar);
      data[g.x] = vec4f(n.xyz, l * n.w);
    }`);
  const stride = 28 + STELLAR_PATTERN_FLOATS, shells = 96, zs = 64;
  // Point samples of the grid kept 4 and 17 % of the first two bulges; the
  // last is all peanut.
  for (const id of ['real_m33', 'barred', 'milky_way']) {
    const clips = new Float32Array(4 * stride), half = id === 'real_m33' ? 16 : 8;
    clips.set([6, 1, 1, half], 24);
    clips.set(stellarPattern(buildGalaxyStructureContext(findScenario(id).params)), 28);
    const data = new Float32Array(4 * 256 * (shells + zs));
    new WgslExec(code).dispatchWorkgroups('main', 256 * (shells + zs), { 0: { 0: clips, 1: data } });
    const sum = (a: number, b: number) => {
      let s = 0;
      for (let i = 256 * a; i < 256 * b; i++) if (Math.max(Math.abs(data[4 * i]!), Math.abs(data[4 * i + 1]!), Math.abs(data[4 * i + 2]!)) < half) s += data[4 * i + 3]!;
      return s;
    };
    expect(sum(0, shells), `${id} bulge`).toBeGreaterThan(.96);
    expect(sum(0, shells), `${id} bulge`).toBeLessThan(1.03);
    expect(sum(shells, shells + zs), `${id} bar`).toBeCloseTo(1, 1);
  }
});
