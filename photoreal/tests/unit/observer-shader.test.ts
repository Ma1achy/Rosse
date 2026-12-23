import { WgslExec, WgslParser } from 'wgsl_reflect/wgsl_reflect.module.js';
import { describe, expect, it } from 'vitest';
import observer from '../../src/shaders/photometric/observer.wgsl?raw';
import { withSpin } from '../../src/photometric/observer/variants';
import { lookRound, observerFrame, OBSERVER_OFF, type ObserverState } from '../../src/photometric/observer/state';
import { cameraFocalPx, defaultCamera, type CameraState } from '../../src/rosse-core/camera';

// The shader's functions, run by the WGSL interpreter on the block the host writes.
const camera: CameraState = { ...defaultCamera(800, 500), mode: 'fly', flyPos: [1, 0, 0], flyQuat: [0, 0, 0, 1] };
const block = (o: Partial<ObserverState>) => observerFrame({ ...OBSERVER_OFF, ...o }, camera, () => [1, 1, 1]).f32;
const hole = (D: number, more: Partial<ObserverState> = {}) => block({ ...more, hole: { at: [1, 0, -D * 1e-9], mass: 1e-9 } });
const parsed = new WgslParser().parse(`struct Obs { reserved0: vec4f }
@group(0) @binding(3) var<uniform> obs: Obs;               // focal length in pixels: fine enough that the rim does not show
${observer}
@group(0) @binding(0) var<uniform> ob: Observer;
@group(0) @binding(1) var<storage, read> dirs: array<vec4f>;
@group(0) @binding(2) var<storage, read_write> found: array<vec4f>;
@compute @workgroup_size(1) fn look(@builtin(global_invocation_id) id: vec3u) {
  let l = ob_look(dirs[id.x].xyz);
  found[2u * id.x] = vec4f(l.dir, l.g);
  found[2u * id.x + 1u] = vec4f(l.sky, 0.0, 0.0, 0.0);
}
@compute @workgroup_size(1) fn image(@builtin(global_invocation_id) id: vec3u) {
  let i = ob_image(dirs[id.x].xyz, u32(dirs[id.x].w));
  found[2u * id.x] = vec4f(i.dir, i.g);
  found[2u * id.x + 1u] = vec4f(i.flux, 0.0, 0.0, 0.0);
}`);
function run(entry: 'look' | 'image', f32: Float32Array, dirs: number[][]) {
  const found = new Float32Array(8 * dirs.length);
  new WgslExec(parsed).dispatchWorkgroups(entry, dirs.length, { 0: [f32, Float32Array.from(dirs.flatMap(d => [d[0]!, d[1]!, d[2]!, d[3] ?? 0])), found,  Float32Array.of(0, 3e6, 0, 0)] });
  return dirs.map((_, i) => ({ dir: Array.from(found.subarray(8 * i, 8 * i + 3)), g: found[8 * i + 3]!, area: found[8 * i + 4]! }));
}
const at = (deg: number, phi = 0) => { const a = deg * Math.PI / 180; return [Math.sin(a) * Math.cos(phi), Math.sin(a) * Math.sin(phi), -Math.cos(a)]; };
const angle = (a: number[], b: number[]) => { const c = [a[1]! * b[2]! - a[2]! * b[1]!, a[2]! * b[0]! - a[0]! * b[2]!, a[0]! * b[1]! - a[1]! * b[0]!]; return Math.atan2(Math.hypot(...c), a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!); };

describe('a full turn of the sky', () => {
  it.each([0.5, 0.9, 0.99])('turns, slides and squeezes by the closed forms at %f c', (beta) => {
    const f = block({ beta, axis: [0, 0, -1], direction: 1, colour: 1, brightness: 1 }), gamma = 1 / Math.sqrt(1 - beta * beta);
    const degs = Array.from({ length: 37 }, (_, i) => 5 * i), seen = run('look', f, degs.map(d => at(d, 0.7)));
    let worst = 0, worstG = 0;
    degs.forEach((d, i) => {
      const mu = Math.cos(d * Math.PI / 180), star = Math.acos(Math.min(Math.max((mu - beta) / (1 - beta * mu), -1), 1)), g = 1 / (gamma * (1 - beta * mu));
      worst = Math.max(worst, angle(seen[i]!.dir, at(star * 180 / Math.PI, 0.7)));
      worstG = Math.max(worstG, Math.abs(seen[i]!.g / g - 1), Math.abs(Math.sqrt(seen[i]!.area) / g - 1));
    });
    expect(worst).toBeLessThan(3e-6);
    expect(worstG).toBeLessThan(3e-6);
  });
  it('puts a star back where its ray came from', () => {
    const f = block({ beta: 0.9, axis: [0.6, 0, -0.8], direction: 1 }), d = [5, 40, 100, 175].map(x => at(x, 1.1));
    const stars = run('look', f, d), back = run('image', f, stars.map(s => s.dir.map(c => 3 * c)));
    back.forEach((b, i) => { expect(angle(b.dir, d[i]!)).toBeLessThan(2e-6); expect(b.area * stars[i]!.area).toBeCloseTo(1, 4); });
  });
  it('shows the true motion in the colour with the directions left alone', () => {
    const f = block({ beta: 0.9, axis: [0, 0, -1], direction: 0, colour: 1 }), [front, side] = run('look', f, [at(0), at(90)]);
    expect(angle(front!.dir, at(0))).toBeLessThan(1e-6);
    expect(front!.g).toBeCloseTo(Math.sqrt(19), 4);
    expect(side!.g).toBeCloseTo(1 / Math.sqrt(0.19), 4);
  });
});

