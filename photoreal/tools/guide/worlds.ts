// Systems as they come, for the tools: every sunlike star of a slab of one galaxy, in order, none picked.
import { openCatalogue } from '../../src/universe/catalogue';
import { Namer, type Home } from '../../src/names/name';
import { numberOf } from '../../src/names/number';
import type { Thing } from '../../src/contents/stars';
import type { Family } from '../../src/names/pack';
import type { SystemInput } from '../../src/guide/layers/system';
import type { Vec3 } from '../../src/universe/interface';
export const GALAXY = { level: 10, cell: [107, 334, 77] as Vec3, path: [0] };
export const namer = () => new Namer(openCatalogue(), 1, { life: true, people: true });
export interface Star { t: Thing; home: Home; input: SystemInput }
export function* stars(N: Namer, families: readonly Family[] = ['sunlike star', 'red dwarf', 'yellow-white star'], from = 0): Generator<Star> {
  const home = N.home(GALAXY)!;
  for (let i = from; i < from + 400000; i++) for (const f of families) for (const t of home.contents.cell(f, [500 + i % 30, Math.floor(i / 30) % 30, Math.floor(i / 900)])) {
    const system = home.system(t); if (!system.worlds.length) continue;
    const id = numberOf({ galaxy: GALAXY, inner: t.inner }).replace(/ /g, ''), name = N.name({ galaxy: GALAXY, inner: t.inner })?.name ?? id;
    yield { t, home, input: { id, name, seed: t.name, age: t.age, family: f, system, names: home.worldNames(t, system) } };
  }
}
