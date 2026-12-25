/**
 * The even mist of a living place's old picture, as its record has it (`mist`: light lost for each metre): in a ball about the eye of that picture, as far as the old program followed it
 * (living-ground/draw main.rs `beam`, 160 m). It has no body of its own to see; the march of the air takes it in (engine/surface/mist.ts).
 */
import { kind, type Item } from '../../engine/kind';
import { madeCell } from '../../engine/made-land';
import { isLiving } from '../../ground/makers';
import { livingPlace } from '../../flora/sites/all';
import { substance } from '../../engine/matter/substances';
import { materialRow } from '../../engine/matter/types';
import wgsl from './mist.wgsl?raw';

export const MIST_M = 160;
/** `loss`: of light, for each metre; `ahead`: how much of what it throws goes on ahead, 0 to 1. */
export interface Standing { loss: number; ahead: number }
/** Null where the record has none. A record with three numbers has one for each colour: their mean, as the old program took its steps. */
export function mistOfPlace(maker: string): Standing | null {
  const { mist, mistg } = livingPlace(maker as Parameters<typeof livingPlace>[0]).sky, each = typeof mist === 'number' ? [mist] : mist ?? [0], loss = each.reduce((a, b) => a + b, 0) / each.length;
  return loss > 0 ? { loss, ahead: mistg ?? 0.72 } : null;
}

const GREY = materialRow({ sub: [substance('grey'), 0xffffffff, 0xffffffff, 0xffffffff], rough: 0.5 });
export const standingMist = kind({
  id: 'standing-mist',
  under: ['body'],
  wanted: s => s.spheres.some(x => { const m = x.land?.place?.maker; return !!m && isLiving(m) && !!mistOfPlace(m); }) ? {} : null,
  place: {
    layers: [{ cellM: 600, reachM: 1200 }],
    *items(ctx, cell): Iterable<Item<Standing, never>> {
      const made = ctx.body && madeCell(ctx.body, cell);
      if (!made || !isLiving(made.maker)) return;
      const mist = mistOfPlace(made.maker), eye = made.there(...livingPlace(made.maker).view.eye);
      // It belongs to the cell its middle lies in.
      if (mist && made.uv(eye)) yield { n: 0, place: { frame: cell.frame, offset: [eye[0], eye[1], eye[2]], turn: made.turn }, data: mist };
    },
  },
  reachM: () => MIST_M,
  mist: (m: Standing) => [{ is: 'even', at: [0, 0, 0], half: [MIST_M, MIST_M, MIST_M], loss: m.loss, g: m.ahead }],
  levels: [{ error: () => ({ lengthM: 0.001, light: 0 }), corners: 3, bytes: () => 0 }],
  row: { fixed: { mat: 'material' } },
  fixed: () => ({ mat: GREY }),
  gpu: { wgsl },
});