describe('the bent map in the shader', () => {
  it.each([6, 30, 300])('agrees with 64 bits from %i masses', (D) => {
    const f = hole(D, { direction: 1, colour: 1, brightness: 1, beta: 0.3, axis: [1, 0, 0] }), d = [1, 3, 8, 15, 30, 60, 90, 140, 178].flatMap(x => [at(x, 0.4), at(x, 3)]);
    run('look', f, d).forEach((s, i) => {
      const t = lookRound(f, d[i]!);
      if (!t) { expect(s.g).toBe(0); return; }
      expect(angle(s.dir, t.dir)).toBeLessThan(1e-4);
      expect(s.g / t.g).toBeCloseTo(1, 4);
      expect(s.area / t.area).toBeCloseTo(1, 1);
    });
  });
  it.each([10, 100, 1000])('sees each star twice, each image on the ray that leads to it, from %i masses', (D) => {
    const f = hole(D), stars = [2, 10, 45, 120, 170].map(x => at(x, 0.9)), both = run('image', f, stars.flatMap(s => [[...s, 0], [...s, 1]]));
    const back = run('look', f, both.map(b => b.dir));
    both.forEach((b, i) => {
      const s = stars[i >> 1]!;
      // Next to the dark one pixel holds all of the sky: there the image itself is exact and the way back is not.
      if (b.area > 1e-5) expect(angle(back[i]!.dir, s)).toBeLessThan(2e-3);
      if (b.area > 1e-3) expect(b.area * back[i]!.area).toBeCloseTo(1, 1);
      const side = b.dir[0]! * s[0]! + b.dir[1]! * s[1]!;
      expect(i % 2 ? side < 0 : side > 0).toBe(true);
    });
  });
  it('leaves rays far from a distant hole exactly alone, and bends the others without a step', () => {
    const f = hole(1e8), x = 2 * Math.asin(Math.sqrt(f[7]!) / 2) * 180 / Math.PI, [near, far] = run('look', f, [at(x * 0.99, 1), at(x * 1.01, 1)]);
    expect(x).toBeLessThan(1);
    expect(far!.dir).toEqual(Array.from(Float32Array.from(at(x * 1.01, 1)))); // not a bit changed
    expect(angle(near!.dir, at(x * 0.99, 1)) * cameraFocalPx(camera)).toBeLessThan(0.1); // pixels
    expect(hole(100)[7]).toBe(1e9); // close by, every ray bends
  });
  it('has the weak lens in its limit: images at (b +- sqrt(b^2 + 4 e^2)) / 2 and their brightness', () => {
    // From 10^6 masses, a star at the edge of the ring: 1.34 times as bright in all (Paczynski).
    const D = 1e6, e = Math.sqrt(4 / D), s = [Math.sin(e), 0, -Math.cos(e)], [a, b] = run('image', hole(D), [[...s, 0], [...s, 1]]);
    expect(Math.atan2(a!.dir[0]!, -a!.dir[2]!) / e).toBeCloseTo((1 + Math.sqrt(5)) / 2, 2);
    expect(Math.atan2(b!.dir[0]!, -b!.dir[2]!) / e).toBeCloseTo((1 - Math.sqrt(5)) / 2, 2);
    expect(a!.area + b!.area).toBeCloseTo(3 / Math.sqrt(5), 2);
  });
  it('keeps the starlight of the sky: over all stars the images away from the ring hold what their patch of view would', () => {
    // Stars spread evenly: the light of images that fall in a zone of view equals the zone's solid angle (surface brightness is kept).
    const f = hole(30), n = 2000, stars = Array.from({ length: n }, (_, i) => { const z = 1 - (2 * i + 1) / n, q = Math.sqrt(1 - z * z); return [q * Math.cos(i * 2.399963), q * Math.sin(i * 2.399963), z]; });
    const both = run('image', f, stars.flatMap(s => [[...s, 0], [...s, 1]]));
    for (const [lo, hi] of [[30, 60], [60, 120], [120, 180]] as const) {
      const sum = both.reduce((q, b) => { const x = Math.acos(Math.min(Math.max(-b.dir[2]!, -1), 1)) * 180 / Math.PI; return q + (x >= lo && x < hi ? b.area : 0); }, 0) / n;
      const share = (Math.cos(lo * Math.PI / 180) - Math.cos(hi * Math.PI / 180)) / 2;
      expect(Math.abs(sum / share - 1)).toBeLessThan(0.03);
    }
  });
});

