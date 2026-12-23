// Long rays through a synthetic disc: the shader's own noise, layer profiles
// and step integrator, in 32 and 16 bits, and what would happen if the running
// values were 16-bit too. Prints errors in optical depth and display levels.
import { readFileSync } from 'node:fs';
import { defaultDustFieldParams, dustFieldUniform } from '../../src/photometric/physics/dust/field';
import { LUT_N, LUT_NA } from '../../src/photometric/physics/dust/gamer';
import { build, buffer, device, lcg, lutTexture, pipeline, read, shader, stats, type Precision } from './gpu';

const SIDE = 384, N = SIDE * SIDE; // rays per view
const KPC = 4.737963903587083;
const march = shader('dust-volume-march.wgsl');
const fn = (name: string) => march.match(new RegExp(`fn ${name}\\([\\s\\S]*?\\n?}\\n`))![0];

const HOST = `
struct Ray { o: vec4f, d: vec4f }
struct Out { tau: vec4f, light: vec4f, alt: vec4f, light16: vec4f, lightT: vec4f }
@group(0) @binding(0) var<storage, read> rays: array<Ray>;
@group(0) @binding(1) var<storage, read_write> outs: array<Out>;
${fn('b_attn')}${fn('b_self')}
@compute @workgroup_size(64) fn probe(@builtin(global_invocation_id) g: vec3u) {
  let r = rays[g.x];
  let k = vec3f(0.62, 1.0, 1.42);
  vt_sys_row = 0u;
  var t = 0.0;
  var tau = 0.0; var trans = vec3f(1.0); var light = vec3f(0.0); var steps = 0u;
  var tau16 = Wide(0.0); var trans16 = Wide3(1.0); var light16 = Wide3(0.0); var light_t = vec3f(0.0);
  loop {
    if (steps >= 700u || t >= r.d.w || 0.62 * tau > 7.0) { break; }
    let z = abs(r.o.z + r.d.z * t);
    let fp = max(t, 1e-3) * r.o.w;
    let dt = min(max(2.0 * fp, 0.35 * max(0.006, 0.5 * z) / max(abs(r.d.z), 0.25)), r.d.w - t);
    let p = r.o.xyz + r.d.xyz * (t + fract(f32(g.x) * 0.618034 + f32(steps) * 0.754877) * dt);
    let rad = length(p.xy);
    let a = 1.1 * exp(-rad / 0.7) * smoothstep(0.02, 0.3, rad);
    let shape = 0.5 * vt_sech2(p.z, 0.008) + 0.35 * vt_sech2(p.z, 0.02) + 0.1 * vt_sech2(p.z, 0.05) + 0.05 * vt_expp(p.z, 0.12);
    let kd = a * shape * vt_dust_field(0u, p, max(fp, 0.12 * dt));
    let j = (vec3f(1.0, 0.75, 0.5) * exp(-rad / 0.55) * vt_expp(p.z, 0.06) + 0.02 * kd + 40.0 * exp(-length(p) / 0.05)) * dt;
    let dtau = kd * dt;
    let step_t = b_attn(k, dtau, 60.0);
    let phi = b_self(k * dtau, step_t);
    light += trans * phi * j;
    light_t += vec3f(trans16) * phi * j;
    light16 += Wide3(trans * phi * j);
    trans *= step_t; trans16 *= Wide3(step_t);
    tau += dtau; tau16 += Wide(dtau);
    t += dt; steps += 1u;
  }
  outs[g.x] = Out(vec4f(tau, f32(steps), 0.0, 0.0), vec4f(light, 0.0), vec4f(f32(tau16), vec3f(trans16)), vec4f(vec3f(light16), 0.0), vec4f(light_t, 0.0));
}`;

const tables = new Float32Array(4 * 16);
tables.set(dustFieldUniform(defaultDustFieldParams(KPC)));
for (let i = 0; i < 16; i++) tables[32 + i] = 3 * Math.log(1 + 15 / (1 + i)); // backtrace angles
tables.set([1, 3, KPC, 1], 48);
const lut = lutTexture(new Uint8Array(readFileSync('src/photometric/physics/data/gamer-lut.r16f')), LUT_N, LUT_NA);
const sampler = device.createSampler({ magFilter: 'linear', minFilter: 'linear', addressModeU: 'repeat', addressModeV: 'repeat', addressModeW: 'repeat' });

