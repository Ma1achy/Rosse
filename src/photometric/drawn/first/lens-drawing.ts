/**
 * The first engine's drawn lens pictures. The old program itself draws them, whole (lens/): its sources with their own dots, its solver, the images of every mark, the deep field bent round the
 * lens. Our lens settings are handed to it, and its marks are hung before the reader at our galaxy's middle. It is a whole picture: the galaxy that bends the light is its own small one
 * too, for behind the dots of a full galaxy a ring is lost. A second lens system beside the engine's own:
 * it stays until that one can give the same picture.
 */
import type { ProceduralGalaxyParams } from '../../types';
import { UNIT_SCALE, type Camera } from './camera';
import { INSTANCE_WORDS } from './classes';
import type { Vec3 } from './curves';
import { LIT_SPIKE_TILE } from './sky';
import { CpuStipple } from './lens/cpu-stipple';
import type { InkLayer } from './lens/layers';
import { ringOf, type LensAsk } from './lens-ask';
import { buildScene } from './lens/scene';
import { withDefaults, type Params } from './params';
import type { Group, Placed } from './placed';
import { metaOf, spikeTile, type FirstSheets } from './scene';

/** Its parameters, with what its page turned on (core/page-overrides.ts). Its page also drew a lens galaxy small and thin and its source small, so that a ring stands clear (core/lens-ring.ts); only a source well beside the lens keeps its size, for it is that which makes an arc. All of it is in its own units, with its own ring (`ringOf`). `large`: how much larger the ring is on our page than on its own, when the eye was near; it gets its dots by length. */
export function lensParams(p: ProceduralGalaxyParams, a: LensAsk, large = 1): Params {
  const drawn = a.source === 'drawing', beside = Math.hypot(a.x, a.y) > .15, wide = beside || a.cluster || drawn || !!a.over, size = wide ? a.size : a.size < .08 ? .03 : .05;
  return withDefaults({ dustAuto: 1, bulgeAuto: 1, starsAuto: 1, cosmicAuto: 1, strokesAuto: 1, lineWorld: 1, thinAuto: 1, armsAuto: 1, skyAuto: 1, lensAuto: 1, skyLit: 1, dynAuto: 1, orbitAuto: 1, discAuto: 1, barAuto: 1, barEnds: 1, typeAuto: 1, spiralLit: 1, mergerLit: 1, popAuto: 1, depthAuto: 1, lensLock: 2, occlAuto: 1, coreAuto: 1, mergeAuto: 1, shellAuto: 1, lensField: 1, bubbles: 0,
    seed: p.seed >>> 0, arms: 0, bulge: 1, sersicN: p.sersicN || 4, bulgeFlat: p.bulgeFlat, lines: 0, knots: 0, sparkle: 0, stars: a.cluster || drawn ? 9500 : 900, re: a.cluster ? .95 : drawn ? .6 : 1, field: a.field, fgstars: .3,
    lensOn: 1, lensR: ringOf(a), lensQ: a.q, lensAngle: a.angle, lensCore: a.core / a.radius, lensShear: a.shear, lensShearA: a.shearAngle, lensSrc: Math.hypot(a.x, a.y) / a.radius, lensSrcA: Math.atan2(a.y, a.x) * 180 / Math.PI, lensSize: size, lensSource: a.source, lensCluster: Number(a.cluster), lensDouble: Number(a.double), lensStars: Math.round((a.cluster ? 10000 : drawn ? 4200 : beside || a.over ? 6000 : 2500) * Math.min(2.5, Math.max(1, large))) } as Partial<Params>);
}
/** One lens in one scene. Made once; `view` is asked again when the eye has turned. */
export class LensDrawing {
  private readonly old: CpuStipple; private readonly home: { incl: number; az: number; w: number }; private readonly ink: number[]; private readonly spike: Spike; /** Our units in one of its own. */ private readonly k: number;
  constructor(p: ProceduralGalaxyParams, private readonly ask: LensAsk, sheets: FirstSheets, fill: readonly number[], home: Camera) { this.k = ask.radius / ringOf(ask); const tile = spikeTile(sheets); this.spike = { tile, k: 23.41 / 32 / (fill[tile] ?? 1) }; const none = { n: 0, src: [], vec: [] }, meta = metaOf(sheets); this.home = { incl: home.incl, az: home.az, w: home.winding }; this.ink = sheets.dots.size.map(v => Math.max(4, v) / 32);
    this.old = new CpuStipple(buildScene(lensParams(p, ask, home.zoom * this.k), { ...meta, stars: { count: 48 }, vectors: { arcs: none, shells: none, trails: none, misc: none, ...meta.vectors } as never }, { lens: { home: this.home } })); }
  view(cam: Camera, spare: readonly [number, number]): Placed {
    const v = this.old.view({ ...cam, zoom: cam.zoom * this.k }, undefined, spare), l = v.lens!.layers; // over two galaxies only its images are laid, in its own order
    return hung(this.ask.over ? [...l.line, ...l.vectors, ...l.pieces, ...l.dots, ...l.knots, ...l.stars, ...l.cores] : v.layers, UNIT_SCALE * cam.zoom, this.ink, this.spike, [500 + spare[0], 500 + spare[1]]);
  }
}
interface Spike { tile: number; k: number }
/** Marks of the old page (px, its middle at 400) hung before the reader. `unit`: its px a unit. A dot keeps its width on every page; what the lens has drawn out grows with it. Lines farther than `reach` from the middle are off the page and are left out. */
export function hung(layers: readonly InkLayer[], unit: number, ink: readonly number[], spike: Spike, reach: readonly [number, number] = [Infinity, Infinity], group: Group = 'base'): Placed {
  const out: Placed = { pens: [], stamps: [] }, on = { group, fades: false, board: true as const, centre: [0, 0, 0] as Vec3, normal: [0, 0, 0] as Vec3, least: 1 }, at = (x: number, y: number): Vec3 => [(x - 400) / unit, (y - 400) / unit, 0];
  for (const l of layers) {
    if (l.kind === 'capsules') { for (let i = 0; i < l.count; i++) { const o = INSTANCE_WORDS * i, c = l.caps; if (!(c[o + 4]! > 0) || Math.abs(c[o]! - 400) > reach[0] || Math.abs(c[o + 1]! - 400) > reach[1]) continue; out.pens.push({ ...on, alpha: c[o + 5]!, a: at(c[o]!, c[o + 1]!), b: at(c[o + 2]!, c[o + 3]!), ps: c[o + 4]! / 1.2 }); } continue; }
    if (l.kind === 'ribbons') continue; // its sources carry no strokes (`skyLit`)
    const sheet = l.atlas === 'stars' ? 'sparks' : l.atlas; if (sheet !== 'dots' && sheet !== 'knots' && sheet !== 'cores' && sheet !== 'sparks') continue;
    for (const q of l.instances) { const [a, b, c, d] = q.m, s = Math.hypot(a, b), t = Math.hypot(c, d); if (!(s > 0) || !(t > 0)) continue; const alpha = q.alpha > 1 ? (q.alpha % 2 || 1) : q.alpha, even = Math.abs(s - t) < .02 * s && sheet !== 'cores' && !(sheet === 'dots' && q.layer === LIT_SPIKE_TILE);
      const k = sheet === 'dots' ? ink[q.layer] ?? 1 : 1, g = sheet === 'dots' ? spike.k : 1; // only a star's core and spikes are dots drawn out, all of one tile
      out.stamps.push(even ? { ...on, alpha, at: at(q.x, q.y), u: [a / s, b / s, 0], v: [c / t, d / t, 0], sheet, tile: q.layer, wide: s * k, grow: 0 } : { ...on, alpha, at: at(q.x, q.y), u: [a * g / unit, b * g / unit, 0], v: [c * g / unit, d * g / unit, 0], sheet, tile: sheet === 'dots' ? spike.tile : q.layer, wide: 0, grow: -1 }); }
  }
  return out;
}
