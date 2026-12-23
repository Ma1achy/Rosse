import { expect, it } from 'vitest';
import { defaultParams } from '../../src/photometric/procedural';
import { buildGalaxyStructureContext } from '../../src/photometric/subsystems/galaxy-field';
import { VolumetricLightingCompiler } from '../../src/photometric/volumetric-lighting';
import { VtHost, vtSceneVolume } from '../../src/photometric/volume/host';
import { VtPrimKind } from '../../src/photometric/volume/layout';
import type { CameraState } from '../../src/rosse-core/camera';
import { makeDefaultObs } from '../../src/session/defaults';

// Scene builds overlap. One that was superseded can finish last, and must
// leave the buffers that every scene shares alone.
it('only the current scene writes the shared buffers, whatever order builds finish in', async () => {
  const log: string[] = [];
  const finish: Record<string, () => void> = {};
  const host = Object.assign(Object.create(VtHost.prototype), {
    scene: null, emptyKey: '', building: '', fills: 0,
    destroyScene: (s: { key: string }) => log.push(`destroy ${s.key}`),
    build: ({ key }: { key: string }) => new Promise(done => {
      finish[key] = () => done({ key, commit: () => log.push(`commit ${key}`) });
    }),
  }) as VtHost;
  const set = (key: string) => host.setScene({ key } as Parameters<VtHost['setScene']>[0]);
  set('old');
  set('new');
  finish.new!();
  await host.whenBuilt();
  finish.old!();
  await new Promise(r => setTimeout(r));
  expect(log).toEqual(['commit new', 'destroy old']);
  expect(host.sceneKey).toBe('new');
});

// A cluster prim names a catalogue record; the march looks its light up in
// the current catalogue, which changes before the new tree is ready.
it('hides cluster prims while a tree of another catalogue is still building', () => {
  const records = new Float32Array(1), kinds = [VtPrimKind.CAVITY, VtPrimKind.CLUSTER, VtPrimKind.CLOUD];
  const scene = { key: 'a', records, prims: [kinds.map(kind => ({ kind }))], primsAt: 9 };
  const host = Object.assign(Object.create(VtHost.prototype), {
    scene, building: 'a', build: () => new Promise(() => {}),
  }) as VtHost;
  const set = (key: string, splats: Float32Array) =>
    host.setScene({ key, catalogue: { splats, count: 1 } } as Parameters<VtHost['setScene']>[0]);
  set('ism edit', records);
  expect(scene.prims[0]!.map(p => p.kind)).toEqual(kinds);
  expect(scene.primsAt).toBe(9);
  set('new galaxy', new Float32Array(1));
  expect(scene.prims[0]!.map(p => p.kind)).toEqual([VtPrimKind.CAVITY, VtPrimKind.CLOUD]);
  expect(scene.primsAt).toBe(-1);   // rebuilt and uploaded with the next frame
});

it('builds the tree from the same volume whether the dust is shown or not', () => {
  const params = defaultParams({ dust: .7 }), ctx = buildGalaxyStructureContext(params);
  const camera = { inclDeg: 40, azDeg: 0, paDeg: 0, zoom: 1, width: 640, height: 480, baseScale256: 58, panGal: [0, 0, 0], flyPos: [0, 0, 0] } as unknown as CameraState;
  const compiler = new VolumetricLightingCompiler();
  const shown = compiler.compile(params, ctx, camera, { ...makeDefaultObs(), enableDust: true });
  const on = vtSceneVolume(shown, params.dust);
  const hidden = compiler.compile(params, ctx, camera, { ...makeDefaultObs(), enableDust: false });
  expect(hidden[3]).toBe(0);
  // The compiler reuses its array; a build reads its input after an await.
  expect(on[3]).toBeCloseTo(.7);
  expect(vtSceneVolume(hidden, params.dust)).toEqual(on);
});
