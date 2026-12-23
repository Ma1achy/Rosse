// 16-bit working floats: one shader source, 32 bits unless the device has
// shader-f16, and nothing that can leave the range of a half.
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { WgslExec, WgslParser, WgslReflect } from 'wgsl_reflect/wgsl_reflect.module.js';
import field from '../../src/shaders/photometric/dust-field.wgsl?raw';
import sampler from '../../src/shaders/photometric/volume/vt-sample.wgsl?raw';
import march from '../../src/shaders/photometric/dust-volume-march.wgsl?raw';
import stars from '../../src/shaders/photometric/stellar-field.wgsl?raw';
import { devicePlan } from '../../src/photometric/gpu/context';
import { halfPrecision, wantsHalf } from '../../src/photometric/half-precision';
import { lightLayers } from '../../src/photometric/light-layers';
import { defaultDustFieldParams, dustFieldUniform } from '../../src/photometric/physics/dust/field';
import { f16Round, LUT_N, LUT_NA } from '../../src/photometric/physics/dust/gamer';

const HALF_MAX = 65504;
const device = (...f: string[]) => ({ features: new Set(f) as unknown as GPUSupportedFeatures });
const fn = (code: string, name: string) => code.match(new RegExp(`fn ${name}\\([\\s\\S]*?\\n?\\}\\n`))![0];
const aliases = field.match(/alias Half[\s\S]*?(?=\/\/ #half-precision end)/)![0];
function run(functions: string, calls: string[]) {
  const result = new Float32Array(calls.length).fill(NaN);
  const code = `${aliases}\n${functions}
    @group(0) @binding(0) var<storage, read_write> result: array<f32>;
    @compute @workgroup_size(1) fn main() { ${calls.map((c, i) => `result[${i}] = f32(${c});`).join('\n')} }`;
  new WgslExec(new WgslParser().parse(code)).dispatchWorkgroups('main', 1, { 0: [result] });
  return result;
}
const constants = `${field.match(/const LOG2_E.*\n/)![0]}${sampler.match(/const VT_TAIL.*\n/)![0]}`;
const profiles = constants + ['vt_root', 'vt_tail', 'vt_sech2', 'vt_gauss', 'vt_expp'].map(n => fn(sampler, n)).join('');

describe('half precision', () => {
  it('is 32-bit WGSL as written, and 16-bit only through the one block', () => {
    for (const code of [field, sampler, march, stars]) expect(code.replace(/\/\/.*/g, '')).not.toMatch(/\bf16\b|\bvec[234]h\b|\bmat\dx\dh\b/);
    expect(aliases.match(/f32/g)).toHaveLength(4);
    const out = halfPrecision(field);
    expect(out.startsWith('enable f16;\n')).toBe(true);
    expect(out.match(/^alias Half\d? = .*f16.*;$/gm)).toHaveLength(4);
    // Every other line is the same source.
    const rest = (s: string) => s.replace(/^enable f16;\n/, '').replace(/^alias Half.*\n/gm, '').replace(/^\/\/ #half-precision.*\n/gm, '');
    expect(rest(out)).toBe(rest(field));
    expect(() => new WgslReflect(out)).not.toThrow();
  });

  it('refuses a module without the block, or with two', () => {
    expect(() => halfPrecision(stars)).toThrow('half-precision');
    expect(() => halfPrecision(field + field)).toThrow('half-precision');
  });

  it('keeps the directive first in a march of several filter layers', () => {
    const out = lightLayers(halfPrecision(stars + march + field), 2);
    expect(out.startsWith('enable f16;\n')).toBe(true);
    expect(out).toContain('alias Half = f16;');
    expect(out).toContain('alias Light = mat2x3f;');
  });

  it('asks for the feature only where the adapter has it, and falls back without it', () => {
    const limits = new Proxy({}, { get: () => 2 ** 30 });
    const plan = (f: string[], pressure = 0) => devicePlan({ features: new Set(f), limits } as unknown as GPUAdapter, pressure).descriptor.requiredFeatures;
    expect(plan(['shader-f16', 'timestamp-query'])).toContain('shader-f16');
    expect(plan(['timestamp-query'])).not.toContain('shader-f16');
    expect(plan(['shader-f16'], 1)).toEqual([]);
    expect(wantsHalf(device('shader-f16'), '')).toBe(true);
    expect(wantsHalf(device('timestamp-query'), '')).toBe(false);
    expect(wantsHalf(device('shader-f16'), '?f16=0')).toBe(false);
    // The switch can only turn it off.
    expect(wantsHalf(device(), '?f16=1')).toBe(false);
  });

  it('the 32-bit profiles are the closed forms, far into the tail', () => {
    const at: [number, number][] = [0, .3, 1, 3, 8, 20].flatMap(x => [3e-4, .02, 1].map(h => [x * h, h] as [number, number]));
    const got = run(profiles, at.flatMap(([d, h]) => ['vt_sech2', 'vt_expp', 'vt_gauss'].map(f => `${f}(${d}, ${h})`)));
    at.forEach(([d, h], i) => {
      const k = Math.PI / Math.sqrt(3) / h;
      const want = [k / 4 / Math.cosh(k * d / 2) ** 2, Math.exp(-d / h) / (2 * h), Math.exp(-.5 * (d / h) ** 2) / (Math.sqrt(2 * Math.PI) * h)];
      want.forEach((w, j) => { if (w * h > 1e-30) expect(Math.abs(got[3 * i + j]! / w - 1)).toBeLessThan(2e-5); });
    });
  });

  it('bounds what has no upper limit before it narrows', () => {
    // Widths and distances over a height reach 1e11 with the height floor of 1e-9.
    expect(fn(field, 'gamer_lost')).toContain('Half(min(width, 1.0))');
    expect(fn(sampler, 'vt_root')).toContain('min(x, VT_TAIL)');
    const got = run(profiles + fn(field, 'gamer_resolve') + fn(field, 'gamer_lost'),
      ['vt_sech2(100.0, 1e-9)', 'vt_expp(100.0, 1e-9)', 'vt_gauss(100.0, 1e-9)', 'gamer_resolve(1e30)', 'gamer_resolve(0.0)', 'gamer_lost(0.375)']);
    expect([...got]).toEqual([0, 0, 0, 0, 1, .5]);
    // 1000 fits a half; its exponential is zero in both widths.
    const tail = Number(sampler.match(/const VT_TAIL: f32 = ([\d.]+)/)![1]);
    expect(tail).toBeLessThan(HALF_MAX);
    expect(Math.fround(Math.exp(-tail / 2))).toBe(0);
  });

  it('the density multiplier and its inputs stay far inside a half', () => {
    const b = readFileSync(new URL('../../src/photometric/physics/data/gamer-lut.r16f', import.meta.url));
    const f16 = (h: number) => { const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, m = h & 1023; return e === 0 ? s * m * 2 ** -24 : s * (1 + m / 1024) * 2 ** (e - 15); };
    const lut = Float64Array.from(new Uint16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), f16);
    let log = 0;
    for (let k = 0; k < LUT_NA; k++) log += lut.subarray(k * LUT_N ** 2, (k + 1) * LUT_N ** 2).reduce((x, y) => Math.max(x, y));
    // The product of the four bands' largest values.
    expect(Math.exp(log)).toBeLessThan(HALF_MAX / 50);
    const amp = [...dustFieldUniform(defaultDustFieldParams(4.737963903587083)).subarray(12, 28)];
    // Largest weighted noise and variance of a band: |noise| < 2.
    for (let k = 0; k < 4; k++) {
      const a = amp.slice(4 * k, 4 * k + 4);
      expect(2 * a.reduce((x, y) => x + Math.abs(y), 0)).toBeLessThan(100);
      expect(a.reduce((x, y) => x + y * y, 0)).toBeLessThan(100);
    }
  });

  it('the fade about the cell centre survives 16-bit rounding', () => {
    const r = f16Round, n = 200000;
    let worst = 0, usual = 0, bias = 0;
    for (let i = 0; i < n; i++) {
      const x = (i + .5) / n, f = r(x), exact = x ** 3 * (x * (6 * x - 15) + 10);
      const t = r(f - .5), t2 = r(t * t);
      const u = r(r(t * r(r(t2 * r(r(t2 * 6) - 5)) + 1.875)) + .5);
      const v = r(r(r(f * f) * f) * r(r(f * r(r(f * 6) - 15)) + 10));
      worst = Math.max(worst, Math.abs(u - exact));
      usual = Math.max(usual, Math.abs(v - exact));
      bias += (u - exact) / n;
    }
    expect(worst).toBeLessThan(1.6e-3);
    expect(usual).toBeGreaterThan(4 * worst);
    // Measured 6.4e-5: under a quarter of a half's spacing below one.
    expect(Math.abs(bias)).toBeLessThan(2 ** -11 / 4);
    // And it is the same quintic in the shader.
    expect(fn(field, 'gamer_noise')).toContain('t * (t2 * (t2 * 6.0 - 5.0) + 1.875) + 0.5');
  });
});
