import { expect, it } from 'vitest';
import { convert, convertVector } from '../../src/core/frames';
import { inFrame, standing } from '../../src/engine/stand';
import { AGE_CASTS, ELSE_CASTS, ORBIT_MOMENTS, ageCamera, ageWorld, fallCamera, fallWorld, sunOf } from '../../src/fauna/cast/worlds';
import { livingPlace, type LivingId } from '../../src/flora/sites/all';
import { alienAnimal } from '../../src/kinds/alien-animal/index';
import { animal } from '../../src/kinds/animal/index';
import { direction } from '../../src/photometric/body/land/cube';
import { systemFrames } from '../../src/photometric/body/scene';
import { MILKY_WAY_KPC_PER_UNIT } from '../../src/photometric/milky-way';
import { flightFrames } from '../../src/photometric/scene/frames';

type V3 = [number, number, number];
it.each([...AGE_CASTS, ...ELSE_CASTS])('%s is a place on its world, with its sun and its picture\'s eye', c => {
  const s = ageWorld(c), w = s.spheres.find(x => x.id === 'world')!, sun = s.spheres.find(x => x.id === 'sun')!, { ground } = systemFrames(s).solid.find(x => x.ground.id.endsWith('/world/ground'))!, p = w.land!.place!; expect(p.maker).toBe(`l-${c}`); const mine = (ELSE_CASTS as readonly string[]).includes(c); expect([animal, alienAnimal].map(k => k.wanted!(s) !== null)).toEqual([!mine, mine]);
  const up = direction(...p.at), turn = standing(up, p.heading), foot = convertVector([...up] as V3, ground, s.frame), l = Math.hypot(...foot), d = sun.position.map((x, k) => x - w.position[k]! - foot[k]! / l * w.radiusM), far = Math.hypot(...d), on = ([[1, 0, 0], [0, 1, 0], [0, 0, 1]] as const).map(a => { const v = convertVector(inFrame(turn, a) as V3, ground, s.frame), m = Math.hypot(...v); return v.reduce((q, x, k) => q + x * d[k]!, 0) / m / far; });
  const [az, el] = sunOf(c); expect(Math.asin(on[2]!) * 180 / Math.PI).toBeCloseTo(el, 3); expect(Math.sin(Math.atan2(on[1]!, on[0]!) - az * Math.PI / 180)).toBeCloseTo(0, 5);
  // The eye stands as high over the middle of the place as in the old picture.
  const cam = ageCamera(s, c), eye = cam.place!.at.offset, seen = livingPlace(`l-${c}` as LivingId).view.eye, along = eye.reduce((q, x, k) => q + x * up[k]!, 0); expect(Math.hypot(...eye.map((x, k) => x - along * up[k]!))).toBeCloseTo(Math.hypot(seen[0], seen[1]), 2);
  expect(w.thrown ? 1 : 0).toBe(c === 'last-day' ? 1 : 0); expect(s.spheres.length).toBe(c === 'last-day' ? 3 : 2);
}, 120_000);
it('shows the fall from orbit at its three moments, from where the old picture was taken', () => {
  for (const m of Object.keys(ORBIT_MOMENTS) as (keyof typeof ORBIT_MOMENTS)[]) {
    const s = fallWorld(m), cam = fallCamera(s), { ground } = systemFrames(s).solid.find(x => x.ground.id.endsWith('/world/ground'))!, eye = convert({ frame: flightFrames(MILKY_WAY_KPC_PER_UNIT, systemFrames(s)).scene, cell: [0, 0, 0], offset: cam.flyPos! }, ground).offset, r = Math.hypot(...eye);
    expect(r / 6.371e6, m).toBeCloseTo(4.3, 2); expect(Math.asin(eye[2]! / r) * 180 / Math.PI).toBeCloseTo(14, 1); expect(Math.atan2(eye[1]!, eye[0]!) * 180 / Math.PI).toBeCloseTo(-68, 1);
  }
}, 120_000);
