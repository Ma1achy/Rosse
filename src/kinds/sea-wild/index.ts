/**
 * What lives in the seas of generated worlds (src/alien-seas/wild.ts): stalks, reefs, swimmers, mats and the lamps of the deep, grown once for a world and set out over its own sea floor in squares, each turned
 * another way, every thing as high over that floor as it stood over its maker's. Imagined: only where the planet's record carries a seed of such life and its sea meets their needs.
 */
import type { LaidMaker } from '../../craft/laid/scene';
import { type Copy, item, laidKind } from '../../craft/laid/kind';
import { cellMiddle, inCell } from '../../engine/place';
import { inFrame, standing } from '../../engine/stand';
import type { Lamp } from '../../engine/surface/lamps';
import type { V3 } from '../../engine/matter/types';
import { seaMaker } from '../../alien-seas/seas';
import { type Ask, grownIn, middleOf, sceneOf, turnedBy, wildSea, zoneAt } from '../../alien-seas/wild';

/** Width of a square, m: what the makers peopled is 72 wide and more. And how far off it is there: clear sea lets nobody see farther, but from the air. */
const SQUARE = 52, SEEN = 180;
/** Nothing that belongs under water comes nearer to its skin, m, or stands in less water. */
const SKIN = 0.5, LEAST = 1.5;
const maker: LaidMaker<Ask> = { version: `wild ${seaMaker.version}`, scene: sceneOf };
const dot = (a: readonly number[], b: readonly number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!;

export const seaWild = laidKind('sea-wild', maker, {
  under: ['body'], imagined: true, alone: true, sceneMs: 90000, soft: (a: Ask) => !('rock' in a), fields: { reads: ['land.height', 'water.depth'] },
  wanted: s => s.spheres.some(x => wildSea(x.land?.planet)) ? {} : null,
  layers: [{ cellM: SQUARE, reachM: SEEN }],
  *items(ctx, cell) {
    const body = ctx.body, sea = wildSea(body?.land?.planet); if (!body || !sea) return;
    const R = body.radiusM, mid = cellMiddle(cell, R).dir, at = (dir: V3) => ({ body: body.id, dir, radiusM: R });
    // Under the sea and not under a lake: its floor lies under the world's zero, and there is water on it.
    const floor = (dir: V3): number | null => { const h = ctx.fields.at('land.height', at(dir)); return h < 0 && ctx.fields.at('water.depth', at(dir)) > 0 ? h : null; };
    const deep = floor(mid), zone = deep === null ? undefined : zoneAt(sea, -deep); if (!zone) return;
    const turn = standing(mid), [x, y] = [inFrame(turn, [1, 0, 0]), inFrame(turn, [0, 1, 0])] as const, origin: [number, number, number] = [mid[0] * R, mid[1] * R, mid[2] * R];
    const there = (a: number, b: number): V3 => { const v = [0, 1, 2].map(k => origin[k]! + a * x[k]! + b * y[k]!), l = Math.hypot(...v); return [v[0]! / l, v[1]! / l, v[2]! / l]; };
    // Half of the square: cells are not quite square, nor all as wide.
    const side = (u: number, v: number) => { const p = inCell(cell, u, v), d = [0, 1, 2].map(k => (p[k]! - mid[k]!) * R); return Math.hypot(dot(d, x), dot(d, y)); }, half = Math.min(36, Math.max(side(1, 0.5), side(0.5, 1)));
    const quarter = Math.floor(4 * ctx.chance(0, 1)), { stood, lamps } = grownIn(sea, zone), heights = new Map<number, number | null>();
    /** How much higher the floor lies here than under the maker, for what stands at x, y on the maker's axes, turned; null: it cannot stand there. On a net of two metres: neighbours go up and down together. */
    const lift = (a: number, b: number, high: number, z: number): number | null => {
      if (Math.abs(a) > half || Math.abs(b) > half) return null;
      if (zone.on === 'skin') return z > -30 ? 0 : null;
      const read = (i: number, j: number) => { const k = (i + 512) * 1024 + j + 512; let h = heights.get(k); if (h === undefined) heights.set(k, h = floor(there(2 * i, 2 * j))); return h; };
      const i = Math.floor(a / 2), j = Math.floor(b / 2), u = a / 2 - i, v = b / 2 - j, [p, q, r, s] = [read(i, j), read(i + 1, j), read(i, j + 1), read(i + 1, j + 1)]; if (p === null || q === null || r === null || s === null) return null;
      const h = (p! * (1 - u) + q! * u) * (1 - v) + (r! * (1 - u) + s! * u) * v, up = h - high; return h < -LEAST && z + up < -SKIN ? up : null;
    };
    const turned = (a: number, b: number): [number, number] => [[a, b], [-b, a], [-a, -b], [b, -a]][quarter]! as [number, number], place = { frame: cell.frame, offset: origin, turn }; let n = 0;
    let lit: Lamp[] = lamps.flatMap(({ lamp, high }) => { const [a, b] = turned(lamp.p[0], lamp.p[1]), up = lift(a, b, high, lamp.p[2]); return up === null ? [] : [{ ...lamp, p: [a, b, lamp.p[2] + up] as V3 }]; });
    for (const { laid, high } of stood) {
      const copies: Copy[] = laid.copies.flatMap((c, i) => { const p = middleOf(laid, c.m), up = lift(...turned(p[0], p[1]), high[i]!, p[2]); return up === null ? [] : [{ m: turnedBy(c.m, quarter, up), tint: c.tint }]; }), k = n++;
      if (copies.length) { yield item(k, place, { shape: laid.shape, copies }, [], lit); lit = []; }
    }
  },
});
