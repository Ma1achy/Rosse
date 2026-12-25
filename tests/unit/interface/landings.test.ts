import { expect, it } from 'vitest';
import { LANDINGS } from '../../../src/ui/places';
import { KINDS } from '../../../src/kinds/index';
import { rig } from './rig';

it.each(LANDINGS.map(p => p.id))('%s: a seed, a spot and an hour bring one down to a living ground in low sun', id => {
  const p = LANDINGS.find(x => x.id === id)!, r = rig(720, 450); r.m.attach(r.engine); r.engine.loadScene(id);
  for (let k = 0; k < 40 && (r.engine as unknown as { trip: unknown }).trip; k++) r.run(1);
  const w = r.engine.system!.spheres.find(s => s.id === p.ground!.world)!, at = r.engine.over(w); expect(w.land!.grown).toBe(true); expect(at.lat).toBeCloseTo(p.ground!.lat, 4); expect(at.lon).toBeCloseTo(p.ground!.lon, 4); expect(at.height).toBeCloseTo(1.7, 1);
  expect(KINDS.filter(k => k.wanted?.(r.engine.system!)).map(k => k.id)).toEqual(expect.arrayContaining(['tree', 'herb']));
}, 120000);
