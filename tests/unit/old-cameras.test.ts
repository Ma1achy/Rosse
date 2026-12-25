/**
 * The cameras of the old places as the page itself puts them, which knows no height of the land before its map has come: each must stand over the land that the makers then raise there.
 * A few by default; OLD_CAMERAS=1 for every building, street and imagined place, some minutes.
 */
import { afterEach, expect, it, vi } from 'vitest';
import type { V3 } from '../../src/photometric/body/light';
import { ALIENS, type AlienId } from '../../src/alien/places';
import { alienCamera, alienWorld } from '../../src/alien/worlds';
import { WORKS, type WorkId } from '../../src/made/works/index';
import { systemOf } from '../../src/photometric/body/living/scenes';
import { finestLevel } from '../../src/photometric/body/land/cube';
import { groundHeight, world } from '../../src/photometric/body/land/relief';
import { systemFrames, type BodyScene } from '../../src/photometric/body/scene';
import { convertVector } from '../../src/core/frames';

const ALL = !!process.env.OLD_CAMERAS, page = <T>(f: () => T): T => { vi.stubGlobal('Worker', class {}); try { return f(); } finally { vi.unstubAllGlobals(); } };
afterEach(() => { vi.unstubAllGlobals(); });
/** How far over the land a point is, m; `at`: from the world's middle, on the axes that turn with it. */
function over(scene: BodyScene, at: V3): number {
  const ball = scene.spheres.find(s => s.id === 'world')!, l = Math.hypot(...at);
  return l - ball.radiusM - (ball.land ? groundHeight(world(ball.land, ball.radiusM), finestLevel(ball.radiusM))(at.map(x => x / l) as V3) : 0);
}
it('buildings and streets', () => {
  for (const id of ALL ? WORKS : ['b-cottage', 'b-light', 'a-village'] as WorkId[]) {
    const scene = page(() => systemOf(`work ${id}`))!, ball = scene.spheres.find(s => s.id === 'world')!, g = systemFrames(scene).solid.find(s => s.ground.id.endsWith('/world/ground'))!;
    const h = over(scene, [...convertVector(scene.look!.eye.map((x, i) => x - ball.position[i]!) as V3, scene.frame, g.ground)] as V3);
    // A shop's camera may stand on a stair or in a boat, none in the air.
    expect(h, id).toBeGreaterThan(0.2); expect(h, id).toBeLessThan(60);
  }
}, 1_800_000);
it('imagined places', () => {
  for (const id of ALL ? ALIENS : ['slake', 'latch-door', 'folk-seat'] as AlienId[]) {
    const [scene, c] = page(() => { const s = alienWorld({ id }); return [s, alienCamera(s, { id })] as const; });
    expect(over(scene, [...c.place!.at.offset] as V3), id).toBeGreaterThan(0);
  }
}, 7_200_000);
