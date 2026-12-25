/** The kept cameras and suns of the alien places (src/alien/views.json) are those their makers give, so that none goes stale. A place takes seconds to minutes, so they are shared out over four files. */
import { expect, it } from 'vitest';
import kept from '../../src/alien/views.json';
import { ALIENS, OF_HOLM, alienScene, alienSoon, isWild, type AlienId } from '../../src/alien/places';
import { PLACES } from '../../src/alien/old/wild-worlds/places.ts';

export const VIEWS = ALIENS.flatMap(id => (isWild(id) ? Object.keys(PLACES[id]!.cams) : OF_HOLM[id] ?? ['']).map(cam => ({ name: `${id}-${cam}`, id: id as AlienId, cam })));
/** As the tool writes them (tools/alien/views.ts). */
const written = (view: object) => JSON.parse(JSON.stringify(view).replaceAll(/"[^"]*\/(plates\/[^"]*)"/g, '"$1"')) as unknown;
export function heldAgainstMakers(part: number): void {
  it.each(VIEWS.filter((_, n) => n % 4 === part).map(v => [v.name, v] as const))('keeps the view of %s as its maker has it', async (name, { id, cam }) => {
    await alienSoon(id); expect(name in kept, name).toBe(true); expect(written(alienScene({ id, ...cam && { cam } }).view)).toEqual((kept as Record<string, unknown>)[name]);
    // The runner wants to hear from a long test.
    await new Promise(r => setTimeout(r, 20));
  }, 600000);
}
