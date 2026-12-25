// Worlds of the atlas as scenes: the numbers of a record are the numbers of the scene, and each opens in sunlight.
import { expect, it } from 'vitest';
import { ATLAS } from '../../../src/atlas';
import bodies from '../../../src/atlas/bodies.json';
import { gravity, light } from '../../../src/atlas/laws';
import { all } from '../../../src/atlas/record';
import { bodiesOf, missing, planetOf } from '../../../src/atlas/world';
import { AU_M } from '../../../src/photometric/body/scene';
import { fromUnixMs } from '../../../src/universe/clock';
import { rig } from '../interface/rig';

const ws = all(), now = fromUnixMs(Date.UTC(2026, 11, 25));
it('keeps for the list exactly what the records say of every world that has a scene', () => {
  expect(bodies).toEqual(JSON.parse(JSON.stringify(ws.filter(w => !missing(w)).map(bodiesOf)))); expect(ATLAS.length).toBe(237); expect(ws.filter(w => missing(w)).length).toBe(19);
});
it('gives each world its size, weight, warmth and light', () => {
  for (const a of ATLAS) {
    const w = ws.find(x => 'atlas-' + x.id === a.id)!, s = a.make(now), world = s.spheres.find(x => x.id === 'world')!, p = planetOf(w);
    expect(s.frame.id).toBe(a.id); expect(world.radiusM / 6.371e6).toBeCloseTo(w.body.radius, 9); expect(world.gravity).toBeCloseTo(gravity(w.body.mass, w.body.radius), 9); expect(p.warmth).toBeCloseTo(w.T + 273.15, 9);
    // Sunlight there, over the Earth's.
    const sun = s.spheres[0]!, d = Math.hypot(...world.position.map((x, i) => x - sun.position[i]!)), lit = (sun.radiusM / 6.957e8) ** 2 * (sun.temperatureK / 5772) ** 4 / (d / AU_M) ** 2;
    if (w.stars.length === 1) expect(lit / light(w), a.id).toBeCloseTo(1, 6);
    expect(s.spheres.length, a.id).toBe(w.stars.length + 1 + w.moons.length + (w.host ? 1 : 0)); expect(new Set(s.spheres.map(x => x.id)).size).toBe(s.spheres.length);
    for (const b of s.spheres) if (b !== world) expect(Math.hypot(...b.position.map((x, i) => x - world.position[i]!)), `${a.id} ${b.id}`).toBeGreaterThan(world.radiusM + b.radiusM);
    expect(Object.values(p.gases).reduce((x, y) => x + y, 0), a.id).toBeLessThan(1.001);
  }
});
it('opens one in the middle of the picture', async () => {
  const { engine } = rig(720, 450);
  for (const id of ['atlas-ferrow', 'atlas-cairn']) {
    engine.loadScene(id); await new Promise(r => setTimeout(r)); expect(engine.system!.frame.id).toBe(id);
    const s = engine.project(engine.sphere('world')!.position)!; expect(s[0]).toBeCloseTo(720, 0); expect(s[1]).toBeCloseTo(450, 0); expect(engine.size('world')).toBeGreaterThan(.1);
  }
});
