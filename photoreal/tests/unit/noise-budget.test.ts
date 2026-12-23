import { expect, it, vi } from 'vitest';
import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import budget from '../../src/shaders/photometric/noise-budget.wgsl?raw';
import spatial from '../../src/shaders/photometric/dust-volume-spatial.wgsl?raw';
import splatTypes from '../../src/shaders/photometric/splat-types.wgsl?raw';
import { DustVolume } from '../../src/photometric/dust-volume';
import { evaluateDetectorElectronsAndSnr, PHYSICAL_CAMERA_PRESETS } from '../../src/photometric/camera-optics';
import { filmParameters, grainExposureVariance } from '../../src/photometric/film/parameters';

const struct = /struct CameraOpticsUniform \{[\s\S]*?\n\}/.exec(splatTypes)![0];
const functions = budget.replace(/^\/\/ #import.*$/gm, '');

/** Camera uniform with the words detector.wgsl expose() reads. */
function camera(o: { k: number; units: number; sky: number; dark: number; read: number; gain: number; well: number; pitch: number; reads: number; program?: number; ideal?: boolean; look?: number }) {
  const u = new Float32Array(60);
  u.set([o.k, o.k, o.k], 16); u.set([o.sky, o.sky, o.sky], 20);
  u.set([o.pitch, o.units, o.gain, o.reads], 24);
  u.set([8, 100, 0, o.program ?? 0], 40);
  u.fill(o.gain, 44, 47); u.fill(o.read, 48, 51); u.fill(o.well, 52, 55); u.fill(o.dark, 56, 59);
  u[4] = Number(o.ideal ?? false);
  u[3] = o.look ?? 0;
  return u;
}
function power(flux: number, u: Float32Array, seconds = 1, stop = 1, reads = 1) {
  const out = new Float32Array(4);
  new WgslExec(new WgslParser().parse(`${struct}\n${functions}
    @group(0) @binding(0) var<uniform> cam: CameraOpticsUniform;
    @group(0) @binding(1) var<storage,read_write> result: array<vec4f>;
    @compute @workgroup_size(1) fn main() {
      result[0] = vec4f(detector_power(vec3f(${flux.toExponential()}), cam, ${seconds.toExponential()}, ${stop.toExponential()}, ${reads.toExponential()}), 0.0);
    }`)).dispatchWorkgroups('main', 1, { 0: [u, out] });
  return out[1]!;
}

it('gives the noise of the stacked detector, per render pixel', () => {
  const cam = { ...PHYSICAL_CAMERA_PRESETS.hst_acs, stackCount: 4 };
  const e = evaluateDetectorElectronsAndSnr(cam, 2, 1, 1);
  // The estimate counts the whole stack; the uniform holds one exposure.
  const k = e.signalElectrons / 2 / 4, sky = (e.skyElectronsPerPx + e.darkElectronsPerPx) / 4;
  const u = camera({ k, units: 1, sky, dark: e.darkElectronsPerPx / 4, read: cam.readNoiseElectrons, gain: cam.gainEPerAdu, well: cam.fullWellElectrons, pitch: 1, reads: 4 });
  // The stack's variance over (k N)², in flux².
  expect(power(2, u) * (k * 4) ** 2 / e.noiseSigmaElectrons ** 2).toBeCloseTo(1, 3);
});

it('keeps noise power per solid angle whatever the pixel grid', () => {
  const at = (pitch: number) => power(3 / pitch ** 2, camera({ k: 50, units: pitch ** 2, sky: 9, dark: 1, read: 3, gain: 2, well: 1e5, pitch, reads: 2 }));
  // The same sky on a grid p times finer: flux per pixel 1/p², its noise power 1/p⁴ x p².
  expect(at(4) * 4 ** 2 / at(1)).toBeCloseTo(1, 3);
  expect(at(.125) * .125 ** 2 / at(1)).toBeCloseTo(1, 3);
});

it('follows the metered shutter, stop and reads', () => {
  const o = { k: 10, units: 1, sky: 0, dark: 0, read: 0, gain: 0, well: 0, pitch: 1, reads: 1 };
  const base = power(1, camera(o));
  const u = camera({ ...o, program: 3 });
  expect(power(1, u, 100, 8, 1) / base).toBeCloseTo(1, 4);
  expect(power(1, u, 400, 8, 1) / base).toBeCloseTo(1 / 4, 4);
  expect(power(1, u, 100, 16, 1) / base).toBeCloseTo(4, 4);
  expect(power(1, u, 100, 8, 5) / base).toBeCloseTo(1 / 5, 4);
});

it('does not count noise that the Ideal display damps', () => {
  const o = { k: 10, units: 1, sky: 0, dark: 0, read: 0, gain: 0, well: 0, pitch: 1, reads: 1, ideal: true, program: 2 };
  expect(power(1, camera({ ...o, look: 2 }), 100, 8)).toBeLessThan(.01 * power(1, camera({ ...o, look: 1 }), 100, 8));
  expect(power(1e5, camera({ ...o, look: 2 }), 100, 8) / power(1e5, camera({ ...o, look: 1 }), 100, 8)).toBeCloseTo(1, 2);
});

it('measures the texel error of noise but not of a smooth image', () => {
  const n = 64, image = new Float32Array(4 * n * n), out = new Float32Array(4 * n * n);
  const code = /fn texel_error[\s\S]*?\n\}/.exec(spatial)![0].replace(/textureLoad\(in_t, (.*), 0\)/, 'image[at($1)]');
  const run = () => {
    new WgslExec(new WgslParser().parse(`
      @group(0) @binding(0) var<storage,read_write> image: array<vec4f>;
      @group(0) @binding(1) var<storage,read_write> result: array<vec4f>;
      fn at(p: vec2<i32>) -> u32 { return u32(p.y * ${n} + p.x); }
      ${code}
      @compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3u) {
        result[id.y * ${n}u + id.x] = vec4f(texel_error(vec2<i32>(id.xy), vec2<i32>(${n})), 0.0);
      }`)).dispatchWorkgroups('main', [n, n, 1], { 0: [image, out] });
    let sum = 0;
    for (let y = 1; y < n - 1; y++) for (let x = 1; x < n - 1; x++) sum += out[4 * (y * n + x)]!;
    return sum / (n - 2) ** 2;
  };
  for (let i = 0; i < n * n; i++) image[4 * i + 1] = 5 + .3 * (i % n) + .2 * Math.floor(i / n);
  expect(run()).toBeLessThan(1e-9);
  let s = 7;
  const u = () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 2 ** 32;
  for (let i = 0; i < n * n; i++) image[4 * i + 1]! += .5 * Math.sqrt(-2 * Math.log(u() + 1e-12)) * Math.cos(2 * Math.PI * u());
  expect(run() / .25).toBeGreaterThan(.93);
  expect(run() / .25).toBeLessThan(1.07);
});

