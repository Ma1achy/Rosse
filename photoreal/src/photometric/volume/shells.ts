/**
 * Closure pages inside a galaxy (closure.ts has the distant camera's). Dust
 * nearer than `near` is marched every frame. Everything beyond it is read
 * from depth shells, each marched with nothing in front of it and stored by
 * direction for a camera of its own. A shell's next copy is marched a band of
 * rows a frame, for the camera predicted at the middle of its use; the farther
 * a shell, the longer a copy lasts. Shaders: dust-shells.wgsl; the marching is
 * the split kernels' own, limited to a shell (u_acc.range, u_acc.until).
 *
 * Two shells of different age are cut by spheres about different points. The
 * join belongs to the farther one: the nearer is marched up to it, and is
 * replaced whenever it is. Every shell has its own life beside that: as long as
 * the copy shown can serve, cut so that one ends where the farther one's ends.
 *
 * The radii are fixed. In fast flight the shells too near to last are left out
 * and the live march runs on to the first one kept.
 */
import { cameraFocalPx, cameraFrame, cameraRotationMatrix, type CameraState } from '../../rosse-core/camera';
import { extrapolateCamera, PLANE_FORMATS, writeObsCamera, type ClosureOptions, type Disc } from './closure';

const SHELLS_MAX = 8;
const RIM = 6;          // scene units: the last shell starts nearer than this and runs to infinity
const HISTORY = 8;
/** What a texel of a shell is stored in, and its bytes: light, column, depths. The words of the shader's pack_main follow this order. */
const STORES: readonly (readonly [GPUTextureFormat, number])[] = [['rgb9e5ufloat', 4], ['r16float', 2], ['rg8unorm', 2]];
const QUICK = 0.5;      // image size of the copies made in one frame when there are none to use, marched at today's step
const QUICK_SCALE = 0.8; // wider than others: the motion after a start is not known yet
const QUICK_FRAMES = 12; // and how soon full ones have taken their place
const STILL = 32;       // frames a held camera takes to prepare its own
const CUT = 0.6;        // radians in one frame that are a new view, not a turn
const LEAST = 5;         // frames: no copy is made faster than this unless it is used up sooner at this speed, or a frame's work has no bound
const LOST = 8;          // the same for a copy a turn has left behind: only the rays it lacks are marched meanwhile
const WORN = 1.4;       // use of a copy (age) up to which a late replacement is waited for
const TURN = 16;        // frames a copy should last in a turn: it is made wider for that
const CAM = 12, SHELL = CAM + 4, HEAD = CAM + 4 + 4 + 4 + 4;
const U_FLOATS = HEAD + SHELL * SHELLS_MAX * 2; // the copies read, and those fading out

export interface ShellHost {
  code: string;
  marchBg: (obs: GPUBuffer, acc: GPUBuffer, froxel: GPUTexture, out: GPUTexture[], prev: GPUTexture[]) => GPUBindGroup;
  froxelBg: (obs: GPUBuffer, acc: GPUBuffer, froxel: GPUTexture) => GPUBindGroup;
  froxelPipe: GPUComputePipeline;
  /** The split kernels over rows [y0, y0 + rows) of a plane `width` wide. */
  march: (pass: GPUComputePassEncoder, bg: GPUBindGroup, y0: number, rows: number, width: number, walk: boolean) => void;
  mean: GPUTexture[]; half: GPUTexture[]; depth: GPUTexture;
  frameFroxel: GPUTexture; frameFroxelBg: GPUBindGroup; frameObs: GPUBuffer;
  froxelTile: number;
  /** This frame's point of the sample sequence. */
  jitter: (i: number) => [number, number, number];
}

/** Inner radii of n shells from `near` outwards, in equal ratios: motion inside a shell then spreads less the farther it is. */
export const shellRadii = (near: number, n: number): number[] => Array.from({ length: n }, (_, j) => near * (RIM / near) ** (j / n));
/** The first of equal parts of `left` frames, each of about `span`: up to a third longer, so that none is much shorter. */
const cut = (left: number, span: number) => Math.ceil(left / Math.max(1, Math.min(Math.ceil(left / span - 0.35), Math.floor(left / Math.max(2, 0.6 * span)))));

/** On its way out of the galaxy the camera's rays no longer start at one eye: no shells then. */
const away = (c: CameraState) => cameraFrame(c).shift !== 0;

