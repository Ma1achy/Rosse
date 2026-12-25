/**
 * Stars like the Sun, drawn as cloud/stars-look-3 drew its Sun: star-sun.wgsl with the rows of sun-rows.ts and the light of star-light.ts. The widest one in the picture; until its light has come, and for
 * all others, the plainer surface of star.ts stands. All its light together stays that of its even disc, so a star does not jump as its surface shows. Flares are not drawn on it, as in the study.
 */
import { Table } from '../../engine/table';
import type { Jobs } from '../../engine/jobs';
import noiseWgsl from '../../shaders/photometric/body/star-noise.wgsl?raw';
import surfaceWgsl from '../../shaders/photometric/body/star-sun.wgsl?raw';
import sunWgsl from '../../shaders/photometric/body/sun.wgsl?raw';
import { seconds, steps, window, type Moment } from '../../universe/clock';
import { Chance } from '../../universe/systems/chance';
import { DAY, SUN_K, SUN_M } from '../../universe/systems/record';
import type { Bands, BodyFrame } from './frame';
import type { V3 } from './light';
import type { PartLayer, TracePart } from './parts';
import type { BodyScene, Sphere } from './scene';
import { ANGLES, lightTable, readLight, starLight, SURFACES, surfacesOf, type SurfaceAsk, type SurfaceLight } from './star-light';
import type { Draw } from './sun-groups';
import { LAYER_TEXELS, type TableRoom } from './tables';
import { SOURCE, sunAt, sunLaws, type SunNow, type SunStar } from './sun-rows';

