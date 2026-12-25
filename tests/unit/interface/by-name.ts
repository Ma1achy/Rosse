/** Every place that stands in no list opens by its name, seen from over its ground, and a link finds it again. A world takes seconds, so the names are shared out over four files. The solved lands and the fungi take up to a minute each: two of each stand for them here, and their light is held by by-name-light. */
import { expect, it } from 'vitest';
import { systemFrames } from '../../../src/photometric/body/scene';
import { NAMED, namedPlace } from '../../../src/ui/by-name';
import { rig } from './rig';

const FEW = new Set(['place-n-pan', 'place-n-cave', 'fungi-agaric', 'green-boulder']), asked = NAMED.filter(n => !/^(place-n-|fungi-|green-)/.test(n.id) || FEW.has(n.id));
export function opensAll(part: number): void {
  it.each(asked.filter((_, n) => n % 4 === part).map(n => [n.id] as const))('opens %s', async id => {
  const { m, engine } = rig(720, 450); m.attach(engine); expect(await engine.openNamed(namedPlace(id)!)).toBe(true);
  const s = engine.system!, c = engine.session.camera, g = systemFrames(s).solid.find(x => x.ground.id.endsWith('/world/ground'))!; expect(s.frame.id).toBe(id);
  const eye = c.place!.at, high = Math.hypot(...eye.offset), up = eye.offset.map(x => x / high) as [number, number, number]; expect(eye.frame.id).toBe(g.ground.id);
  // Over the ground, and near enough to it to be the old picture's eye. A giant has none: there the eye is at the height its old picture counts from.
  if (s.spheres.find(x => x.id === 'world')!.land) expect(high - g.radius - (g.height?.(up) ?? 0)).toBeGreaterThan(0); else expect(high - g.radius).toBeGreaterThan(-1); expect(high - g.radius - (g.height?.(up) ?? 0)).toBeLessThan(5000); expect(c.flyQuat!.every(Number.isFinite)).toBe(true); expect(c.fovYDeg).toBeGreaterThan(5);
  // A link finds it again.
  const kept = engine.extra(); engine.loadScene('two-suns'); engine.putExtra(kept); expect(engine.system!.frame.id).toBe(id);
}, 120000);
}
