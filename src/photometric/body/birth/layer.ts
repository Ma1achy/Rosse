/**
 * A disc in which planets form, marched into a layer of its own over the part of the picture where dust or a jet can be (birth/march.wgsl). At rest it is the mean of PASSES pictures with
 * other chances, a pass a picture; while the eye moves, one pass of wider texels. The body trace reads it at the place `ball` of the star it lies about. Nothing is made before the first one comes.
 */
import { Table } from '../../../engine/table';
import { computePipeline } from '../../gpu/pipelines';
import { retire } from '../../gpu/retired';
import { resolveWgslModule } from '../../gpu/wgsl-modules';
import { seconds, YEAR_S } from '../../../universe/clock';
import noiseWgsl from '../../../shaders/photometric/body/birth/noise.wgsl?raw';
import layerWgsl from '../../../shaders/photometric/body/birth/layer.wgsl?raw';
import marchWgsl from '../../../shaders/photometric/body/birth/march.wgsl?raw';
import lookWgsl from '../../../shaders/photometric/body/birth/look.wgsl?raw';
import type { Bands, BodyFrame } from '../frame';
import { eyeOf, window } from '../hole/layer';
import type { V3 } from '../light';
import type { PartLayer, TracePart } from '../parts';
import { radiance } from '../planck';
import { AU_M, type BodyScene } from '../scene';
import { loadJet, type JetPiece } from './jet';
import { BirthTables } from './made';
import { optics, otherStar, planetLight, sizes, starSpec } from './optics';
import { at, bodies, type Birth } from './record';

const xyz = (v: ArrayLike<number>) => ({ x: v[0]!, y: v[1]!, z: v[2]! }), rgb = (v: ArrayLike<number>) => ({ r: v[0]!, g: v[1]!, b: v[2]! });
/** Struct March of birth/march.wgsl. */
export const MarchRows = new Table('MARCH', {
  near: ['x', 'y', 'z', 'away'], right: ['x', 'y', 'z', 'pixel'], up: ['x', 'y', 'z', 'width'], fwd: ['x', 'y', 'z', 'height'],
  grid: ['r0', 'dl', 'rmax', 'rout'], cells: ['radii', 'from', 'rows', 'all'], many: ['dl', 'nr', 'nt', 'nf'], small: 3, medium: 3, star: ['r', 'g', 'b'], wind: ['r', 'g', 'b'], jet: ['dx', 'near', 'throat', 'on'],
  jetCells: ['x', 'y', 'z', 'light'], lines: 3, warm: ['r', 'g', 'b', 'on'], kv: ['small', 'medium', 'rd'], heat: ['skin', 'middle', 'least'],
  sand: ['sigma', 'opacity', 'glow', 'rout'], sandB: ['height', 'rs', 'light', 'beam'], tilt: ['break', 'tilt', 'node', 'warp'], spin: ['rmap', 'turn', 'rin'], unit: ['r', 'g', 'b'], turn: ['done:u32', 'first:u32', 'planets:u32', 'sand:u32'], planets: 8,
} as const);
/** Struct Points. */
export const PointRows = new Table('POINTS', { count: ['n'], eye: ['x', 'y', 'z', 'seed'], rim: ['tau', 'hin', 'rag', 'tilt'], rimB: ['node', 'time'], at: 6 } as const);
/** Struct Birth of birth/look.wgsl. */
export const BirthRows = new Table('BIRTH', { unit: ['r', 'g', 'b', 'ball'], place: ['x', 'y', 'texel', 'km'], used: ['width', 'height', 'ready', 'points'], points: 12 } as const);

export const birthMarchCode = () => resolveWgslModule('body/birth/march.wgsl', { 'body/birth/march.wgsl': marchWgsl, 'body/birth/noise.wgsl': noiseWgsl, 'body/birth/layer.wgsl': layerWgsl });
/** What stands in the trace: the disc's light and its points over what is behind, then its star through its own part of the dust, then the rest of the ray through all of it. */
export const birthPart: TracePart = { id: 'birth', module: lookWgsl, at: {
  ball: `if (birth_open) { through = birth_behind * through / birth_before; birth_open = false; }
if (birth.used.z > 0.5 && f32(b.id) == birth.unit.w) {
  let seen = birth_look(id.xy);
  light += through * (seen.light + birth_points(p));
  if (dist == 0.0 && seen.dist > 0.0) { dist = seen.dist; }
  birth_behind = through * seen.clear;
  through = max(through * textureLoad(birth_clear, vec2i(0), 0).rgb * birth.points[0].at.w, vec3f(1e-18)); birth_before = through; birth_open = true;
}`,
  end: 'if (birth_open) { through = birth_behind * through / birth_before; birth_open = false; }' } };