export const SUN_POLES = 1536;
/** Height of granules over the lanes, Mm: the study's. */
const RELIEF = .35;
/** The rows body/sun.wgsl reads, in one layer of the shared tables: the trace has no uniform or storage buffer left when every part is on. */
export const SunRows = new Table('SUN', {
  x: ['x', 'y', 'z', 'ball'], y: ['x', 'y', 'z', 'from'], z: ['x', 'y', 'z', 'step'], m: ['x', 'y', 'z', 'rss'], size: ['mm', 'gran', 'rms', 'life'], heat: ['super', 't0', 'tu', 'tp'], peak: ['b', 'net', 't', 'seed'],
  count: ['poles', 'pad0', 'pad1', 'pad2'], relief: ['high', 'pad0', 'pad1', 'pad2'], light: SURFACES * ANGLES, pole: SUN_POLES,
} as const);
/** The star's record for the study's laws. */
export function sunStar(s: Sphere): SunStar {
  return { seed: s.star!.seed, teff: s.temperatureK, logg: Math.log10(100 * s.star!.gravity), radius: s.radiusM / SUN_M, lum: (s.radiusM / SUN_M) ** 2 * (s.temperatureK / SUN_K) ** 4, period: s.star!.day / DAY };
}
/** Dwarfs whose outer layer boils, down to where the study's red dwarf has rules of its own [A: 3700 K]. */
export const sunLike = (s: Sphere) => !!s.star && s.temperatureK > 3700 && s.star.gravity > 30 && sunLaws(sunStar(s)).convective > .5;
/** Hours for the patterns: over after 65536 turns of the granules' clock, 1.7 years on the Sun, or a float could not tell the minutes. */
const hours = (t: Moment, life: number) => window(t, steps(2 * life * 3600 * 65536)).share * 2 * life * 65536;
/** Groups are laid out anew each quarter of an hour of the clock. */
const LAID = steps(900);
export function sunNow(s: Sphere, t: Moment): SunNow {
  const star = sunStar(s), now = sunAt(star, seconds(window(t, LAID).number * LAID) / DAY, uid => { const c = new Chance(star.seed >>> 0, Math.imul(uid + 1, 0x85ebca6b) >>> 0); let k = 0; return { u: () => c.u(1, k++), n: () => c.n(2, k++) } satisfies Draw; });
  // Should there be too many, the weakest go.
  if (now.poles.length > SUN_POLES) now.poles = [...now.poles].sort((a, b) => Math.abs(b.q) - Math.abs(a.q)).slice(0, SUN_POLES);
  return now;
}
/** The table over the mean of the even disc: 2 int I mu dmu at the star's own temperature is 1 in every channel. */
export function overDisc(all: readonly SurfaceLight[], asks: readonly SurfaceAsk[], kelvin: number, bands: Bands): Float32Array {
  const t = lightTable(all, bands), n = 400;
  for (let c = 0; c < 3; c++) { let mean = 0; for (let i = 0; i < n; i++) { const mu = (i + .5) / n; mean += 2 * mu / n * Math.exp(readLight(t, asks, kelvin, mu, c)); } const l = Math.log(mean); for (let i = c; i < t.length; i += 4) t[i]! -= l; }
  return t;
}
export function sunRows(s: Sphere, now: SunNow, t: Moment, row: number, view: (v: readonly number[]) => V3, asks: readonly SurfaceAsk[], light: Float32Array): Float32Array {
  const out = new Float32Array(LAYER_TEXELS * 4), w = now.laws, a = s.star!.axes, axis = (i: number) => { const v = view(a.slice(3 * i, 3 * i + 3)); return { x: v[0], y: v[1], z: v[2] }; }, from = 1 / asks[0]!.teff;
  SunRows.writeSome({ x: { ...axis(0), ball: row }, y: { ...axis(1), from }, z: { ...axis(2), step: (1 / asks[asks.length - 1]!.teff - from) / (asks.length - 1) }, m: { x: now.m[0], y: now.m[1], z: now.m[2], rss: SOURCE },
    size: { mm: w.mm, gran: w.gran, rms: w.granRms, life: w.granLife }, heat: { super: w.super, t0: now.t0, tu: w.tu, tp: w.tp }, peak: { b: w.bpeak, net: w.qnet, t: hours(t, w.granLife), seed: (s.star!.seed >>> 0) % 4096 },
    count: { poles: now.poles.length, pad0: 0, pad1: 0, pad2: 0 }, relief: { high: RELIEF / w.mm, pad0: 0, pad1: 0, pad2: 0 }, light }, out);
  now.poles.forEach((p, i) => out.set([...p.at, p.q], SunRows.float('pole') + 4 * i));
  return out;
}
const own = (text: string) => text.replace(/\bsun_poles\[(\w+)\]/g, 'sun_row(SUN_FIRST + $1)');
export const sunPart: TracePart = { id: 'sun', shares: [noiseWgsl], module: `${own(surfaceWgsl)}\n${sunWgsl}`, tables: 1, at: { leaving: 'if (b.star > 0.5 && sun_here(b)) { return sun_light(b, normal, mu); }' } };
export class SunLayer implements PartLayer {
  readonly part = sunPart; waits = false; /** Given by the pass before each picture. */ jobs: (() => Jobs) | null = null;
  private readonly none = new Float32Array(LAYER_TEXELS * 4).fill(-1, 3, 4); private readonly made = new Map<string, SurfaceLight>(); private stop?: () => void;
  private laid?: { key: string; now: SunNow }; private table?: { key: string; light: Float32Array };
  constructor(private readonly ready: () => void) {}
  static wanted(scene: BodyScene) { return scene.spheres.some(sunLike); }
  wanted(scene: BodyScene) { return SunLayer.wanted(scene); }
  entries(): GPUBindGroupEntry[] { return []; }
  /** The fourteen surfaces, when all are there; asks for what is not. */
  private surfaces(asks: readonly SurfaceAsk[]): SurfaceLight[] | null {
    const jobs = this.jobs?.(); if (!jobs) return null;
    this.stop ??= jobs.onDone(this.ready);
    for (const d of jobs.take<SurfaceLight>(starLight, 1e7)) this.made.set(d.key, d.made);
    const keys = asks.map(a => { const k = `${starLight.id}|surface|${JSON.stringify(a)}`; return this.made.has(k) ? k : jobs.ask(starLight, 'surface', a, 40); }), all = keys.map(k => this.made.get(k));
    jobs.begin(starLight); this.waits = all.some((l, i) => !l && !jobs.hopeless(keys[i]!));
    return all.every(l => l) ? all as SurfaceLight[] : null;
  }
  write(f: BodyFrame, bands: Bands, scene: BodyScene, _from?: unknown, _air?: unknown, room?: TableRoom): void {
    if (!room) throw new Error('The Sun needs its place among the tables');
    const wide = f.order.map((s, row) => ({ s, row, a: s.radiusM / Math.hypot(...f.eyeKm[row]!) })).filter(x => sunLike(x.s)).sort((x, y) => y.a - x.a || (x.s.id < y.s.id ? -1 : 1))[0]; this.waits = false;
    if (!wide) { room.put(0, this.none); return; }
    const { s, row } = wide, star = sunStar(s), asks = surfacesOf(sunLaws(star), star.logg), all = this.surfaces(asks);
    if (!all) { room.put(0, this.none); return; }
    const key = JSON.stringify([star, bands]), when = JSON.stringify([star, String(window(scene.time, LAID).number)]);
    if (this.table?.key !== key) this.table = { key, light: overDisc(all, asks, star.teff, bands) };
    if (this.laid?.key !== when) this.laid = { key: when, now: sunNow(s, scene.time) };
    room.put(0, sunRows(s, this.laid.now, scene.time, row, f.view, asks, this.table.light) as Float32Array<ArrayBuffer>);
  }
  destroy(): void { this.stop?.(); }
}
