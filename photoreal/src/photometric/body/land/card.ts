/** Makes pages of ground on the graphics card from their coarser pages (body/make-passes.wgsl), several generations in one go. */
import makeWgsl from '../../../shaders/photometric/body/make.wgsl?raw';
import passesWgsl from '../../../shaders/photometric/body/make-passes.wgsl?raw';
import { resolveWgslModule } from '../../gpu/wgsl-modules';
import { STORE } from './cube';
import { ACROSS, JOB_WORDS, gradients, makeJob, wholeLevel, writeJob, type MakeJob } from './make';
import type { World } from './relief';
import type { PageName } from './table';

export const makeCode = () => resolveWgslModule('body/make-passes.wgsl', { 'body/make-passes.wgsl': passesWgsl, 'body/make.wgsl': makeWgsl });
/** Pages in one go, and words of make-passes.wgsl: MADE, WORK, ROW, PLANE; bytes of a page's state. */
export const AT_ONCE = 64;
const MADE = 52544, CRATER = 12, CRATERS = 1024, FOLDS = 40, WORK = 16, ROW = 128, PLANE = ROW * STORE, HEAD = 16, STATE = 16 * ACROSS * ACROSS;
const PASSES = ['list', 'before_page', 'fold', 'refine_page', 'lay', 'name'] as const;

/** What a page's making says of it, km over the sphere: with all that finer pages can add. */
export interface MadeOf { name: PageName; low: number; high: number }
/** One world on the card: its table of what weather leaves, and the lowest level that is made here. */
export interface CardWorld { w: World; first: number; weathered: GPUBuffer }
interface Planned { name: PageName; job: MakeJob; go: number; slot: number }

export class CardMaker {
  private readonly pipes: Record<typeof PASSES[number], GPUComputePipeline>;
  private readonly state: GPUBuffer; private readonly jobs: GPUBuffer; private readonly ways: GPUBuffer; private readonly craters: GPUBuffer; private readonly counts: GPUBuffer; private readonly work: GPUBuffer; private readonly made: GPUBuffer;
  private readonly batches: { buffer: GPUBuffer; bind: GPUBindGroup }[]; private readonly groups = new Map<GPUBuffer, GPUBindGroup>();
  /** Slots of the states by page, the longest unused first. */
  private readonly slots = new Map<string, number>(); private readonly free: number[];
  private readonly layout: GPUBindGroupLayout;
  readonly bytes: number;