type View = [string, (x: number, y: number) => number[]];
const unit = (v: number[]) => { const l = Math.hypot(...v); return v.map(x => x / l); };
const VIEWS: View[] = [
  // Eye xyz, footprint per unit range, direction xyz, length. 3024 pixels across, half resolution.
  ['inside, toward the centre', (x, y) => [1.7, 0, 0.004, 2 * 1.2 / 3024, ...unit([-1, 0.6 * x, 0.35 * y]), 4]],
  ['inside, off the plane', (x, y) => [1.7, 0, 0.004, 2 * 1.2 / 3024, ...unit([0.3, 1, 0.5 + 0.5 * y + 0.2 * x]), 4]],
  ['outside, 60 degrees', (x, y) => outside(60, x, y)],
  ['outside, edge-on', (x, y) => outside(88.5, x, 0.25 * y)],
];
function outside(incl: number, x: number, y: number) {
  const i = incl * Math.PI / 180, far = 6, d = [-Math.sin(i), 0, -Math.cos(i)], up = [-Math.cos(i), 0, Math.sin(i)];
  const o = d.map((v, k) => -far * v + 1.6 * y * up[k]! + (k === 1 ? 1.6 * x : 0));
  // Start where the ray nears the disc; the footprint is that of the whole range.
  const near = far - 2.2;
  return [...o.map((v, k) => v + near * d[k]!), 3.2 / 3024 * 2 / 2.2, ...d, 4.4];
}

async function run(view: View, precision: Precision, wide: 'f32' | 'f16') {
  const r = lcg(9), rays = new Float32Array(8 * N);
  for (let i = 0; i < N; i++) rays.set(view[1](2 * ((i % SIDE) + r()) / SIDE - 1, 2 * (Math.floor(i / SIDE) + r()) / SIDE - 1), 8 * i);
  // The rejected 16-bit running values are typed apart from Half.
  const enable = precision === 'f32' && wide === 'f16' ? 'enable f16;\n' : '';
  const code = enable + build(`${shader('volume/vt-sample.wgsl')}\nalias Wide = ${wide};\nalias Wide3 = vec3<${wide}>;\n${HOST}`, precision);
  const p = await pipeline(code, 'probe'), out = buffer(80 * N);
  const enc = device.createCommandEncoder(), pass = enc.beginComputePass();
  pass.setPipeline(p);
  pass.setBindGroup(0, device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [
    { binding: 0, resource: { buffer: buffer(rays) } }, { binding: 1, resource: { buffer: out } }] }));
  pass.setBindGroup(1, device.createBindGroup({ layout: p.getBindGroupLayout(1), entries: [
    { binding: 3, resource: { buffer: buffer(tables) } }, { binding: 15, resource: sampler }, { binding: 16, resource: lut.createView() }] }));
  pass.dispatchWorkgroups(N / 64);
  pass.end();
  device.queue.submit([enc.finish()]);
  return new Float32Array(await read(out));
}
/** The viewer's survey tone family in outline: asinh stretch, sRGB, 0..255. White at the 99th percentile. */
function levels(light: Float64Array, white: number) {
  return light.map(v => { const x = Math.min(1, Math.asinh(9.2 * v / white) / Math.asinh(9.2)); return 255 * (x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055); });
}
const column = (a: Float32Array, at: number, n = 1) => Float64Array.from({ length: N * n }, (_, i) => a[20 * Math.floor(i / n) + at + i % n]!);
const max = (a: Float64Array) => a.reduce((x, y) => Math.max(x, y));
const minus = (a: Float64Array, b: Float64Array) => a.map((v, i) => v - b[i]!);

for (const view of VIEWS) {
  const f32 = await run(view, 'f32', 'f32'), f16 = await run(view, 'f16', 'f16'), only = await run(view, 'f32', 'f16');
  const tau = column(f32, 0), light = column(f32, 4, 3), white = [...light].sort((a, b) => a - b)[Math.floor(.99 * light.length)]!;
  const steps = column(f32, 1), base = levels(light, white), sum = (a: Float64Array) => a.reduce((x, y) => x + y, 0);
  console.log(`\n${view[0]}: ${N} rays, mean ${(sum(steps) / N).toFixed(0)} steps, max ${max(steps)}; tau median ${[...tau].sort((a, b) => a - b)[N >> 1]!.toPrecision(3)} max ${max(tau).toPrecision(3)}; light max/min ${(max(light) / light.reduce((a, b) => Math.min(a, b))).toExponential(1)}`);
  const show = (name: string, d: Float64Array) => console.log(`  ${name.padEnd(46)} ${stats(d)}`);
  const lv = (name: string, a: Float32Array, at: number) => {
    const d = minus(levels(column(a, at, 3), white), base);
    show(`${name}, levels`, d);
    console.log(`  ${''.padEnd(46)} over 1 level ${(100 * d.filter(v => Math.abs(v) > 1).length / d.length).toFixed(3)}%, total light ${(100 * (sum(column(a, at, 3)) / sum(light) - 1)).toFixed(4)}%`);
  };
  console.log('  SHIPPED: noise and profiles 16-bit, running values 32-bit');
  show('optical depth', minus(column(f16, 0), tau));
  console.log(`  ${''.padEnd(46)} total column ${(100 * (sum(column(f16, 0)) / sum(tau) - 1)).toFixed(4)}%`);
  lv('light', f16, 4);
  console.log('  REJECTED: running values 16-bit, density 32-bit');
  show('optical depth summed in 16 bits', minus(column(only, 8), tau));
  lv('light, transmittance multiplied in 16 bits', only, 16);
  lv('light summed in 16 bits', only, 12);
}
process.exit(0);