/** Widest layer, texels: the kept pictures had 1600. Moving: so many. Passes at rest, of light and of cold sand. */
export const WIDEST = 1600, MOVING = 640, PASSES = 8, SAND_PASSES = 48;
/** From here on, um, warm dust gives way to the settled layer of large grains. */
export const SAND_UM = 100;
const EYE = 0, STAR_SHOWN = .02;
/** Which band sees which line: rows are the three channels, columns hydrogen, [S II], [O III]. By the first band, as in light.py. */
const LINES = [[[1, 1, .10], [.035, .09, 1], [.16, .02, .62]], [[.10, .5, 0], [0, 1.2, 0], [.4, .3, 0]], [[0, .0004, 0], [.001, .003, 0], [0, .0004, 0]]] as const;
const WIND = [[2.2e-16, 1.6e-17, 4e-17], [6e-14, 1.5e-14, 5e-15], [0, 2e-12, 1e-12]] as const;
const bandOf = (um: number) => um < 1 ? EYE : um < 5 ? 1 : 2;
/** One wavelength for each channel, at the source: the mean of the channel's. The old code took one each. */
export const waves = (bands: Bands): number[] => bands.channels.map(c => { const w = c.reduce((a, [, x]) => a + x, 0); return Number(((w ? c.reduce((a, [um, x]) => a + um * x, 0) / w : .55) / (1 + bands.z)).toPrecision(5)); });
/** Light of the old unit, a body of 5772 K, in each channel, nMgy a steradian. */
export const white = (bands: Bands): number[] => bands.channels.map(c => c.reduce((a, [um, w]) => a + w * radiance(5772, um, bands.z), 0));