// What a ray of the dust walk costs: a constant, and its way through the thin layer that holds most of the dust. Fitted to the
// times of a held camera's bands at the Sun (tools/closure-cache/start.js): with a layer as thick as the gas its middle bands took five times the others.
export const ROW_COST = { empty: 0.05, half: 0.02, power: 0.3 }; // layer half-thickness in a disc's own units
/**
 * Rows of a copy done after each of its frames, so that each frame costs about the same: seen from inside a disc a few rows
 * hold most of the dust. Even numbers, at most `cap` a frame. The shell is what lies between r0 and r1 from the camera.
 */
export function rowPlan(camera: CameraState, scale: number, r0: number, r1: number, discs: readonly Disc[], high: number, slices: number, cap: number, cost = ROW_COST): number[] {
  const m = cameraRotationMatrix(camera), eye = cameraFrame(camera).eye, focal = cameraFocalPx(camera) * scale, Y = 64, X = 12, sum = [0];
  for (let y = 0; y < Y; y++) {
    let c = 0;
    for (let x = 0; x < X; x++) {
      const u = ((x + 0.5) / X - 0.5) * camera.width / focal, v = ((y + 0.5) / Y - 0.5) * camera.height / focal, l = 1 / Math.hypot(u, v, 1);
      const d = [0, 1, 2].map(i => (m[i]! * u + m[3 + i]! * v - m[6 + i]!) * l);
      c += cost.empty;
      for (const g of discs) {
        const n = g.rotation.slice(6, 9), dot = (a: readonly number[]) => a.reduce((t, q, i) => t + q * n[i]!, 0), z = dot(eye.map((q, i) => q - g.centre[i]!)), k = dot(d);
        const a = (-Math.sign(k || 1) * cost.half * g.scale - z) / (k || 1e-9), b = (Math.sign(k || 1) * cost.half * g.scale - z) / (k || 1e-9);
        c += Math.max(0, Math.min(b, r1) - Math.max(a, r0)) ** cost.power;
      }
    }
    sum.push(sum[y]! + c);
  }
  const rows: number[] = []; let at = 0, y = 0;
  for (let i = 1; i <= slices; i++) {
    const want = sum[Y]! * i / slices;
    while (at < Y - 1 && sum[at + 1]! < want) at++;
    const to = i === slices ? high : 2 * Math.round(high * (at + (want - sum[at]!) / Math.max(sum[at + 1]! - sum[at]!, 1e-30)) / Y / 2);
    y = Math.min(high, y + cap, Math.max(y, to, high - cap * (slices - i)));
    rows.push(y);
  }
  return rows;
}

const stepOf = (o: ClosureOptions, j: number) => o.shellSteps[Math.min(j, o.shellSteps.length - 1)] ?? 1;

/** One stored copy of a shell. */
interface Copy { camera: CameraState | null; layer: number; /** Image scale: below 1 it is wider than the frame. */ scale: number;
  /** Travel against the shell's distance it was made for. */
  travel: number;
  /** Part of the store it fills, each way. */
  part: number;
  /** Made at a cold start, to be replaced as soon as can be. */
  quick?: boolean }
interface Shell { radius: number; front: Copy; back: Copy; /** The copy shown before `front`, while that fades in. */ old: Copy; /** The frame from which `back` is shown. */ due: number; /** Frames it is then shown for. */ use: number; done: number; slices: number; /** Rows done after each slice. */ rows: number[]; half: boolean; w: number; h: number; pitch: number;
  obs: GPUBuffer; acc: GPUBuffer; accFroxel: GPUBuffer; froxel: GPUTexture; packU: GPUBuffer; words: GPUBuffer;
  march: GPUBindGroup; light: GPUBindGroup; pack: GPUBindGroup }

export class ClosureShells {
  readonly shown: GPUTexture[];
  /** The scene's discs: rotation (rows, the last its normal), scale and centre. */
  discs: Disc[] = [];
  readonly stats = { frames: 0, whole: 0, pages: 0, fills: 0, points: 1, slices: 0, first: 0 };
  readonly shells: Shell[];
  private history: CameraState[] = [];
  private key = '';
  /** Frames counted, and whether the copies under way belong to one plan. */
  private clock = 0; private planned = false;
  private scale = 1;
  /** The nearest shell kept at this speed, and the travel against its distance a copy may have. */
  private base = 0; private travel: number;
  /** The shells replaced at the last change, and the frames their old copies still show. */
  private changed = new Set<Shell>(); private fading = 0; private faded = 1;
  private readonly n: number;
  private readonly full: number; // shells stored at full size; the rest at half
  private readonly tex: GPUTexture[];
  private readonly accNear: GPUBuffer; private readonly accFill: GPUBuffer; private readonly readU: GPUBuffer;
  private readonly nearBg: GPUBindGroup; private readonly fillBg: GPUBindGroup;
  private readonly packPipe: GPUComputePipeline; private readonly coverPipe: GPUComputePipeline; private readonly readPipe: GPUComputePipeline; private readonly tentPipe: GPUComputePipeline;
  private readonly readBg0: GPUBindGroup; private readonly readBg1: GPUBindGroup; private readonly coverBg: GPUBindGroup[]; private readonly tentBg: GPUBindGroup[];

