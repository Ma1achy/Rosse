import { beforeAll, describe, expect, it } from 'vitest';
import { CLOSURE_DEFAULTS } from '../../src/photometric/volume/closure';
import { ClosureShells, rowPlan, type ShellHost } from '../../src/photometric/volume/shells';
import { cameraFocalPx, cameraFrame, cameraRotationMatrix, mat3ToQuat, type CameraState } from '../../src/rosse-core/camera';
import { sunPose } from '../../src/photometric/milky-way';

const g = globalThis as Record<string, unknown>;
beforeAll(() => { g.GPUBufferUsage ??= { UNIFORM: 64, COPY_DST: 8, COPY_SRC: 4, STORAGE: 128 }; g.GPUTextureUsage ??= { STORAGE_BINDING: 8, TEXTURE_BINDING: 4, COPY_DST: 2, COPY_SRC: 1 }; });

// A device that keeps what is written to its buffers and draws nothing.
function world(opt = {}) {
  const pass = new Proxy({}, { get: () => () => undefined });
  const size = (d: GPUTextureDescriptor) => { const s = d.size as number[]; return { width: s[0], height: s[1], depthOrArrayLayers: s[2] ?? 1, createView: () => ({}), destroy() { } }; };
  const written = new Map<object, Float32Array>();
  const dev = {
    createBuffer: (d: { size: number }) => ({ size: d.size, destroy() { } }), createTexture: size, createSampler: () => ({}), createShaderModule: () => ({}), createBindGroup: () => ({}),
    createComputePipeline: () => ({ getBindGroupLayout: () => ({}) }),
    queue: { writeBuffer: (b: object, at: number, x: Float32Array | ArrayBuffer) => { if (x instanceof ArrayBuffer) return; const f = written.get(b) ?? new Float32Array(400); f.set(x, at / 4); written.set(b, f); } },
  };
  const marches: { rows: number; width: number }[] = [], tex = size({ size: [48, 30, 128] } as unknown as GPUTextureDescriptor), planes = [tex, tex, tex];
  const host = { code: '', marchBg: () => ({}), froxelBg: () => ({}), froxelPipe: {}, march: (_p: unknown, _b: unknown, _y: number, rows: number, width: number) => marches.push({ rows, width }),
    mean: planes, half: planes, depth: tex, frameFroxel: tex, frameFroxelBg: {}, frameObs: {}, froxelTile: 32, jitter: () => [0, 0, 0] } as unknown as ShellHost;
  const s = new ClosureShells(dev as unknown as GPUDevice, 1512, 945, host, { ...CLOSURE_DEFAULTS, inside: true, near: 0.0635, maxTravel: 0.04, shells: 6, fullShells: 3, ...opt });
  const enc = { beginComputePass: () => pass, copyBufferToTexture(_: unknown, to: { texture: { width: number; height: number }; origin: number[] }, n: number[]) {
    if (to.origin[0]! + n[0]! > to.texture.width || to.origin[1]! + n[1]! > to.texture.height) throw Error(`copy of ${n} at ${to.origin} leaves the texture`);
  } } as unknown as GPUCommandEncoder;
  return { s, enc, written, marches };
}
const base = { zoom: 1, paDeg: 0, inclDeg: 0, azDeg: 0, panGal: [0, 0, 0], ...sunPose(0, 0, 40), width: 3024, height: 1890 } as unknown as CameraState;
const at = (y: number): CameraState => ({ ...structuredClone(base), flyPos: [base.flyPos![0], base.flyPos![1] + y, base.flyPos![2]] });