it('leans on grain by film speed and averaged negatives', () => {
  const film = (id: 'trix' | 'ektar') => filmParameters({ id, cdPerUnit: 1, skyCd: 0, seconds: 1 / 60, fNumber: 1.8, automatic: true, tracking: true, crop: 1, frame: 0 }, 1512, 944);
  const fast = grainExposureVariance(film('trix'), 1), slow = grainExposureVariance(film('ektar'), 1);
  // 24 µm pixels: about 11% for Tri-X. Ektar 100 has 4.7%, of which 3.1% counts at blotch scale.
  expect(Math.sqrt(fast[1])).toBeGreaterThan(.08);
  expect(Math.sqrt(fast[1])).toBeLessThan(.15);
  expect(Math.sqrt(slow[1])).toBeGreaterThan(.02);
  expect(Math.sqrt(slow[1])).toBeLessThan(.04);
  expect(grainExposureVariance(film('trix'), 16)[1] * 16 / fast[1]).toBeCloseTo(1, 6);
});

// WebGPU's flags, which Node lacks.
vi.stubGlobal('GPUBufferUsage', { UNIFORM: 64, COPY_DST: 8 });

/** The GPU work of a still view, by phase. */
function trace(share: number) {
  const dust = new DustVolume(), log: string[] = [], writes: [unknown, number, number[]][] = [];
  const tex = (name: string) => ({ createView: () => name }), plane = (name: string) => [0, 1, 2].map(i => tex(name + i));
  const named = (name: string) => ({ name });
  const pipe = (name: string) => ({ name, getBindGroupLayout() {} });
  const enc = {
    beginComputePass: () => ({ setPipeline() {}, dispatchWorkgroups() {}, dispatchWorkgroupsIndirect() {}, end() {},
      setBindGroup(index: number, bg: Record<number, { buffer?: { name: string } } | string>) {
        if (index) return;
        const at = (i: number) => typeof bg[i] === 'string' ? bg[i] : (bg[i] as { buffer?: { name: string } })?.buffer?.name;
        if (bg[12]) log.push('march'); else if (bg[9]) log.push('tent ' + at(6)); else log.push('prep ' + at(2));
      } }),
    clearBuffer: (b: { name: string }) => log.push('clear ' + b.name),
    copyTextureToTexture(a: { texture: ReturnType<typeof tex> }, b: typeof a) { if (a.texture.createView().endsWith('0')) log.push(a.texture.createView() + '>' + b.texture.createView()); },
  };
  Object.assign(dust, {
    device: { createBindGroup: ({ entries }: GPUBindGroupDescriptor) => Object.fromEntries(Array.from(entries, e => [e.binding, e.resource])),
      createBuffer: () => named('uniform'), queue: { writeBuffer: (b: unknown, at: number, v: Float32Array) => writes.push([b, at, Array.from(v)]) } },
    spatialPipe: pipe('tent'), vt: { bindGroup() {} }, half: plane('half'), mean: plane('mean'), starMap: tex('star'), froxelTex: tex('froxel'), depth: tex('depth'),
    accBufs: Array.from({ length: 16 }, (_, i) => named('acc' + i)), bandCount: 1, bandHeight: 4, halfW: 16, halfH: 4, ksStripeRows: 4, bandBgs: [{}], kernelSplit: true,
    ksPipes: { prepScan: pipe('prep') }, ksWorkBuf: named('work'), ksIndirectBuf: named('indirect'), ksBandLayout: {},
    settledBuf: named('settled'), unsettledBuf: named('all'), budgetBuf: named('budget'), noBudgetBuf: named('none'),
  });
  const b = named('b') as unknown as GPUBuffer;
  dust.bind(b, b, b, b, b, {} as GPUTextureView, {} as GPUSampler, b, b);
  dust.setNoiseBudget(share);
  const v = dust as unknown as { lastFrame: number; budgeting: boolean; froxelDirty: boolean; encodeUnits(e: typeof enc, g: [number, number][]): void };
  v.budgeting = share > 0;
  v.froxelDirty = false;
  const phase = (j: number) => { v.lastFrame = j; v.encodeUnits(enc, [[j, 0]]); return log.splice(0).filter(x => x !== 'march'); };
  return { phases: [phase(0), phase(1), phase(2)], writes };
}

it('marches and filters as before without a budget', () => {
  const { phases, writes } = trace(0);
  expect(phases).toEqual([['prep all', 'tent none'], ['prep all', 'tent none'], ['prep all', 'half0>mean0', 'tent none']]);
  expect(writes.some(([, at]) => at === 16)).toBe(false);
});

it('leaves settled tiles alone after the first frame of a budgeted view', () => {
  const { phases, writes } = trace(.1);
  expect(phases).toEqual([
    ['clear settled', 'prep all', 'tent budget'],
    // The meter has read this view by now: the first frame is judged again before tiles stop.
    ['clear settled', 'tent budget', 'prep settled', 'tent budget'],
    // The third frame writes the other set of planes: settled tiles must already hold the mean there.
    ['mean0>half0', 'prep settled', 'half0>mean0', 'tent budget'],
  ]);
  // One field filter for all sixteen frames: tiles that stop early are as bright as those that go on.
  expect(writes.filter(([, at]) => at === 16).map(([, , v]) => v[0])).toEqual(Array(15).fill(Math.fround(.12)));
});