/** The system at a moment: billows go on, the pattern turns with its planets, the tipped inner rim goes round in 16 years (planet-discs-2/clip.py). In steps of its frames, .625 years. */
export function birthAt(b: Birth, years: number): Birth {
  const y = Math.round(years / .625) * .625;
  if (!y) return b;
  const om = 2 * Math.PI * at(b, 'rmap') ** -1.5;
  return { ...b, params: { ...b.params, time: at(b, 'time') + 2 * Math.PI * y, rot: at(b, 'rot') + om * y, inner_node: at(b, 'inner_node') + 2 * Math.PI * y / 16 } };
}
/** Numbers of the march for one system, eye and set of bands; the pass and the strip are put in later. */
export function marchNumbers(b: Birth, t: Pick<BirthTables, 'dust' | 'light' | 'flow'>, jet: JetPiece | null, bands: Bands, e: { near: V3; away: number; right: V3; up: V3; fwd: V3; pixel: number; width: number; height: number }): { data: Float32Array<ArrayBuffer>; unit: number[]; sand: boolean } {
  const um = waves(bands), sand = Math.min(...um) >= SAND_UM, o = um.map(optics), star = starSpec(b, um), dust = t.dust, light = t.light, dl = dust ? Math.log(b.rmax / b.r0) / dust.cells.shape[0] : 1, thermal = Math.max(...um) > 2.5 && !sand, k = bandOf(um[0]!), warm = um.map(u => 14387.769 / u / 5772);
  const L = (b.lum * (1 + b.rim)) ** .25, planets = b.planets && t.flow ? bodies(b, t.flow) : [], v = optics(.55), rout = .85 * at(b, 'rd'), rs = at(b, 'rs'), jetOn = !!jet && !!b.jet && !sand;
  // Cold sand: 45 Earth masses of grains to 2 mm, .008 of its radius thick (planet-discs-2/sand.py). Each channel takes the middle one's opacity: the shader has one.
  const s = sand ? sizes(um[1]!, 2000) : [0, 0, 0] as const, al = sand ? s[1] * (1 - s[2]) / (s[0] + s[1] * (1 - s[2])) : 0, eps = 2 * Math.sqrt(1 - al) / (1 + Math.sqrt(1 - al)), au = 1.495978707e13;
  const glow = (T: number, c: number) => Math.expm1(warm[c]!) / Math.expm1(warm[c]! * 5772 / T);
  // The layer's unit: a power of two under the brightest it can hold.
  const unit = um.map((_, c) => 2 ** (Math.ceil(Math.log2(sand ? glow(150, c) : Math.max(4 * Math.PI * star[c]! / b.r0 ** 2, thermal ? glow(285 * L * b.r0 ** -.42, c) : 0))) - 14));
  const data = MarchRows.patch({
    near: { ...xyz(e.near), away: e.away }, right: { ...xyz(e.right), pixel: e.pixel }, up: { ...xyz(e.up), width: e.width }, fwd: { ...xyz(e.fwd), height: e.height },
    grid: { r0: b.r0, dl, rmax: b.rmax * .999, rout: 5 * at(b, 'rd') }, cells: dust ? { radii: dust.kept.radii, from: dust.kept.from, rows: dust.kept.rows, all: dust.cells.shape[1] } : { radii: 1, from: 0, rows: 1, all: 1 },
    many: light ? { dl: dl * light.of.cells.by[0], nr: light.cells[0], nt: light.cells[1], nf: light.cells[2] } : { dl: 1, nr: 2, nt: 2, nf: 2 }, small: o.flatMap(x => [...x[0], 0]), medium: o.flatMap(x => [...x[1], 0]),
    star: rgb(star), wind: rgb(WIND[k]!.map(x => jetOn ? x * b.wind : 0)), jet: jetOn ? { dx: jet.dx * b.jet!.unit, near: 80, throat: .35, on: 1 } : { dx: 1, near: 1, throat: 1, on: 0 }, jetCells: jet ? { x: jet.cells[0], y: jet.cells[1], z: jet.cells[2], light: jetOn ? jet.lightOf(b.jet!.lum, b.jet!.unit) : 0 } : { x: 2, y: 2, z: 2, light: 0 },
    lines: LINES[k]!.flatMap(r => [...r, 0]), warm: { ...rgb(warm), on: Number(thermal) }, kv: { small: v[0][0] + v[0][1], medium: v[1][0] + v[1][1], rd: at(b, 'rd') }, heat: { skin: 285 * L, middle: 88 * L, least: 11 },
    sand: { sigma: 45 * 5.9722e27 / (2 * Math.PI * rs ** .8 * rout ** 1.2 / 1.2 * au ** 2), opacity: s[0], glow: eps, rout }, sandB: { height: .008, rs, light: b.lum ** .25, beam: sand && e.away > 0 ? 3 / 2.355 / (e.away * e.pixel) : 0 },
    tilt: { break: at(b, 'rbreak'), tilt: at(b, 'tiltin'), node: at(b, 'tiltnode'), warp: at(b, 'warp') }, spin: { rmap: at(b, 'rmap'), turn: at(b, 'rot'), rin: at(b, 'rin') }, unit: rgb(unit), turn: { done: 0, first: 0, planets: planets.length, sand: Number(sand) },
    planets: [...planets.flatMap(p => [...p.pos, .05, ...planetLight(um).map(x => x / (4 * Math.PI)), p.disc]), ...Array<number>(32).fill(0)].slice(0, 32),
  }).data;
  return { data: data as Float32Array<ArrayBuffer>, unit, sand };
}
/** Light and place of its points: what the star's warm rim adds to the star, its planets, a second star. Flux times au^2 in old units. */
export function pointsOf(b: Birth, flow: BirthTables['flow'], um: readonly number[]): { at: V3; flux: number[] }[] {
  const bare = starSpec({ ...b, rim: 0 }, um), rim = starSpec(b, um).map((x, i) => 4 * Math.PI * (x - bare[i]!) * STAR_SHOWN), all: { at: V3; flux: number[] }[] = [{ at: [0, 0, 0], flux: rim }], young = flow ? bodies(b, flow) : [];
  if (b.planets) for (const p of young) all.push({ at: p.pos, flux: planetLight(um) });
  if (b.other && young[0]) all.push({ at: young[0].pos, flux: otherStar(b.other.lum, b.other.teff, um) });
  return all.slice(0, 6);
}

