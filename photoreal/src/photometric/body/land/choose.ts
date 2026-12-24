/**
 * The pages a picture reads, coarse ones first, each after its coarser one. A stand-in for the scene's tree, which already walks the
 * same six roots by the same rule (`reads` as VtContent.reads, scratch/planet-u1): it keeps nothing, so it can go when the tree asks.
 */
import { patchOf, reads, texelKm, type GroundView } from './ask';
import type { Page } from './page';
import { finestLevel } from './cube';
import { Skyline } from './hidden';
import { cross, dot, unit } from './noise';
import type { V3 } from '../light';
import type { PageName, PageTable } from './table';

/** Heights of the pages here, km over the ball's radius: by slot. And, where kept, their places (ask.ts patchOf). */
export interface Heights { low: Float32Array; high: Float32Array; mid?: Float64Array; reach?: Float64Array }
export const boundsKm = (p: Pick<Page, 'lowM' | 'highM'>) => ({ low: p.lowM / 1e3 - 1e-6, high: p.highM / 1e3 + 1e-6 });

/** A page that is read, its slot or -1, and the first of the views that reads it. */
export interface Read { name: PageName; slot: number; when: number }

/** What hides ground from each view: hills count for an eye near them only, within this many times their height. */
const LOW_ENOUGH = 4;
function skylines(table: PageTable, { low, high, mid, reach }: Heights, ball: number, radiusKm: number, views: readonly GroundView[]): (Skyline | undefined)[] {
  if (!mid || !reach) return [];
  const here = table.slots().filter(s => (table.names[3 * s]! & 255) === ball), top = here.reduce((a, s) => Math.max(a, high[s]!), -Infinity), bottom = here.reduce((a, s) => Math.min(a, low[s]!), Infinity);
  return views.map(v => {
    if (Math.hypot(...v.eye) - radiusKm - bottom > LOW_ENOUGH * (top - bottom)) return undefined;
    const line = new Skyline(v.eye, radiusKm);
    for (const s of here) line.add([mid[3 * s]!, mid[3 * s + 1]!, mid[3 * s + 2]!], reach[s]!, low[s]!);
    return line.close();
  });
}

/** `views`: the picture, then what is likely seen after it. At most `most` pages: what is seen last goes first, and of that the finest. */
export function choose(table: PageTable, heights: Heights, ball: number, radiusKm: number, views: readonly GroundView[], texelPx: number, most: number, finest = finestLevel(radiusKm * 1e3), hills = true): Read[] {
  const out: Read[] = [], width = texelKm(radiusKm);
  let floor = Infinity;
  for (let face = 0; face < 6; face++) { const s = table.find({ ball, face, level: 0, i: 0, j: 0 }); floor = Math.min(floor, s < 0 ? -30 : heights.low[s]!); }
  const lines = hills ? skylines(table, heights, ball, radiusKm, views) : [];
  let row: (Read & { from: number })[] = Array.from({ length: 6 }, (_, face) => { const name = { ball, face, level: 0, i: 0, j: 0 }, slot = table.find(name); return { name, slot, from: slot, when: 0 }; });
  while (row.length && out.length < 4 * table.capacity) {
    const next: typeof row = [];
    for (const { name, slot, from, when } of row) {
      out.push({ name, slot, when });
      const { face, level, i, j } = name;
      // A page not made yet is as high and low as the nearest coarser one that is.
      if (from < 0 || level >= finest) continue;
      const m = 3 * slot, place = slot >= 0 && heights.mid && heights.reach ? { mid: [heights.mid[m]!, heights.mid[m + 1]!, heights.mid[m + 2]!] as V3, reach: heights.reach[slot]! } : patchOf(radiusKm, face, level, i, j);
      const patch = { ...place, low: heights.low[from]!, high: heights.high[from]! }, voxel = width(level + 1);
      const first = views.findIndex((v, n) => n >= when && reads(v, radiusKm, floor, texelPx, patch, voxel, lines[n]));
      if (first < 0) continue;
      for (let q = 0; q < 4; q++) { const child = { ball, face, level: level + 1, i: 2 * i + (q & 1), j: 2 * j + (q >> 1) }, s = table.find(child); next.push({ name: child, slot: s, from: s < 0 ? from : s, when: first }); }
    }
    row = next;
  }
  // A coarser page is never seen later than its finer ones, so none loses it here.
  return out.length <= most ? out : out.sort((a, b) => a.when - b.when || a.name.level - b.name.level).slice(0, most);
}

const mixed = (a: V3, b: V3, k: number) => a.map((x, i) => x + (x - b[i]!) * k) as V3;
/**
 * Where the camera is likely to look from `seconds` later, from this frame and the one `dt` before it. Heights over the ground go on by the
 * same ratio, as a pilot flies who slows towards the ground; the way along it and the turn of the camera go on evenly.
 */
export function onward(now: GroundView, before: GroundView, dt: number, seconds: number, groundKm: number): GroundView {
  const k = Math.min(seconds / dt, 1e4), far = Math.hypot(...now.eye), was = Math.hypot(...before.eye), n = unit(now.eye), m = unit(before.eye);
  const h = Math.max(far - groundKm, 1e-6), h0 = Math.max(was - groundKm, 1e-6), up = h * Math.exp(Math.min(Math.max(k * Math.log(h / h0), -4), 1));
  const turned = Math.hypot(...n.map((x, i) => x - m[i]!)) * k, at = unit(mixed(n, m, turned > 1 ? k / turned : k)).map(x => x * (groundKm + up)) as V3;
  const spin = Math.max(...now.axes.map((a, q) => Math.hypot(...a.map((x, i) => x - before.axes[q]![i]!)))) * k, s = spin > 1 ? k / spin : k;
  const back = unit(mixed(now.axes[2], before.axes[2], s)), r = mixed(now.axes[0], before.axes[0], s), right = unit(r.map((x, i) => x - back[i]! * dot(r, back)) as V3);
  return { ...now, eye: at, axes: [right, cross(back, right), back] };
}
