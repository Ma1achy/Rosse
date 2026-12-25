/**
 * Opening an imagined place on the page's own thread asks no maker: camera, sun and level are kept, and the ground's heights wait for the pages of the workers. Here the page has its globals,
 * and whoever starts a scene or a core breaks.
 */
import { expect, it, vi } from 'vitest';

vi.mock('../../src/alien/old/living-ground/kit.ts', async whole => { const k = await whole<typeof import('../../src/alien/old/living-ground/kit.ts')>(); return { ...k, Scene: class { constructor() { throw new Error('A maker was asked on the page'); } } }; });
vi.mock('../../src/engine/wasm', async whole => { const w = await whole<typeof import('../../src/engine/wasm')>(); return { ...w, wasmCore: (name: string, _: unknown, version: string) => ({ version, here: () => true, soon: async () => {}, drop: () => {}, ask: () => { throw new Error(`The core '${name}' was asked on the page`); } }) }; });
const { NAMED } = await import('../../src/ui/by-name'), { systemFrames } = await import('../../src/photometric/body/scene');
vi.stubGlobal('document', {}); vi.stubGlobal('Worker', class {});

const alien = NAMED.filter(n => n.id.startsWith('alien-'));
it('opens every imagined place without asking a maker, in little time', () => {
  expect(alien.length).toBeGreaterThan(90); let worst = 0, who = '';
  for (const n of alien) { const at = performance.now(), s = n.make(0n as never), c = n.camera(s, 1), ms = performance.now() - at; if (ms > worst) { worst = ms; who = n.id; } expect(c.flyPos!.every(Number.isFinite), n.id).toBe(true); expect(c.fovYDeg, n.id).toBeGreaterThan(0); expect(n.up(s).every(Number.isFinite), n.id).toBe(true); }
  console.log('longest on the page', who, worst.toFixed(1), 'ms'); expect(worst, who).toBeLessThan(250);
});
it('does not say its heights before its pages have come', () => { const w = systemFrames(alien[0]!.make(0n as never)).solid[0]!; expect(w.waits).toBe(true); expect(w.height).toBeUndefined(); });
