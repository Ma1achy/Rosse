/** Animals of Earth, of now and of other ages, grown from records of measured bones and flesh (src/fauna/cast). */
import { madeCell } from '../../engine/made-land';
import { castAt, middleOf } from '../../fauna/cast/land';
import { castItems } from '../../fauna/cast/scenes';
import { after, animalAt, animalKind } from '../../fauna/kind';

export const animal = animalKind('animal', {
  // A place of an old cast (`l-hell-creek`) has its animals where they stood.
  wanted: s => s.spheres.some(x => x.land?.place && castAt(x.land.place.maker)) ? {} : null,
  place: { layers: [{ cellM: 1500, reachM: 4000 }], *items(ctx, cell) {
    const made = ctx.body && madeCell(ctx.body, cell), cast = made && castAt(made.maker); if (!made || !cast) return;
    const [x0, y0] = middleOf(cast); let n = 0;
    for (const { being, at: [x, y, z], turn } of castItems(cast)) { const k = n++, p = made.there(x - x0, y - y0, z); if (made.uv(p)) yield animalAt(k, { frame: cell.frame, offset: [...p] as [number, number, number], turn: after(made.turn, turn) }, being, { seenM: 4000 }); }
  } },
});
