// A solved page handed on through the shared interface (../landforms/interface.md): height with detail, and materials by name.
import { type Ground, type Look as Coat } from '../landforms/scene.ts';
import type { Material } from '../planet-surfaces/materials.ts';
import { type Grid, blockMax, grid } from '../planet-lava/trace.ts';
import { sat, shared, smooth } from '../planet-lava/fast.ts';
import { MAT, type Patch } from './page.ts';
import { EARTHLOOK, type Clim, type Look, Q, type SceneArgs, heightAt, read } from './scene.ts';

const NAME: Record<number, [Material, number]> = { [MAT.soil]: ['soil', 1], [MAT.lava]: ['lavaRock', 1.3], [MAT.ash]: ['basalt', 1.15], [MAT.scoria]: ['basalt', 0.95], [MAT.pumice]: ['limestone', 1.3], [MAT.gravel]: ['shale', 1], [MAT.dome]: ['shale', 1.3], [MAT.rock]: ['shale', 1.05], [MAT.sinter]: ['oldSnow', 0.72], [MAT.mud]: ['shale', 2.1], [MAT.sulphur]: ['ash', 1.6], [MAT.ice]: ['oldIce', 0.8], [MAT.granite]: ['granite', 0.85], [MAT.dike]: ['basalt', 1.1], [MAT.frost]: ['oldIce', 1.1], [MAT.tuff]: ['redRock', 0.8], [MAT.sand]: ['sand', 1], [MAT.reef]: ['limestone', 0.8], [MAT.columns]: ['basalt', 1.2] };
/** The page as a shared-interface ground. far: country past its edge. */
export function pageGround(p: Patch, far: (x: number, y: number) => number, clim: Clim, look: Partial<Look> = {}): Ground {
  const o = grid(512, p.size * 5, shared(512 * 512)), c = o.size / 512; for (let j = 0; j < 512; j++) for (let i = 0; i < 512; i++) o.h[j * 512 + i] = far((i + 0.5) * c - o.size / 2, (j + 0.5) * c - o.size / 2);
  const gs: Grid[] = [blockMax(grid(p.n, p.size, p.h)), blockMax(o)], A = { p, gs, look: { ...EARTHLOOK, ...look }, clim, cam: { eye: [0, 0, 0] } } as unknown as SceneArgs; let top = -1e9, low = 1e9; for (const z of p.h) { if (z > top) top = z; if (z < low) low = z; }
  return { top: top + 12, low, steep: true, height: (x, y, fp) => heightAt(A, x, y, fp), look: (x: number, y: number, _z: number, steep: number, _fp: number, k: Coat) => {
    read(A, x, y, true); const [m, b] = NAME[Q.mat]!; k.put(m, 1); k.put('redRock', 0.6 * sat(Q.tint)); const s = 1 - smooth(0.6, 1, steep); k.put('dryGrass', 0.7 * Q.veg * s); k.put('forest', smooth(0.45, 0.85, Q.veg) * s); k.put('snow', smooth(0.3, 0.6, Q.snow)); k.mul = Q.veg > 0.4 || Q.snow > 0.4 ? 1 : b; k.rough = Q.mat === MAT.lava ? 0.1 : 0.05; } };
}