describe('a hole with spin, traced', () => {
  const spun = new WgslParser().parse(`struct Obs { reserved0: vec4f }\n@group(0) @binding(3) var<uniform> obs: Obs;\n${withSpin(observer, true)}
@group(0) @binding(0) var<uniform> ob: Observer;
@group(0) @binding(1) var<storage, read> dirs: array<vec4f>;
@group(0) @binding(2) var<storage, read_write> found: array<vec4f>;
@compute @workgroup_size(1) fn look(@builtin(global_invocation_id) id: vec3u) { let l = ob_look(dirs[id.x].xyz); found[2u * id.x] = vec4f(l.dir, l.g); }
@compute @workgroup_size(1) fn image(@builtin(global_invocation_id) id: vec3u) { let i = ob_image(dirs[id.x].xyz, u32(dirs[id.x].w)); found[2u * id.x] = vec4f(i.dir, i.g); found[2u * id.x + 1u] = vec4f(i.flux, 0.0, 0.0, 0.0); }`);
  const trace = (entry: string, f32: Float32Array, dirs: number[][]) => {
    const found = new Float32Array(8 * dirs.length);
    new WgslExec(spun).dispatchWorkgroups(entry, dirs.length, { 0: [f32, Float32Array.from(dirs.flatMap(d => [d[0]!, d[1]!, d[2]!, d[3] ?? 0])), found, Float32Array.of(0, 3e6, 0, 0)] });
    return dirs.map((_, i) => ({ dir: Array.from(found.subarray(8 * i, 8 * i + 3)), g: found[8 * i + 3]!, flux: found[8 * i + 4]! }));
  };
  const spinning = (D: number, spin: number, more: Partial<ObserverState> = {}) => block({ ...more, hole: { at: [1, 0, -D * 1e-9], mass: 1e-9, spin, spinAxis: [0, 1, 0] } });
  it.each([6, 30])('is the round hole when it hardly turns, from %i masses', (D) => {
    const d = [15, 40, 80, 130, 175].flatMap(x => [at(x, 0.4), at(x, 2.5)]), round = run('look', hole(D), d), slow = trace('look', spinning(D, 1e-6), d);
    slow.forEach((s, i) => { if (round[i]!.g > 0) { expect(angle(s.dir, round[i]!.dir)).toBeLessThan(1e-3); expect(s.g).toBeCloseTo(round[i]!.g, 3); } });
  });
  it('drags the dark to one side by the known amount: photon orbits in the plane of spin 0.9', () => {
    const D = 1000, a = 0.9, f = spinning(D, a), b = (r: number) => (r * r * (3 - r) - a * a * (r + 1)) / (a * (r - 1));
    const turn = (s: number) => 2 * (1 + Math.cos(2 / 3 * Math.acos(s * a))), want = [turn(-1), turn(1)].map(r => Math.abs(b(r)));
    const edge = (side: number) => { let lo = 0.5 / D, hi = 12 / D; for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (trace('look', f, [[side * Math.sin(m), 0, -Math.cos(m)]])[0]!.g > 0) hi = m; else lo = m; } return hi * D; };
    const got = [edge(1), edge(-1)].sort((p, q) => p - q);
    want.sort((p, q) => p - q).forEach((w, i) => expect(Math.abs(got[i]! / w - 1)).toBeLessThan(4e-3));
  });
  it('closes the star images in on the traced map', () => {
    const D = 60, f = spinning(D, 0.9), stars = [15, 40, 100].flatMap(x => [at(x, 0.5), at(x, 2.2)]), both = trace('image', f, stars.flatMap(s => [[...s, 0], [...s, 1]]));
    const back = trace('look', f, both.map(b => (b.flux > 0 ? b.dir : [0, 0, 1])));
    both.forEach((b, i) => { if (b.flux > 1e-3) expect(angle(back[i]!.dir, stars[i >> 1]!)).toBeLessThan(3e-3); });
    expect(both.filter((b, i) => i % 2 === 0 && b.flux > 0)).toHaveLength(stars.length);
  });
  // Every first image is found. Of the second ones, about 1% as bright, some next to the winding edge of the dark are not.
  it.each([[12, 0.95, 0.9], [60, 0.9, 0.95]])('keeps the images of an even sky from %i masses, spin %f', (D, spin, faint) => {
    const f = spinning(D, spin), n = 150, stars = Array.from({ length: n }, (_, i) => { const z = 1 - (2 * i + 1) / n, q = Math.sqrt(1 - z * z); return [q * Math.cos(i * 2.399963), q * Math.sin(i * 2.399963), z]; });
    const both = trace('image', f, stars.flatMap(s => [[...s, 0], [...s, 1]])), found = [0, 1].map(k => both.filter((b, i) => i % 2 === k && b.flux > 0).length / n);
    expect(found[0]).toBeGreaterThan(0.99);
    expect(found[1]).toBeGreaterThan(faint);
    // The two images of a star are not one image found twice.
    for (let i = 0; i < n; i++) if (both[2 * i]!.flux > 0 && both[2 * i + 1]!.flux > 0) expect(angle(both[2 * i]!.dir, both[2 * i + 1]!.dir)).toBeGreaterThan(1e-3);
  }, 60000);
});