describe('depth shells inside a galaxy', () => {
  it('replaces a farther shell less often, and every nearer one with it', () => {
    const { s, enc } = world(), obs = new Float32Array(80), n = s.shells.map(() => 0);
    for (let i = 0; i < 700; i++) {
      const was = s.shells.map(x => x.front.camera); s.frame(enc, at(i * 0.000667), obs, 'k', {} as GPUBindGroup);
      if (i < 100) continue;
      const swapped = s.shells.map((x, j) => x.front.camera !== was[j]); swapped.forEach((x, j) => { if (x) { n[j]!++; if (j) expect(swapped[j - 1]).toBe(true); } });
    }
    n.forEach((x, j) => { if (j) expect(x).toBeLessThanOrEqual(n[j - 1]!); });
    expect(n[0]! / n[2]!).toBeGreaterThan(3); expect(600 / n[5]!).toBeGreaterThan(50);
  });

  it('marches every shell up to the sphere the next one starts at, through changes of speed', () => {
    const { s, enc, written } = world(), obs = new Float32Array(80);
    const ends = s.shells.map(() => null as null | Float32Array);
    let y = 0, drawn = 0, swaps = 0;
    for (let i = 0; i < 600; i++) {
      y += i < 200 ? 0.000667 : i < 230 ? 0.004 : i < 400 ? 0.0001 : 0.001;
      const before = s.shells.map(x => x.front), acc = s.shells.map(x => written.get(x.acc)?.slice(8, 16));
      const read = s.frame(enc, at(y), obs, 'k', {} as GPUBindGroup);
      // A copy made is shown at once after a start, else once the next has begun.
      s.shells.forEach((x, j) => { if (x.front !== before[j]) { ends[j] = x.front.quick ? written.get(x.acc)!.slice(8, 16) : acc[j]!; swaps++; } });
      if (!read) continue;
      drawn++;
      for (let j = s.stats.first; j < s.shells.length; j++) {
        const e = ends[j]!, own = cameraFrame(s.shells[j]!.front.camera!).eye;
        [0, 1, 2].forEach(k => expect(e[k]).toBeCloseTo(own[k]!, 5));
        if (j + 1 === s.shells.length) { expect(e[7]).toBe(0); continue; }
        const next = cameraFrame(s.shells[j + 1]!.front.camera!).eye;
        [0, 1, 2].forEach(k => expect(e[4 + k]).toBeCloseTo(next[k]!, 5));
        expect(e[7]).toBeCloseTo(s.shells[j + 1]!.radius, 5);
      }
    }
    expect(drawn).toBeGreaterThan(560);
    expect(swaps).toBeGreaterThan(60);
  });

  it('spreads a copy so that rows full of dust get more frames', () => {
    const disc = { rotation: [1, 0, 0, 0, 1, 0, 0, 0, 1], scale: 1, centre: [0, 0, 0] }, plan = rowPlan(at(0), 0.9, 0.3, 0.6, [disc], 945, 16, 474);
    expect(plan.at(-1)).toBe(945);
    const each = plan.map((y, i) => y - (plan[i - 1] ?? 0));
    expect(Math.min(...each)).toBeGreaterThan(0);
    expect(Math.min(...each)).toBeLessThan(Math.max(...each));
    plan.slice(0, -1).forEach(y => expect(y % 2).toBe(0));
    const tight = rowPlan(at(0), 0.9, 0.3, 0.6, [disc], 945, 5, 190);
    expect(tight.at(-1)).toBe(945);
    tight.forEach((y, i) => expect(y - (tight[i - 1] ?? 0)).toBeLessThanOrEqual(190));
  });

  it('marches each shell once a life, evenly', () => {
    const { s, enc, marches } = world(), obs = new Float32Array(80), rows: number[] = [];
    for (let i = 0; i < 400; i++) { marches.length = 0; s.frame(enc, at(i * 0.000667), obs, 'k', {} as GPUBindGroup); if (i > 200) rows.push(marches.reduce((n, m) => n + m.rows * m.width, 0) - 945 * 1512); }
    const mean = rows.reduce((a, b) => a + b, 0) / rows.length;
    expect(Math.max(...rows)).toBeLessThan(1.6 * mean);
    expect(mean).toBeLessThan(0.6 * 945 * 1512);
  });

  it('fades new copies in over old ones that nothing writes to meanwhile', () => {
    const { s, enc } = world(), obs = new Float32Array(80); let fades = 0;
    for (let i = 0; i < 200; i++) {
      s.frame(enc, at(i * 0.000667), obs, 'k', {} as GPUBindGroup);
      for (const x of s.shells) expect(new Set([x.front.layer, x.back.layer, x.old.layer]).size).toBe(3);
      if (s['fading'] > 0) { fades++; for (const x of s['changed']) expect(x.old.camera).not.toBe(x.back.camera ?? undefined); }
    }
    expect(fades).toBeGreaterThan(60);
  });

  it('reaches the life its speed allows soon after a move begins', () => {
    const { s, enc } = world(), obs = new Float32Array(80);
    for (let i = 0; i < 40; i++) s.frame(enc, at(i * 0.000667), obs, 'k', {} as GPUBindGroup);
    expect(s.stats.slices).toBe(8);
  });

  it('gives a held camera copies of its own, drawn once, and moves on from them without a whole march', () => {
    const { s, enc } = world(), obs = new Float32Array(80), vt = {} as GPUBindGroup, drawn: number[] = [], draw = s['draw'].bind(s);
    let i = 0; for (; i < 40; i++) s.frame(enc, at(i * 0.000667), obs, 'k', vt);
    const held = at((i - 1) * 0.000667); let k = 0;
    s['draw'] = (...a: Parameters<typeof draw>) => { drawn.push(k); draw(...a); };
    for (; k < 60; k++) s.hold(enc, held, obs, 'k', vt);
    expect(s.ready(held, 'k')).toBe(true);
    expect(drawn).toEqual([31]);
    for (; i < 60; i++) expect(s.frame(enc, at(i * 0.000667), obs, 'k', vt)).toBe(true);
  });

  it('leaves the near shells out in fast flight, keeps drawing through the change, and takes them up again', () => {
    const { s, enc } = world(), obs = new Float32Array(80), first: number[] = [], whole: number[] = []; let y = 0;
    for (let i = 0; i < 700; i++) {
      y += i > 200 && i < 450 ? 0.019 : 0.000667;
      const read = s.frame(enc, at(y), obs, 'k', {} as GPUBindGroup);
      if (!read) whole.push(i);
      if ([200, 440, 690].includes(i)) first.push(s.stats.first);
    }
    expect(first[0]).toBe(0);
    expect(first[1]).toBe(2);
    expect(first[2]).toBe(0);
    expect(whole).toEqual([]);
  });

  it('starts from nothing in one frame, with small copies, and soon has full ones', () => {
    const { s, enc, marches } = world(), obs = new Float32Array(80), vt = {} as GPUBindGroup, full = 945 * 1512;
    const start = (y: number) => {
      marches.length = 0;
      expect(s.frame(enc, at(y), obs, 'k', vt)).toBe(true);
      expect(marches.reduce((n, m) => n + m.rows * m.width, 0) - full).toBeLessThan(0.27 * full * s.shells.length);
      expect(s.shells.every(x => x.front.part === 0.5)).toBe(true);
      const used: number[] = [];
      for (let i = 1; i < 40; i++) { marches.length = 0; expect(s.frame(enc, at(y + i * 0.000667), obs, 'k', vt)).toBe(true); used.push(marches.reduce((n, m) => n + m.rows * m.width, 0) / full - 1); if (i === 20) expect(s.shells.every(x => x.front.part === 1)).toBe(true); }
      expect(Math.max(...used)).toBeLessThan(1);
    };
    start(0); start(3);
  });

  it('keeps the work of a frame bounded, and takes up a view again soon after a turn ends', () => {
    const { s, enc, marches } = world(), obs = new Float32Array(80), full = 945 * 1512; let turn = 0;
    const seen = (i: number) => { const c = at(i * 0.000667), m = cameraRotationMatrix(c), C = Math.cos(turn), S = Math.sin(turn), r = new Float64Array(9);
      for (let k = 0; k < 3; k++) { r[k] = C * m[k]! + S * m[6 + k]!; r[3 + k] = m[3 + k]!; r[6 + k] = C * m[6 + k]! - S * m[k]!; }
      return { ...c, flyQuat: mat3ToQuat(r) } as CameraState; };
    let fills = 0;
    for (let i = 0; i < 200; i++) {
      if (i >= 60 && i < 100) turn += 40 / cameraFocalPx(at(0));
      marches.length = 0; const before = s.stats.fills;
      expect(s.frame(enc, seen(i), obs, 'k', {} as GPUBindGroup)).toBe(true);
      const filled = s.stats.fills - before;
      if (i > 0) expect(marches.reduce((n, m) => n + m.rows * m.width, 0) / full - 1 - filled).toBeLessThan(0.9);
      if (i >= 125) fills += filled;
    }
    expect(fills).toBe(0);
  });
});