  /** `states`: how many pages' states are held, 83 KB each: only pages with a state can have finer ones made. */
  constructor(private readonly device: GPUDevice, readonly states = 1085) {
    const S = GPUBufferUsage.STORAGE, D = GPUBufferUsage.COPY_DST, make = (label: string, size: number, usage: number) => device.createBuffer({ label: `ground maker ${label}`, size, usage });
    const module = device.createShaderModule({ label: 'ground maker', code: makeCode() }), C = GPUShaderStage.COMPUTE;
    this.layout = device.createBindGroupLayout({ entries: Array.from({ length: 8 }, (_, binding) => ({ binding, visibility: C, buffer: { type: ([0, 1, 5].includes(binding) ? 'read-only-storage' : 'storage') as GPUBufferBindingType } })) });
    const one = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: C, buffer: { type: 'uniform' } }] }), layout = device.createPipelineLayout({ bindGroupLayouts: [this.layout, one] });
    this.pipes = Object.fromEntries(PASSES.map(entryPoint => [entryPoint, device.createComputePipeline({ label: `ground maker ${entryPoint}`, layout, compute: { module, entryPoint } })])) as typeof this.pipes;
    this.state = make('state', states * STATE, S | D | GPUBufferUsage.COPY_SRC);
    this.jobs = make('jobs', 4 * JOB_WORDS * AT_ONCE, S | D);
    this.ways = make('gradients', 4 * 768, S | D); device.queue.writeBuffer(this.ways, 0, gradients());
    this.craters = make('craters', 4 * CRATER * CRATERS * AT_ONCE, S | D);
    this.counts = make('counts', 4 * AT_ONCE, S | D);
    this.work = make('work', 4 * WORK * AT_ONCE, S | D);
    this.made = make('made', 4 * MADE * AT_ONCE, S | GPUBufferUsage.COPY_SRC);
    this.batches = Array.from({ length: 32 }, () => { const buffer = make('batch', 16, GPUBufferUsage.UNIFORM | D); return { buffer, bind: device.createBindGroup({ layout: one, entries: [{ binding: 0, resource: { buffer } }] }) }; });
    this.free = Array.from({ length: states }, (_, k) => states - 1 - k);
    this.bytes = [this.state, this.jobs, this.ways, this.craters, this.counts, this.work, this.made].reduce((a, b) => a + b.size, 0);
  }
  world(w: World): CardWorld {
    const data = Float32Array.from(w.weathered), weathered = this.device.createBuffer({ label: 'ground maker weather', size: data.byteLength, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
    this.device.queue.writeBuffer(weathered, 0, data);
    return { w, first: wholeLevel(w.radiusM), weathered };
  }
  private key = (n: PageName) => `${n.ball}/${n.face}/${n.level}/${n.i}/${n.j}`;
  has(n: PageName): boolean { return this.slots.has(this.key(n)); }
  /** A slot for a page's state: the longest unused gives way, unless `kept` holds it. */
  private slot(n: PageName, kept: ReadonlySet<string>): number {
    const key = this.key(n), old = this.slots.get(key);
    if (old !== undefined) { this.slots.delete(key); this.slots.set(key, old); return old; }
    let slot = this.free.pop();
    if (slot === undefined) for (const [k, s] of this.slots) if (!kept.has(k)) { this.slots.delete(k); slot = s; break; }
    if (slot === undefined) return -1;
    this.slots.set(key, slot);
    return slot;
  }
  /** The state of a page that the whole world's rules made. */
  begin(n: PageName, state: Uint32Array<ArrayBuffer>): void { const s = this.slot(n, new Set()); this.device.queue.writeBuffer(this.state, s * STATE, state); }
  /** The pages of a ball are gone. */
  drop(ball: number): void { for (const [k, s] of this.slots) if (k.startsWith(`${ball}/`)) { this.slots.delete(k); this.free.push(s); } }

  private readonly kept = new Set<string>();
  private plan: Planned[] = [];
  /**
   * Add a page to the next go, with those over it whose states have been given up. -1: it does not fit any more; -2: the state of its first page,
   * which `lacks` then has, must come from the rules.
   */
  add(world: CardWorld, name: PageName, room: number, lacks: PageName[]): number {
    const line: PageName[] = [name];
    for (let up = name; ;) {
      up = { ...up, level: up.level - 1, i: up.i >> 1, j: up.j >> 1 };
      if (this.has(up)) break;
      if (up.level <= world.first) { lacks.push(up); return -2; }
      line.push(up);
    }
    if (this.plan.length + line.length > Math.min(room, AT_ONCE)) return -1;
    for (const n of line.reverse()) {
      const up = { ...n, level: n.level - 1, i: n.i >> 1, j: n.j >> 1 }, over = this.key(up);
      this.kept.add(over); this.kept.add(this.key(n));
      const parent = this.slot(up, this.kept), slot = this.slot(n, this.kept);
      if (slot < 0) return -1;
      const go = (this.plan.find(p => this.key(p.name) === over)?.go ?? -1) + 1;
      if (go >= this.batches.length) return -1;
      const job = makeJob(world.w, n.face, n.level, n.i, n.j, parent, slot);
      job.name = [n.ball | n.face << 8 | n.level << 11, n.i, n.j, 0];
      this.plan.push({ name: n, job, go, slot });
    }
    return this.plan.length;
  }
  get planned(): number { return this.plan.length; }

  /** Make what was added. `to`: where in the store each page goes and when it began to come; none for one that is made for its state only. */
  run(world: CardWorld, to: (name: PageName) => { slot: number; since: number } | null, tiles: readonly GPUTexture[], perSide: number, heads: GPUBuffer, headsAt: number, told: (made: MadeOf[]) => void): void {
    const plan = this.plan.sort((a, b) => a.go - b.go), n = plan.length, dev = this.device, q = dev.queue;
    this.plan = []; this.kept.clear();
    if (!n) return;
    const data = new ArrayBuffer(4 * JOB_WORDS * n), bits = new Uint32Array(1), since = new Float32Array(bits.buffer), places = plan.map(p => to(p.name));
    plan.forEach((p, k) => { since[0] = places[k]?.since ?? 0; p.job.name[3] = bits[0]!; writeJob(p.job, data, k); });
    q.writeBuffer(this.jobs, 0, data);
    q.writeBuffer(this.counts, 0, Uint32Array.from(plan, p => p.job.thrown.length / CRATER));
    plan.forEach((p, k) => { if (p.job.thrown.length) q.writeBuffer(this.craters, 4 * CRATER * CRATERS * k, p.job.thrown); });
    q.writeBuffer(this.work, 0, Uint32Array.from({ length: WORK * n }, (_, k) => k % WORK === 0 ? 0xffffffff : 0));
    let group = this.groups.get(world.weathered);
    if (!group) this.groups.set(world.weathered, group = dev.createBindGroup({ layout: this.layout, entries: [this.jobs, this.ways, this.state, this.craters, this.counts, world.weathered, this.work, this.made].map((buffer, binding) => ({ binding, resource: { buffer } })) }));
    const enc = dev.createCommandEncoder({ label: 'ground maker' }), across = Math.ceil(ACROSS / 8), nodes = Math.ceil(STORE / 8);
    for (let first = 0; first < n;) {
      const go = plan[first]!.go;
      let end = first; while (end < n && plan[end]!.go === go) end++;
      const count = end - first, { buffer, bind } = this.batches[go]!, cells = Math.max(...plan.slice(first, end).flatMap(p => p.job.octave.map(o => o.cells[0] * o.cells[1] * o.cells[2])));
      q.writeBuffer(buffer, 0, new Uint32Array([first, count, 0, 0]));
      const pass = enc.beginComputePass({ label: 'ground maker' });
      pass.setBindGroup(0, group); pass.setBindGroup(1, bind);
      const go4 = [[Math.ceil(cells / 64), count, 16], [1, 1, count], [FOLDS / 8, FOLDS / 8, count], [across, across, count], [nodes, nodes, count], [nodes, nodes, count]] as const;
      PASSES.forEach((name, k) => { if (go4[k]![0] === 0) return; pass.setPipeline(this.pipes[name]); const [x, y, z] = go4[k]!; pass.dispatchWorkgroups(x, y, z); });
      pass.end();
      first = end;
    }
    const side = perSide * STORE, back = dev.createBuffer({ label: 'ground maker heads', size: 4 * (HEAD + 4) * n, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
    plan.forEach((_, k) => {
      const at = places[k], from = 4 * MADE * k;
      enc.copyBufferToBuffer(this.made, from, back, 4 * (HEAD + 4) * k, 4 * (HEAD + 4));
      if (!at) return;
      const origin = [at.slot % perSide * STORE, Math.floor(at.slot / perSide) % perSide * STORE, Math.floor(at.slot / (perSide * perSide))];
      if (origin[0]! + STORE > side) throw Error('a page outside its layer');
      tiles.forEach((texture, t) => enc.copyBufferToTexture({ buffer: this.made, offset: from + 256 + 4 * PLANE * t, bytesPerRow: 4 * ROW }, { texture, origin }, [STORE, STORE]));
      enc.copyBufferToBuffer(this.made, from, heads, headsAt + 4 * HEAD * at.slot, 4 * HEAD);
    });
    q.submit([enc.finish()]);
    back.mapAsync(GPUMapMode.READ).then(() => {
      const f = new Float32Array(back.getMappedRange().slice(0)); back.destroy();
      told(plan.map((p, k) => { const o = (HEAD + 4) * k, high = f[o + 2]!; return { name: p.name, high, low: (f[o + 16]! - p.job.above) / 1e3 }; }));
    }, () => {});
  }
  destroy(): void { for (const b of [this.state, this.jobs, this.ways, this.craters, this.counts, this.work, this.made, ...this.batches.map(x => x.buffer), ...this.groups.keys()]) b.destroy(); }
}