interface Job { width: number; height: number; done: number; data: Float32Array<ArrayBuffer>; points: boolean }
type Bound = GPUBuffer | GPUBindingResource;
export class BirthLayer implements PartLayer {
  readonly part = birthPart;
  private readonly head: GPUBuffer; private readonly points: GPUBuffer; private readonly clear: GPUTexture; private readonly none3: GPUTexture; private readonly none2: GPUTexture; private readonly sampler: GPUSampler;
  private seen: GPUTexture[] = []; private readonly strips: GPUBuffer[] = [];
  private pipes?: { march: GPUComputePipeline; clear: GPUComputePipeline }; private asked = false; private failed = false;
  private tables: BirthTables | null = null; private next: BirthTables | null = null; private of = '';
  private jet: JetPiece | null = null; private jetV: GPUTexture | null = null; private jetAsked = false;
  private shown = ''; private done = 0; private most = PASSES; private last = ''; private turn = 0; private job: Job | null = null;

  /** `tables`: a test or tool hands in its own. */
  constructor(private readonly device: GPUDevice, private readonly ready: () => void, private readonly tablesOf = (b: Birth) => new BirthTables(device, b, ready)) {
    const U = GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST, T = GPUTextureUsage.TEXTURE_BINDING;
    this.head = device.createBuffer({ label: 'birth', size: 16 * BirthRows.rows, usage: U }); this.points = device.createBuffer({ label: 'birth points', size: 16 * PointRows.rows, usage: U });
    this.clear = device.createTexture({ label: 'birth points let through', format: 'rgba32float', size: [6, 1], usage: T | GPUTextureUsage.STORAGE_BINDING });
    this.none3 = device.createTexture({ label: 'birth none', format: 'rgba16float', dimension: '3d', size: [2, 2, 2], usage: T }); this.none2 = device.createTexture({ label: 'birth none', format: 'r32float', size: [2, 2], usage: T });
    this.sampler = device.createSampler({ addressModeU: 'repeat', addressModeV: 'clamp-to-edge', addressModeW: 'clamp-to-edge', magFilter: 'linear', minFilter: 'linear' });
    this.room(256, 256);
  }
  static wanted(scene: BodyScene) { return scene.spheres.some(s => s.birth); }
  wanted(scene: BodyScene) { return BirthLayer.wanted(scene); }
  get waits() { return !this.failed && !!this.asked && (!this.pipes || !this.tables?.done && !this.tables?.failed || this.jetAsked && !this.jet || this.done < this.most); }
  entries(): GPUBindGroupEntry[] { return [{ binding: 26, resource: { buffer: this.head } }, { binding: 27, resource: this.seen[this.turn]!.createView() }, { binding: 28, resource: this.clear.createView() }]; }