  constructor(private readonly dev: GPUDevice, private readonly w: number, private readonly h: number, private readonly host: ShellHost, readonly options: ClosureOptions) {
    this.travel = options.maxTravel;
    const n = this.n = Math.min(SHELLS_MAX, Math.max(1, options.shells)), full = this.full = Math.min(n, Math.max(1, options.fullShells));
    const uniform = (size: number) => dev.createBuffer({ size, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    const use = GPUTextureUsage.STORAGE_BINDING | GPUTextureUsage.TEXTURE_BINDING;
    this.shown = PLANE_FORMATS.map((format, i) => dev.createTexture({ label: `dust planes ${i}`, size: [w, h], format, usage: use | GPUTextureUsage.COPY_DST | GPUTextureUsage.COPY_SRC }));
    const w2 = Math.ceil(w / 2), h2 = Math.ceil(h / 2);
    const store = (half: boolean, layers: number) => STORES.map(([format]) => dev.createTexture({ label: `shell ${format}`, format, size: half ? [w2, h2, 3 * Math.max(1, layers)] : [w, h, 3 * layers],
      usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST }));
    this.tex = [...store(false, full), ...store(true, n - full)];
    const [a, b, c] = host.jitter(0), T = host.froxelTile;
    const acc = (tile: number, step: number, walk: number[], part = 0) => { const x = uniform(80); dev.queue.writeBuffer(x, 0, Float32Array.of(a, b, c, 1, 0.12, step, tile, part, ...new Array<number>(8).fill(0), ...walk)); return x; };
    this.accNear = acc(T, options.nearStep, options.walkNear); this.accFill = acc(T, options.walkFill.length ? 1 : options.nearStep, options.walkFill, -1); this.readU = uniform(U_FLOATS * 4);
    const module = dev.createShaderModule({ code: host.code, label: 'dust shells' });
    const pipe = (entryPoint: string) => dev.createComputePipeline({ layout: 'auto', compute: { module, entryPoint } });
    this.packPipe = pipe('pack_main'); this.coverPipe = pipe('cover'); this.readPipe = pipe('draw_frame'); this.tentPipe = pipe('near_main');
    const bg = (layout: GPUBindGroupLayout, e: [number, GPUBindingResource][]) => dev.createBindGroup({ layout, entries: e.map(([binding, resource]) => ({ binding, resource })) });
    const views = (first: number, t: GPUTexture[]) => t.map((x, i): [number, GPUBindingResource] => [first + i, x.createView()]);
    const F = host.frameFroxel;
    this.shells = Array.from({ length: n }, (_, j) => {
      const half = j >= full, sw = half ? w2 : w, sh = half ? h2 : h, pitch = Math.ceil(sw / 128) * 128, layer = 3 * (half ? j - full : j), copy = (i: number): Copy => ({ camera: null, layer: layer + i, scale: 1, travel: options.maxTravel, part: 1 });
      const obs = uniform(304), x = acc(half ? T / 2 : T, 1, options.walkFill), accFroxel = acc(half ? T / 2 : T, 1, []), packU = uniform(U_FLOATS * 4);
      const froxel = dev.createTexture({ label: 'shell froxel', dimension: '3d', format: 'rgba16float', size: [F.width, F.height, F.depthOrArrayLayers], usage: use });
      const words = dev.createBuffer({ label: 'shell texels', size: 8 * pitch * this.bandRows(sh, options.minFrames), usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC });
      return { radius: 0, front: copy(0), back: copy(1), old: copy(2), due: 0, use: 1, done: 0, slices: 1, rows: [], half, w: sw, h: sh, pitch, obs, acc: x, accFroxel, froxel, packU, words,
        march: host.marchBg(obs, x, froxel, host.mean, host.half), light: host.froxelBg(obs, accFroxel, froxel),
        pack: bg(this.packPipe.getBindGroupLayout(0), [[0, { buffer: packU }], ...views(1, [...host.mean, host.depth]), [5, { buffer: words }]]) };
    });
    this.nearBg = host.marchBg(host.frameObs, this.accNear, F, host.mean, host.half);
    this.fillBg = host.marchBg(host.frameObs, this.accFill, F, host.mean, this.shown);
    this.readBg0 = bg(this.readPipe.getBindGroupLayout(0), [[0, { buffer: this.readU }], ...views(1, host.half)]);
    this.tentBg = [bg(this.tentPipe.getBindGroupLayout(0), [[0, { buffer: this.readU }], ...views(1, host.mean)]), bg(this.tentPipe.getBindGroupLayout(1), views(7, host.half))];
    const linear = dev.createSampler({ magFilter: 'linear', minFilter: 'linear' });
    this.readBg1 = bg(this.readPipe.getBindGroupLayout(1), [...this.tex.map((t, i): [number, GPUBindingResource] => [i, t.createView({ dimension: '2d-array' })]), [6, linear], ...views(7, this.shown), ...views(10, host.mean)]);
    this.coverBg = [bg(this.coverPipe.getBindGroupLayout(0), [[0, { buffer: this.readU }]]), bg(this.coverPipe.getBindGroupLayout(1), [[9, this.shown[2]!.createView()]])];
  }

  /** Rows a slice marches. */
  private bandRows(h: number, slices: number): number { return 2 * Math.ceil(h / slices / 2); }
  /** Bytes of the stores, the planes and the buffers between them. */
  get bytes(): number {
    return 32 * this.w * this.h + this.tex.reduce((s, t, i) => s + STORES[i % STORES.length]![1] * t.width * t.height * t.depthOrArrayLayers, 0)
      + this.shells.reduce((s, x) => s + x.words.size + 8 * x.froxel.width * x.froxel.height * x.froxel.depthOrArrayLayers, 0);
  }
  destroy(): void {
    for (const t of [...this.shown, ...this.tex, ...this.shells.map(s => s.froxel)]) t.destroy();
    for (const b of [this.accNear, this.accFill, this.readU, ...this.shells.flatMap(s => [s.obs, s.acc, s.accFroxel, s.packU, s.words])]) b.destroy();
  }
  reset(): void { for (const s of this.shells) s.front.camera = s.back.camera = s.old.camera = null; this.fading = 0; this.history = []; this.planned = false; }
  note(camera: CameraState): void {
    this.history.push(structuredClone(camera));
    if (this.history.length > HISTORY + 1) this.history.shift();
  }

  /** After a sudden change of speed only the last frame tells where the camera goes; after a jump or a cut, nothing does. */
  private forget(camera: CameraState): void {
    const last = this.history.at(-1), first = this.history[0], n = this.history.length - 1;
    if (!last || !first) return;
    const step = (a: CameraState, b: CameraState) => { const x = cameraFrame(a).eye, y = cameraFrame(b).eye; return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]); };
    const now = step(last, camera), mean = step(first, last) / Math.max(n, 1), rim = shellRadii(this.options.near, this.n)[this.n - 1]!;
    if (now > 2 * this.options.fastTravel * rim / this.options.shellFrames || this.turn(last, camera) > CUT) { this.history = []; return; }
    if (n < 1) return;
    // The copies under way are for places the camera will not reach.
    if (now > 2 * mean + 1e-9 || mean > 2 * now + 1e-9) { this.history = [last]; this.planned = false; return; }
    // Nor those a turn, begun or ended since, takes it past.
    const from = Math.min(n, 3), lately = this.history[n + 1 - from]!;
    if (this.planned && this.shells.some(s => s.back.camera && s.done < s.slices && this.turned(s.back, extrapolateCamera(lately, camera, (s.slices - s.done) / from)) > 2)) { this.history = [last]; this.planned = false; }
  }
  /** How far a copy is used up at `b`: 1 is the end of its life. Travel against its distance (in fast flight more is allowed), turn against what its rim holds. */
  private age(copy: Pick<Copy, 'camera' | 'scale' | 'travel'>, b: CameraState, radius: number, turn = 1): number {
    const a = copy.camera!, x = cameraFrame(a).eye, y = cameraFrame(b).eye;
    const rim = (1 / copy.scale - 1) * b.width / 2 / cameraFocalPx(b);
    return Math.max(Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]) / (Math.max(copy.travel, this.travel) * radius), turn * this.turn(a, b) / Math.max(rim, 1e-6),
      Math.abs(Math.log(cameraFocalPx(a) / cameraFocalPx(b))) / this.options.maxZoom);
  }
  /** Turn from a copy's camera against what its rim holds. */
  private turned(copy: Copy, b: CameraState): number { return this.turn(copy.camera!, b) / Math.max((1 / copy.scale - 1) * b.width / 2 / cameraFocalPx(b), 1e-6); }
  /** Turn between two cameras as the picture sees it, in radians at its edge. */
  private turn(a: CameraState, b: CameraState): number {
    const p = cameraRotationMatrix(a), q = cameraRotationMatrix(b), d = (i: number) => Math.hypot(p[i]! - q[i]!, p[i + 1]! - q[i + 1]!, p[i + 2]! - q[i + 2]!);
    return d(6) + 0.5 * d(0);
  }

  private uniforms(to: GPUBuffer, now: CameraState, obs: Float32Array, first: number, copy: (s: Shell) => Copy, rows = [0, 0, 0, 0], old = 0): void {
    const f = new Float32Array(U_FLOATS), u = new Uint32Array(f.buffer), eye = cameraFrame(now).eye;
    const row = (c: CameraState, s: number, part = 1) => { const r = cameraRotationMatrix(c); return [r[0]!, r[1]!, r[2]!, c.width / 2 * part, r[3]!, r[4]!, r[5]!, c.height / 2 * part, r[6]!, r[7]!, r[8]!, cameraFocalPx(c) * s * part]; };
    f.set(row(now, 1));
    f.set([obs[36]!, obs[37]!, obs[38]!, obs[29]!], CAM);
    u.set([this.w, this.h, this.n, this.full], CAM + 4);
    u[CAM + 8] = first;
    u.set(rows, CAM + 12);
    f[CAM + 11] = old;
    for (const set of old > 0 ? [0, 1] : [0]) this.shells.forEach((s, j) => {
      const c = set ? this.before(s) : copy(s), at = HEAD + SHELL * (j + SHELLS_MAX * set);
      if (!c.camera) return;
      const e = cameraFrame(c.camera).eye;
      f.set(row(c.camera, c.scale, c.part), at); f.set([eye[0] - e[0], eye[1] - e[1], eye[2] - e[2], s.radius], at + CAM);
      u[CAM + 9 + set]! |= (c.layer % 3) << (2 * j);
    });
    this.dev.queue.writeBuffer(to, 0, f);
  }
  /** Begin the next copy of shell j for `camera`; `behind` is the copy of the next shell that will be shown with it. */
  private start(j: number, camera: CameraState, slices: number, behind: Copy | null, obs: Float32Array, k = this.options.shellScale, part = 1, quick = false): void {
    const s = this.shells[j]!, q = this.dev.queue, o = obs.slice(), eye = cameraFrame(camera).eye;
    s.back.camera = structuredClone(camera); s.back.scale = k; s.back.travel = this.travel; s.back.part = part; s.back.quick = quick; s.slices = slices; s.done = 0;
    const high = Math.min(s.h, 2 * Math.ceil(s.h * part / 2));
    s.rows = rowPlan(camera, k, s.radius, this.shells[j + 1]?.radius ?? 2 * RIM, this.discs, high, slices, s.words.size / 8 / s.pitch);
    writeObsCamera(o, camera);
    o[11]! *= k; o[49]! *= k;
    if (part < 1) for (const i of [3, 7, 11, 49]) o[i]! *= part;
    if (s.half) for (const i of [3, 7, 11, 24, 25, 49]) o[i]! *= 0.5;
    q.writeBuffer(s.obs, 0, o.buffer as ArrayBuffer, o.byteOffset, o.byteLength);
    q.writeBuffer(s.acc, 20, Float32Array.of(quick ? 1 : Math.min(1, Math.max(stepOf(this.options, j), 1 / (this.options.shellWork * slices)))));
    q.writeBuffer(s.acc, 32, Float32Array.of(...eye, -s.radius, ...(behind?.camera ? [...cameraFrame(behind.camera).eye, this.shells[j + 1]!.radius] : [0, 0, 0, 0])));
  }
  /** March the next band of rows of every shell with a copy under way. */
  private build(enc: GPUCommandEncoder, vt: GPUBindGroup, camera: CameraState, obs: Float32Array): void {
    const pass = enc.beginComputePass(), copies: (() => void)[] = [];
    this.shells.forEach((s, j) => {
      if (!s.back.camera || s.done >= s.slices) return;
      if (s.done === 0) {
        pass.setPipeline(this.host.froxelPipe); pass.setBindGroup(0, s.light); pass.setBindGroup(1, vt);
        pass.dispatchWorkgroups(Math.ceil(s.froxel.width / 8), Math.ceil(s.froxel.height / 8), s.froxel.depthOrArrayLayers);
      }
      const high = Math.min(s.h, 2 * Math.ceil(s.h * s.back.part / 2)), wide = Math.ceil(s.w * s.back.part);
      const y0 = s.rows[s.done - 1] ?? 0, rows = s.rows[s.done]! - y0;
      s.done++;
      if (rows <= 0) return;
      // Two rows more either side, for the tent.
      const a = Math.max(0, y0 - 2), b = Math.min(high, y0 + rows + 2);
      this.host.march(pass, s.march, a, b - a, wide, this.options.walkFill.length > 0);
      this.uniforms(s.packU, camera, obs, 0, x => x.back, [y0, rows, j, s.pitch]);
      pass.setPipeline(this.packPipe); pass.setBindGroup(0, s.pack);
      pass.dispatchWorkgroups(Math.ceil(wide / 8), Math.ceil(rows / 8));
      const layer = s.back.layer;
      copies.push(() => {
        let at = 0;
        STORES.forEach(([, size], i) => {
          enc.copyBufferToTexture({ buffer: s.words, offset: at * rows * s.pitch, bytesPerRow: s.pitch * size, rowsPerImage: rows }, { texture: this.tex[(s.half ? STORES.length : 0) + i]!, origin: [0, y0, layer] }, [wide, rows, 1]);
          at += size;
        });
      });
    });
    pass.end();
    for (const c of copies) c();
  }
  private swap(s: Shell): void { const free = s.old; s.old = s.front; s.front = s.back; s.back = free; free.camera = null; this.stats.pages++; }
  /** The copy of a shell that was shown before the last change. */
  private before(s: Shell): Copy { return this.changed.has(s) && s.old.camera ? s.old : s.front; }
  /** The nearest shell from which on every one can still be read; n when none can. A turn costs only the rays that enter, until most do. */
  private usable(camera: CameraState): number {
    let j = this.n;
    while (j > 0) { const s = this.shells[j - 1]!; if (!s.front.camera || this.age(s.front, camera, s.radius, 0.3) > WORN + 0.3) break; j--; }
    return j;
  }

  frame(enc: GPUCommandEncoder, camera: CameraState, obs: Float32Array, key: string, vt: GPUBindGroup): boolean {
    if (away(camera)) { this.reset(); return false; }
    this.forget(camera);
    const known = this.history.length > 0;
    if (!known) this.note(camera);
    const o = this.options, last = this.history.at(-1), first = this.history[0], before = this.history.length;
    if (known) this.note(camera);
    if (this.key !== key) { for (const s of this.shells) s.front.camera = s.back.camera = s.old.camera = null; this.fading = 0; this.planned = false; this.key = key; }
    if (!last || !first || last.width !== camera.width || last.height !== camera.height) return false;
    const ahead = (k: number) => extrapolateCamera(first, camera, k / before);
    const t = ++this.clock, radii = shellRadii(o.near, this.n), least = LEAST;
    if (this.fading > 0) this.fading--;
    const ready = this.planned ? this.shells.filter(s => s.back.camera && s.due <= t) : [], event = ready.length > 0;
    if (event) {
      this.changed = new Set(ready);
      for (const s of ready) this.swap(s);
      // One left out ended at the copy that has gone.
      this.shells.forEach((s, j) => { if (!this.changed.has(s) && this.changed.has(this.shells[j + 1]!)) s.front.camera = null; });
    }
    const held = this.usable(camera), cold = held === this.n;
    // A copy that would be used up well before the next is ready: all are planned anew.
    if (cold || event && this.shells.some(s => s.back.camera && s.front.camera && s.due - t > least && this.age(s.front, ahead(s.due - t), s.radius, 0.3) > WORN + 0.2)) this.planned = false;
    if (event || !this.planned) {
      if (!this.planned) for (const s of this.shells) s.back.camera = null;
      this.planned = true;
      if (this.shells.some((s, j) => s.radius !== radii[j])) this.shells.forEach((s, j) => { s.radius = radii[j]!; s.front.camera = null; });
      // A copy lives from one end of its reach to the other.
      // In a fast turn the copies are made wider, and so coarser, to last: the picture is smeared by then.
      const turn = Math.max(this.turn(camera, ahead(1)), 1e-9), half = camera.width / 2 / cameraFocalPx(camera);
      const scale = this.scale = Math.min(o.shellScale, Math.max(o.minScale, half / (half + turn * TURN / 2)));
      const rim = 2 * (1 / scale - 1) * half / turn, x = cameraFrame(camera).eye, y = cameraFrame(ahead(1)).eye;
      const step = Math.max(Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]), 1e-12);
      // The nearest shell that lasts shellFrames within fastTravel; its copies last as long as maxTravel allows, but no less.
      const found = radii.findIndex(r => 2 * o.fastTravel * r / step >= o.shellFrames), target = found < 0 ? this.n - 1 : found;
      // Slowing down, the nearer shells come one after another, the farthest first: each shortens the part marched every frame.
      const base = this.base = cold ? target : Math.max(target, held - 1);
      const flight = Math.max(o.shellFrames, 2 * o.maxTravel * radii[base]! / step);
      this.travel = Math.max(o.maxTravel, flight * step / (2 * radii[base]!));
      const want = radii.map(r => Math.max(o.minFrames, Math.floor(Math.min(o.maxFrames, rim, flight * r / radii[base]!))));
      // Wide enough for the parallax of its nearest content over the frames it is used, half before its middle and half after; the picture's corners see it larger.
      const wide = (j: number, use: number) => Math.min(this.scale, cold ? QUICK_SCALE : 1, Math.max(o.minScale, half / (1.03 * half + step * use / 2 / radii[j]! * (1 + 1.4 * half * half))));
      for (let j = 0; j < target; j++) this.shells[j]!.back.camera = null;
      for (let j = this.n - 1; j >= base; j--) {
        const s = this.shells[j]!, next = this.shells[j + 1], f = s.front;
        if (s.back.camera) continue;
        // Made while the copy shown still serves, but never so fast that the work of a frame has no bound: that one may run past its reach for a few frames instead.
        let span = cold ? 0 : Math.min(want[j]!, f.quick ? QUICK_FRAMES : o.maxFrames);
        const floor = Math.min(span, f.camera && !this.holds(s, ahead(least)) && this.age(f, ahead(LOST), s.radius, 0.3) < WORN + 0.3 ? LOST : least), left = next ? next.due - t : span;
        if (!f.camera) span = floor;
        else while (span > floor && (!this.holds(s, ahead(span)) || this.age(f, ahead(span), s.radius, 0.3) > WORN)) span = Math.max(floor, Math.floor(span * 0.8));
        if (left > 0) span = cut(left, span);
        s.due = t + span;
        const shown = next ? next.due > s.due ? next.due - s.due : next.use : 0;
        const use = s.use = cold ? Math.min(want[j]!, QUICK_FRAMES) : shown ? cut(shown, want[j]!) : want[j]!;
        this.start(j, ahead(span + (use - 1) / 2), Math.max(span, 1), next ? next.due === s.due ? next.back : next.front : null, obs, wide(j, use), cold ? QUICK : 1, cold);
      }
      this.stats.slices = this.shells[base]!.slices;
      if (event) {
        this.fading = this.shells.every((s, j) => j < base || this.before(s).camera) ? Math.max(0, Math.min(o.fade, Math.min(...this.shells.slice(base).map(s => s.due)) - t - 1)) : 0;
        this.faded = this.fading + 1;
      }
    }
    this.build(enc, vt, camera, obs);
    if (cold) { this.fading = 0; this.planned = false; for (const s of this.shells) if (s.back.camera) this.swap(s); else s.front.camera = null; }
    const from = this.usable(camera);
    this.stats.first = from;
    if (from === this.n) { this.stats.whole++; return false; }
    this.stats.frames++;
    this.draw(enc, camera, obs, vt, from);
    return true;
  }
  /** The live part just marched, from `mean` to `half`. */
  private tent(pass: GPUComputePassEncoder): void {
    pass.setPipeline(this.tentPipe); this.tentBg.forEach((g, i) => pass.setBindGroup(i, g));
    pass.dispatchWorkgroups(Math.ceil(this.w / 8), Math.ceil(this.h / 8));
  }
  private draw(enc: GPUCommandEncoder, camera: CameraState, obs: Float32Array, vt: GPUBindGroup, from = 0): void {
    const host = this.host, s = this.shells[from]!;
    // The farther out the live march goes, the faster the flight and the longer its steps.
    this.dev.queue.writeBuffer(this.accNear, 20, Float32Array.of(Math.min(1, this.options.nearStep * s.radius / this.options.near)));
    // While old copies fade out the live march's end moves from their sphere to the new ones'.
    const old = from === this.base ? this.fading / this.faded : 0, end = cameraFrame(s.front.camera!).eye, was = cameraFrame(this.before(s).camera!).eye;
    const ball = end.map((x, i) => x + old * (was[i]! - x));
    this.dev.queue.writeBuffer(this.accNear, 32, Float32Array.of(...ball, s.radius));
    this.dev.queue.writeBuffer(this.accFill, 32, Float32Array.of(...ball, -s.radius));
    this.uniforms(this.readU, camera, obs, from, x => x.front, [this.options.cubic ? 1 : 0, 0, 0, 0], old);
    const pass = enc.beginComputePass(), gx = Math.ceil(this.w / 8), gy = Math.ceil(this.h / 8), F = host.frameFroxel;
    pass.setPipeline(host.froxelPipe); pass.setBindGroup(0, host.frameFroxelBg); pass.setBindGroup(1, vt);
    pass.dispatchWorkgroups(Math.ceil(F.width / 8), Math.ceil(F.height / 8), F.depthOrArrayLayers);
    host.march(pass, this.nearBg, 0, this.h, this.w, this.options.walkNear.length > 0);
    this.tent(pass);
    if (!this.covers(camera, from)) {
      this.stats.fills++;
      pass.setPipeline(this.coverPipe); this.coverBg.forEach((g, i) => pass.setBindGroup(i, g));
      pass.dispatchWorkgroups(gx, gy);
      host.march(pass, this.fillBg, 0, this.h, this.w, this.options.walkFill.length > 0);
    }
    pass.setPipeline(this.readPipe); pass.setBindGroup(0, this.readBg0); pass.setBindGroup(1, this.readBg1);
    pass.dispatchWorkgroups(gx, gy);
    pass.end();
  }
  /** The shells hold every ray of this camera: its corners decide. */
  private covers(camera: CameraState, from: number): boolean { return this.shells.slice(from).every(s => this.holds(s, camera)); }
  private holds(s: Shell, camera: CameraState): boolean {
    const r = cameraRotationMatrix(camera), f = cameraFocalPx(camera), e = cameraFrame(camera).eye;
    const p = s.front.camera!, m = cameraRotationMatrix(p), F = cameraFocalPx(p) * s.front.scale, g = cameraFrame(p).eye, off = e.map((x, i) => x - g[i]!);
    for (const x of [-1, 1]) for (const y of [-1, 1]) for (const R of [s.radius, 1e6]) {
      const ax = x * camera.width / 2 / f, ay = y * camera.height / 2 / f, d = [0, 1, 2].map(i => (r[i]! * ax + r[3 + i]! * ay - r[6 + i]!) * R / Math.hypot(ax, ay, 1) + off[i]!);
      const dot = (k: number) => d[0]! * m[k]! + d[1]! * m[k + 1]! + d[2]! * m[k + 2]!, z = -dot(6);
      if (z <= 0 || Math.abs(F * dot(0) / z) > camera.width / 2 - 8 || Math.abs(F * dot(3) / z) > camera.height / 2 - 8) return false;
    }
    return true;
  }

  /** A held camera has shells of its own, so the next move starts without a whole march. */
  ready(camera: CameraState, key: string): boolean {
    return away(camera) || this.key === key && this.shells.every(s => s.front.camera && this.age(s.front, camera, s.radius) < 0.05);
  }
  still(enc: GPUCommandEncoder, camera: CameraState, obs: Float32Array, key: string, vt: GPUBindGroup): void {
    if (away(camera) || this.ready(camera, key)) return;
    this.whole(enc, camera, obs, key, vt, STILL);
  }
  /** A frame of a held camera: the picture stays as it is until copies of its own are whole, and is then drawn from them. */
  hold(enc: GPUCommandEncoder, camera: CameraState, obs: Float32Array, key: string, vt: GPUBindGroup): boolean {
    if (away(camera)) return false;
    if (this.ready(camera, key)) return true;
    this.whole(enc, camera, obs, key, vt, STILL);
    if (this.ready(camera, key)) this.draw(enc, camera, obs, vt);
    return true;
  }
  /** One of `slices` steps of copies of every shell for one camera. */
  whole(enc: GPUCommandEncoder, camera: CameraState, obs: Float32Array, key: string, vt: GPUBindGroup, slices: number): void {
    const begun = !this.planned && this.key === key && this.shells.every(s => s.back.camera && s.slices === slices && this.age(s.back, camera, s.radius) < 0.01);
    if (!begun) {
      this.key = key; this.planned = false;
      const radii = shellRadii(this.options.near, this.n);
      this.shells.forEach((s, j) => { if (s.radius !== radii[j]) { s.radius = radii[j]!; s.front.camera = null; } });
      for (let j = this.n - 1; j >= 0; j--) this.start(j, camera, slices, this.shells[j + 1]?.back ?? null, obs);
    }
    this.build(enc, vt, camera, obs);
    if (this.shells[0]!.done === slices) { for (const s of this.shells) this.swap(s); this.fading = 0; }
  }
}
