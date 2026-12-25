/** Opening an old place on the page's own thread asks no maker: camera, sun, opening and size are kept, and the ground's heights wait for the pages of the workers. Here the page has its globals, and whoever starts a scene or a core breaks. */
import { expect, it, vi } from 'vitest';

vi.mock('../../src/alien/old/living-ground/kit.ts', async whole => { const k = await whole<typeof import('../../src/alien/old/living-ground/kit.ts')>(); return { ...k, Scene: class { constructor() { throw new Error('A maker was asked on the page'); } } }; });
vi.mock('../../src/made/old/living-ground/kit.ts', async whole => { const k = await whole<typeof import('../../src/made/old/living-ground/kit.ts')>(); return { ...k, Scene: class { constructor() { throw new Error('A maker was asked on the page'); } } }; });
vi.mock('../../src/engine/wasm', async whole => { const w = await whole<typeof import('../../src/engine/wasm')>(); return { ...w, wasmCore: (name: string, _: unknown, version: string) => ({ version, here: () => true, soon: async () => {}, drop: () => {}, ask: () => { throw new Error(`The core '${name}' was asked on the page`); } }) }; });

const { ALIENS } = await import('../../src/alien/places');
const { alienCamera, alienWorld } = await import('../../src/alien/worlds');
const { MADE, WORKS, systems, systemOf } = await (async () => ({ MADE: (await import('../../src/made/pictures')).PICTURES, WORKS: (await import('../../src/made/works/index')).WORKS, systems: (await import('../../src/photometric/body/scene')).systemFrames, systemOf: (await import('../../src/photometric/body/living/scenes')).systemOf }))();
vi.stubGlobal('document', {}); vi.stubGlobal('Worker', class {});

it('buildings, streets, stations, craft and instruments', () => {
  for (const id of [...MADE.map(p => `made ${p[0]}`), ...WORKS.map(w => `work ${w}`)]) { const s = systemOf(id); expect(s?.look, id).toBeTruthy(); expect(s!.look!.eye.every(Number.isFinite), id).toBe(true); expect(systems(s!).solid.length, id).toBeGreaterThan(0); }
});
it('alien places, with those of other peoples', () => {
  for (const id of ALIENS) { const s = alienWorld({ id }), c = alienCamera(s, { id }); expect(c.flyPos!.every(Number.isFinite), id).toBe(true); expect(c.fovYDeg, id).toBeGreaterThan(0); }
});
it('the heights of an alien place are not said before its pages have come', () => { const w = systems(alienWorld({ id: ALIENS[0]! })).solid[0]!; expect(w.waits).toBe(true); expect(w.height).toBeUndefined(); });