  private room(width: number, height: number): boolean {
    const now = this.seen[0], up = (n: number) => Math.ceil(n / 256) * 256;
    if (now && now.width >= width && now.height >= height) return false;
    const size = [Math.max(now?.width ?? 0, up(width)), Math.max(now?.height ?? 0, up(height))]; retire(this.device, ...this.seen);
    this.seen = [0, 1].map(i => this.device.createTexture({ label: `birth light seen ${i}`, format: 'rgba32uint', size, usage: GPUTextureUsage.STORAGE_BINDING | GPUTextureUsage.TEXTURE_BINDING })); this.shown = '';
    return true;
  }
  private ask(): void {
    if (this.asked) return;
    this.asked = true; const d = this.device, module = d.createShaderModule({ label: 'birth march', code: birthMarchCode() }), make = (entryPoint: string) => computePipeline(d, `birth ${entryPoint}`, { label: `birth ${entryPoint}`, layout: 'auto', compute: { module, entryPoint } });
    void Promise.all([make('march'), make('clear')]).then(([march, clear]) => { this.pipes = { march, clear }; this.ready(); }, (e: unknown) => { this.failed = true; console.error('A disc in which planets form cannot be drawn: its shaders.', e); this.ready(); });
  }
  private askJet(): void {
    if (this.jetAsked) return;
    this.jetAsked = true;
    void loadJet().then(j => { this.jet = j; this.jetV = this.device.createTexture({ label: 'birth jet', format: 'rgba16float', dimension: '3d', size: j.cells, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
      this.device.queue.writeTexture({ texture: this.jetV }, j.half, { bytesPerRow: 8 * j.cells[0], rowsPerImage: j.cells[1] }, j.cells); this.ready(); }, (e: unknown) => { this.jetAsked = false; this.jet = null; console.error('The jet of a young star did not come.', e); });
  }
  /** Tables of the system of this moment. While those of another moment are made the earlier ones stand; when they are whole they are let go. */
  private system(b: Birth, um: number[], sand: boolean): BirthTables {
    const key = JSON.stringify([b.kind, b.params]);
    if (!this.tables || this.tables.birth.kind !== b.kind) { this.tables?.destroy(); this.next?.destroy(); this.next = null; this.tables = this.tablesOf(b); this.of = key; }
    else if (key !== this.of && !this.next && this.tables.done) { this.next = this.tablesOf(b); this.next.ask(um, sand); }
    if (this.next?.done) { this.tables.destroy(); this.tables = this.next; this.of = JSON.stringify([this.tables.birth.kind, this.tables.birth.params]); this.next = null; }
    this.tables.ask(um, sand);
    return this.tables;
  }

  write(f: BodyFrame, bands: Bands, scene: BodyScene): boolean {
    this.job = null; const q = this.device.queue, row = f.order.findIndex(s => s.birth), star = f.order[row], none = () => { q.writeBuffer(this.head, 0, new Float32Array(4 * BirthRows.rows)); return false; };
    if (!star?.birth) return none();
    this.ask();
    const um = waves(bands), sandOnly = Math.min(...um) >= SAND_UM, t = this.system(birthAt(star.birth.disc, seconds(scene.time - star.birth.since) / YEAR_S), um, sandOnly), b = t.birth;
    if (b.jet && !sandOnly) this.askJet();
    if (!this.pipes || (sandOnly ? !t.sand : !t.light || !t.dust)) return none();
    const auKm = AU_M / 1e3, centre = f.eyeKm[row]!, reach = sandOnly ? 1.87 * at(b, 'rd') : b.rmax, w = window(centre, reach * auKm, f.focal, f.width, f.height);
    if (!w || reach * auKm / Math.hypot(...centre) * f.focal < 1) return none();
    const e = eyeOf(centre, [0, 1, 2].map(i => f.view(star.birth!.axes.slice(3 * i, 3 * i + 3))), auKm);
    // Of the middle of the window, not of the picture: rays are told from the point of the picture's middle ray nearest the star.
    const away = Math.max(0, -(e.eye[0] * e.fwd[0] + e.eye[1] * e.fwd[1] + e.eye[2] * e.fwd[2])), near = e.eye.map((x, i) => x + away * e.fwd[i]!) as V3, view = [...e.eye, ...e.fwd, ...e.up, f.focal, f.width, f.height].map(x => x.toPrecision(7)).join(), still = view === this.last; this.last = view;
    const cap = still ? WIDEST : MOVING, texel = Math.max(1, w.w / cap, w.h / cap), wide = Math.ceil(w.w / texel), high = Math.ceil(w.h / texel), aside = [(w.x + wide * texel / 2 - f.width / 2) / f.focal, -(w.y + high * texel / 2 - f.height / 2) / f.focal] as const;
    // The window's own middle on the image plane goes into the forward axis and the near point.
    const fwd = e.fwd.map((x, i) => x + aside[0] * e.right[i]! + aside[1] * e.up[i]!) as V3, mid = near.map((x, i) => x + away * (aside[0] * e.right[i]! + aside[1] * e.up[i]!)) as V3;
    const m = marchNumbers(b, t, this.jet, bands, { near: mid, away, right: e.right, up: e.up, fwd, pixel: texel / f.focal, width: wide, height: high }), W = white(bands);
    this.most = m.sand ? SAND_PASSES : PASSES;
    const now = `${m.data.join()} ${t.dust?.which} ${t.light?.key} ${this.of} ${!!this.jet}`, fresh = this.room(wide, high);
    if (now !== this.shown || fresh) { this.shown = now; this.done = 0; }
    const pts = pointsOf(b, t.flow, um), P = PointRows.patch({ count: { n: pts.length }, eye: { ...xyz(e.eye), seed: at(b, 'seed') }, rim: { tau: at(b, 'tau_in'), hin: at(b, 'hin'), rag: at(b, 'inner_rag'), tilt: at(b, 'inner_tilt') }, rimB: { node: at(b, 'inner_node'), time: at(b, 'time') }, at: [...pts.flatMap(p => [...p.at, 0]), ...Array<number>(24).fill(0)].slice(0, 24) }).data;
    const on = pts.flatMap((p, i) => {
      const v = p.at.map((x, k) => x - e.eye[k]!), a = (u: V3) => v[0]! * u[0] + v[1]! * u[1] + v[2]! * u[2], z = a(e.fwd), shown = z > 0 && !m.sand;
      return [shown ? a(e.right) / z : 1e6, shown ? -a(e.up) / z : 1e6, i, i ? 1 : m.sand ? 1 : STAR_SHOWN, ...p.flux.map((x, c) => x * W[c]! / Math.max(z * z, 1e-12)), 0];
    });
    const drawn = this.done > 0 || !!this.pipes; q.writeBuffer(this.points, 0, P as Float32Array<ArrayBuffer>);
    q.writeBuffer(this.head, 0, BirthRows.patch({ unit: { ...rgb(m.unit.map((x, c) => x * W[c]!)), ball: row }, place: { x: w.x, y: w.y, texel, km: auKm }, used: { width: wide, height: high, ready: Number(drawn), points: pts.length }, points: [...on, ...Array<number>(48).fill(0)].slice(0, 48) }).data as Float32Array<ArrayBuffer>);
    if (this.done < this.most) {
      new Uint32Array(m.data.buffer)[MarchRows.float('turn', 'done')] = this.done; this.job = { width: wide, height: high, done: this.done, data: m.data, points: this.done === 0 }; this.turn = 1 - this.turn; this.done++;
      queueMicrotask(this.ready); return true;
    }
    if (!still) queueMicrotask(this.ready);
    return fresh;
  }
  /** The next pass, before the trace that reads it: strips of at most 16384 texels. */
  encode(enc: GPUCommandEncoder, between?: () => void): void {
    const j = this.job, d = this.device, t = this.tables;
    if (!j || !this.pipes || !t) return;
    const run = (p: GPUComputePipeline, label: string, bound: Record<number, Bound>, groups: [number, number, number]) => { const c = enc.beginComputePass({ label }); c.setPipeline(p);
      c.setBindGroup(0, d.createBindGroup({ layout: p.getBindGroupLayout(0), entries: Object.entries(bound).map(([b, r]) => ({ binding: Number(b), resource: r instanceof GPUBuffer ? { buffer: r } : r })) })); c.dispatchWorkgroups(...groups); c.end(); };
    const rows = Math.max(4, Math.floor(16384 / j.width / 4) * 4), grid = (t.dust?.grid ?? this.none3).createView(), strip = (i: number) => this.strips[i] ??= d.createBuffer({ label: 'birth strip', size: j.data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    for (let y = 0, i = 0; y < j.height; y += rows, i++) {
      const v = j.data.slice(); new Uint32Array(v.buffer)[MarchRows.float('turn', 'first')] = y; d.queue.writeBuffer(strip(i), 0, v);
      if (!i && j.points) run(this.pipes.clear, 'birth points', { 0: strip(0), 1: grid, 5: this.sampler, 9: this.points, 10: this.clear.createView() }, [6, 1, 1]);
      run(this.pipes.march, 'birth march', { 0: strip(i), 1: grid, 2: (t.light?.a ?? this.none3).createView(), 3: (t.light?.b ?? this.none3).createView(), 4: (this.jetV ?? this.none3).createView(), 5: this.sampler, 6: this.seen[this.turn]!.createView(), 7: this.seen[1 - this.turn]!.createView(), 8: (t.sand ?? this.none2).createView() }, [Math.ceil(j.width / 8), Math.ceil(Math.min(rows, j.height - y) / 4), 1]);
      between?.();
    }
  }
  destroy(): void { this.tables?.destroy(); this.next?.destroy(); for (const x of [this.head, this.points, this.clear, this.none2, this.none3, this.jetV, ...this.seen, ...this.strips]) x?.destroy(); }
}
